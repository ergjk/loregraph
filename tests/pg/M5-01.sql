-- M5-01: evidence quote/hash validation acceptance (rollback-only).
BEGIN;

DO $$
DECLARE
  w text := 'm5-' || substr(md5(random()::text), 1, 12);
  d1 uuid;
  d2 uuid;
  v1 uuid;
  v2 uuid;
  s1 uuid;
  s2 uuid;
  e1 uuid;
  h_bcd text;
  h_abc text;
  n int;
BEGIN
  INSERT INTO source.novel(novel_id, title) VALUES (w, 'M5 Work');
  INSERT INTO source.document(work_id, title) VALUES (w, 'M5 Doc 1') RETURNING document_id INTO d1;
  INSERT INTO source.document(work_id, title) VALUES (w, 'M5 Doc 2') RETURNING document_id INTO d2;

  INSERT INTO source.source_version(
    novel_id, version_no, content_hash, document_id, char_count, content, content_policy)
  VALUES (w, 1, 'm5-hash-1', d1, 6, 'abcdef', 'stored_authorized')
  RETURNING version_id INTO v1;
  INSERT INTO source.source_version(
    novel_id, version_no, content_hash, document_id, char_count, content_policy)
  VALUES (w, 2, 'm5-hash-2', d2, 6, 'ref_only')
  RETURNING version_id INTO v2;

  INSERT INTO source.span(version_id, start_offset, end_offset, fingerprint)
  VALUES (v1, 1, 4, 'm5-fp-1') RETURNING span_id INTO s1;
  INSERT INTO source.span(version_id, start_offset, end_offset, fingerprint)
  VALUES (v2, 0, 3, 'm5-fp-2') RETURNING span_id INTO s2;

  h_bcd := 'sha256:' || encode(sha256(convert_to('bcd', 'UTF8')), 'hex');
  h_abc := 'sha256:' || encode(sha256(convert_to('abc', 'UTF8')), 'hex');

  INSERT INTO evidence.evidence(
    version_id, span_id, fingerprint, quote_hash, quote)
  VALUES (v1, s1, 'm5-fp-1', h_bcd, 'bcd')
  RETURNING evidence_id INTO e1;

  SELECT count(*) INTO n FROM evidence.evidence
   WHERE evidence_id = e1 AND validation_status = 'valid' AND validated_at IS NOT NULL;
  IF n <> 1 THEN
    RAISE EXCEPTION 'M5 correct quote not marked valid';
  END IF;

  BEGIN
    INSERT INTO evidence.evidence(
      version_id, span_id, fingerprint, quote_hash, quote)
    VALUES (v1, s1, 'm5-fp-bad1', h_bcd, 'xyz');
    RAISE EXCEPTION 'M5 wrong quote accepted';
  EXCEPTION WHEN raise_exception THEN NULL;
  END;

  BEGIN
    INSERT INTO evidence.evidence(
      version_id, span_id, fingerprint, quote_hash, quote)
    VALUES (v1, s1, 'm5-fp-bad2', h_abc, 'bcd');
    RAISE EXCEPTION 'M5 wrong hash accepted';
  EXCEPTION WHEN raise_exception THEN NULL;
  END;

  INSERT INTO evidence.evidence(
    version_id, span_id, fingerprint, quote_hash, quote)
  VALUES (v2, s2, 'm5-fp-pending', h_abc, 'abc')
  RETURNING evidence_id INTO e1;

  SELECT count(*) INTO n FROM evidence.evidence
   WHERE evidence_id = e1 AND validation_status = 'pending' AND validated_at IS NULL;
  IF n <> 1 THEN
    RAISE EXCEPTION 'M5 ref-only evidence not pending';
  END IF;

  BEGIN
    INSERT INTO evidence.evidence(
      version_id, span_id, fingerprint, quote_hash, quote)
    VALUES (v1, s2, 'm5-fp-mismatch', h_abc, 'abc');
    RAISE EXCEPTION 'M5 cross-version evidence accepted';
  EXCEPTION WHEN raise_exception THEN NULL;
  END;

  BEGIN
    UPDATE evidence.evidence
       SET quote = 'xyz', quote_hash = h_bcd
     WHERE evidence_id = (SELECT evidence_id FROM evidence.evidence
                           WHERE fingerprint = 'm5-fp-1');
    RAISE EXCEPTION 'M5 invalid quote update accepted';
  EXCEPTION WHEN raise_exception THEN NULL;
  END;

  SELECT count(*) INTO n FROM evidence.evidence
   WHERE fingerprint = 'm5-fp-1' AND validation_status = 'valid';
  IF n <> 1 THEN
    RAISE EXCEPTION 'M5 failed update changed status';
  END IF;

  RAISE NOTICE 'M5_ACCEPTANCE_OK valid_and_pending_checks';
END $$;

ROLLBACK;
