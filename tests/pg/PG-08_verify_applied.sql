\set ON_ERROR_STOP on
-- PG-08 verify migration applied.
DO $$
BEGIN
  IF to_regclass('runtime.pg08_probe') IS NULL THEN RAISE EXCEPTION 'probe table missing'; END IF;
  IF (SELECT count(*) FROM runtime.pg08_probe) <> 1 THEN RAISE EXCEPTION 'probe data missing'; END IF;
  RAISE NOTICE 'PG-08 APPLIED_OK';
END $$;
SELECT 'PG-08_APPLIED PASS' AS result;
