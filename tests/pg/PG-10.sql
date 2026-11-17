\set ON_ERROR_STOP on
-- PG-10: derived snapshot atomic publish; old current becomes stale; bad publish rejected.
DO $$
DECLARE a uuid := '1a000000-0000-0000-0000-00000000000a';
        b uuid := '1b000000-0000-0000-0000-00000000000b';
        ok boolean;
BEGIN
  PERFORM derived.lg_publish_snapshot(a,'auth-1','[{"item_id":"i1","view_type":"wiki","payload_ref":"p1"},{"item_id":"i2","view_type":"timeline","payload_ref":"p2"}]'::jsonb);
  IF (SELECT status FROM derived.derived_snapshot WHERE snapshot_id=a) <> 'current' THEN RAISE EXCEPTION 'A not current'; END IF;
  PERFORM derived.lg_publish_snapshot(b,'auth-2','[{"item_id":"i1","view_type":"wiki","payload_ref":"p1"},{"item_id":"i2","view_type":"timeline","payload_ref":"p2"},{"item_id":"i3","view_type":"graph","payload_ref":"p3"}]'::jsonb);
  IF (SELECT status FROM derived.derived_snapshot WHERE snapshot_id=a) <> 'stale' THEN RAISE EXCEPTION 'old snapshot not stale'; END IF;
  IF (SELECT status FROM derived.derived_snapshot WHERE snapshot_id=b) <> 'current' THEN RAISE EXCEPTION 'B not current'; END IF;
  IF (SELECT item_count FROM derived.export_manifest WHERE snapshot_id=b) <> 3 THEN RAISE EXCEPTION 'manifest count wrong'; END IF;
  -- invalid publish must fail and not change current
  BEGIN
    PERFORM derived.lg_publish_snapshot('1c000000-0000-0000-0000-00000000000c','auth-3','[]'::jsonb);
    RAISE EXCEPTION 'empty publish should have failed';
  EXCEPTION WHEN others THEN
    NULL;
  END;
  IF (SELECT status FROM derived.derived_snapshot WHERE snapshot_id=b) <> 'current' THEN
    RAISE EXCEPTION 'invalid publish changed current snapshot';
  END IF;
  IF EXISTS (SELECT 1 FROM derived.derived_snapshot WHERE snapshot_id='1c000000-0000-0000-0000-00000000000c') THEN
    RAISE EXCEPTION 'failed publish left snapshot row';
  END IF;
  RAISE NOTICE 'PG-10 SNAPSHOT_ATOMIC_OK';
END $$;
SELECT 'PG-10 PASS' AS result;
