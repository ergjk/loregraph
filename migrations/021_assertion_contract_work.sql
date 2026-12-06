-- 021_assertion_contract_work.sql
-- Bind knowledge.assertion to the frozen contract and to its Work.
-- Additive, idempotent, isolated-DB scope. Existing rows without a single
-- evidence-derived Work keep work_id NULL and are not exported.

BEGIN;

ALTER TABLE knowledge.assertion
  ADD COLUMN IF NOT EXISTS contract_id text,
  ADD COLUMN IF NOT EXISTS work_id text;

DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM pg_constraint
    WHERE conname = 'assertion_work_id_fkey'
      AND conrelid = 'knowledge.assertion'::regclass
  ) THEN
    ALTER TABLE knowledge.assertion
      ADD CONSTRAINT assertion_work_id_fkey
      FOREIGN KEY (work_id) REFERENCES source.novel(contract_id);
  END IF;
END $$;

UPDATE knowledge.assertion
   SET contract_id = contract.make_id('asr', assertion_id::text)
 WHERE contract_id IS NULL;

WITH w AS (
  SELECT l.assertion_id,
         count(DISTINCT n.contract_id) AS n,
         min(n.contract_id) AS work_id
    FROM knowledge.evidence_assertion_link l
    JOIN evidence.evidence e ON e.evidence_id = l.evidence_id
    JOIN source.span s ON s.span_id = e.span_id
    JOIN source.source_version v ON v.version_id = s.version_id
    JOIN source.document d ON d.document_id = v.document_id
    JOIN source.novel n ON n.novel_id = d.work_id
   WHERE n.contract_id IS NOT NULL
   GROUP BY l.assertion_id
)
UPDATE knowledge.assertion a
   SET work_id = w.work_id
  FROM w
 WHERE w.assertion_id = a.assertion_id
   AND w.n = 1
   AND a.work_id IS NULL;

CREATE UNIQUE INDEX IF NOT EXISTS assertion_contract_id_uq
  ON knowledge.assertion (contract_id);
CREATE INDEX IF NOT EXISTS assertion_work_id_idx
  ON knowledge.assertion (work_id);

DROP TRIGGER IF EXISTS assertion_set_contract_id ON knowledge.assertion;
CREATE TRIGGER assertion_set_contract_id
  BEFORE INSERT ON knowledge.assertion
  FOR EACH ROW EXECUTE FUNCTION contract.set_contract_id('asr', 'assertion_id');

COMMIT;
