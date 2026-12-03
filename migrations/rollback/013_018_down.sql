-- LoreGraph Next - destructive rollback of migrations 013-019.
--
-- This is NOT a data-preserving rollback. It removes the DB-first contract
-- layer (Document/SourceVersion extensions, ChangeRequest/ChangeSet,
-- Alignment, evidence quotes, run versioning and the parent-document guard).
-- Rows and columns created by 013-019 are lost. Only use it on an isolated
-- database after a backup, or as part of a documented rebuild.
--
-- Ordering matters: drop downstream objects before the columns/tables they
-- depend on. Re-running this script is safe on an already-rolled-back empty
-- database (all drops use IF EXISTS and the legacy constraint is guarded), but
-- it is not safe to run while application writers are active.
BEGIN;

-- 019: parent/document guard.
DROP TRIGGER IF EXISTS source_version_parent_same_document ON source.source_version;
DROP FUNCTION IF EXISTS source.ensure_parent_same_document();

-- 018: extraction-run versioning.
DROP TRIGGER IF EXISTS processing_run_mark_finished ON runtime.processing_run;
DROP TRIGGER IF EXISTS processing_run_set_contract_id ON runtime.processing_run;
DROP FUNCTION IF EXISTS runtime.mark_run_finished();
DROP VIEW IF EXISTS contract.v_extraction_run;
DROP INDEX IF EXISTS runtime.processing_run_contract_id_uq;
DROP INDEX IF EXISTS runtime.processing_run_version_idx;
ALTER TABLE runtime.processing_run
  DROP COLUMN IF EXISTS finished_at,
  DROP COLUMN IF EXISTS failures,
  DROP COLUMN IF EXISTS token_usage,
  DROP COLUMN IF EXISTS params,
  DROP COLUMN IF EXISTS schema_version,
  DROP COLUMN IF EXISTS prompt_hash,
  DROP COLUMN IF EXISTS model,
  DROP COLUMN IF EXISTS version_id,
  DROP COLUMN IF EXISTS contract_id;

-- 017: evidence quote validation.
DROP TRIGGER IF EXISTS evidence_validate_quote ON evidence.evidence;
DROP FUNCTION IF EXISTS evidence.validate_quote();

-- 016: change cursor / source-version seq.
DROP TRIGGER IF EXISTS source_version_assign_change_seq ON source.source_version;
DROP FUNCTION IF EXISTS source.assign_change_seq();
DROP VIEW IF EXISTS contract.v_changeset;
DROP FUNCTION IF EXISTS contract.read_changes(bigint, integer);
DROP INDEX IF EXISTS source.source_version_change_seq_uq;
ALTER TABLE source.source_version DROP COLUMN IF EXISTS change_seq;

-- 015: correction workflow (functions, review table, added columns).
DO $$
BEGIN
  IF to_regclass('governance.change_request') IS NOT NULL THEN
    EXECUTE 'DROP TRIGGER IF EXISTS change_request_prepare ON governance.change_request';
  END IF;
  IF to_regclass('governance.change_set') IS NOT NULL THEN
    EXECUTE 'DROP TRIGGER IF EXISTS change_set_set_contract_id ON governance.change_set';
  END IF;
  IF to_regclass('governance.change_review') IS NOT NULL THEN
    EXECUTE 'DROP TRIGGER IF EXISTS change_review_set_contract_id ON governance.change_review';
  END IF;
END $$;
DROP FUNCTION IF EXISTS governance.rollback_change_set(uuid, text, text);
DROP FUNCTION IF EXISTS governance.apply_change_request(uuid, jsonb, jsonb, text);
DROP FUNCTION IF EXISTS governance.review_change_request(uuid, text, text, text);
DROP FUNCTION IF EXISTS governance.prepare_change_request();
DROP TABLE IF EXISTS governance.change_review;
ALTER TABLE IF EXISTS governance.change_request
  DROP COLUMN IF EXISTS legacy_status,
  DROP COLUMN IF EXISTS reviewed_at,
  DROP COLUMN IF EXISTS review_note,
  DROP COLUMN IF EXISTS reviewed_by,
  DROP COLUMN IF EXISTS submitted_by,
  DROP COLUMN IF EXISTS evidence_ids,
  DROP COLUMN IF EXISTS target_refs,
  DROP COLUMN IF EXISTS kind;

-- 014: alignment and the generic contract-id trigger/function.
DROP VIEW IF EXISTS contract.v_alignment;
DROP TABLE IF EXISTS source.version_alignment;

-- The contract schema holds the views and ID/validation functions. CASCADE
-- also removes any triggers still referencing contract.set_contract_id().
DROP SCHEMA IF EXISTS contract CASCADE;

-- 013: contract tables, then the added columns on existing tables.
DROP TABLE IF EXISTS knowledge.interpretation;
DROP TABLE IF EXISTS governance.change_set;
DROP TABLE IF EXISTS governance.change_request;
DROP TABLE IF EXISTS governance.change_sequence;

-- 013 helper functions only survive while their table does. Drop them after the
-- tables so a second run leaves no orphan function (strict zero-residue check).
DROP TRIGGER IF EXISTS change_set_assign_seq ON governance.change_set;
DROP FUNCTION IF EXISTS governance.assign_change_seq();
DROP FUNCTION IF EXISTS governance.next_change_seq();

DROP TABLE IF EXISTS source.chapter_version;

ALTER TABLE source.source_version
  DROP COLUMN IF EXISTS document_id,
  DROP COLUMN IF EXISTS parent_version_id,
  DROP COLUMN IF EXISTS contract_id,
  DROP COLUMN IF EXISTS raw_ref,
  DROP COLUMN IF EXISTS normalization_version,
  DROP COLUMN IF EXISTS change_reason,
  DROP COLUMN IF EXISTS created_by,
  DROP COLUMN IF EXISTS char_count,
  DROP COLUMN IF EXISTS content,
  DROP COLUMN IF EXISTS content_policy;

DROP INDEX IF EXISTS source.source_version_active_uq;
DROP INDEX IF EXISTS source.source_version_document_hash_idx;
DROP TABLE IF EXISTS source.document;

ALTER TABLE source.novel DROP COLUMN IF EXISTS contract_id;
ALTER TABLE source.span DROP COLUMN IF EXISTS contract_id;
ALTER TABLE evidence.evidence
  DROP COLUMN IF EXISTS validated_at,
  DROP COLUMN IF EXISTS validation_status,
  DROP COLUMN IF EXISTS quote,
  DROP COLUMN IF EXISTS contract_id;

-- Restore the legacy global uniqueness. This can fail if two documents share
-- identical content; that is a real data conflict, not a migration bug. The
-- guard makes a second down run idempotent when the constraint already exists.
DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM pg_constraint
     WHERE conrelid = 'source.source_version'::regclass
       AND conname = 'source_version_content_hash_key'
  ) THEN
    ALTER TABLE source.source_version
      ADD CONSTRAINT source_version_content_hash_key UNIQUE (content_hash);
  END IF;
END $$;

COMMIT;
