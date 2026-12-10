BEGIN;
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

COMMIT;
