\set ON_ERROR_STOP on
-- PG-11: D9 revision pin must match project registry_revision; stale pin rejected.
DO $$
DECLARE r uuid := '1a111111-1111-1111-1111-111111111111';
        t bigint;
BEGIN
  PERFORM runtime.lg_set_project_revision('default', 5);
  PERFORM runtime.lg_start_run(r,'import','PG-11');
  UPDATE runtime.processing_run SET revision_pin='{"project_id":"default","registry_revision":5}'::jsonb WHERE run_id=r;
  IF NOT runtime.lg_assert_revision_pin(r) THEN RAISE EXCEPTION 'valid pin rejected'; END IF;
  PERFORM runtime.lg_set_project_revision('default', 6);
  IF runtime.lg_assert_revision_pin(r) THEN RAISE EXCEPTION 'stale pin accepted'; END IF;
  UPDATE runtime.processing_run SET revision_pin='{"project_id":"default","registry_revision":6}'::jsonb WHERE run_id=r;
  IF NOT runtime.lg_assert_revision_pin(r) THEN RAISE EXCEPTION 'refreshed pin rejected'; END IF;
  RAISE NOTICE 'PG-11 REVISION_PIN_OK';
END $$;
SELECT 'PG-11 PASS' AS result;
