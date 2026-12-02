-- LoreGraph Next - M6: extraction-run versioning (018).
-- Additive, idempotent; requires 001-017. Local isolated cluster only.
BEGIN;

ALTER TABLE runtime.processing_run
  ADD COLUMN IF NOT EXISTS contract_id text,
  ADD COLUMN IF NOT EXISTS version_id uuid REFERENCES source.source_version(version_id),
  ADD COLUMN IF NOT EXISTS model text,
  ADD COLUMN IF NOT EXISTS prompt_hash text,
  ADD COLUMN IF NOT EXISTS schema_version text,
  ADD COLUMN IF NOT EXISTS params jsonb NOT NULL DEFAULT '{}'::jsonb,
  ADD COLUMN IF NOT EXISTS token_usage jsonb NOT NULL DEFAULT '{}'::jsonb,
  ADD COLUMN IF NOT EXISTS failures jsonb NOT NULL DEFAULT '[]'::jsonb,
  ADD COLUMN IF NOT EXISTS finished_at timestamptz;

UPDATE runtime.processing_run
   SET contract_id = contract.make_id('run', run_id::text)
 WHERE contract_id IS NULL;

ALTER TABLE runtime.processing_run
  ALTER COLUMN contract_id SET NOT NULL;

CREATE UNIQUE INDEX IF NOT EXISTS processing_run_contract_id_uq
  ON runtime.processing_run(contract_id);
CREATE INDEX IF NOT EXISTS processing_run_version_idx
  ON runtime.processing_run(version_id, status);

DROP TRIGGER IF EXISTS processing_run_set_contract_id ON runtime.processing_run;
CREATE TRIGGER processing_run_set_contract_id BEFORE INSERT ON runtime.processing_run
FOR EACH ROW EXECUTE FUNCTION contract.set_contract_id('run', 'run_id');

CREATE OR REPLACE FUNCTION runtime.mark_run_finished()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF NEW.status IN ('DONE','FAILED','CANCELLED') AND NEW.finished_at IS NULL THEN
    NEW.finished_at := now();
  END IF;
  RETURN NEW;
END $$;

DROP TRIGGER IF EXISTS processing_run_mark_finished ON runtime.processing_run;
CREATE TRIGGER processing_run_mark_finished BEFORE INSERT OR UPDATE OF status
ON runtime.processing_run
FOR EACH ROW EXECUTE FUNCTION runtime.mark_run_finished();

CREATE OR REPLACE VIEW contract.v_extraction_run AS
SELECT r.contract_id       AS id,
       v.contract_id       AS version_id,
       r.model,
       r.prompt_hash,
       r.schema_version,
       r.params,
       r.token_usage,
       CASE r.status
         WHEN 'DONE' THEN 'done'
         WHEN 'FAILED' THEN 'failed'
         WHEN 'BLOCKED' THEN 'blocked'
         ELSE 'running'
       END                  AS status,
       r.failures,
       r.created_at         AS started_at,
       r.finished_at
  FROM runtime.processing_run r
  JOIN source.source_version v ON v.version_id = r.version_id
 WHERE r.version_id IS NOT NULL;

COMMIT;
