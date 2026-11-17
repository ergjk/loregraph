\set ON_ERROR_STOP on
-- PG-05: failure after completion must not downgrade DONE; no re-commit.
DO $$
DECLARE r uuid := '15555555-5555-5555-5555-555555555555';
        j uuid := '25555555-5555-5555-5555-555555555555';
        t bigint;
BEGIN
  PERFORM runtime.lg_start_run(r,'import','PG-05');
  t := runtime.lg_claim_run(r,'owner-A',60);
  INSERT INTO runtime.job(job_id, run_id, slice_key, status, idempotency_key)
  VALUES (j,r,'ch1','RUNNING','PG-05-ch1');
  PERFORM runtime.lg_commit_job(r,'owner-A',t,j,1,'ref',5);
  IF NOT runtime.lg_complete_run(r,'owner-A',t) THEN RAISE EXCEPTION 'complete failed'; END IF;
  IF runtime.lg_fail_run(r,'owner-A',t,'late_failure') THEN RAISE EXCEPTION 'fail_run must not downgrade DONE'; END IF;
  IF (SELECT status FROM runtime.processing_run WHERE run_id=r) <> 'DONE' THEN
    RAISE EXCEPTION 'status changed after late failure';
  END IF;
  IF runtime.lg_commit_job(r,'owner-A',t,j,2,'ref2',5) THEN RAISE EXCEPTION 'commit allowed after DONE'; END IF;
  RAISE NOTICE 'PG-05 NO_DOWNGRADE_OK';
END $$;
SELECT 'PG-05 PASS' AS result;
