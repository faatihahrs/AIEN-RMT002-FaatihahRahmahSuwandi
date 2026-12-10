-- One-time owner setup. Does not change supplied seed or core table definitions.
BEGIN;
CREATE TABLE IF NOT EXISTS ops.stock_gate (
 merchant_id text PRIMARY KEY REFERENCES core.merchants,
 state text NOT NULL CHECK(state IN ('confirmed','blocked')),
 observed_ms bigint NOT NULL, last_success timestamptz, reason text,
 updated_at timestamptz NOT NULL DEFAULT clock_timestamp()
);
CREATE TABLE IF NOT EXISTS ops.product_confirmation (
 merchant_id text NOT NULL, product_id text NOT NULL,
 confirmed boolean NOT NULL, confirmed_at timestamptz,
 PRIMARY KEY(merchant_id,product_id)
);
CREATE TABLE IF NOT EXISTS ops.test_customer_chats (
 customer_id text PRIMARY KEY, chat_id bigint NOT NULL, enabled boolean NOT NULL DEFAULT true
);
CREATE TABLE IF NOT EXISTS ops.stock_reminders (
 id bigserial PRIMARY KEY, fingerprint text NOT NULL, customer_id text NOT NULL,
 merchant_id text NOT NULL, items jsonb NOT NULL,
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 expires_at timestamptz NOT NULL DEFAULT clock_timestamp()+interval '24 hours',
 status text NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','sent','expired','unknown'))
);
CREATE UNIQUE INDEX IF NOT EXISTS one_pending_stock_reminder ON ops.stock_reminders(fingerprint) WHERE status='pending';
CREATE TABLE IF NOT EXISTS ops.notice_outbox (
 id bigserial PRIMARY KEY, event_key text UNIQUE NOT NULL, kind text NOT NULL,
 chat_id bigint, text text NOT NULL, reminder_id bigint REFERENCES ops.stock_reminders,
 status text NOT NULL DEFAULT 'pending' CHECK(status IN('pending','sending','sent','unknown','cancelled')),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(), claimed_at timestamptz, sent_at timestamptz,
 message_id text, detail text
);
CREATE TABLE IF NOT EXISTS ops.order_identity (
 order_id text PRIMARY KEY REFERENCES core.orders, identity jsonb NOT NULL, response jsonb NOT NULL
);
CREATE TABLE IF NOT EXISTS ops.payment_claims (
 key text PRIMARY KEY, order_id text NOT NULL, kind text NOT NULL,
 amount numeric NOT NULL, status text NOT NULL CHECK(status IN ('sending','done','unknown','failed','review')),
 execution_id text, updated_at timestamptz NOT NULL DEFAULT clock_timestamp(), payment_ref text
);
CREATE TABLE IF NOT EXISTS ops.voucher_events (
 order_id text PRIMARY KEY, first_delay numeric NOT NULL, largest_reported_delay numeric NOT NULL
);
CREATE TABLE IF NOT EXISTS ops.merchant_scopes (
 token text PRIMARY KEY, merchant_id text NOT NULL REFERENCES core.merchants,
 expires_at timestamptz NOT NULL DEFAULT clock_timestamp()+interval '15 minutes'
);
-- Only narrowly scoped read access is added for mcp_reader. Tokens and recipient mappings stay private.
GRANT SELECT,INSERT,UPDATE ON ops.stock_gate,ops.product_confirmation,ops.test_customer_chats,
 ops.stock_reminders,ops.notice_outbox,ops.order_identity,ops.payment_claims,ops.voucher_events,ops.merchant_scopes TO ops_writer;
GRANT USAGE,SELECT ON SEQUENCE ops.stock_reminders_id_seq,ops.notice_outbox_id_seq TO ops_writer;

CREATE OR REPLACE FUNCTION ops.queue_ops(k text,msg text) RETURNS void
LANGUAGE sql VOLATILE SET search_path=pg_catalog,ops AS $$
 INSERT INTO ops.notice_outbox(event_key,kind,text) VALUES(k,'ops',msg) ON CONFLICT(event_key) DO NOTHING;
$$;

CREATE OR REPLACE FUNCTION ops.normalize_items(items jsonb) RETURNS jsonb
LANGUAGE sql IMMUTABLE SET search_path=pg_catalog AS $$
 SELECT coalesce(jsonb_agg(jsonb_build_object('sku',sku,'qty',qty) ORDER BY sku),'[]'::jsonb)
 FROM (SELECT upper(btrim(x->>'sku')) sku,sum((x->>'qty')::bigint) qty FROM jsonb_array_elements(items) x GROUP BY 1) q;
$$;

CREATE OR REPLACE FUNCTION ops.apply_shop(payload jsonb, observed bigint, exec_id text) RETURNS jsonb
LANGUAGE plpgsql VOLATILE SET search_path=pg_catalog,core,ops AS $$
DECLARE m text:=payload->>'merchant_id'; old ops.stock_gate; reason text:=nullif(payload->>'error','');
 r jsonb; product text; n int:=0; zeros jsonb:='[]'; prev int; oldstate text; q int; valid boolean:=true;
BEGIN
 PERFORM pg_advisory_xact_lock(84830,1);
 IF NOT EXISTS(SELECT 1 FROM core.merchants WHERE merchant_id=m AND active) THEN RAISE EXCEPTION 'Unknown active merchant'; END IF;
 SELECT * INTO old FROM ops.stock_gate WHERE merchant_id=m FOR UPDATE;
 IF old.observed_ms>observed THEN RETURN jsonb_build_object('merchant_id',m,'stale_ignored',true,'ok',false,'rows',0); END IF;
 IF old.observed_ms=observed THEN RETURN jsonb_build_object('merchant_id',m,'replayed',true,'ok',old.state='confirmed','rows',0); END IF;
 IF reason IS NULL AND payload->>'response_merchant_id' IS NOT NULL AND payload->>'response_merchant_id'<>m THEN reason:='Merchant identity mismatch'; END IF;
 IF reason IS NULL THEN
  IF jsonb_typeof(payload->'items') IS DISTINCT FROM 'array' THEN reason:='Invalid stock response: items must be an array';
  ELSIF jsonb_array_length(payload->'items')=0 THEN reason:='No usable stock records received';
  ELSE
   FOR r IN SELECT value FROM jsonb_array_elements(payload->'items') LOOP
    IF jsonb_typeof(r->'sku') IS DISTINCT FROM 'string' OR btrim(r->>'sku')='' OR
       coalesce(r->>'qty','') !~ '^\d+$' OR length(r->>'qty')>10 OR (r->>'qty')::numeric>2147483647
       OR jsonb_typeof(r->'qty') NOT IN ('number','string') THEN reason:='Invalid SKU or quantity'; EXIT; END IF;
    IF NOT EXISTS(SELECT 1 FROM core.products WHERE sku=upper(btrim(r->>'sku'))) THEN reason:='Unknown SKU in stock response'; EXIT; END IF;
   END LOOP;
   IF reason IS NULL AND EXISTS(SELECT 1 FROM jsonb_array_elements(payload->'items') v GROUP BY upper(btrim(v->>'sku')) HAVING count(*)>1) THEN reason:='Duplicate SKU in stock response'; END IF;
  END IF;
 END IF;
 oldstate:=coalesce(old.state,'unconfirmed');
 IF reason IS NOT NULL THEN
  INSERT INTO ops.stock_gate VALUES(m,'blocked',observed,old.last_success,left(reason,400),clock_timestamp())
  ON CONFLICT(merchant_id) DO UPDATE SET state='blocked',observed_ms=excluded.observed_ms,reason=excluded.reason,updated_at=excluded.updated_at;
  INSERT INTO ops.dead_letter(workflow,node,execution_id,business_key,error_message,payload,attempts)
  VALUES('WF1','Validate and confirm merchant stock',exec_id,m,left(reason,600),jsonb_build_object('merchant_id',m,'category',CASE WHEN payload->>'error' IS NULL THEN 'validation' ELSE 'http' END),CASE WHEN payload->>'error' IS NULL THEN 1 ELSE 3 END);
  IF oldstate<>'blocked' THEN PERFORM ops.queue_ops('blocked:'||m||':'||observed,'Stock unconfirmed: '||m||'. New orders paused. Previous stock and successful timestamps kept. Reason: '||left(reason,180)); END IF;
  RETURN jsonb_build_object('merchant_id',m,'ok',false,'rows',0,'error',left(reason,400));
 END IF;
 UPDATE ops.product_confirmation SET confirmed=false WHERE merchant_id=m;
 -- Existing/seeded items omitted from a response are explicitly unconfirmed.
 INSERT INTO ops.product_confirmation(merchant_id,product_id,confirmed)
 SELECT m,s.product_id,false FROM core.merchant_stock s WHERE s.merchant_id=m ON CONFLICT DO NOTHING;
 FOR r IN SELECT value FROM jsonb_array_elements(payload->'items') LOOP
  SELECT product_id INTO product FROM core.products WHERE sku=upper(btrim(r->>'sku'));
  q:=(r->>'qty')::int;
  SELECT qty INTO prev FROM core.merchant_stock WHERE merchant_id=m AND product_id=product;
  IF q=0 AND prev>0 THEN zeros:=zeros||jsonb_build_array(jsonb_build_object('merchant_id',m,'sku',upper(btrim(r->>'sku')))); END IF;
  INSERT INTO core.merchant_stock VALUES(m,product,q,clock_timestamp()) ON CONFLICT(merchant_id,product_id)
  DO UPDATE SET qty=excluded.qty,synced_at=excluded.synced_at;
  INSERT INTO ops.product_confirmation VALUES(m,product,true,clock_timestamp()) ON CONFLICT(merchant_id,product_id)
  DO UPDATE SET confirmed=true,confirmed_at=excluded.confirmed_at;
  n:=n+1;
 END LOOP;
 INSERT INTO ops.stock_gate VALUES(m,'confirmed',observed,clock_timestamp(),NULL,clock_timestamp()) ON CONFLICT(merchant_id)
 DO UPDATE SET state='confirmed',observed_ms=excluded.observed_ms,last_success=excluded.last_success,reason=NULL,updated_at=excluded.updated_at;
 IF jsonb_array_length(zeros)>0 THEN PERFORM ops.queue_ops('stockout:'||m||':'||observed,'Newly out of stock at '||m||': '||zeros::text); END IF;
 IF oldstate='blocked' THEN PERFORM ops.queue_ops('recovered:'||m||':'||observed,'Stock connection recovered: '||m||'. Included products are confirmed; omitted products remain unavailable.'); END IF;
 RETURN jsonb_build_object('merchant_id',m,'ok',true,'rows',n,'new_stockouts',jsonb_array_length(zeros),'stockouts',zeros);
END $$;

CREATE OR REPLACE FUNCTION ops.place_order(b jsonb) RETURNS jsonb
LANGUAGE plpgsql VOLATILE SET search_path=pg_catalog,core,ops AS $$
DECLARE lines jsonb; identity_value jsonb; old_identity jsonb; old_result jsonb; o core.orders;
 r jsonb; product core.products; stock core.merchant_stock; gate ops.stock_gate;
 unconfirmed boolean:=false; shortage jsonb:='[]'; unknown boolean:=false;
 total numeric:=8000; zone_value text; fp text; rid bigint; registered boolean:=false;
BEGIN
 PERFORM pg_advisory_xact_lock(84830,1);
 IF b->>'event' IS DISTINCT FROM 'order.created' OR jsonb_typeof(b->'order_id') IS DISTINCT FROM 'string' OR btrim(coalesce(b->>'order_id',''))='' OR length(b->>'order_id')>200
 OR jsonb_typeof(b->'customer_id') IS DISTINCT FROM 'string' OR btrim(coalesce(b->>'customer_id',''))='' OR length(b->>'customer_id')>200
 OR coalesce(b->>'merchant_id','') !~ '^M\d{3}$' OR jsonb_typeof(b->'items') IS DISTINCT FROM 'array'
 OR (b ? 'customer_note' AND jsonb_typeof(b->'customer_note') NOT IN ('string','null')) THEN
 RETURN jsonb_build_object('code',422,'response',jsonb_build_object('status','ditolak','alasan','event_tidak_valid')); END IF;
 IF jsonb_array_length(b->'items') NOT BETWEEN 1 AND 100 THEN RETURN jsonb_build_object('code',422,'response',jsonb_build_object('status','ditolak','alasan','event_tidak_valid')); END IF;
 FOR r IN SELECT value FROM jsonb_array_elements(b->'items') LOOP
  IF jsonb_typeof(r->'sku') IS DISTINCT FROM 'string' OR btrim(r->>'sku')='' OR length(r->>'sku')>100 OR jsonb_typeof(r->'qty') IS DISTINCT FROM 'number'
  OR coalesce(r->>'qty','') !~ '^\d+$' OR length(r->>'qty')>10 OR (r->>'qty')::numeric NOT BETWEEN 1 AND 2147483647 THEN
   RETURN jsonb_build_object('code',422,'response',jsonb_build_object('status','ditolak','alasan','event_tidak_valid')); END IF;
 END LOOP;
 lines:=ops.normalize_items(b->'items');
 IF EXISTS(SELECT 1 FROM jsonb_array_elements(lines) x WHERE (x->>'qty')::bigint>2147483647) THEN RETURN jsonb_build_object('code',422,'response',jsonb_build_object('status','ditolak','alasan','event_tidak_valid')); END IF;
 identity_value:=jsonb_build_object('customer_id',b->>'customer_id','merchant_id',b->>'merchant_id','customer_note',coalesce(b->>'customer_note',''),'items',lines);
 SELECT * INTO o FROM core.orders WHERE order_id=b->>'order_id';
 IF FOUND THEN
  SELECT identity,response INTO old_identity,old_result FROM ops.order_identity WHERE order_id=o.order_id;
  IF NOT FOUND THEN
   SELECT jsonb_build_object('customer_id',o.customer_id,'merchant_id',o.merchant_id,'customer_note',coalesce(o.customer_note,''),'items',
    coalesce(jsonb_agg(jsonb_build_object('sku',p.sku,'qty',i.qty) ORDER BY p.sku),'[]'::jsonb)) INTO old_identity
   FROM core.order_items i JOIN core.products p USING(product_id) WHERE i.order_id=o.order_id;
   IF jsonb_array_length(old_identity->'items')=0 THEN RETURN jsonb_build_object('code',409,'response',jsonb_build_object('status','ditolak','alasan','legacy_order_unverifiable')); END IF;
   old_result:=jsonb_build_object('status','diterima','order_id',o.order_id);
  END IF;
  IF identity_value<>old_identity THEN RETURN jsonb_build_object('code',409,'response',jsonb_build_object('status','ditolak','alasan','order_id_conflict')); END IF;
  RETURN jsonb_build_object('code',200,'response',old_result||jsonb_build_object('replayed',true));
 END IF;
 SELECT zone INTO zone_value FROM core.merchants WHERE merchant_id=b->>'merchant_id' AND active;
 IF NOT FOUND THEN RETURN jsonb_build_object('code',422,'response',jsonb_build_object('status','ditolak','alasan','unknown_or_inactive_merchant')); END IF;
 SELECT * INTO gate FROM ops.stock_gate WHERE merchant_id=b->>'merchant_id';
 unconfirmed:=gate.state IS DISTINCT FROM 'confirmed';
 FOR r IN SELECT value FROM jsonb_array_elements(lines) LOOP
  SELECT * INTO product FROM core.products WHERE sku=r->>'sku';
  IF NOT FOUND THEN unknown:=true; CONTINUE; END IF;
  SELECT * INTO stock FROM core.merchant_stock WHERE merchant_id=b->>'merchant_id' AND product_id=product.product_id;
  IF NOT EXISTS(SELECT 1 FROM ops.product_confirmation WHERE merchant_id=b->>'merchant_id' AND product_id=product.product_id AND confirmed) THEN unconfirmed:=true; END IF;
  IF (r->>'qty')::int>coalesce(stock.qty,0) THEN shortage:=shortage||jsonb_build_array(jsonb_build_object('sku',product.sku,'diminta',(r->>'qty')::int,'tersedia',coalesce(stock.qty,0))); END IF;
  total:=total+(r->>'qty')::int*product.price;
 END LOOP;
 IF unknown THEN RETURN jsonb_build_object('code',409,'response',jsonb_build_object('status','ditolak','alasan','unknown_product')); END IF;
 IF unconfirmed THEN
  IF EXISTS(SELECT 1 FROM ops.test_customer_chats WHERE customer_id=b->>'customer_id' AND enabled) THEN
   fp:=md5((identity_value - 'customer_note')::text); -- Identity already canonical; no recipient supplied by caller.
   UPDATE ops.stock_reminders SET status='expired' WHERE fingerprint=fp AND status='pending' AND expires_at<=clock_timestamp();
   INSERT INTO ops.stock_reminders(fingerprint,customer_id,merchant_id,items) VALUES(fp,b->>'customer_id',b->>'merchant_id',lines)
   ON CONFLICT(fingerprint) WHERE status='pending' DO NOTHING;
   registered:=true;
  END IF;
  RETURN jsonb_build_object('code',503,'response',jsonb_build_object('status','temporarily_unavailable','reason','stock_unconfirmed','message','Your order was not created. Please try again later.','notification_registered',registered));
 END IF;
 IF jsonb_array_length(shortage)>0 THEN RETURN jsonb_build_object('code',409,'response',jsonb_build_object('status','ditolak','alasan','stok_habis','item',shortage)); END IF;
 INSERT INTO core.orders(order_id,customer_id,merchant_id,zone,order_date,created_at,status,total_amount,payment_status,customer_note)
 VALUES(b->>'order_id',b->>'customer_id',b->>'merchant_id',zone_value,(clock_timestamp() AT TIME ZONE 'Asia/Jakarta')::date,clock_timestamp(),'active',total,'unpaid',b->>'customer_note');
 INSERT INTO core.order_items SELECT b->>'order_id',p.product_id,(v->>'qty')::int,p.price FROM jsonb_array_elements(lines) v JOIN core.products p ON p.sku=v->>'sku';
 old_result:=jsonb_build_object('status','diterima','order_id',b->>'order_id');
 IF EXISTS(SELECT 1 FROM jsonb_array_elements(lines) v JOIN core.products p ON p.sku=v->>'sku' JOIN core.merchant_stock s ON s.product_id=p.product_id AND s.merchant_id=b->>'merchant_id' WHERE s.qty-(v->>'qty')::int<=5) THEN old_result:=old_result||jsonb_build_object('warning','stok_menipis'); END IF;
 INSERT INTO ops.order_identity VALUES(b->>'order_id',identity_value,old_result);
 RETURN jsonb_build_object('code',200,'response',old_result);
END $$;

CREATE OR REPLACE FUNCTION ops.reminder_available(r ops.stock_reminders) RETURNS boolean
LANGUAGE sql VOLATILE SET search_path=pg_catalog,core,ops AS $$
 SELECT r.expires_at>clock_timestamp() AND EXISTS(SELECT 1 FROM ops.test_customer_chats WHERE customer_id=r.customer_id AND enabled)
 AND EXISTS(SELECT 1 FROM ops.stock_gate WHERE merchant_id=r.merchant_id AND state='confirmed')
 AND NOT EXISTS(SELECT 1 FROM jsonb_array_elements(r.items) x LEFT JOIN core.products p ON p.sku=x->>'sku'
 LEFT JOIN core.merchant_stock s ON s.product_id=p.product_id AND s.merchant_id=r.merchant_id
 LEFT JOIN ops.product_confirmation c ON c.product_id=p.product_id AND c.merchant_id=r.merchant_id
 WHERE p.product_id IS NULL OR c.confirmed IS DISTINCT FROM true OR coalesce(s.qty,0)<(x->>'qty')::int);
$$;

CREATE OR REPLACE FUNCTION ops.claim_notice() RETURNS jsonb
LANGUAGE plpgsql VOLATILE SET search_path=pg_catalog,core,ops AS $$
DECLARE r ops.stock_reminders; n ops.notice_outbox; destination bigint; description text;
BEGIN
 PERFORM pg_advisory_xact_lock(84830,1);
 UPDATE ops.stock_reminders SET status='expired' WHERE status='pending' AND expires_at<=clock_timestamp();
 -- Crash after a send was claimed is ambiguous, never blindly resend.
 FOR n IN UPDATE ops.notice_outbox SET status='unknown',detail='Worker interrupted; manual review before resend' WHERE status='sending' AND claimed_at<clock_timestamp()-interval '2 minutes' RETURNING * LOOP
  IF n.reminder_id IS NOT NULL THEN UPDATE ops.stock_reminders SET status='unknown' WHERE id=n.reminder_id; END IF;
  IF n.kind<>'ops' THEN PERFORM ops.queue_ops('unknown:'||n.id,'Notification delivery uncertain. Review outbox '||n.id||' before any resend.'); END IF;
 END LOOP;
 FOR r IN SELECT * FROM ops.stock_reminders WHERE status='pending' ORDER BY id LOOP
  IF ops.reminder_available(r) THEN
   SELECT chat_id INTO destination FROM ops.test_customer_chats WHERE customer_id=r.customer_id AND enabled;
   SELECT string_agg((x->>'qty')||' × '||(x->>'sku'),', ') INTO description FROM jsonb_array_elements(r.items) x;
   INSERT INTO ops.notice_outbox(event_key,kind,chat_id,text,reminder_id)
   VALUES('reminder:'||r.id,'stock_recovery',destination,'Stock verified for '||r.merchant_id||': '||description||'. The latest update has enough stock for your request. You can try ordering again. Stock is not reserved and will be checked again when you order.',r.id) ON CONFLICT DO NOTHING;
  END IF;
 END LOOP;
 FOR n IN SELECT * FROM ops.notice_outbox WHERE status='pending' ORDER BY id FOR UPDATE LOOP
  IF n.reminder_id IS NOT NULL THEN
   SELECT * INTO r FROM ops.stock_reminders WHERE id=n.reminder_id;
   IF r.status<>'pending' OR r.expires_at<=clock_timestamp() THEN UPDATE ops.notice_outbox SET status='cancelled' WHERE id=n.id; CONTINUE; END IF;
   IF NOT ops.reminder_available(r) THEN CONTINUE; END IF;
   SELECT chat_id INTO destination FROM ops.test_customer_chats WHERE customer_id=r.customer_id AND enabled;
  ELSE destination:=n.chat_id; END IF;
  UPDATE ops.notice_outbox SET status='sending',claimed_at=clock_timestamp(),chat_id=destination WHERE id=n.id;
  RETURN jsonb_build_object('id',n.id,'kind',n.kind,'chat_id',destination,'text',n.text);
 END LOOP;
 RETURN NULL;
END $$;
CREATE OR REPLACE FUNCTION ops.finish_notice(notice bigint, delivered boolean, ref text DEFAULT NULL) RETURNS void
LANGUAGE plpgsql VOLATILE SET search_path=pg_catalog,ops AS $$
DECLARE n ops.notice_outbox;
BEGIN
 PERFORM pg_advisory_xact_lock(84830,1);
 UPDATE ops.notice_outbox SET status=CASE WHEN delivered THEN 'sent' ELSE 'unknown' END,sent_at=CASE WHEN delivered THEN clock_timestamp() END,message_id=ref,
 detail=CASE WHEN delivered THEN NULL ELSE 'Send failed or acknowledgement uncertain; manual review required' END WHERE id=notice AND status='sending' RETURNING * INTO n;
 IF NOT FOUND THEN RETURN; END IF;
 IF n.reminder_id IS NOT NULL THEN UPDATE ops.stock_reminders SET status=CASE WHEN delivered THEN 'sent' ELSE 'unknown' END WHERE id=n.reminder_id; END IF;
 IF NOT delivered AND n.kind<>'ops' THEN PERFORM ops.queue_ops('unknown:'||n.id,'Notification delivery uncertain. Review outbox '||n.id||' before resending.'); END IF;
END $$;

CREATE OR REPLACE FUNCTION ops.authorized_merchant(scope text, requested text) RETURNS text
LANGUAGE plpgsql SECURITY DEFINER STABLE SET search_path=pg_catalog,ops AS $$
DECLARE allowed text;
BEGIN
 SELECT merchant_id INTO allowed FROM ops.merchant_scopes WHERE token=scope AND expires_at>clock_timestamp();
 IF allowed IS NULL OR allowed IS DISTINCT FROM requested THEN RAISE EXCEPTION 'Merchant scope denied' USING ERRCODE='42501'; END IF;
 RETURN allowed;
END $$;
REVOKE ALL ON FUNCTION ops.authorized_merchant(text,text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION ops.authorized_merchant(text,text) TO mcp_reader,ops_writer;
-- No other role may invoke mutating routines by default.
REVOKE ALL ON FUNCTION ops.queue_ops(text,text),ops.normalize_items(jsonb),ops.apply_shop(jsonb,bigint,text),ops.place_order(jsonb),ops.reminder_available(ops.stock_reminders),ops.claim_notice(),ops.finish_notice(bigint,boolean,text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION ops.queue_ops(text,text),ops.normalize_items(jsonb),ops.apply_shop(jsonb,bigint,text),ops.place_order(jsonb),ops.reminder_available(ops.stock_reminders),ops.claim_notice(),ops.finish_notice(bigint,boolean,text) TO ops_writer;
COMMIT;
