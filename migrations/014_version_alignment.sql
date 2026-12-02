-- LoreGraph Next - M2: version alignment + generic contract-id triggers (014).
-- Additive, idempotent; requires 001-013. Local isolated cluster only.
BEGIN;

-- Stable IDs for all contract-bearing rows. Explicit IDs are preserved.
CREATE OR REPLACE FUNCTION contract.set_contract_id()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF NEW.contract_id IS NOT NULL THEN
    RETURN NEW;
  END IF;
  NEW.contract_id := contract.make_id(
    TG_ARGV[0],
    coalesce(to_jsonb(NEW)->>TG_ARGV[1], gen_random_uuid()::text)
  );
  RETURN NEW;
END $$;

-- Existing tables: fill gaps for future inserts without explicit contract_id.
DROP TRIGGER IF EXISTS novel_set_contract_id ON source.novel;
CREATE TRIGGER novel_set_contract_id BEFORE INSERT ON source.novel
FOR EACH ROW EXECUTE FUNCTION contract.set_contract_id('wrk', 'novel_id');

DROP TRIGGER IF EXISTS document_set_contract_id ON source.document;
CREATE TRIGGER document_set_contract_id BEFORE INSERT ON source.document
FOR EACH ROW EXECUTE FUNCTION contract.set_contract_id('doc', 'document_id');

DROP TRIGGER IF EXISTS source_version_set_contract_id ON source.source_version;
CREATE TRIGGER source_version_set_contract_id BEFORE INSERT ON source.source_version
FOR EACH ROW EXECUTE FUNCTION contract.set_contract_id('ver', 'version_id');

DROP TRIGGER IF EXISTS chapter_version_set_contract_id ON source.chapter_version;
CREATE TRIGGER chapter_version_set_contract_id BEFORE INSERT ON source.chapter_version
FOR EACH ROW EXECUTE FUNCTION contract.set_contract_id('chp', 'chapter_version_id');

DROP TRIGGER IF EXISTS span_set_contract_id ON source.span;
CREATE TRIGGER span_set_contract_id BEFORE INSERT ON source.span
FOR EACH ROW EXECUTE FUNCTION contract.set_contract_id('spn', 'span_id');

DROP TRIGGER IF EXISTS evidence_set_contract_id ON evidence.evidence;
CREATE TRIGGER evidence_set_contract_id BEFORE INSERT ON evidence.evidence
FOR EACH ROW EXECUTE FUNCTION contract.set_contract_id('evd', 'evidence_id');

DROP TRIGGER IF EXISTS interpretation_set_contract_id ON knowledge.interpretation;
CREATE TRIGGER interpretation_set_contract_id BEFORE INSERT ON knowledge.interpretation
FOR EACH ROW EXECUTE FUNCTION contract.set_contract_id('int', 'interpretation_id');

-- ---------------------------------------------------------------- Alignment
-- Mapping is a JSONB array because Alignment is one logical object in the
-- contract; each element is {from:{start,end},to:{start,end},status}.
CREATE OR REPLACE FUNCTION contract.alignment_mapping_valid(
  p_kind text, p_mapping jsonb
) RETURNS boolean LANGUAGE plpgsql IMMUTABLE AS $$
DECLARE
  m jsonb;
  side jsonb;
  v_start bigint;
  v_end bigint;
BEGIN
  IF p_kind NOT IN ('chapter','span') THEN
    RETURN false;
  END IF;
  IF p_mapping IS NULL OR jsonb_typeof(p_mapping) <> 'array' THEN
    RETURN false;
  END IF;
  FOR m IN SELECT value FROM jsonb_array_elements(p_mapping) LOOP
    IF jsonb_typeof(m) <> 'object'
       OR NOT (m ? 'from') OR NOT (m ? 'to') OR NOT (m ? 'status') THEN
      RETURN false;
    END IF;
    IF coalesce(m->>'status','') NOT IN ('mapped','unmapped','conflict') THEN
      RETURN false;
    END IF;
    FOR side IN SELECT value FROM jsonb_array_elements(jsonb_build_array(m->'from', m->'to')) LOOP
      IF jsonb_typeof(side) <> 'object'
         OR NOT (side ? 'start') OR NOT (side ? 'end') THEN
        RETURN false;
      END IF;
      IF (side->>'start') !~ '^[0-9]+$' OR (side->>'end') !~ '^[0-9]+$' THEN
        RETURN false;
      END IF;
      v_start := (side->>'start')::bigint;
      v_end := (side->>'end')::bigint;
      IF v_start < 0 OR v_end <= v_start THEN
        RETURN false;
      END IF;
    END LOOP;
  END LOOP;
  RETURN true;
END $$;

CREATE TABLE IF NOT EXISTS source.version_alignment (
  alignment_id      uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  contract_id       text NOT NULL UNIQUE,
  from_version_id   uuid NOT NULL REFERENCES source.source_version(version_id),
  to_version_id     uuid NOT NULL REFERENCES source.source_version(version_id),
  kind              text NOT NULL CHECK (kind IN ('chapter','span')),
  mapping           jsonb NOT NULL,
  algorithm_version text NOT NULL DEFAULT 'manual',
  status            text NOT NULL DEFAULT 'active'
                     CHECK (status IN ('active','superseded','draft')),
  created_at        timestamptz NOT NULL DEFAULT now(),
  created_by        text,
  CHECK (from_version_id <> to_version_id),
  CHECK (contract.alignment_mapping_valid(kind, mapping))
);
CREATE INDEX IF NOT EXISTS version_alignment_from_idx
  ON source.version_alignment(from_version_id, kind, status);
CREATE INDEX IF NOT EXISTS version_alignment_to_idx
  ON source.version_alignment(to_version_id, kind, status);
CREATE UNIQUE INDEX IF NOT EXISTS version_alignment_pair_uq
  ON source.version_alignment(from_version_id, to_version_id, kind)
  WHERE status = 'active';

DROP TRIGGER IF EXISTS alignment_set_contract_id ON source.version_alignment;
CREATE TRIGGER alignment_set_contract_id BEFORE INSERT ON source.version_alignment
FOR EACH ROW EXECUTE FUNCTION contract.set_contract_id('aln', 'alignment_id');

CREATE OR REPLACE VIEW contract.v_alignment AS
SELECT a.contract_id       AS id,
       f.contract_id       AS from_version,
       t.contract_id       AS to_version,
       a.kind,
       a.mapping,
       a.status,
       a.algorithm_version,
       a.created_at
  FROM source.version_alignment a
  JOIN source.source_version f ON f.version_id = a.from_version_id
  JOIN source.source_version t ON t.version_id = a.to_version_id;

COMMIT;
