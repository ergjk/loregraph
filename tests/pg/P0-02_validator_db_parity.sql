-- P0-02: Python validator and DB evidence hash parity for non-ASCII text.
-- Uses code-point offsets (the contract's semantics), not bytes/graphemes.
BEGIN;

DO $$
DECLARE
  v_doc uuid;
  v_id uuid;
  v_content text;
  v_quote text;
  v_hash text;
  v_status text;
  v_len integer;
BEGIN
  v_quote := chr(128578) || 'e' || chr(769);  -- 🙂 e combining acute
  v_content := '林昭' || v_quote || '中';       -- codepoints: 林 昭 🙂 e ◌́ 中
  v_hash := 'sha256:10a4627222c21bdca640494185ba343085394befedeb1639c963e9ccf921f27f';

  INSERT INTO source.novel (novel_id, title)
  VALUES ('p0_validator_parity', 'P0 validator parity');

  INSERT INTO source.document (work_id, title)
  VALUES ('p0_validator_parity', 'P0 document')
  RETURNING document_id INTO v_doc;

  INSERT INTO source.source_version
    (novel_id, version_no, content_hash, status, document_id,
     content, content_policy, char_count)
  VALUES ('p0_validator_parity', 1,
          'sha256:' || encode(sha256(convert_to(v_content, 'UTF8')), 'hex'),
          'active', v_doc, v_content, 'stored_authorized', length(v_content))
  RETURNING version_id INTO v_id;

  v_len := length(v_content);
  IF v_len <> 6 OR length(v_quote) <> 3 THEN
    RAISE EXCEPTION 'unexpected code-point length content=% quote=%', v_len, length(v_quote);
  END IF;

  v_status := contract.evidence_validation_status(v_id, 2, 5, v_quote, v_hash);
  IF v_status <> 'valid' THEN
    RAISE EXCEPTION 'expected valid, got %', v_status;
  END IF;

  v_status := contract.evidence_validation_status(v_id, 3, 5, v_quote, v_hash);
  IF v_status <> 'invalid' THEN
    RAISE EXCEPTION 'expected invalid for shifted span, got %', v_status;
  END IF;

  v_status := contract.evidence_validation_status(v_id, 2, 4, v_quote, v_hash);
  IF v_status <> 'invalid' THEN
    RAISE EXCEPTION 'expected invalid for truncated emoji slice, got %', v_status;
  END IF;

  v_status := contract.evidence_validation_status(v_id, 2, 5, v_quote, 'sha256:' || repeat('0', 64));
  IF v_status <> 'invalid' THEN
    RAISE EXCEPTION 'expected invalid for wrong hash, got %', v_status;
  END IF;

  RAISE NOTICE 'P0_02_DB_PARITY_OK length=% quote_len=%', v_len, length(v_quote);
END $$;

ROLLBACK;
