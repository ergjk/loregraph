-- LoreGraph Next - N4 core data domain migrations (PostgreSQL)
-- Scope: source / evidence / knowledge / narrative / blueprint / governance / audit
-- Reference: docs/architecture/DATA_ARCHITECTURE.md (logical model) + DOMAIN_MODEL v1.2
-- Constraints: additive, idempotent, no destructive statements; no product data seeded.
BEGIN;

-- ============================ source ============================
CREATE SCHEMA IF NOT EXISTS source;

CREATE TABLE IF NOT EXISTS source.novel (
  novel_id   text PRIMARY KEY,
  title      text NOT NULL,
  metadata   jsonb NOT NULL DEFAULT '{}'::jsonb,
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS source.chapter (
  chapter_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  novel_id   text NOT NULL REFERENCES source.novel(novel_id),
  chapter_no int NOT NULL,
  title      text,
  order_index int NOT NULL,
  UNIQUE (novel_id, chapter_no)
);

CREATE TABLE IF NOT EXISTS source.source_version (
  version_id     uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  novel_id       text NOT NULL REFERENCES source.novel(novel_id),
  version_no     int NOT NULL,
  content_hash   text NOT NULL UNIQUE,
  status         text NOT NULL DEFAULT 'active',
  imported_by    text,
  imported_run_id uuid,
  created_at     timestamptz NOT NULL DEFAULT now(),
  UNIQUE (novel_id, version_no)
);

CREATE TABLE IF NOT EXISTS source.span (
  span_id       uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  version_id    uuid NOT NULL REFERENCES source.source_version(version_id),
  start_offset  int NOT NULL,
  end_offset    int NOT NULL,
  normalize_version text NOT NULL DEFAULT 'N-1',
  fingerprint   text NOT NULL,
  CHECK (end_offset > start_offset)
);
CREATE INDEX IF NOT EXISTS span_version_idx ON source.span(version_id, start_offset);
CREATE INDEX IF NOT EXISTS span_fp_idx ON source.span(fingerprint);

-- ============================ evidence ============================
CREATE SCHEMA IF NOT EXISTS evidence;

CREATE TABLE IF NOT EXISTS evidence.evidence (
  evidence_id  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  version_id   uuid NOT NULL REFERENCES source.source_version(version_id),
  span_id      uuid NOT NULL REFERENCES source.span(span_id),
  fingerprint  text NOT NULL,
  quote_hash   text NOT NULL,
  created_by   text,
  created_at   timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS evidence_span_idx ON evidence.evidence(span_id);
CREATE INDEX IF NOT EXISTS evidence_fp_idx ON evidence.evidence(fingerprint);

CREATE TABLE IF NOT EXISTS evidence.version_span_map (
  from_version uuid NOT NULL REFERENCES source.source_version(version_id),
  to_version   uuid NOT NULL REFERENCES source.source_version(version_id),
  from_span    uuid NOT NULL REFERENCES source.span(span_id),
  to_span      uuid REFERENCES source.span(span_id),
  quality      text NOT NULL CHECK (quality IN ('exact','approx','unmapped','unknown')),
  algorithm_version text NOT NULL,
  PRIMARY KEY (from_version, to_version, from_span)
);

CREATE TABLE IF NOT EXISTS evidence.invalidation_record (
  invalidation_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  evidence_id     uuid REFERENCES evidence.evidence(evidence_id),
  version_id      uuid REFERENCES source.source_version(version_id),
  kind            text NOT NULL CHECK (kind IN ('UNCHANGED','MOVED','CHANGED','MISSING','UNKNOWN')),
  target_kind     text,
  target_id       text,
  status          text NOT NULL DEFAULT 'open' CHECK (status IN ('open','resolved','accepted')),
  detected_at     timestamptz NOT NULL DEFAULT now(),
  resolved_at     timestamptz
);
CREATE INDEX IF NOT EXISTS invalidation_status_idx ON evidence.invalidation_record(status, kind);

-- ============================ knowledge ============================
CREATE SCHEMA IF NOT EXISTS knowledge;

CREATE TABLE IF NOT EXISTS knowledge.entity (
  entity_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  type      text NOT NULL,
  canonical_name text NOT NULL,
  status    text NOT NULL DEFAULT 'candidate' CHECK (status IN ('candidate','accepted','rejected','superseded')),
  created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS entity_type_idx ON knowledge.entity(type);
CREATE INDEX IF NOT EXISTS entity_name_idx ON knowledge.entity(canonical_name);

CREATE TABLE IF NOT EXISTS knowledge.entity_alias (
  entity_id uuid NOT NULL REFERENCES knowledge.entity(entity_id),
  alias     text NOT NULL,
  alias_type text,
  confidence numeric,
  evidence_id uuid REFERENCES evidence.evidence(evidence_id),
  PRIMARY KEY (entity_id, alias)
);

CREATE TABLE IF NOT EXISTS knowledge.event (
  event_id   uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  story_time_start numeric,
  story_time_end   numeric,
  time_precision   text,
  calendar         text,
  status           text NOT NULL DEFAULT 'candidate' CHECK (status IN ('candidate','accepted','rejected','superseded')),
  created_at       timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS event_time_idx ON knowledge.event(story_time_start, story_time_end);

CREATE TABLE IF NOT EXISTS knowledge.assertion (
  assertion_id    uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  subject_ref     text NOT NULL,
  predicate_id    text NOT NULL,
  object_kind     text NOT NULL CHECK (object_kind IN ('entity','event','literal')),
  object_ref      text,
  modality        text NOT NULL,
  truth_status    text NOT NULL DEFAULT 'UNDECIDED' CHECK (truth_status IN ('TRUE','FALSE','UNDECIDED')),
  valid_time      jsonb,
  blueprint_version text,
  revision        int NOT NULL DEFAULT 1,
  state           text NOT NULL DEFAULT 'candidate' CHECK (state IN ('candidate','accepted','rejected','superseded','invalidated')),
  created_at      timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS assertion_subject_pred_idx ON knowledge.assertion(subject_ref, predicate_id);
CREATE INDEX IF NOT EXISTS assertion_state_idx ON knowledge.assertion(state);

CREATE TABLE IF NOT EXISTS knowledge.assertion_revision (
  assertion_id uuid NOT NULL REFERENCES knowledge.assertion(assertion_id),
  revision     int NOT NULL,
  change_snapshot jsonb NOT NULL,
  decision_id  uuid,
  superseded_by int,
  created_at   timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (assertion_id, revision)
);

CREATE TABLE IF NOT EXISTS knowledge.evidence_assertion_link (
  evidence_id  uuid NOT NULL REFERENCES evidence.evidence(evidence_id),
  assertion_id uuid NOT NULL REFERENCES knowledge.assertion(assertion_id),
  support_scope text,
  is_primary   boolean NOT NULL DEFAULT false,
  PRIMARY KEY (evidence_id, assertion_id)
);
CREATE INDEX IF NOT EXISTS eal_assertion_idx ON knowledge.evidence_assertion_link(assertion_id);

-- ============================ narrative ============================
CREATE SCHEMA IF NOT EXISTS narrative;

CREATE TABLE IF NOT EXISTS narrative.narrative_unit (
  nu_id      uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  nu_type    text,
  order_start int,
  order_end   int,
  viewpoint_entity_id uuid REFERENCES knowledge.entity(entity_id),
  reliability text,
  temporal_relation text,
  status     text NOT NULL DEFAULT 'candidate' CHECK (status IN ('candidate','accepted','rejected','superseded')),
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS narrative.nu_event (
  nu_id    uuid NOT NULL REFERENCES narrative.narrative_unit(nu_id),
  event_id uuid NOT NULL REFERENCES knowledge.event(event_id),
  role     text,
  PRIMARY KEY (nu_id, event_id)
);

CREATE TABLE IF NOT EXISTS narrative.narrative_reveal (
  reveal_id      uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  nu_id          uuid NOT NULL REFERENCES narrative.narrative_unit(nu_id),
  proposition_ref text NOT NULL,
  reveal_kind    text NOT NULL CHECK (reveal_kind IN ('clue','reveal','misdirection')),
  evidence_id    uuid REFERENCES evidence.evidence(evidence_id),
  position_hint  text
);

CREATE TABLE IF NOT EXISTS narrative.reading_position (
  position_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  version_id  uuid NOT NULL REFERENCES source.source_version(version_id),
  order_index int NOT NULL,
  span_id     uuid REFERENCES source.span(span_id),
  UNIQUE (version_id, order_index)
);

CREATE TABLE IF NOT EXISTS narrative.rks_snapshot (
  position_id      uuid NOT NULL REFERENCES narrative.reading_position(position_id),
  proposition_key  text NOT NULL,
  epistemic_status text NOT NULL,
  believed_value   jsonb,
  derived_misled   boolean NOT NULL DEFAULT false,
  rule_version     text NOT NULL,
  computed_at      timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (position_id, proposition_key)
);

-- ============================ blueprint ============================
CREATE SCHEMA IF NOT EXISTS blueprint;

CREATE TABLE IF NOT EXISTS blueprint.blueprint_version (
  blueprint_id text NOT NULL,
  version_no   int NOT NULL,
  status       text NOT NULL DEFAULT 'draft' CHECK (status IN ('draft','approved','retired')),
  parent_version int,
  approved_by  text,
  approved_at  timestamptz,
  PRIMARY KEY (blueprint_id, version_no)
);

CREATE TABLE IF NOT EXISTS blueprint.predicate (
  blueprint_id text NOT NULL,
  version_no   int NOT NULL,
  predicate_id text NOT NULL,
  name         text NOT NULL,
  allowed_subject_types jsonb,
  allowed_object_types  jsonb,
  arity        int,
  reversible   boolean NOT NULL DEFAULT false,
  semantics_version text,
  PRIMARY KEY (blueprint_id, version_no, predicate_id),
  FOREIGN KEY (blueprint_id, version_no) REFERENCES blueprint.blueprint_version(blueprint_id, version_no)
);

-- ============================ governance ============================
CREATE SCHEMA IF NOT EXISTS governance;

CREATE TABLE IF NOT EXISTS governance.candidate (
  candidate_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  kind         text NOT NULL,
  payload_ref  jsonb NOT NULL,
  evidence_refs jsonb,
  run_id       uuid,
  blueprint_version text,
  state        text NOT NULL DEFAULT 'candidate' CHECK (state IN ('candidate','validated','reviewing','accepted','rejected','superseded')),
  created_at   timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS candidate_state_idx ON governance.candidate(state);

CREATE TABLE IF NOT EXISTS governance.review_decision (
  decision_id  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  candidate_id uuid NOT NULL REFERENCES governance.candidate(candidate_id),
  action       text NOT NULL CHECK (action IN ('accept','reject','merge','split','rollback')),
  actor        text NOT NULL,
  reason       text,
  evidence_snapshot jsonb,
  decided_at   timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS governance.canonical_revision (
  target_kind  text NOT NULL,
  target_id    text NOT NULL,
  revision     int NOT NULL,
  decision_id  uuid NOT NULL REFERENCES governance.review_decision(decision_id),
  supersedes   int,
  state        text NOT NULL DEFAULT 'active' CHECK (state IN ('active','superseded','invalidated')),
  effective_from timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (target_kind, target_id, revision)
);
CREATE INDEX IF NOT EXISTS canonical_state_idx ON governance.canonical_revision(target_kind, state);

CREATE TABLE IF NOT EXISTS governance.rollback_record (
  rollback_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  decision_id uuid NOT NULL REFERENCES governance.review_decision(decision_id),
  target_kind text NOT NULL,
  target_id   text NOT NULL,
  target_revision int NOT NULL,
  restored_revision int,
  reason      text,
  created_at  timestamptz NOT NULL DEFAULT now()
);

COMMIT;
