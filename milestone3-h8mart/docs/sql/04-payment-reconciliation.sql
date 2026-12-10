BEGIN;
CREATE OR REPLACE FUNCTION ops.reconcile_claim(k text,operator_verified boolean,exec_id text) RETURNS jsonb
LANGUAGE plpgsql VOLATILE SET search_path=pg_catalog,core,ops AS $$
DECLARE c ops.payment_claims; o core.orders;
BEGIN
 PERFORM pg_advisory_xact_lock(84830,2);
 SELECT * INTO c FROM ops.payment_claims WHERE key=k FOR UPDATE;
 IF NOT operator_verified OR NOT FOUND OR c.status NOT IN ('unknown','sending') THEN RETURN jsonb_build_object('pay',false,'reason','manual_provider_review_required'); END IF;
 IF c.status='sending' AND c.updated_at>clock_timestamp()-interval '2 minutes' THEN RETURN jsonb_build_object('pay',false,'reason','execution_may_still_be_running'); END IF;
 SELECT * INTO o FROM core.orders WHERE order_id=c.order_id;
 IF c.kind='refund' AND (o.total_amount IS DISTINCT FROM c.amount OR o.status IS DISTINCT FROM 'failed' OR o.payment_status IS DISTINCT FROM 'captured') THEN
  PERFORM ops.queue_ops('reconciliation-review:'||k,'Refund reconciliation stopped: current order differs. Investigate before any retry.');
  RETURN jsonb_build_object('pay',false,'reason','refund_mismatch');
 END IF;
 UPDATE ops.payment_claims SET status='sending',execution_id=exec_id,updated_at=clock_timestamp() WHERE key=k;
 RETURN jsonb_build_object('pay',true,'key',c.key,'order_id',c.order_id,'kind',c.kind,'amount',c.amount);
END $$;
REVOKE ALL ON FUNCTION ops.reconcile_claim(text,boolean,text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION ops.reconcile_claim(text,boolean,text) TO ops_writer;
COMMIT;
