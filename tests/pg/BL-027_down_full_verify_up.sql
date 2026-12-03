-- Verify the 013-018 rollback can be followed by a clean 013-019 reapply.
DO $$
BEGIN
  IF to_regclass('source.document') IS NULL THEN
    RAISE EXCEPTION 'source.document missing after reapply';
  END IF;
  IF to_regclass('source.chapter_version') IS NULL THEN
    RAISE EXCEPTION 'source.chapter_version missing after reapply';
  END IF;
  IF to_regclass('source.version_alignment') IS NULL THEN
    RAISE EXCEPTION 'source.version_alignment missing after reapply';
  END IF;
  IF to_regclass('governance.change_request') IS NULL THEN
    RAISE EXCEPTION 'governance.change_request missing after reapply';
  END IF;
  IF to_regclass('governance.change_set') IS NULL THEN
    RAISE EXCEPTION 'governance.change_set missing after reapply';
  END IF;
  IF to_regclass('contract.v_alignment') IS NULL THEN
    RAISE EXCEPTION 'contract view missing after reapply';
  END IF;
  IF NOT EXISTS (
    SELECT 1 FROM information_schema.columns
     WHERE table_schema = 'source' AND table_name = 'source_version'
       AND column_name = 'document_id') THEN
    RAISE EXCEPTION 'source_version.document_id missing after reapply';
  END IF;
  IF NOT EXISTS (
    SELECT 1 FROM information_schema.columns
     WHERE table_schema = 'evidence' AND table_name = 'evidence'
       AND column_name = 'quote') THEN
    RAISE EXCEPTION 'evidence.quote missing after reapply';
  END IF;
  IF EXISTS (
    SELECT 1 FROM pg_constraint
     WHERE conrelid = 'source.source_version'::regclass
       AND contype = 'u'
       AND pg_get_constraintdef(oid) = 'UNIQUE (content_hash)') THEN
    RAISE EXCEPTION 'legacy UNIQUE(content_hash) unexpectedly survived reapply';
  END IF;
  IF to_regclass('source.source_version_document_hash_idx') IS NULL THEN
    RAISE EXCEPTION 'non-unique (document_id, content_hash) index missing after reapply';
  END IF;
  IF NOT EXISTS (SELECT 1 FROM admin.schema_migration WHERE version = '019') THEN
    RAISE EXCEPTION '019 ledger row missing after reapply';
  END IF;
END $$;

SELECT 'UP_VERIFY_OK' AS result;
