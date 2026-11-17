\set ON_ERROR_STOP on
-- PG-07 verify after backup/restore: data must be identical.
DO $$
DECLARE n_run int; n_job int; n_cp int;
BEGIN
  SELECT count(*) INTO n_run FROM runtime.processing_run WHERE run_id='17777777-7777-7777-7777-777777777777';
  SELECT count(*) INTO n_job FROM runtime.job WHERE run_id='17777777-7777-7777-7777-777777777777' AND status='COMMITTED';
  SELECT count(*) INTO n_cp FROM runtime.checkpoint WHERE job_id='27777777-7777-7777-7777-777777777777';
  IF n_run <> 1 OR n_job <> 1 OR n_cp <> 1 THEN
    RAISE EXCEPTION 'PG-07 restore mismatch run=% job=% cp=%', n_run,n_job,n_cp;
  END IF;
  RAISE NOTICE 'PG-07 RESTORE_OK';
END $$;
SELECT 'PG-07 PASS' AS result;
