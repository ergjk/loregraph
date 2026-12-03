-- BL-027 down-path check for 019. Run only after the down script has been
-- applied to a disposable database; this fixture expects the guard to be gone.
BEGIN;

DO $$
DECLARE
  d_a uuid;
  d_b uuid;
  v_a1 uuid;
BEGIN
  IF EXISTS (
    SELECT 1 FROM pg_trigger
     WHERE tgname = 'source_version_parent_same_document'
  ) THEN
    RAISE EXCEPTION '019 trigger still present before down-path fixture';
  END IF;

  INSERT INTO source.novel (novel_id, title)
  VALUES ('p1_guard_down', 'P1 guard down');

  INSERT INTO source.document (work_id, title)
  VALUES ('p1_guard_down', 'Document A');
  INSERT INTO source.document (work_id, title)
  VALUES ('p1_guard_down', 'Document B');

  SELECT document_id INTO d_a FROM source.document
   WHERE work_id = 'p1_guard_down' AND title = 'Document A';
  SELECT document_id INTO d_b FROM source.document
   WHERE work_id = 'p1_guard_down' AND title = 'Document B';

  INSERT INTO source.source_version
    (novel_id, version_no, content_hash, status, document_id)
  VALUES ('p1_guard_down', 1, 'down-hash-a1', 'active', d_a)
  RETURNING version_id INTO v_a1;

  -- With 019 removed, this historically-invalid row must be accepted.
  INSERT INTO source.source_version
    (novel_id, version_no, content_hash, status, document_id, parent_version_id)
  VALUES ('p1_guard_down', 2, 'down-hash-b1', 'active', d_b, v_a1);

  RAISE NOTICE 'P1_PARENT_GUARD_DOWN_OK';
END;
$$;

ROLLBACK;
