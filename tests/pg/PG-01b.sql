\set ON_ERROR_STOP on
-- PG-01 phase B (after crash/restart): committed checkpoint must survive; resume and complete.
DO $$
DECLARE v_run runtime.processing_run%ROWTYPE; v_job runtime.job%ROWTYPE; v_cp int; v_t bigint;
BEGIN
  SELECT * INTO v_run FROM runtime.processing_run WHERE run_id='11111111-1111-1111-1111-111111111111';
  IF v_run.status <> 'RUNNING' THEN RAISE EXCEPTION 'run status after crash = %, expected RUNNING', v_run.status; END IF;
  SELECT * INTO v_job FROM runtime.job WHERE job_id='21111111-1111-1111-1111-111111111111';
  IF v_job.status <> 'COMMITTED' THEN RAISE EXCEPTION 'job not committed after crash: %', v_job.status; END IF;
  SELECT count(*) INTO v_cp FROM runtime.checkpoint WHERE job_id=v_job.job_id;
  IF v_cp <> 1 THEN RAISE EXCEPTION 'checkpoint missing after crash: %', v_cp; END IF;
  -- simulated lease expiry -> recover with new fencing token
  UPDATE runtime.processing_run SET lease_expires_at=now()-interval '1 min'
   WHERE run_id=v_run.run_id;
  v_t := runtime.lg_claim_run(v_run.run_id,'owner-B',60);
  IF v_t IS NULL THEN RAISE EXCEPTION 'PG-01b recovery claim failed'; END IF;
  IF NOT runtime.lg_complete_run(v_run.run_id,'owner-B',v_t) THEN
    RAISE EXCEPTION 'PG-01b complete failed (checkpoint gate)';
  END IF;
  IF (SELECT status FROM runtime.processing_run WHERE run_id=v_run.run_id) <> 'DONE' THEN
    RAISE EXCEPTION 'run not DONE after recovery';
  END IF;
  RAISE NOTICE 'PG-01b RECOVERY_OK token=% checkpoint=%', v_t, v_cp;
END $$;
SELECT 'PG-01 PASS' AS result;
