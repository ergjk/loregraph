\set ON_ERROR_STOP on
-- PG-09: D1 threshold stage terminal must trigger next-stage recompute; final gate blocks incomplete.
DO $$
DECLARE r uuid := '19999999-9999-9999-9999-999999999999';
        j uuid := '29999999-9999-9999-9999-999999999999';
        t bigint;
BEGIN
  PERFORM runtime.lg_start_run(r,'review','PG-09');
  t := runtime.lg_claim_run(r,'owner-A',60);
  INSERT INTO runtime.threshold_stage(run_id, stage_key) VALUES (r,'stage-1'),(r,'stage-2');
  IF NOT runtime.lg_stage_terminal(r,'stage-1') THEN RAISE EXCEPTION 'terminal failed'; END IF;
  IF NOT (SELECT recompute_triggered FROM runtime.threshold_stage WHERE run_id=r AND stage_key='stage-1') THEN
    RAISE EXCEPTION 'D1 recompute not triggered after terminal';
  END IF;
  PERFORM runtime.lg_ensure_next_stage(r,'stage-1','stage-2');
  IF NOT EXISTS (SELECT 1 FROM runtime.threshold_stage WHERE run_id=r AND stage_key='stage-2' AND stage_status='pending') THEN
    RAISE EXCEPTION 'next stage not pending';
  END IF;
  -- final gate: incomplete job blocks completion
  INSERT INTO runtime.job(job_id, run_id, slice_key, status, idempotency_key)
  VALUES (j,r,'ch1','RUNNING','PG-09-ch1');
  IF runtime.lg_complete_run(r,'owner-A',t) THEN RAISE EXCEPTION 'final gate allowed with unreviewed job'; END IF;
  RAISE NOTICE 'PG-09 STAGE_GATE_OK';
END $$;
SELECT 'PG-09 PASS' AS result;
