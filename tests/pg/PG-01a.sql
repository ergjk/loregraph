\set ON_ERROR_STOP on
-- PG-01 phase A: start run, claim, commit a checkpoint (should survive crash).
DO $$
DECLARE t bigint; j uuid := '21111111-1111-1111-1111-111111111111';
BEGIN
  PERFORM runtime.lg_start_run('11111111-1111-1111-1111-111111111111','import','PG-01');
  t := runtime.lg_claim_run('11111111-1111-1111-1111-111111111111','owner-A',60);
  IF t IS NULL THEN RAISE EXCEPTION 'PG-01a claim failed'; END IF;
  INSERT INTO runtime.job(job_id, run_id, slice_key, status, idempotency_key)
  VALUES (j,'11111111-1111-1111-1111-111111111111','ch1','CLAIMED','PG-01-ch1');
  IF NOT runtime.lg_commit_job('11111111-1111-1111-1111-111111111111','owner-A',t,j,1,'ch1-ref',10) THEN
    RAISE EXCEPTION 'PG-01a commit failed';
  END IF;
  RAISE NOTICE 'PG-01a PHASE_A_OK token=%', t;
END $$;
SELECT 'PG-01a PASS' AS result;
