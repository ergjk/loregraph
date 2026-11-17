\set ON_ERROR_STOP on
-- N5-01: RKS projection across reading positions + incremental invalidation/reprojection.
DO $$
DECLARE v uuid; p1 uuid; p2 uuid; p3 uuid; p4 uuid; p5 uuid; p6 uuid;
        n int; st text; mv boolean;
BEGIN
  INSERT INTO source.novel(novel_id,title) VALUES ('n5-novel','N5 Test') ON CONFLICT (novel_id) DO NOTHING;
  INSERT INTO source.source_version(version_id,novel_id,version_no,content_hash,imported_by)
  VALUES (gen_random_uuid(),'n5-novel',1,'n5-hash','n5-test') RETURNING version_id INTO v;
  INSERT INTO narrative.reading_position(version_id,order_index) VALUES (v,1),(v,2),(v,3),(v,4),(v,5),(v,6);
  INSERT INTO narrative.proposition(proposition_key,statement) VALUES ('p-true','主角知道真相'),('p-mislead','反派是好人');
  INSERT INTO narrative.reveal_event(proposition_key,order_index,reveal_kind) VALUES
    ('p-true',2,'clue'), ('p-true',4,'reveal'), ('p-mislead',3,'clue'), ('p-mislead',5,'misdirection');
  SELECT position_id INTO p1 FROM narrative.reading_position WHERE version_id=v AND order_index=1;
  SELECT position_id INTO p2 FROM narrative.reading_position WHERE version_id=v AND order_index=2;
  SELECT position_id INTO p4 FROM narrative.reading_position WHERE version_id=v AND order_index=4;
  SELECT position_id INTO p5 FROM narrative.reading_position WHERE version_id=v AND order_index=5;

  PERFORM narrative.lg_project_rks(v,1);
  IF EXISTS (SELECT 1 FROM narrative.rks_snapshot WHERE position_id=p1) THEN
    RAISE EXCEPTION 'position 1 should have no knowledge';
  END IF;
  PERFORM narrative.lg_project_rks(v,2);
  SELECT epistemic_status INTO st FROM narrative.rks_snapshot WHERE position_id=p2 AND proposition_key='p-true';
  IF st <> 'SUSPECTED' THEN RAISE EXCEPTION 'p2 expected SUSPECTED, got %', st; END IF;
  PERFORM narrative.lg_project_rks(v,4);
  SELECT epistemic_status INTO st FROM narrative.rks_snapshot WHERE position_id=p4 AND proposition_key='p-true';
  IF st <> 'KNOWN_TRUE' THEN RAISE EXCEPTION 'p4 expected KNOWN_TRUE, got %', st; END IF;
  PERFORM narrative.lg_project_rks(v,5);
  SELECT epistemic_status, derived_misled INTO st, mv FROM narrative.rks_snapshot WHERE position_id=p5 AND proposition_key='p-mislead';
  IF st <> 'MISLED' OR NOT mv THEN RAISE EXCEPTION 'p5 expected MISLED (got %, misled=%)', st, mv; END IF;

  -- recompute idempotency
  n := narrative.lg_project_rks(v,4);
  SELECT epistemic_status INTO st FROM narrative.rks_snapshot WHERE position_id=p4 AND proposition_key='p-true';
  IF st <> 'KNOWN_TRUE' THEN RAISE EXCEPTION 'recompute changed state'; END IF;

  -- incremental: new reveal at 6 invalidates >=6 only; earlier snapshots untouched
  INSERT INTO narrative.reveal_event(proposition_key,order_index,reveal_kind) VALUES ('p-true',6,'reveal');
  n := narrative.lg_invalidate_from(v,6);
  SELECT position_id INTO p6 FROM narrative.reading_position WHERE version_id=v AND order_index=6;
  IF EXISTS (SELECT 1 FROM narrative.rks_snapshot WHERE position_id=p6) THEN
    RAISE EXCEPTION 'position 6 should not exist before projection';
  END IF;
  IF EXISTS (SELECT 1 FROM narrative.rks_snapshot WHERE position_id=p1 AND is_stale) THEN
    RAISE EXCEPTION 'position 1 must not be invalidated';
  END IF;
  PERFORM narrative.lg_project_rks(v,6);
  SELECT epistemic_status INTO st FROM narrative.rks_snapshot WHERE position_id=p6 AND proposition_key='p-true';
  IF st <> 'KNOWN_TRUE' THEN RAISE EXCEPTION 'p6 expected KNOWN_TRUE, got %', st; END IF;
  RAISE NOTICE 'N5-01 RKS OK positions=6 propositions=2 incremental=ok';
END $$;
SELECT 'N5-01 PASS' AS result;
