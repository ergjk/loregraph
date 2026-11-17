\set ON_ERROR_STOP on
-- PG-07 setup: create stable data to be backed up/restored.
DO $$
DECLARE r uuid := '17777777-7777-7777-7777-777777777777';
        j uuid := '27777777-7777-7777-7777-777777777777';
        t bigint;
BEGIN
  PERFORM runtime.lg_start_run(r,'import','PG-07');
  t := runtime.lg_claim_run(r,'owner-A',60);
  INSERT INTO runtime.job(job_id, run_id, slice_key, status, idempotency_key)
  VALUES (j,r,'ch1','RUNNING','PG-07-ch1');
  PERFORM runtime.lg_commit_job(r,'owner-A',t,j,1,'ref7',7);
  RAISE NOTICE 'PG-07 SETUP_OK';
END $$;
SELECT 'PG-07_SETUP PASS' AS result;
