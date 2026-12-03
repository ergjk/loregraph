-- P1-02: database-level parent/version document consistency (rolled back).
BEGIN;

DO $$
DECLARE
  d_a uuid;
  d_b uuid;
  v_a1 uuid;
  v_a2 uuid;
  v_self uuid := gen_random_uuid();
  caught boolean;
BEGIN
  INSERT INTO source.novel (novel_id, title)
  VALUES ('p1_parent_guard', 'P1 parent guard');

  INSERT INTO source.document (work_id, title)
  VALUES ('p1_parent_guard', 'Document A');
  INSERT INTO source.document (work_id, title)
  VALUES ('p1_parent_guard', 'Document B');

  SELECT document_id INTO d_a FROM source.document
   WHERE work_id = 'p1_parent_guard' AND title = 'Document A';
  SELECT document_id INTO d_b FROM source.document
   WHERE work_id = 'p1_parent_guard' AND title = 'Document B';

  INSERT INTO source.source_version
    (novel_id, version_no, content_hash, status, document_id)
  VALUES ('p1_parent_guard', 1, 'hash-a1', 'active', d_a)
  RETURNING version_id INTO v_a1;

  -- Cross-document parent must be rejected by the database.
  caught := false;
  BEGIN
    INSERT INTO source.source_version
      (novel_id, version_no, content_hash, status, document_id, parent_version_id)
    VALUES ('p1_parent_guard', 1, 'hash-b1', 'active', d_b, v_a1);
    RAISE EXCEPTION 'expected cross-document parent rejection';
  EXCEPTION WHEN check_violation THEN
    caught := true;
  END;
  IF NOT caught THEN
    RAISE EXCEPTION 'cross-document parent was accepted';
  END IF;

  -- Same-document parent must succeed.
  INSERT INTO source.source_version
    (novel_id, version_no, content_hash, status, document_id, parent_version_id)
  VALUES ('p1_parent_guard', 2, 'hash-a2', 'superseded', d_a, v_a1)
  RETURNING version_id INTO v_a2;

  IF NOT EXISTS (
    SELECT 1 FROM source.source_version
     WHERE version_id = v_a2 AND parent_version_id = v_a1
  ) THEN
    RAISE EXCEPTION 'same-document parent was not persisted';
  END IF;

  -- Self-parent must be rejected by the existing check constraint.
  caught := false;
  BEGIN
    INSERT INTO source.source_version
      (version_id, novel_id, version_no, content_hash, status, document_id, parent_version_id)
    VALUES (v_self, 'p1_parent_guard', 3, 'hash-self', 'superseded', d_a, v_self);
    RAISE EXCEPTION 'expected self-parent rejection';
  EXCEPTION WHEN check_violation THEN
    caught := true;
  END;
  IF NOT caught THEN
    RAISE EXCEPTION 'self-parent was accepted';
  END IF;

  -- Missing parent must be rejected.
  caught := false;
  BEGIN
    INSERT INTO source.source_version
      (novel_id, version_no, content_hash, status, document_id, parent_version_id)
    VALUES ('p1_parent_guard', 4, 'hash-missing', 'superseded', d_a, gen_random_uuid());
    RAISE EXCEPTION 'expected missing-parent rejection';
  EXCEPTION WHEN foreign_key_violation THEN
    caught := true;
  END;
  IF NOT caught THEN
    RAISE EXCEPTION 'missing parent was accepted';
  END IF;

  RAISE NOTICE 'P1_PARENT_GUARD_OK';
END;
$$;

ROLLBACK;
