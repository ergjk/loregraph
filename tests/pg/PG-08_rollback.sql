\set ON_ERROR_STOP on
-- PG-08 rollback: drop probe table (simulated migration rollback).
DROP TABLE IF EXISTS runtime.pg08_probe;
SELECT 'PG-08_ROLLBACK PASS' AS result;
