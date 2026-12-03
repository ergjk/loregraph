-- P1-01: imported versions, alignment, correction workflow (isolated PG, rolled back).
BEGIN;

DO $$
DECLARE
  d uuid;
  v1 uuid;
  v2 uuid;
  a uuid;
  aln uuid;
  aln_contract text;
  req uuid;
  req_contract text;
  rev uuid;
  chg uuid;
  rb uuid;
  n int;
  c governance.change_set%ROWTYPE;
BEGIN
  SELECT document_id INTO d FROM source.document
   WHERE work_id = 'p1_mini' AND doc_type = 'book';
  IF d IS NULL THEN
    RAISE EXCEPTION 'P1 imported document not found; run p1_import.py first';
  END IF;
  SELECT version_id INTO v1 FROM source.source_version
   WHERE document_id = d AND version_no = 1;
  SELECT version_id INTO v2 FROM source.source_version
   WHERE document_id = d AND version_no = 2;
  IF v1 IS NULL OR v2 IS NULL THEN
    RAISE EXCEPTION 'P1 expected v1 and v2';
  END IF;
  IF (SELECT status FROM source.source_version WHERE version_id = v1) <> 'superseded' THEN
    RAISE EXCEPTION 'P1 v1 is not superseded';
  END IF;
  IF (SELECT status FROM source.source_version WHERE version_id = v2) <> 'active' THEN
    RAISE EXCEPTION 'P1 v2 is not active';
  END IF;
  IF (SELECT parent_version_id FROM source.source_version WHERE version_id = v2) <> v1 THEN
    RAISE EXCEPTION 'P1 v2 parent is not v1';
  END IF;

  SELECT count(*) INTO n FROM source.span WHERE version_id IN (v1, v2);
  IF n <> 8 THEN RAISE EXCEPTION 'P1 expected 8 spans, got %', n; END IF;
  SELECT count(*) INTO n FROM evidence.evidence WHERE version_id IN (v1, v2);
  IF n <> 8 THEN RAISE EXCEPTION 'P1 expected 8 evidence rows, got %', n; END IF;
  SELECT count(*) INTO n FROM evidence.evidence
   WHERE version_id IN (v1, v2) AND validation_status = 'valid';
  IF n <> 8 THEN RAISE EXCEPTION 'P1 expected 8 valid evidence rows, got %', n; END IF;
  SELECT count(DISTINCT l.assertion_id) INTO n
    FROM knowledge.evidence_assertion_link l
    JOIN evidence.evidence e ON e.evidence_id = l.evidence_id
   WHERE e.version_id IN (v1, v2);
  IF n <> 4 THEN RAISE EXCEPTION 'P1 expected 4 linked assertions, got %', n; END IF;

  INSERT INTO source.version_alignment(
    from_version_id, to_version_id, kind, mapping, created_by)
  VALUES (
    v1, v2, 'chapter',
    '[{"from":{"start":0,"end":37},"to":{"start":0,"end":37},"status":"mapped"},'
    '{"from":{"start":38,"end":72},"to":{"start":38,"end":80},"status":"mapped"}]'::jsonb,
    'p1_test')
  RETURNING alignment_id, contract_id INTO aln, aln_contract;
  IF aln_contract NOT LIKE 'aln_%' THEN
    RAISE EXCEPTION 'P1 alignment contract_id not auto-assigned: %', aln_contract;
  END IF;
  SELECT count(*) INTO n FROM contract.v_alignment WHERE status = 'active';
  IF n < 1 THEN RAISE EXCEPTION 'P1 alignment view is empty'; END IF;

  SELECT assertion_id INTO a FROM knowledge.assertion
   WHERE subject_ref = '林舟' AND predicate_id = 'located_at'
     AND object_ref = '旧书店' AND state = 'candidate' LIMIT 1;
  IF a IS NULL THEN RAISE EXCEPTION 'P1 assertion not found'; END IF;

  INSERT INTO governance.change_request(
    target_kind, target_refs, kind, proposed, reason, submitted_by)
  VALUES (
    'assertion', ARRAY[a::text], 'correct',
    '{"op":"replace_field","field":"state","value":"accepted"}'::jsonb,
    'P1 correction test', 'p1_test')
  RETURNING request_id, contract_id INTO req, req_contract;
  IF req_contract NOT LIKE 'crq_%' THEN
    RAISE EXCEPTION 'P1 change request contract_id not auto-assigned';
  END IF;

  rev := governance.review_change_request(req, 'accept', 'reviewer', 'ok');
  IF rev IS NULL OR (SELECT status FROM governance.change_request WHERE request_id = req) <> 'accepted' THEN
    RAISE EXCEPTION 'P1 review did not accept request';
  END IF;

  chg := governance.apply_change_request(
    req, '{"state":"candidate"}'::jsonb, '{"state":"accepted"}'::jsonb, 'applier');
  SELECT * INTO c FROM governance.change_set WHERE change_id = chg;
  IF c.status <> 'applied' OR c.before <> '{"state":"candidate"}'::jsonb
     OR c.after <> '{"state":"accepted"}'::jsonb OR c.contract_id NOT LIKE 'chg_%' THEN
    RAISE EXCEPTION 'P1 applied change set is incorrect';
  END IF;

  rb := governance.rollback_change_set(chg, 'rollbacker', 'P1 test rollback');
  SELECT * INTO c FROM governance.change_set WHERE change_id = rb;
  IF c.status <> 'applied' OR c.rollback_of <> chg OR c.after <> '{"state":"candidate"}'::jsonb THEN
    RAISE EXCEPTION 'P1 rollback change set is incorrect';
  END IF;
  IF (SELECT status FROM governance.change_set WHERE change_id = chg) <> 'rolled_back' THEN
    RAISE EXCEPTION 'P1 original change set not rolled_back';
  END IF;

  RAISE NOTICE 'P1_ACCEPTANCE_OK doc=% v1=% v2=% alignment=% change=% rollback=%',
    d, v1, v2, aln, chg, rb;
END $$;

ROLLBACK;
