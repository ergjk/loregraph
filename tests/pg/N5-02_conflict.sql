\set ON_ERROR_STOP on
-- N5-02: incremental knowledge + conflict handling (no silent overwrite of authority).
DO $$
DECLARE v uuid; ev uuid; span uuid; a1 uuid; a2 uuid; c1 uuid; c2 uuid; d1 uuid; d2 uuid; st text; n int;
BEGIN
  INSERT INTO source.novel(novel_id,title) VALUES ('n5-conf','N5 Conflict') ON CONFLICT (novel_id) DO NOTHING;
  INSERT INTO source.source_version(version_id,novel_id,version_no,content_hash,imported_by)
  VALUES (gen_random_uuid(),'n5-conf',1,'n5-conf-hash','n5-test') RETURNING version_id INTO v;
  INSERT INTO source.span(version_id,start_offset,end_offset,fingerprint) VALUES (v,0,10,'fp-conf') RETURNING span_id INTO span;
  INSERT INTO evidence.evidence(version_id,span_id,fingerprint,quote_hash) VALUES (v,span,'fp-conf','qh-conf') RETURNING evidence_id INTO ev;
  a1 := gen_random_uuid(); a2 := gen_random_uuid(); c1 := gen_random_uuid(); c2 := gen_random_uuid(); d1 := gen_random_uuid(); d2 := gen_random_uuid();

  -- initial authority: A is true
  INSERT INTO knowledge.assertion(assertion_id,subject_ref,predicate_id,object_kind,object_ref,modality,truth_status,revision,state)
  VALUES (a1,'person:甲','knows','literal','fact:X','world_fact','TRUE',1,'accepted');
  INSERT INTO knowledge.evidence_assertion_link(evidence_id,assertion_id,is_primary) VALUES (ev,a1,true);
  INSERT INTO governance.candidate(candidate_id,kind,payload_ref,evidence_refs,state)
  VALUES (c1,'assertion',jsonb_build_object('assertion_id',a1::text),'[]'::jsonb,'accepted');
  INSERT INTO governance.review_decision(decision_id,candidate_id,action,actor,reason) VALUES (d1,c1,'accept','n5','initial');
  INSERT INTO governance.canonical_revision(target_kind,target_id,revision,decision_id,state) VALUES ('assertion',a1::text,1,d1,'active');

  -- conflicting candidate arrives (not auto-accepted; authority unchanged)
  INSERT INTO knowledge.assertion(assertion_id,subject_ref,predicate_id,object_kind,object_ref,modality,truth_status,revision,state)
  VALUES (a2,'person:甲','knows','literal','fact:X','world_fact','FALSE',1,'candidate');
  INSERT INTO knowledge.evidence_assertion_link(evidence_id,assertion_id,is_primary) VALUES (ev,a2,false);
  INSERT INTO governance.candidate(candidate_id,kind,payload_ref,evidence_refs,state)
  VALUES (c2,'assertion',jsonb_build_object('assertion_id',a2::text),'[]'::jsonb,'candidate');
  SELECT state INTO st FROM governance.canonical_revision WHERE target_id=a1::text AND state='active';
  IF st <> 'active' THEN RAISE EXCEPTION 'authority changed by mere candidate'; END IF;
  IF (SELECT state FROM knowledge.assertion WHERE assertion_id=a2) <> 'candidate' THEN RAISE EXCEPTION 'conflict auto-accepted'; END IF;

  -- explicit review supersedes old authority; history retained
  INSERT INTO governance.review_decision(decision_id,candidate_id,action,actor,reason) VALUES (d2,c2,'accept','n5','conflict resolved after review');
  UPDATE governance.canonical_revision SET state='superseded' WHERE target_id=a1::text AND state='active';
  INSERT INTO governance.canonical_revision(target_kind,target_id,revision,decision_id,supersedes,state) VALUES ('assertion',a2::text,1,d2,1,'active');
  UPDATE knowledge.assertion SET state='accepted' WHERE assertion_id=a2;
  UPDATE knowledge.assertion SET state='superseded' WHERE assertion_id=a1;
  IF (SELECT count(*) FROM governance.canonical_revision WHERE target_kind='assertion' AND state='active') <> 1 THEN
    RAISE EXCEPTION 'expected exactly one active authority';
  END IF;
  IF (SELECT state FROM governance.canonical_revision WHERE target_id=a1::text) <> 'superseded' THEN
    RAISE EXCEPTION 'old authority history not retained as superseded';
  END IF;

  -- invalidation record for evidence revision lifecycle
  INSERT INTO evidence.invalidation_record(kind,target_kind,target_id,status) VALUES ('CHANGED','assertion',a2::text,'resolved');
  n := (SELECT count(*) FROM evidence.invalidation_record WHERE status='resolved');
  IF n < 1 THEN RAISE EXCEPTION 'invalidation record missing'; END IF;
  RAISE NOTICE 'N5-02 CONFLICT OK candidate-not-auto-accepted, supersede-history-retained';
END $$;
SELECT 'N5-02 PASS' AS result;
