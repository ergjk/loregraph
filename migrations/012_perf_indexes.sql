-- LoreGraph Next - N10 performance indexes (E2). Additive.
BEGIN;

-- canonical lookups by target/state (governance joins in wiki/cli)
CREATE INDEX IF NOT EXISTS canonical_target_state_idx
  ON governance.canonical_revision(target_kind, target_id, state);

-- assertion subject lookups (entity/assertion pages)
CREATE INDEX IF NOT EXISTS assertion_subject_state_idx
  ON knowledge.assertion(subject_ref, state);

-- evidence by version/span (traceability queries)
CREATE INDEX IF NOT EXISTS evidence_version_span_idx
  ON evidence.evidence(version_id, span_id);

-- reveal lookups by proposition/order (RKS projection)
CREATE INDEX IF NOT EXISTS reveal_prop_order_idx
  ON narrative.reveal_event(proposition_key, order_index);

COMMIT;
