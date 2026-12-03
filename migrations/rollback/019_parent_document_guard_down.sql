-- Down migration for 019_parent_document_guard.sql (isolated/local use only).
-- Removes only the 019 parent-document guard. It does NOT revert 013–018
-- data-model changes and must not be used as a general schema rollback.
BEGIN;

DROP TRIGGER IF EXISTS source_version_parent_same_document
  ON source.source_version;

DROP FUNCTION IF EXISTS source.ensure_parent_same_document();

COMMIT;
