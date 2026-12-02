-- M1-02 legacy fixture: pre-013 rows with duplicate active versions and no quotes.
BEGIN;
INSERT INTO source.novel (novel_id, title, metadata)
VALUES ('legacy_a', 'Legacy A', '{"author":"Anon","language":"zh"}'::jsonb);

INSERT INTO source.source_version
  (version_id, novel_id, version_no, content_hash, status, imported_by)
VALUES
  ('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', 'legacy_a', 1,
   'sha256:' || repeat('d', 64), 'active', 'legacy'),
  ('bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb', 'legacy_a', 2,
   'sha256:' || repeat('e', 64), 'active', 'legacy');

INSERT INTO source.chapter (chapter_id, novel_id, chapter_no, title, order_index)
VALUES ('cccccccc-cccc-cccc-cccc-cccccccccccc', 'legacy_a', 1, 'Legacy Ch', 1);

INSERT INTO source.span (span_id, version_id, start_offset, end_offset, fingerprint)
VALUES ('dddddddd-dddd-dddd-dddd-dddddddddddd',
        'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', 0, 5, 'legacy_fp');

INSERT INTO evidence.evidence
  (evidence_id, version_id, span_id, fingerprint, quote_hash, created_by)
VALUES ('eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee',
        'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa',
        'dddddddd-dddd-dddd-dddd-dddddddddddd', 'legacy_fp',
        'sha256:' || repeat('f', 64), 'legacy');
COMMIT;
