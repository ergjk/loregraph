\set ON_ERROR_STOP on
-- PG-04: budget exceeded -> BLOCKED + budget_hit recorded; not DONE; continue=false.
DO $$
DECLARE r uuid := '14444444-4444-4444-4444-444444444444';
        j uuid := '24444444-4444-4444-4444-444444444444';
        t bigint; ok1 boolean; ok2 boolean;
BEGIN
  INSERT INTO runtime.processing_run(run_id, kind, status, budget_limit)
  VALUES (r,'import','QUEUED',100);
  t := runtime.lg_claim_run(r,'owner-A',60);
  INSERT INTO runtime.job(job_id, run_id, slice_key, status, idempotency_key)
  VALUES (j,r,'ch1','RUNNING','PG-04-ch1');
  PERFORM runtime.lg_commit_job(r,'owner-A',t,j,1,'ref',0);
  ok1 := runtime.lg_budget_record(r,j,0,60,0);
  ok2 := runtime.lg_budget_record(r,j,0,60,0);
  IF NOT ok1 THEN RAISE EXCEPTION 'first budget record should be within limit'; END IF;
  IF ok2 THEN RAISE EXCEPTION 'second budget record should exceed limit'; END IF;
  IF (SELECT status FROM runtime.processing_run WHERE run_id=r) <> 'BLOCKED' THEN
    RAISE EXCEPTION 'run should be BLOCKED, got %', (SELECT status FROM runtime.processing_run WHERE run_id=r);
  END IF;
  IF runtime.lg_budget_continue(r) THEN RAISE EXCEPTION 'budget_continue should be false'; END IF;
  IF NOT EXISTS (SELECT 1 FROM runtime.token_usage WHERE run_id=r AND budget_hit='exceeded') THEN
    RAISE EXCEPTION 'budget_hit not recorded';
  END IF;
  IF (SELECT status FROM runtime.processing_run WHERE run_id=r) = 'DONE' THEN
    RAISE EXCEPTION 'budget exceeded must not be DONE';
  END IF;
  RAISE NOTICE 'PG-04 BUDGET_EXIT_OK';
END $$;
SELECT 'PG-04 PASS' AS result;
