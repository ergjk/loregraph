\set ON_ERROR_STOP on
-- N8-02: synthetic scale/performance smoke (T-095). Not a benchmark suite.
DO $$
DECLARE t0 timestamptz; t1 timestamptz; n int; ms int;
BEGIN
  t0 := clock_timestamp();
  INSERT INTO source.novel(novel_id,title) VALUES ('n8-bench','N8 Bench') ON CONFLICT DO NOTHING;
  INSERT INTO source.source_version(version_id,novel_id,version_no,content_hash,imported_by)
  VALUES (gen_random_uuid(),'n8-bench',1,'n8-bench-hash','bench');
  INSERT INTO knowledge.assertion(subject_ref,predicate_id,object_kind,object_ref,modality,truth_status,revision,state)
  SELECT 'entity:e'||(i%500),'knows','literal','obj'||i,'world_fact','TRUE',1,'accepted'
  FROM generate_series(1,5000) i;
  INSERT INTO knowledge.entity(type,canonical_name,status)
  SELECT 'person','人物'||i,'candidate' FROM generate_series(1,500) i;
  INSERT INTO knowledge.event(status) SELECT 'accepted' FROM generate_series(1,1000);
  t1 := clock_timestamp(); ms := extract(milliseconds from t1-t0)::int;
  RAISE NOTICE 'N8-BENCH seed_ms=% assertions=5000 entities=500 events=1000', ms;
  IF ms > 30000 THEN RAISE EXCEPTION 'seed too slow: % ms', ms; END IF;

  t0 := clock_timestamp();
  SELECT count(*) INTO n FROM wiki.current_assertion;
  t1 := clock_timestamp(); ms := extract(milliseconds from t1-t0)::int;
  RAISE NOTICE 'N8-BENCH current_assertion ms=% rows=%', ms, n;
  IF ms > 5000 THEN RAISE EXCEPTION 'wiki query too slow: % ms', ms; END IF;

  t0 := clock_timestamp();
  SELECT count(*) INTO n FROM knowledge.assertion;
  t1 := clock_timestamp(); ms := extract(milliseconds from t1-t0)::int;
  RAISE NOTICE 'N8-BENCH assertion_count ms=% rows=%', ms, n;
  IF ms > 5000 THEN RAISE EXCEPTION 'assertion count too slow: % ms', ms; END IF;
END $$;
SELECT 'N8-02 PASS' AS result;
