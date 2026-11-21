\set ON_ERROR_STOP on
-- N8-03: larger synthetic scale + EXPLAIN-lite smoke (E1; not a production benchmark).
DO $$
DECLARE t0 timestamptz; t1 timestamptz; ms int; n int; plan text;
BEGIN
  t0 := clock_timestamp();
  INSERT INTO source.novel(novel_id,title) VALUES ('n8-bench50','N8 Bench50') ON CONFLICT DO NOTHING;
  INSERT INTO source.source_version(version_id,novel_id,version_no,content_hash,imported_by)
  VALUES (gen_random_uuid(),'n8-bench50',1,'n8-bench50-hash','bench');
  INSERT INTO knowledge.assertion(subject_ref,predicate_id,object_kind,object_ref,modality,truth_status,revision,state)
  SELECT 'entity:e'||(i%5000),'knows','literal','obj'||i,'world_fact','TRUE',1,'accepted'
  FROM generate_series(1,50000) i;
  INSERT INTO knowledge.entity(type,canonical_name,status)
  SELECT 'person','人物'||i,'candidate' FROM generate_series(1,5000) i;
  t1 := clock_timestamp(); ms := extract(milliseconds from t1-t0)::int;
  RAISE NOTICE 'N8-50K seed_ms=% assertions=50000 entities=5000', ms;
  IF ms > 60000 THEN RAISE EXCEPTION 'seed too slow: % ms', ms; END IF;

  t0 := clock_timestamp();
  SELECT count(*) INTO n FROM wiki.current_assertion;
  t1 := clock_timestamp(); ms := extract(milliseconds from t1-t0)::int;
  RAISE NOTICE 'N8-50K current_assertion ms=% rows=%', ms, n;
  IF ms > 10000 THEN RAISE EXCEPTION 'wiki query too slow: % ms', ms; END IF;

  t0 := clock_timestamp();
  SELECT count(*) INTO n FROM knowledge.assertion WHERE subject_ref='entity:e1';
  t1 := clock_timestamp(); ms := extract(milliseconds from t1-t0)::int;
  RAISE NOTICE 'N8-50K subject_lookup ms=% rows=%', ms, n;
  IF ms > 2000 THEN RAISE EXCEPTION 'subject lookup too slow: % ms', ms; END IF;

  SELECT coalesce(string_agg('indexes='||relname, ','),'') INTO plan
  FROM pg_class c JOIN pg_namespace ns ON ns.oid=c.relnamespace
  WHERE ns.nspname IN ('governance','knowledge','evidence','narrative') AND c.relkind='i'
    AND c.relname IN ('canonical_target_state_idx','assertion_subject_state_idx','evidence_version_span_idx','reveal_prop_order_idx');
  IF plan NOT LIKE '%canonical_target_state_idx%' THEN RAISE EXCEPTION 'perf indexes missing: %', plan; END IF;
  RAISE NOTICE 'N8-50K indexes=%', plan;
END $$;
SELECT 'N8-03 PASS' AS result;
