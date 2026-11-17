\set ON_ERROR_STOP on
-- PG-08 verify rollback: probe table gone; runtime tables intact.
DO $$
BEGIN
  IF to_regclass('runtime.pg08_probe') IS NOT NULL THEN RAISE EXCEPTION 'probe table still exists after rollback'; END IF;
  IF to_regclass('runtime.processing_run') IS NULL THEN RAISE EXCEPTION 'runtime core tables were damaged'; END IF;
  RAISE NOTICE 'PG-08 ROLLBACK_OK';
END $$;
SELECT 'PG-08 PASS' AS result;
