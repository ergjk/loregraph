-- M2-01: version alignment contract acceptance (isolated PG, rolled back).
BEGIN;

DO $$
DECLARE
  w text := 'm2-' || substr(md5(random()::text), 1, 12);
  d1 uuid;
  d2 uuid;
  v1 uuid;
  v2 uuid;
  a1 text;
  n int;
  m jsonb := jsonb_build_array(
    jsonb_build_object(
      'from', jsonb_build_object('start', 0, 'end', 10),
      'to',   jsonb_build_object('start', 0, 'end', 12),
      'status', 'mapped'));
BEGIN
  INSERT INTO source.novel(novel_id, title) VALUES (w, 'M2 Work');

  IF (SELECT contract_id FROM source.novel WHERE novel_id = w) NOT LIKE 'wrk_%' THEN
    RAISE EXCEPTION 'M2 novel contract_id not auto-assigned';
  END IF;

  INSERT INTO source.document(work_id, title) VALUES (w, 'M2 Doc 1') RETURNING document_id INTO d1;
  INSERT INTO source.document(work_id, title) VALUES (w, 'M2 Doc 2') RETURNING document_id INTO d2;

  IF (SELECT contract_id FROM source.document WHERE document_id = d1) NOT LIKE 'doc_%' THEN
    RAISE EXCEPTION 'M2 document contract_id not auto-assigned';
  END IF;

  INSERT INTO source.source_version(novel_id, version_no, content_hash, document_id, raw_ref)
  VALUES (w, 1, 'm2-hash-1', d1, 'm2/raw/1') RETURNING version_id INTO v1;
  INSERT INTO source.source_version(novel_id, version_no, content_hash, document_id, raw_ref)
  VALUES (w, 2, 'm2-hash-2', d2, 'm2/raw/2') RETURNING version_id INTO v2;

  IF (SELECT contract_id FROM source.source_version WHERE version_id = v1) NOT LIKE 'ver_%' THEN
    RAISE EXCEPTION 'M2 source_version contract_id not auto-assigned';
  END IF;

  INSERT INTO source.version_alignment(from_version_id, to_version_id, kind, mapping)
  VALUES (v1, v2, 'chapter', m) RETURNING contract_id INTO a1;

  IF a1 NOT LIKE 'aln_%' THEN
    RAISE EXCEPTION 'M2 alignment contract_id not auto-assigned';
  END IF;

  SELECT count(*) INTO n FROM contract.v_alignment
   WHERE from_version = (SELECT contract_id FROM source.source_version WHERE version_id = v1)
     AND to_version   = (SELECT contract_id FROM source.source_version WHERE version_id = v2);
  IF n <> 1 THEN
    RAISE EXCEPTION 'M2 v_alignment expected 1 row, got %', n;
  END IF;

  BEGIN
    INSERT INTO source.version_alignment(from_version_id, to_version_id, kind, mapping)
    VALUES (v1, v2, 'chapter', m);
    RAISE EXCEPTION 'M2 duplicate active alignment accepted';
  EXCEPTION WHEN unique_violation THEN NULL;
  END;

  BEGIN
    INSERT INTO source.version_alignment(from_version_id, to_version_id, kind, mapping)
    VALUES (v1, v1, 'chapter', m);
    RAISE EXCEPTION 'M2 self alignment accepted';
  EXCEPTION WHEN check_violation THEN NULL;
  END;

  BEGIN
    INSERT INTO source.version_alignment(from_version_id, to_version_id, kind, mapping)
    VALUES (v1, v2, 'chapter', '[{"from":{"start":0,"end":0},"to":{"start":0,"end":1},"status":"mapped"}]'::jsonb);
    RAISE EXCEPTION 'M2 invalid mapping range accepted';
  EXCEPTION WHEN check_violation THEN NULL;
  END;

  BEGIN
    INSERT INTO source.version_alignment(from_version_id, to_version_id, kind, mapping)
    VALUES (v1, v2, 'chapter', '[{"from":{"start":0,"end":1},"to":{"start":0,"end":1},"status":"bogus"}]'::jsonb);
    RAISE EXCEPTION 'M2 invalid mapping status accepted';
  EXCEPTION WHEN check_violation THEN NULL;
  END;

  RAISE NOTICE 'M2_ACCEPTANCE_OK alignment=%', a1;
END $$;

ROLLBACK;
