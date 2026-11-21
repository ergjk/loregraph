\set ON_ERROR_STOP on
-- N9-02: audit triggers on canonical revision and assertion state (C2).
DO $$
DECLARE c uuid; a uuid; d uuid; n int;
BEGIN
  INSERT INTO governance.candidate(candidate_id, kind, payload_ref, evidence_refs, state)
  VALUES (gen_random_uuid(), 'assertion', '{}'::jsonb, '[]'::jsonb, 'accepted') RETURNING candidate_id INTO c;
  INSERT INTO governance.review_decision(decision_id, candidate_id, action, actor, reason)
  VALUES (gen_random_uuid(), c, 'accept', 'n10-test', 'audit trigger test') RETURNING decision_id INTO d;
  INSERT INTO governance.canonical_revision(target_kind,target_id,revision,decision_id,state)
  VALUES ('assertion', replace(gen_random_uuid()::text, '-', ''), 1, d, 'active');
  SELECT count(*) INTO n FROM runtime.audit_event WHERE action LIKE 'governance.canonical_revision.%';
  IF n < 1 THEN RAISE EXCEPTION 'canonical_revision audit trigger did not fire'; END IF;

  INSERT INTO knowledge.assertion(subject_ref,predicate_id,object_kind,object_ref,modality,truth_status,revision,state)
  VALUES ('entity:t','knows','literal','o','world_fact','TRUE',1,'candidate') RETURNING assertion_id INTO a;
  UPDATE knowledge.assertion SET state='superseded' WHERE assertion_id=a;
  SELECT count(*) INTO n FROM runtime.audit_event WHERE action = 'knowledge.assertion.UPDATE';
  IF n < 1 THEN RAISE EXCEPTION 'assertion audit trigger did not fire'; END IF;
  RAISE NOTICE 'N9-02 AUDIT OK events=%', n;
END $$;
SELECT 'N9-02 PASS' AS result;
