-- Verify the 013-018 destructive down script left the pre-013 schema intact.
DO $$
BEGIN
  IF to_regclass('source.document') IS NOT NULL THEN
    RAISE EXCEPTION 'source.document still exists';
  END IF;
  IF to_regclass('source.chapter_version') IS NOT NULL THEN
    RAISE EXCEPTION 'source.chapter_version still exists';
  END IF;
  IF to_regclass('source.version_alignment') IS NOT NULL THEN
    RAISE EXCEPTION 'source.version_alignment still exists';
  END IF;
  IF to_regclass('governance.change_request') IS NOT NULL THEN
    RAISE EXCEPTION 'governance.change_request still exists';
  END IF;
  IF to_regclass('governance.change_set') IS NOT NULL THEN
    RAISE EXCEPTION 'governance.change_set still exists';
  END IF;
  IF to_regclass('governance.change_sequence') IS NOT NULL THEN
    RAISE EXCEPTION 'governance.change_sequence still exists';
  END IF;
  IF to_regclass('knowledge.interpretation') IS NOT NULL THEN
    RAISE EXCEPTION 'knowledge.interpretation still exists';
  END IF;
  IF to_regclass('contract.v_alignment') IS NOT NULL THEN
    RAISE EXCEPTION 'contract views still exist';
  END IF;
  IF to_regprocedure('governance.next_change_seq()') IS NOT NULL THEN
    RAISE EXCEPTION 'governance.next_change_seq() still exists';
  END IF;
  IF to_regprocedure('governance.assign_change_seq()') IS NOT NULL THEN
    RAISE EXCEPTION 'governance.assign_change_seq() still exists';
  END IF;
  IF to_regprocedure('source.ensure_parent_same_document()') IS NOT NULL THEN
    RAISE EXCEPTION 'source.ensure_parent_same_document() still exists';
  END IF;
  IF to_regprocedure('evidence.validate_quote()') IS NOT NULL THEN
    RAISE EXCEPTION 'evidence.validate_quote() still exists';
  END IF;

  IF EXISTS (
    SELECT 1 FROM information_schema.columns
     WHERE table_schema = 'source' AND table_name = 'source_version'
       AND column_name IN ('document_id','parent_version_id','contract_id',
                           'raw_ref','normalization_version','change_reason',
                           'created_by','char_count','content','content_policy',
                           'change_seq')) THEN
    RAISE EXCEPTION 'source_version contract columns still exist';
  END IF;
  IF EXISTS (
    SELECT 1 FROM information_schema.columns
     WHERE table_schema = 'source' AND table_name = 'novel'
       AND column_name = 'contract_id') THEN
    RAISE EXCEPTION 'source.novel.contract_id still exists';
  END IF;
  IF EXISTS (
    SELECT 1 FROM information_schema.columns
     WHERE table_schema = 'evidence' AND table_name = 'evidence'
       AND column_name IN ('contract_id','quote','validation_status','validated_at')) THEN
    RAISE EXCEPTION 'evidence contract columns still exist';
  END IF;
  IF EXISTS (
    SELECT 1 FROM information_schema.columns
     WHERE table_schema = 'runtime' AND table_name = 'processing_run'
       AND column_name IN ('contract_id','version_id','model','prompt_hash',
                           'schema_version','params','token_usage','failures','finished_at')) THEN
    RAISE EXCEPTION 'runtime.processing_run contract columns still exist';
  END IF;

  IF NOT EXISTS (
    SELECT 1 FROM pg_constraint
     WHERE conrelid = 'source.source_version'::regclass
       AND contype = 'u'
       AND pg_get_constraintdef(oid) = 'UNIQUE (content_hash)') THEN
    RAISE EXCEPTION 'legacy UNIQUE(content_hash) was not restored';
  END IF;
END $$;

SELECT 'DOWN_VERIFY_OK' AS result;
