\set ON_ERROR_STOP on
-- N7-01: RKS spoiler leakage fixture (synthetic; 10 propositions x 10 positions = 100 checks).
DO $$
DECLARE
  v uuid; n int; leaks int := 0; misses int := 0; checks int := 0;
  i int; p int; aid uuid; vis int;
BEGIN
  INSERT INTO source.novel(novel_id,title) VALUES ('n7-rks','N7 RKS Fixture') ON CONFLICT (novel_id) DO NOTHING;
  INSERT INTO source.source_version(version_id,novel_id,version_no,content_hash,imported_by)
  VALUES (gen_random_uuid(),'n7-rks',1,'n7-rks-hash','n7-test') RETURNING version_id INTO v;
  INSERT INTO knowledge.entity(type,canonical_name,status) VALUES ('person','林昭','accepted') ON CONFLICT DO NOTHING;
  FOR i IN 1..10 LOOP
    INSERT INTO narrative.reading_position(version_id,order_index) VALUES (v,i);
    aid := gen_random_uuid();
    INSERT INTO knowledge.assertion(assertion_id,subject_ref,predicate_id,object_kind,object_ref,modality,truth_status,revision,state)
    VALUES (aid,'entity:林昭','knows','literal','secret_'||i,'world_fact','TRUE',1,'accepted');
    INSERT INTO narrative.proposition(proposition_key,statement) VALUES (aid::text,'秘密'||i);
    INSERT INTO narrative.reveal_event(proposition_key,order_index,reveal_kind) VALUES (aid::text,i,'reveal');
  END LOOP;
  FOR p IN 1..10 LOOP
    FOR i IN 1..10 LOOP
      checks := checks + 1;
      SELECT count(*) INTO vis FROM wiki.lg_search('secret_'||i, p) WHERE kind='assertion';
      IF i > p AND vis > 0 THEN leaks := leaks + 1; END IF;
      IF i <= p AND vis = 0 THEN misses := misses + 1; END IF;
    END LOOP;
  END LOOP;
  RAISE NOTICE 'N7-RKS checks=% leaks=% misses=% leakage_rate=%', checks, leaks, misses,
    round(CASE WHEN checks=0 THEN 0 ELSE leaks::numeric/checks END, 4);
  IF leaks > 0 THEN RAISE EXCEPTION 'RKS leakage detected: %', leaks; END IF;
  IF misses > 0 THEN RAISE EXCEPTION 'visible reveal missing: %', misses; END IF;
END $$;
SELECT 'N7-01 PASS' AS result;
