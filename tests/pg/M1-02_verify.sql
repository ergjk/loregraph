-- M1-02 verify: legacy backfill, duplicate-active preclean, pending evidence.
\set ON_ERROR_STOP on
DO $$
DECLARE
  v_docs int;
  v_active int;
  v_superseded int;
  v_null_contract int;
  v_quote text;
  v_status text;
BEGIN
  SELECT count(*) INTO v_docs FROM source.document WHERE work_id = 'legacy_a';
  IF v_docs <> 1 THEN RAISE EXCEPTION 'expected 1 default document, got %', v_docs; END IF;

  SELECT count(*) INTO v_active
    FROM source.source_version v
    JOIN source.document d ON d.document_id = v.document_id
   WHERE d.work_id = 'legacy_a' AND v.status = 'active';
  IF v_active <> 1 THEN RAISE EXCEPTION 'expected 1 active version, got %', v_active; END IF;

  SELECT count(*) INTO v_superseded
    FROM source.source_version v
    JOIN source.document d ON d.document_id = v.document_id
   WHERE d.work_id = 'legacy_a' AND v.status = 'superseded';
  IF v_superseded <> 1 THEN RAISE EXCEPTION 'expected 1 superseded version, got %', v_superseded; END IF;

  SELECT count(*) INTO v_null_contract FROM source.source_version WHERE contract_id IS NULL;
  IF v_null_contract <> 0 THEN RAISE EXCEPTION 'null source_version contract_id: %', v_null_contract; END IF;

  SELECT quote, validation_status INTO v_quote, v_status
    FROM evidence.evidence WHERE evidence_id = 'eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee';
  IF v_quote IS NOT NULL OR v_status <> 'pending' THEN
    RAISE EXCEPTION 'legacy evidence must stay quote-null/pending, got quote=%, status=%', v_quote, v_status;
  END IF;

  IF (SELECT count(*) FROM contract.v_work WHERE id LIKE 'wrk_%') < 1 THEN
    RAISE EXCEPTION 'contract.v_work missing';
  END IF;
END $$;
SELECT 'M1_LEGACY_OK' AS result;
