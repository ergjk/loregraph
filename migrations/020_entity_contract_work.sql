-- LoreGraph Next - 020: entity contract id and work binding (M2 follow-up).
-- Additive, idempotent; requires 001-019. Local isolated cluster only.
-- Source: docs/plans/ASSERTION_ENTITY_BINDING_PLAN.md (minimal Entity slice).
-- Authorization: user m03151 "需要授权的，你研究后可以直接执行"; no production/staging.
BEGIN;

ALTER TABLE knowledge.entity
  ADD COLUMN IF NOT EXISTS contract_id text,
  ADD COLUMN IF NOT EXISTS work_id text;

-- Stable contract ids for rows that predate this migration. A conflict is
-- impossible for the deterministic seed, but the unique index is the guard.
UPDATE knowledge.entity
   SET contract_id = contract.make_id('ent', entity_id::text)
 WHERE contract_id IS NULL;

ALTER TABLE knowledge.entity
  ALTER COLUMN contract_id SET NOT NULL;

CREATE UNIQUE INDEX IF NOT EXISTS entity_contract_id_uq
  ON knowledge.entity(contract_id);
CREATE INDEX IF NOT EXISTS entity_work_idx
  ON knowledge.entity(work_id);

ALTER TABLE knowledge.entity
  DROP CONSTRAINT IF EXISTS entity_work_fk;
ALTER TABLE knowledge.entity
  ADD CONSTRAINT entity_work_fk
  FOREIGN KEY (work_id) REFERENCES source.novel(contract_id);

DROP TRIGGER IF EXISTS entity_set_contract_id ON knowledge.entity;
CREATE TRIGGER entity_set_contract_id BEFORE INSERT ON knowledge.entity
FOR EACH ROW EXECUTE FUNCTION contract.set_contract_id('ent', 'entity_id');

COMMIT;
