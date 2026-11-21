-- LoreGraph Next - N10 data integrity constraints (C1/A3). Additive.
BEGIN;

-- entity: one entity per (type, case-insensitive name)
CREATE UNIQUE INDEX IF NOT EXISTS entity_type_name_uidx
  ON knowledge.entity(type, lower(canonical_name));

-- assertion: no duplicate accepted propositions with same key fields
CREATE UNIQUE INDEX IF NOT EXISTS assertion_accepted_dedupe_uidx
  ON knowledge.assertion(subject_ref, predicate_id, object_kind, coalesce(object_ref, ''), modality)
  WHERE state = 'accepted';

-- entity alias: one alias maps to one entity
CREATE UNIQUE INDEX IF NOT EXISTS entity_alias_name_uidx
  ON knowledge.entity_alias(lower(alias));

COMMIT;
