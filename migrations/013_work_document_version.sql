-- LoreGraph Next - M1: Work/Document/Version + contract IDs (013).
-- Additive, idempotent; requires migrations 001-012. Does not delete product data.
-- AP-07-M1: local isolated cluster only (D:\loregraph-pg-acceptance).
BEGIN;

CREATE SCHEMA IF NOT EXISTS contract;

-- Stable, filesystem-safe contract IDs. A short hash suffix avoids collisions
-- between raw keys that normalize to the same ASCII slug.
CREATE OR REPLACE FUNCTION contract.make_id(p_prefix text, p_raw text)
RETURNS text LANGUAGE sql IMMUTABLE AS $$
  SELECT p_prefix || '_' ||
         COALESCE(NULLIF(left(regexp_replace(p_raw, '[^A-Za-z0-9_-]', '', 'g'), 24), ''), 'x') ||
         '_' || left(md5(p_raw), 8)
$$;

-- ---------------------------------------------------------------- Work
ALTER TABLE source.novel ADD COLUMN IF NOT EXISTS contract_id text;
UPDATE source.novel
   SET contract_id = contract.make_id('wrk', novel_id)
 WHERE contract_id IS NULL;
ALTER TABLE source.novel ALTER COLUMN contract_id SET NOT NULL;
CREATE UNIQUE INDEX IF NOT EXISTS novel_contract_id_uq
  ON source.novel(contract_id);

-- ---------------------------------------------------------------- Document
CREATE TABLE IF NOT EXISTS source.document (
  document_id     uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  contract_id     text NOT NULL UNIQUE,
  work_id         text NOT NULL REFERENCES source.novel(novel_id),
  title           text NOT NULL,
  doc_type        text NOT NULL DEFAULT 'book'
                  CHECK (doc_type IN ('book','chapter','letter','note','other')),
  language        text,
  status          text NOT NULL DEFAULT 'active'
                  CHECK (status IN ('active','archived')),
  created_at      timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS document_work_idx
  ON source.document(work_id, status);

-- One default Document per existing Work; legacy rows are books.
INSERT INTO source.document (contract_id, work_id, title, doc_type)
SELECT contract.make_id('doc', n.novel_id), n.novel_id, n.title, 'book'
  FROM source.novel n
 WHERE NOT EXISTS (SELECT 1 FROM source.document d WHERE d.work_id = n.novel_id);

-- ---------------------------------------------------------------- SourceVersion
ALTER TABLE source.source_version
  ADD COLUMN IF NOT EXISTS document_id uuid REFERENCES source.document(document_id),
  ADD COLUMN IF NOT EXISTS parent_version_id uuid REFERENCES source.source_version(version_id),
  ADD COLUMN IF NOT EXISTS contract_id text,
  ADD COLUMN IF NOT EXISTS raw_ref text,
  ADD COLUMN IF NOT EXISTS normalization_version text NOT NULL DEFAULT 'N-1',
  ADD COLUMN IF NOT EXISTS change_reason text,
  ADD COLUMN IF NOT EXISTS created_by text,
  ADD COLUMN IF NOT EXISTS char_count int,
  ADD COLUMN IF NOT EXISTS content text,
  ADD COLUMN IF NOT EXISTS content_policy text NOT NULL DEFAULT 'ref_only';

UPDATE source.source_version v
   SET document_id = d.document_id
  FROM source.document d
 WHERE v.document_id IS NULL AND d.work_id = v.novel_id;

UPDATE source.source_version
   SET contract_id = 'ver_' || replace(version_id::text, '-', '')
 WHERE contract_id IS NULL;

UPDATE source.source_version
   SET char_count = length(content)
 WHERE char_count IS NULL AND content IS NOT NULL;

ALTER TABLE source.source_version
  ALTER COLUMN document_id SET NOT NULL,
  ALTER COLUMN contract_id SET NOT NULL;

ALTER TABLE source.source_version
  DROP CONSTRAINT IF EXISTS source_version_content_policy_chk;
ALTER TABLE source.source_version
  ADD CONSTRAINT source_version_content_policy_chk
  CHECK (content_policy IN ('ref_only','stored_authorized')) NOT VALID;
ALTER TABLE source.source_version
  VALIDATE CONSTRAINT source_version_content_policy_chk;

-- Full text is allowed only when explicitly authorized; ref-only forbids it.
ALTER TABLE source.source_version
  DROP CONSTRAINT IF EXISTS source_version_content_authorized_chk;
ALTER TABLE source.source_version
  ADD CONSTRAINT source_version_content_authorized_chk
  CHECK (content IS NULL OR (content_policy = 'stored_authorized' AND content <> '')) NOT VALID;
ALTER TABLE source.source_version
  VALIDATE CONSTRAINT source_version_content_authorized_chk;

-- Legacy global UNIQUE(content_hash) blocks the same public-domain text in two
-- works. Keep a non-unique lookup index instead; identity is (document, version).
DO $$
DECLARE c record;
BEGIN
  FOR c IN
    SELECT conname
      FROM pg_constraint
     WHERE conrelid = 'source.source_version'::regclass
       AND contype = 'u'
       AND pg_get_constraintdef(oid) = 'UNIQUE (content_hash)'
  LOOP
    EXECUTE format('ALTER TABLE source.source_version DROP CONSTRAINT %I', c.conname);
  END LOOP;
END $$;
CREATE INDEX IF NOT EXISTS source_version_document_hash_idx
  ON source.source_version(document_id, content_hash);
CREATE UNIQUE INDEX IF NOT EXISTS source_version_contract_id_uq
  ON source.source_version(contract_id);

-- A document has at most one active version. Legacy duplicates are superseded
-- deterministically (newest created_at/version_id wins); no row is deleted.
WITH ranked AS (
  SELECT version_id,
         row_number() OVER (
           PARTITION BY document_id
           ORDER BY created_at DESC, version_id DESC
         ) AS rn
    FROM source.source_version
   WHERE status = 'active'
)
UPDATE source.source_version v
   SET status = 'superseded'
  FROM ranked r
 WHERE v.version_id = r.version_id AND r.rn > 1;

CREATE UNIQUE INDEX IF NOT EXISTS source_version_active_uq
  ON source.source_version(document_id) WHERE status = 'active';

ALTER TABLE source.source_version
  DROP CONSTRAINT IF EXISTS source_version_parent_not_self;
ALTER TABLE source.source_version
  ADD CONSTRAINT source_version_parent_not_self
  CHECK (parent_version_id IS NULL OR parent_version_id <> version_id) NOT VALID;

-- ---------------------------------------------------------------- ChapterVersion
CREATE TABLE IF NOT EXISTS source.chapter_version (
  chapter_version_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  contract_id        text NOT NULL UNIQUE,
  version_id         uuid NOT NULL REFERENCES source.source_version(version_id) ON DELETE CASCADE,
  chapter_id         uuid NOT NULL REFERENCES source.chapter(chapter_id),
  order_index        int NOT NULL,
  title              text,
  char_start         int,
  char_end           int,
  content_hash       text,
  status             text NOT NULL DEFAULT 'mapped'
                     CHECK (status IN ('mapped','unmapped','changed')),
  UNIQUE (version_id, chapter_id),
  UNIQUE (version_id, order_index),
  CHECK (char_start IS NULL OR char_end IS NULL OR char_end > char_start)
);
CREATE INDEX IF NOT EXISTS chapter_version_version_idx
  ON source.chapter_version(version_id, order_index);

-- ---------------------------------------------------------------- Span / Evidence
ALTER TABLE source.span ADD COLUMN IF NOT EXISTS contract_id text;
UPDATE source.span
   SET contract_id = 'spn_' || replace(span_id::text, '-', '')
 WHERE contract_id IS NULL;
ALTER TABLE source.span ALTER COLUMN contract_id SET NOT NULL;
CREATE UNIQUE INDEX IF NOT EXISTS span_contract_id_uq
  ON source.span(contract_id);

ALTER TABLE evidence.evidence
  ADD COLUMN IF NOT EXISTS contract_id text,
  ADD COLUMN IF NOT EXISTS quote text,
  ADD COLUMN IF NOT EXISTS validation_status text NOT NULL DEFAULT 'pending',
  ADD COLUMN IF NOT EXISTS validated_at timestamptz;
UPDATE evidence.evidence
   SET contract_id = 'evd_' || replace(evidence_id::text, '-', '')
 WHERE contract_id IS NULL;
ALTER TABLE evidence.evidence ALTER COLUMN contract_id SET NOT NULL;
CREATE UNIQUE INDEX IF NOT EXISTS evidence_contract_id_uq
  ON evidence.evidence(contract_id);

ALTER TABLE evidence.evidence
  DROP CONSTRAINT IF EXISTS evidence_validation_status_chk;
ALTER TABLE evidence.evidence
  ADD CONSTRAINT evidence_validation_status_chk
  CHECK (validation_status IN ('valid','pending','invalid')) NOT VALID;
ALTER TABLE evidence.evidence
  VALIDATE CONSTRAINT evidence_validation_status_chk;
-- Legacy evidence has no verbatim quote: it stays pending, never silently valid.

-- ---------------------------------------------------------------- ChangeRequest / ChangeSet
CREATE TABLE IF NOT EXISTS governance.change_request (
  request_id   uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  contract_id  text NOT NULL UNIQUE,
  target_kind  text NOT NULL CHECK (target_kind IN
               ('entity','assertion','event','interpretation','alignment','document','source_version')),
  target_id    text NOT NULL,
  operation    text NOT NULL CHECK (operation IN ('correct','merge','split','add','remove')),
  proposed     jsonb NOT NULL,
  reason       text NOT NULL,
  status       text NOT NULL DEFAULT 'submitted'
               CHECK (status IN ('draft','submitted','approved','rejected','applied','withdrawn')),
  requested_by text,
  created_at   timestamptz NOT NULL DEFAULT now(),
  updated_at   timestamptz NOT NULL DEFAULT now(),
  revision     int NOT NULL DEFAULT 1 CHECK (revision >= 1)
);
CREATE INDEX IF NOT EXISTS change_request_target_idx
  ON governance.change_request(target_kind, target_id, status);

-- Commit-visible sequence: row lock on a singleton. Allocation order is commit
-- order because the lock is held until transaction end. Never use identity here.
CREATE TABLE IF NOT EXISTS governance.change_sequence (
  singleton boolean PRIMARY KEY DEFAULT true,
  last_seq  bigint NOT NULL DEFAULT 0 CHECK (last_seq >= 0),
  CONSTRAINT change_sequence_singleton CHECK (singleton)
);
INSERT INTO governance.change_sequence (singleton, last_seq)
VALUES (true, 0)
ON CONFLICT (singleton) DO NOTHING;

CREATE OR REPLACE FUNCTION governance.next_change_seq()
RETURNS bigint LANGUAGE plpgsql AS $$
DECLARE v bigint;
BEGIN
  UPDATE governance.change_sequence
     SET last_seq = last_seq + 1
   WHERE singleton
   RETURNING last_seq INTO v;
  IF v IS NULL THEN
    INSERT INTO governance.change_sequence (singleton, last_seq)
    VALUES (true, 1)
    ON CONFLICT (singleton) DO UPDATE
      SET last_seq = governance.change_sequence.last_seq + 1
    RETURNING last_seq INTO v;
  END IF;
  RETURN v;
END $$;

CREATE TABLE IF NOT EXISTS governance.change_set (
  change_id    uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  contract_id  text NOT NULL UNIQUE,
  seq          bigint NOT NULL UNIQUE,
  request_id   uuid REFERENCES governance.change_request(request_id),
  target_kind  text NOT NULL,
  target_id    text NOT NULL,
  before       jsonb,
  after        jsonb NOT NULL,
  status       text NOT NULL DEFAULT 'applied'
               CHECK (status IN ('applied','rolled_back')),
  applied_by   text,
  applied_at   timestamptz NOT NULL DEFAULT now(),
  revision     int NOT NULL DEFAULT 1 CHECK (revision >= 1),
  rollback_of  uuid REFERENCES governance.change_set(change_id)
);
CREATE INDEX IF NOT EXISTS change_set_seq_idx ON governance.change_set(seq);
CREATE INDEX IF NOT EXISTS change_set_target_idx
  ON governance.change_set(target_kind, target_id);

CREATE OR REPLACE FUNCTION governance.assign_change_seq()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  NEW.seq := governance.next_change_seq();
  RETURN NEW;
END $$;
DROP TRIGGER IF EXISTS change_set_assign_seq ON governance.change_set;
CREATE TRIGGER change_set_assign_seq
  BEFORE INSERT ON governance.change_set
  FOR EACH ROW EXECUTE FUNCTION governance.assign_change_seq();

-- ---------------------------------------------------------------- Interpretation
CREATE TABLE IF NOT EXISTS knowledge.interpretation (
  interpretation_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  contract_id       text NOT NULL UNIQUE,
  work_id           text NOT NULL REFERENCES source.novel(novel_id),
  claim             text NOT NULL,
  about_refs        text[] NOT NULL DEFAULT '{}',
  evidence_ids      uuid[] NOT NULL DEFAULT '{}',
  confidence        text NOT NULL CHECK (confidence IN ('low','medium','high')),
  provenance        text NOT NULL CHECK (provenance IN ('human','model','import')),
  status            text NOT NULL DEFAULT 'candidate'
                    CHECK (status IN ('candidate','accepted','rejected','superseded')),
  revision          int NOT NULL DEFAULT 1 CHECK (revision >= 1),
  created_at        timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS interpretation_work_idx
  ON knowledge.interpretation(work_id, status);

-- ---------------------------------------------------------------- Read-only views
CREATE OR REPLACE VIEW contract.v_work AS
SELECT contract_id                         AS id,
       title,
       metadata->>'author'                 AS author,
       metadata->>'language'               AS language,
       metadata->>'work_date'              AS work_date,
       created_at                          AS recorded_at
  FROM source.novel
 WHERE contract_id IS NOT NULL;

CREATE OR REPLACE VIEW contract.v_document AS
SELECT d.contract_id   AS id,
       n.contract_id   AS work_id,
       d.doc_type      AS source_type,
       d.title         AS edition_label,
       d.language,
       d.status
  FROM source.document d
  JOIN source.novel n ON n.novel_id = d.work_id;

CREATE OR REPLACE VIEW contract.v_source_version AS
SELECT v.contract_id                AS id,
       d.contract_id                AS document_id,
       p.contract_id                AS parent_version_id,
       v.content_hash,
       v.raw_ref,
       v.content,
       v.content_policy,
       v.normalization_version,
       COALESCE(v.char_count, 0)    AS char_count,
       v.status,
       v.change_reason,
       v.created_at,
       v.created_by
  FROM source.source_version v
  JOIN source.document d ON d.document_id = v.document_id
  LEFT JOIN source.source_version p ON p.version_id = v.parent_version_id;

CREATE OR REPLACE VIEW contract.v_chapter_version AS
SELECT cv.contract_id   AS id,
       v.contract_id    AS version_id,
       c.chapter_id::text AS chapter_id,
       cv.order_index   AS ordinal,
       cv.title,
       cv.char_start    AS start,
       cv.char_end      AS "end",
       cv.status
  FROM source.chapter_version cv
  JOIN source.source_version v ON v.version_id = cv.version_id
  JOIN source.chapter c ON c.chapter_id = cv.chapter_id;

CREATE OR REPLACE VIEW contract.v_evidence AS
SELECT e.contract_id    AS id,
       v.contract_id    AS version_id,
       s.contract_id    AS span_id,
       s.start_offset   AS start,
       s.end_offset     AS "end",
       e.quote,
       e.quote_hash,
       e.validation_status,
       e.created_at,
       e.created_by
  FROM evidence.evidence e
  JOIN source.source_version v ON v.version_id = e.version_id
  JOIN source.span s ON s.span_id = e.span_id;

COMMIT;
