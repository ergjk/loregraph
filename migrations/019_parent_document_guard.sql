-- 019_parent_document_guard.sql
-- BL-027c: enforce parent_version_id and document_id consistency in the database.
-- The CLI already rejects cross-document parents; this closes the direct-SQL gap.
-- Idempotent. Apply after 018.

BEGIN;

CREATE OR REPLACE FUNCTION source.ensure_parent_same_document()
RETURNS trigger
LANGUAGE plpgsql
AS $$
DECLARE
  parent_doc uuid;
BEGIN
  IF NEW.parent_version_id IS NULL THEN
    RETURN NEW;
  END IF;

  IF NEW.parent_version_id = NEW.version_id THEN
    RAISE EXCEPTION 'version % cannot be its own parent', NEW.version_id
      USING ERRCODE = 'check_violation';
  END IF;

  SELECT sv.document_id
    INTO parent_doc
    FROM source.source_version sv
   WHERE sv.version_id = NEW.parent_version_id;

  IF parent_doc IS NULL THEN
    RAISE EXCEPTION 'parent version % does not exist', NEW.parent_version_id
      USING ERRCODE = 'foreign_key_violation';
  END IF;

  IF parent_doc <> NEW.document_id THEN
    RAISE EXCEPTION 'parent version % belongs to document %, not %',
      NEW.parent_version_id, parent_doc, NEW.document_id
      USING ERRCODE = 'check_violation';
  END IF;

  RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS source_version_parent_same_document ON source.source_version;

CREATE TRIGGER source_version_parent_same_document
  BEFORE INSERT OR UPDATE OF parent_version_id, document_id
  ON source.source_version
  FOR EACH ROW
  EXECUTE FUNCTION source.ensure_parent_same_document();

COMMIT;
