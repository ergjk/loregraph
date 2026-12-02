-- M1-01: contract identity/version/content-policy/sequence acceptance (rollback-only).
-- Run: psql -v ON_ERROR_STOP=1 -f tests/pg/M1-01.sql
\set ON_ERROR_STOP on
BEGIN;

INSERT INTO source.novel (novel_id, title, contract_id)
VALUES ('m1_novel_a', 'M1 Work A', contract.make_id('wrk', 'm1_novel_a'));

INSERT INTO source.document (contract_id, work_id, title)
VALUES ('doc_m1_a', 'm1_novel_a', 'M1 Doc A');

INSERT INTO source.source_version
  (version_id, novel_id, version_no, content_hash, status, document_id,
   contract_id, normalization_version, char_count, content, content_policy)
VALUES
  ('11111111-1111-1111-1111-111111111111', 'm1_novel_a', 1,
   'sha256:' || repeat('a', 64), 'active', (SELECT document_id FROM source.document WHERE contract_id = 'doc_m1_a'),
   'ver_m1_a1', 'N-1', 5, 'hello', 'stored_authorized');

INSERT INTO source.chapter (chapter_id, novel_id, chapter_no, title, order_index)
VALUES ('22222222-2222-2222-2222-222222222222', 'm1_novel_a', 1, 'Ch 1', 1);

INSERT INTO source.chapter_version
  (contract_id, version_id, chapter_id, order_index, title, char_start, char_end, status)
VALUES
  ('chp_m1_a1', '11111111-1111-1111-1111-111111111111',
   '22222222-2222-2222-2222-222222222222', 1, 'Ch 1', 0, 5, 'mapped');

INSERT INTO source.span (span_id, version_id, start_offset, end_offset, fingerprint, contract_id)
VALUES ('33333333-3333-3333-3333-333333333333',
        '11111111-1111-1111-1111-111111111111', 0, 5, 'fp_m1', 'spn_m1_a1');

INSERT INTO evidence.evidence
  (evidence_id, version_id, span_id, fingerprint, quote_hash, contract_id,
   quote, validation_status)
VALUES ('44444444-4444-4444-4444-444444444444',
        '11111111-1111-1111-1111-111111111111',
        '33333333-3333-3333-3333-333333333333', 'fp_m1',
        'sha256:2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824',
        'evd_m1_a1', 'hello', 'pending');

INSERT INTO governance.change_request
  (contract_id, target_kind, target_id, operation, proposed, reason)
VALUES ('crq_m1_1', 'assertion', 'asr_m1', 'correct', '{"op":"replace_field"}'::jsonb, 'test');

INSERT INTO governance.change_set (contract_id, request_id, target_kind, target_id, after)
VALUES ('chg_m1_1', (SELECT request_id FROM governance.change_request WHERE contract_id = 'crq_m1_1'),
        'assertion', 'asr_m1', '{"state":"accepted"}'::jsonb);
INSERT INTO governance.change_set (contract_id, target_kind, target_id, after)
VALUES ('chg_m1_2', 'assertion', 'asr_m1', '{"state":"accepted"}'::jsonb);

INSERT INTO knowledge.interpretation
  (contract_id, work_id, claim, about_refs, evidence_ids, confidence, provenance, status)
VALUES ('int_m1_1', 'm1_novel_a', 'hello means greeting', ARRAY['asr_m1'],
        ARRAY['44444444-4444-4444-4444-444444444444']::uuid[], 'medium', 'human', 'candidate');

-- Same public-domain text in another work must be allowed (global hash unique dropped).
INSERT INTO source.novel (novel_id, title, contract_id)
VALUES ('m1_novel_b', 'M1 Work B', contract.make_id('wrk', 'm1_novel_b'));
INSERT INTO source.document (contract_id, work_id, title)
VALUES ('doc_m1_b', 'm1_novel_b', 'M1 Doc B');

DO $$
DECLARE
  v_doc uuid;
  v_seq1 bigint;
  v_seq2 bigint;
BEGIN
  SELECT document_id INTO v_doc FROM source.document WHERE contract_id = 'doc_m1_b';
  SELECT seq INTO v_seq1 FROM governance.change_set WHERE contract_id = 'chg_m1_1';
  SELECT seq INTO v_seq2 FROM governance.change_set WHERE contract_id = 'chg_m1_2';

  IF (SELECT count(*) FROM source.document WHERE work_id = 'm1_novel_a') <> 1 THEN
    RAISE EXCEPTION 'M1-V1 default document missing';
  END IF;
  IF (SELECT count(*) FROM source.source_version WHERE contract_id IS NULL) <> 0 THEN
    RAISE EXCEPTION 'M1-V3 contract_id backfill missing';
  END IF;
  IF (SELECT count(*) FROM contract.v_source_version WHERE id = 'ver_m1_a1') <> 1 THEN
    RAISE EXCEPTION 'contract.v_source_version missing';
  END IF;
  IF (SELECT count(*) FROM contract.v_evidence WHERE id = 'evd_m1_a1') <> 1 THEN
    RAISE EXCEPTION 'contract.v_evidence missing';
  END IF;
  IF v_seq2 <> v_seq1 + 1 THEN
    RAISE EXCEPTION 'change_set seq not consecutive: %, %', v_seq1, v_seq2;
  END IF;

  -- The second work may reuse the content hash; no global uniqueness.
  INSERT INTO source.source_version
    (novel_id, version_no, content_hash, status, document_id, contract_id,
     normalization_version, char_count, content, content_policy)
  VALUES
    ('m1_novel_b', 1, 'sha256:' || repeat('a', 64), 'active', v_doc,
     'ver_m1_b1', 'N-1', 5, 'hello', 'stored_authorized');

  -- A second active version for one document is rejected.
  BEGIN
    INSERT INTO source.source_version
      (novel_id, version_no, content_hash, status, document_id, contract_id,
       normalization_version, char_count)
    VALUES
      ('m1_novel_a', 2, 'sha256:' || repeat('b', 64), 'active',
       (SELECT document_id FROM source.document WHERE contract_id = 'doc_m1_a'),
       'ver_m1_a2', 'N-1', 0);
    RAISE EXCEPTION 'active unique index not enforced';
  EXCEPTION WHEN unique_violation THEN
    NULL;
  END;

  -- ref_only must not carry full text.
  BEGIN
    INSERT INTO source.source_version
      (novel_id, version_no, content_hash, status, document_id, contract_id,
       normalization_version, char_count, content, content_policy)
    VALUES
      ('m1_novel_a', 3, 'sha256:' || repeat('c', 64), 'draft',
       (SELECT document_id FROM source.document WHERE contract_id = 'doc_m1_a'),
       'ver_m1_a3', 'N-1', 5, 'hello', 'ref_only');
    RAISE EXCEPTION 'ref_only content check not enforced';
  EXCEPTION WHEN check_violation THEN
    NULL;
  END;
END $$;

SELECT 'M1_ACCEPTANCE_OK' AS result,
       (SELECT count(*) FROM contract.v_work) AS works,
       (SELECT count(*) FROM contract.v_document) AS documents,
       (SELECT count(*) FROM contract.v_source_version) AS versions,
       (SELECT count(*) FROM contract.v_evidence) AS evidence,
       (SELECT max(last_seq) FROM governance.change_sequence) AS sequence_last;

ROLLBACK;
