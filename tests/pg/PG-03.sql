\set ON_ERROR_STOP on
-- PG-03: unknown result -> reconcile -> deterministic state; no blind retry.
DO $$
DECLARE r uuid := '13333333-3333-3333-3333-333333333333';
        j uuid := '23333333-3333-3333-3333-333333333333';
        item uuid; t bigint; ok boolean;
BEGIN
  PERFORM runtime.lg_start_run(r,'import','PG-03');
  t := runtime.lg_claim_run(r,'owner-A',60);
  INSERT INTO runtime.job(job_id, run_id, slice_key, status, idempotency_key)
  VALUES (j,r,'ch1','RUNNING','PG-03-ch1');
  item := runtime.lg_mark_unknown(r,'owner-A',t,j,'call-1');
  IF (SELECT status FROM runtime.unknown_result_queue WHERE item_id=item) <> 'pending' THEN
    RAISE EXCEPTION 'unknown item not pending';
  END IF;
  IF (SELECT status FROM runtime.job WHERE job_id=j) <> 'NEEDS_REVIEW' THEN
    RAISE EXCEPTION 'job should be NEEDS_REVIEW';
  END IF;
  ok := runtime.lg_reconcile_unknown(item,'succeeded');
  IF NOT ok THEN RAISE EXCEPTION 'reconcile failed'; END IF;
  IF runtime.lg_reconcile_unknown(item,'succeeded') THEN RAISE EXCEPTION 'double reconcile allowed'; END IF;
  IF (SELECT status FROM runtime.unknown_result_queue WHERE item_id=item) <> 'reconciled' THEN
    RAISE EXCEPTION 'not reconciled';
  END IF;
  RAISE NOTICE 'PG-03 RECONCILE_OK item=%', item;
END $$;
SELECT 'PG-03 PASS' AS result;
