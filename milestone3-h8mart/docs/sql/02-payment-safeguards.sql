BEGIN;
CREATE OR REPLACE FUNCTION ops.prepare_action(payload jsonb,exec_id text) RETURNS jsonb
LANGUAGE plpgsql VOLATILE SET search_path=pg_catalog,core,ops AS $$
DECLARE o core.orders; kind_value text; amt numeric; approval boolean:=false; k text; delay numeric; first_event ops.voucher_events; new_action boolean:=false; s text;
BEGIN
 PERFORM pg_advisory_xact_lock(84830,2);
 SELECT * INTO o FROM core.orders WHERE order_id=payload->>'order_id';
 IF NOT FOUND THEN RETURN jsonb_build_object('skip',true,'reason','unknown_order'); END IF;
 IF payload->>'event'='delivery.late' THEN
  IF jsonb_typeof(payload->'minutes_late') IS DISTINCT FROM 'number' OR length(coalesce(payload->>'minutes_late',''))>12 THEN RETURN jsonb_build_object('skip',true,'reason','invalid_minutes_late'); END IF;
  delay:=(payload->>'minutes_late')::numeric;
  IF delay<=0 OR delay>525600 THEN RETURN jsonb_build_object('skip',true,'reason','invalid_minutes_late'); END IF;
  kind_value:='voucher';amt:=CASE WHEN delay<=15 THEN 10000 WHEN delay<=30 THEN 20000 ELSE 30000 END;
  SELECT * INTO first_event FROM ops.voucher_events WHERE order_id=o.order_id;
  IF FOUND AND delay>first_event.largest_reported_delay THEN
   UPDATE ops.voucher_events SET largest_reported_delay=delay WHERE order_id=o.order_id;
   PERFORM ops.queue_ops('voucher-delay:'||o.order_id||':'||delay,'Voucher review: '||o.order_id||' later delay '||delay||' minutes. Keep original voucher; no additional payment.');
  END IF;
 ELSE
  IF payload->>'event' IS DISTINCT FROM 'order.failed' THEN RETURN jsonb_build_object('skip',true,'reason','unsupported_event'); END IF;
  kind_value:='refund';amt:=o.total_amount;approval:=amt>100000;
  IF o.status<>'failed' OR o.payment_status<>'captured' OR amt<=0 THEN RETURN jsonb_build_object('skip',true,'reason','refund_not_eligible'); END IF;
 END IF;
 k:='h8mart-'||kind_value||'-'||o.order_id;
 IF kind_value='voucher' THEN
  INSERT INTO ops.compensations(order_id,kind,amount,idempotency_key,status) VALUES(o.order_id,'voucher',amt,k,'pending') ON CONFLICT DO NOTHING;
  GET DIAGNOSTICS new_action=ROW_COUNT;
  INSERT INTO ops.voucher_events VALUES(o.order_id,delay,delay) ON CONFLICT DO NOTHING;
 ELSE
  INSERT INTO ops.refund_actions(order_id,idempotency_key,amount,status,approved_by) VALUES(o.order_id,k,amt,CASE WHEN approval THEN 'pending_approval' ELSE 'approved' END,CASE WHEN approval THEN NULL ELSE 'auto' END) ON CONFLICT DO NOTHING;
  GET DIAGNOSTICS new_action=ROW_COUNT;
 END IF;
 RETURN jsonb_build_object('order_id',o.order_id,'kind',kind_value,'amount',amt,'approval',approval,'key',k,'created',new_action,'skip',false);
END $$;

CREATE OR REPLACE FUNCTION ops.finance_decision(k text, decision text, actor text) RETURNS jsonb
LANGUAGE plpgsql VOLATILE SET search_path=pg_catalog,core,ops AS $$
DECLARE a ops.refund_actions; o core.orders; status_value text;
BEGIN
 PERFORM pg_advisory_xact_lock(84830,2);
 SELECT * INTO a FROM ops.refund_actions WHERE idempotency_key=k FOR UPDATE;
 IF NOT FOUND OR a.status<>'pending_approval' THEN RETURN jsonb_build_object('status','ignored','reason','decision_already_final_or_missing'); END IF;
 IF decision IS NULL OR decision NOT IN ('approve','decline') OR actor IS DISTINCT FROM '8795919880' THEN RETURN jsonb_build_object('status','ignored','reason','unauthorized_or_invalid_decision'); END IF;
 SELECT * INTO o FROM core.orders WHERE order_id=a.order_id;
 IF decision='decline' THEN status_value:='rejected';
 ELSIF o.total_amount IS DISTINCT FROM a.amount OR o.status IS DISTINCT FROM 'failed' OR o.payment_status IS DISTINCT FROM 'captured' OR EXISTS(SELECT 1 FROM ops.payment_claims WHERE key=k AND status IN('sending','done','unknown')) THEN
  status_value:='failed';
  PERFORM ops.queue_ops('refund-review:'||k,'Refund stopped for investigation: '||a.order_id||'. Current eligibility/amount differs or payment is already claimed. No replacement approval.');
 ELSE status_value:='approved'; END IF;
 UPDATE ops.refund_actions SET status=status_value,approved_by='finance-telegram:'||actor,updated_at=clock_timestamp() WHERE idempotency_key=k;
 RETURN jsonb_build_object('order_id',a.order_id,'kind','refund','amount',a.amount,'key',k,'status',status_value);
END $$;

CREATE OR REPLACE FUNCTION ops.claim_payment(k text,exec_id text) RETURNS jsonb
LANGUAGE plpgsql VOLATILE SET search_path=pg_catalog,core,ops AS $$
DECLARE o core.orders; a ops.refund_actions; v ops.compensations; c ops.payment_claims; amt numeric; typ text; oid text;
BEGIN
 PERFORM pg_advisory_xact_lock(84830,2);
 SELECT * INTO c FROM ops.payment_claims WHERE key=k FOR UPDATE;
 IF FOUND THEN RETURN jsonb_build_object('pay',false,'reason','payment_'||c.status,'key',k); END IF;
 SELECT * INTO a FROM ops.refund_actions WHERE idempotency_key=k FOR UPDATE;
 IF FOUND THEN
  SELECT * INTO o FROM core.orders WHERE order_id=a.order_id;
  IF a.status<>'approved' OR o.status IS DISTINCT FROM 'failed' OR o.payment_status IS DISTINCT FROM 'captured' OR o.total_amount IS DISTINCT FROM a.amount THEN
   -- Persist final-check failure so later event replays cannot report it as processing.
   UPDATE ops.refund_actions SET status='failed',note='Final payment check requires investigation; no payment claim created',updated_at=clock_timestamp()
   WHERE idempotency_key=k AND status='approved';
   PERFORM ops.queue_ops('claim-review:'||k,'Payment stopped: '||a.order_id||'. Refund approval/eligibility/amount needs review.');
   RETURN jsonb_build_object('pay',false,'reason','refund_review_required','key',k);
  END IF;
  typ:='refund';amt:=a.amount;oid:=a.order_id;
 ELSE
  SELECT * INTO v FROM ops.compensations WHERE idempotency_key=k FOR UPDATE;
  IF NOT FOUND OR v.status<>'pending' THEN RETURN jsonb_build_object('pay',false,'reason','voucher_not_pending','key',k); END IF;
  typ:='voucher';amt:=v.amount;oid:=v.order_id;
 END IF;
 INSERT INTO ops.payment_claims(key,order_id,kind,amount,status,execution_id) VALUES(k,oid,typ,amt,'sending',exec_id);
 RETURN jsonb_build_object('pay',true,'key',k,'kind',typ,'amount',amt,'order_id',oid);
END $$;

CREATE OR REPLACE FUNCTION ops.complete_payment(k text,ref text) RETURNS jsonb
LANGUAGE plpgsql VOLATILE SET search_path=pg_catalog,core,ops AS $$
DECLARE c ops.payment_claims;
BEGIN
 PERFORM pg_advisory_xact_lock(84830,2);
 SELECT * INTO c FROM ops.payment_claims WHERE key=k FOR UPDATE;
 IF NOT FOUND OR ref IS NULL OR c.status NOT IN('sending','unknown','done') THEN RAISE EXCEPTION 'Payment reconciliation required'; END IF;
 IF c.status='done' AND c.payment_ref IS DISTINCT FROM ref THEN RAISE EXCEPTION 'Payment reference mismatch'; END IF;
 UPDATE ops.payment_claims SET status='done',payment_ref=ref,updated_at=clock_timestamp() WHERE key=k;
 IF c.kind='refund' THEN UPDATE ops.refund_actions SET status='refunded',payment_ref=ref,updated_at=clock_timestamp() WHERE idempotency_key=k;
 ELSE UPDATE ops.compensations SET status='issued',payment_ref=ref,updated_at=clock_timestamp() WHERE idempotency_key=k; END IF;
 RETURN jsonb_build_object('order_id',c.order_id,'amount',c.amount,'kind',c.kind,'payment_ref',ref,'key',k);
END $$;
CREATE OR REPLACE FUNCTION ops.fail_payment(k text,exec_id text) RETURNS jsonb
LANGUAGE plpgsql VOLATILE SET search_path=pg_catalog,ops AS $$
DECLARE c ops.payment_claims;
BEGIN
 PERFORM pg_advisory_xact_lock(84830,2);
 UPDATE ops.payment_claims SET status='unknown',updated_at=clock_timestamp() WHERE key=k AND status='sending' RETURNING * INTO c;
 IF FOUND THEN
  UPDATE ops.refund_actions SET status='failed',note='Payment outcome uncertain; reconcile same key and amount before retry',updated_at=clock_timestamp() WHERE idempotency_key=k;
  UPDATE ops.compensations SET status='failed',note='Payment outcome uncertain; reconcile same key and amount before retry' WHERE idempotency_key=k;
  INSERT INTO ops.dead_letter(workflow,node,execution_id,business_key,error_message,payload,attempts) VALUES('WF4','Payment',exec_id,c.order_id,'Payment failed after bounded attempts; outcome may be uncertain',jsonb_build_object('key',k,'amount',c.amount,'kind',c.kind),3);
  PERFORM ops.queue_ops('payment-unknown:'||k,'Payment requires reconciliation: '||c.order_id||'. Use the original key and amount; do not issue another payment.');
 END IF;
 RETURN jsonb_build_object('business_key',coalesce(c.order_id,k),'error_message','Payment failed or outcome uncertain; manual reconciliation required');
END $$;
REVOKE ALL ON FUNCTION ops.prepare_action(jsonb,text),ops.finance_decision(text,text,text),ops.claim_payment(text,text),ops.complete_payment(text,text),ops.fail_payment(text,text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION ops.prepare_action(jsonb,text),ops.finance_decision(text,text,text),ops.claim_payment(text,text),ops.complete_payment(text,text),ops.fail_payment(text,text) TO ops_writer;
COMMIT;
