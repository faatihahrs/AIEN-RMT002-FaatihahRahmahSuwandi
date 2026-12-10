BEGIN;
CREATE OR REPLACE FUNCTION ops.review_notice(notice bigint, decision text) RETURNS jsonb
LANGUAGE plpgsql VOLATILE SET search_path=pg_catalog,ops AS $$
DECLARE n ops.notice_outbox;r ops.stock_reminders;
BEGIN
 PERFORM pg_advisory_xact_lock(84830,1);
 SELECT * INTO n FROM ops.notice_outbox WHERE id=notice FOR UPDATE;
 IF NOT FOUND OR n.status<>'unknown' THEN RETURN jsonb_build_object('changed',false,'reason','not_uncertain'); END IF;
 IF decision='confirmed_delivered' THEN
  UPDATE ops.notice_outbox SET status='sent',sent_at=clock_timestamp(),detail='Operator confirmed delivery' WHERE id=notice;
  UPDATE ops.stock_reminders SET status='sent' WHERE id=n.reminder_id;
 ELSIF decision='resend_after_review' THEN
  IF n.reminder_id IS NOT NULL THEN
   SELECT * INTO r FROM ops.stock_reminders WHERE id=n.reminder_id;
   IF r.expires_at<=clock_timestamp() THEN UPDATE ops.stock_reminders SET status='expired' WHERE id=r.id;UPDATE ops.notice_outbox SET status='cancelled' WHERE id=notice;RETURN jsonb_build_object('changed',false,'reason','expired');END IF;
   IF NOT ops.reminder_available(r) THEN RETURN jsonb_build_object('changed',false,'reason','stock_not_available'); END IF;
   UPDATE ops.stock_reminders SET status='pending' WHERE id=r.id;
  END IF;
  UPDATE ops.notice_outbox SET status='pending',claimed_at=NULL,detail='Operator reviewed and requested resend' WHERE id=notice;
 ELSE RETURN jsonb_build_object('changed',false,'reason','review_required'); END IF;
 RETURN jsonb_build_object('changed',true,'decision',decision);
END $$;
REVOKE ALL ON FUNCTION ops.review_notice(bigint,text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION ops.review_notice(bigint,text) TO ops_writer;
COMMIT;
