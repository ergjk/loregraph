-- M4-01: contract change cursor over ChangeSet + SourceVersion (rollback-only).
BEGIN;

DO $$
DECLARE
  w text := 'm4-' || substr(md5(random()::text), 1, 12);
  d1 uuid;
  d2 uuid;
  v1 uuid;
  v2 uuid;
  v1c text;
  v2c text;
  req uuid;
  chg uuid;
  chgc text;
  cur jsonb;
  cur2 jsonb;
  cur3 jsonb;
  n int;
  next1 bigint;
  seq_v1 bigint;
  seq_v2 bigint;
BEGIN
  INSERT INTO source.novel(novel_id, title) VALUES (w, 'M4 Work');
  INSERT INTO source.document(work_id, title) VALUES (w, 'M4 Doc 1') RETURNING document_id INTO d1;
  INSERT INTO source.document(work_id, title) VALUES (w, 'M4 Doc 2') RETURNING document_id INTO d2;

  INSERT INTO source.source_version(novel_id, version_no, content_hash, document_id, raw_ref)
  VALUES (w, 1, 'm4-hash-1', d1, 'm4/raw/1')
  RETURNING version_id, contract_id, change_seq INTO v1, v1c, seq_v1;

  INSERT INTO governance.change_request(
    target_kind, target_refs, kind, proposed, reason, submitted_by)
  VALUES ('assertion', ARRAY['asr_m4'], 'correct',
          '{"op":"replace_field","field":"state","value":"accepted"}'::jsonb,
          'M4 cursor', 'submitter')
  RETURNING request_id INTO req;
  PERFORM governance.review_change_request(req, 'accept', 'reviewer', 'ok');
  chg := governance.apply_change_request(
    req, '{"state":"pending"}'::jsonb, '{"state":"accepted"}'::jsonb, 'applier');
  SELECT contract_id INTO chgc FROM governance.change_set WHERE change_id = chg;

  cur := contract.read_changes(0, 100);
  IF jsonb_array_length(cur->'changes') < 2 THEN
    RAISE EXCEPTION 'M4 expected at least 2 changes, got %', cur;
  END IF;
  IF (cur->>'next_cursor')::bigint <> (SELECT max(seq) FROM (
        SELECT change_seq AS seq FROM source.source_version
        UNION ALL SELECT seq FROM governance.change_set) x) THEN
    RAISE EXCEPTION 'M4 next_cursor mismatch: %', cur;
  END IF;
  IF NOT EXISTS (
    SELECT 1 FROM jsonb_array_elements(cur->'changes') e
     WHERE e->>'kind' = 'source_version' AND e->>'id' = v1c) THEN
    RAISE EXCEPTION 'M4 source_version missing from cursor';
  END IF;
  IF NOT EXISTS (
    SELECT 1 FROM jsonb_array_elements(cur->'changes') e
     WHERE e->>'kind' = 'changeset' AND e->>'id' = chgc) THEN
    RAISE EXCEPTION 'M4 changeset missing from cursor';
  END IF;
  IF (SELECT count(*) FROM (
        SELECT (e->>'seq')::bigint AS s,
               lag((e->>'seq')::bigint) OVER (ORDER BY ord) AS prev
          FROM jsonb_array_elements(cur->'changes') WITH ORDINALITY AS t(e, ord)) q
       WHERE prev IS NOT NULL AND s <= prev) <> 0 THEN
    RAISE EXCEPTION 'M4 cursor seq not strictly increasing: %', cur;
  END IF;

  next1 := (cur->>'next_cursor')::bigint;
  cur2 := contract.read_changes(next1, 100);
  IF jsonb_array_length(cur2->'changes') <> 0 THEN
    RAISE EXCEPTION 'M4 replay after next_cursor returned rows';
  END IF;
  IF (cur2->>'next_cursor')::bigint <> next1 THEN
    RAISE EXCEPTION 'M4 empty replay moved next_cursor';
  END IF;

  INSERT INTO source.source_version(novel_id, version_no, content_hash, document_id, raw_ref)
  VALUES (w, 2, 'm4-hash-2', d2, 'm4/raw/2')
  RETURNING version_id, contract_id, change_seq INTO v2, v2c, seq_v2;

  cur3 := contract.read_changes(next1, 100);
  IF jsonb_array_length(cur3->'changes') <> 1 THEN
    RAISE EXCEPTION 'M4 delta expected 1 change, got %', cur3;
  END IF;
  IF (cur3->'changes'->0->>'id') <> v2c
     OR (cur3->'changes'->0->>'kind') <> 'source_version' THEN
    RAISE EXCEPTION 'M4 delta wrong change: %', cur3;
  END IF;
  IF (cur3->>'next_cursor')::bigint <> seq_v2 THEN
    RAISE EXCEPTION 'M4 delta next_cursor wrong: %', cur3;
  END IF;

  SELECT count(*) INTO n FROM contract.v_changeset WHERE id = chgc AND status = 'applied';
  IF n <> 1 THEN
    RAISE EXCEPTION 'M4 v_changeset missing applied row';
  END IF;

  RAISE NOTICE 'M4_ACCEPTANCE_OK cursor_next=% v2_seq=%', next1, seq_v2;
END $$;

ROLLBACK;
