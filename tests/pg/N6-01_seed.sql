\set ON_ERROR_STOP on
-- N6 seed: canonical data + reveal positions for wiki/search acceptance.
DO $$
DECLARE v uuid; e1 uuid; e2 uuid; a1 uuid; a2 uuid; c1 uuid; c2 uuid; d1 uuid; d2 uuid;
BEGIN
  INSERT INTO source.novel(novel_id,title) VALUES ('n6-novel','N6 Wiki') ON CONFLICT (novel_id) DO NOTHING;
  INSERT INTO source.source_version(version_id,novel_id,version_no,content_hash,imported_by)
  VALUES (gen_random_uuid(),'n6-novel',1,'n6-hash','n6-test') RETURNING version_id INTO v;
  INSERT INTO narrative.reading_position(version_id,order_index) VALUES (v,1),(v,2),(v,3),(v,4);

  INSERT INTO knowledge.entity(type,canonical_name,status) VALUES ('person','林昭','accepted') RETURNING entity_id INTO e1;
  INSERT INTO knowledge.entity(type,canonical_name,status) VALUES ('person','苏晚','accepted') RETURNING entity_id INTO e2;
  INSERT INTO knowledge.event(status) VALUES ('accepted');

  a1 := gen_random_uuid(); a2 := gen_random_uuid(); c1 := gen_random_uuid(); c2 := gen_random_uuid(); d1 := gen_random_uuid(); d2 := gen_random_uuid();
  INSERT INTO knowledge.assertion(assertion_id,subject_ref,predicate_id,object_kind,object_ref,modality,truth_status,revision,state)
  VALUES (a1,'entity:'||e1,'knows','literal','secret:star','world_fact','TRUE',1,'accepted'),
         (a2,'entity:'||e2,'located_at','literal','place:north','world_fact','TRUE',1,'accepted');
  INSERT INTO governance.candidate(candidate_id,kind,payload_ref,evidence_refs,state)
  VALUES (c1,'assertion',jsonb_build_object('assertion_id',a1::text),'[]'::jsonb,'accepted'),
         (c2,'assertion',jsonb_build_object('assertion_id',a2::text),'[]'::jsonb,'accepted');
  INSERT INTO governance.review_decision(decision_id,candidate_id,action,actor,reason)
  VALUES (d1,c1,'accept','n6','seed'),(d2,c2,'accept','n6','seed');
  INSERT INTO governance.canonical_revision(target_kind,target_id,revision,decision_id,state)
  VALUES ('assertion',a1::text,1,d1,'active'),('assertion',a2::text,1,d2,'active');

  -- a1 is revealed at position 4; a2 clue at position 2
  INSERT INTO narrative.proposition(proposition_key,statement) VALUES (a1::text,'star secret'),(a2::text,'north location');
  INSERT INTO narrative.reveal_event(proposition_key,order_index,reveal_kind) VALUES (a1::text,4,'reveal'),(a2::text,2,'clue');
  RAISE NOTICE 'N6 seed OK v=%', v;
END $$;
SELECT 'N6_SEED PASS' AS result;
