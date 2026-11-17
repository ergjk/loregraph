-- LoreGraph Next - N6 wiki/product views (derived, read-only over canonical data)
-- Reference: DATA_ARCHITECTURE derived; NARRATIVE_MODEL spoiler semantics.
-- Additive/idempotent. No product data seeded.

BEGIN;

CREATE SCHEMA IF NOT EXISTS wiki;

-- Current canonical assertions joined with their assertion/entity display info.
CREATE OR REPLACE VIEW wiki.current_assertion AS
SELECT a.assertion_id,
       a.subject_ref,
       a.predicate_id,
       a.object_ref,
       a.modality,
       a.truth_status,
       cr.revision,
       cr.state,
       cr.effective_from
  FROM knowledge.assertion a
  JOIN governance.canonical_revision cr
    ON cr.target_kind = 'assertion' AND cr.target_id = a.assertion_id::text
 WHERE cr.state = 'active';

-- Entity pages: entities that have at least one active canonical assertion (read-only).
CREATE OR REPLACE VIEW wiki.entity_page AS
SELECT e.entity_id, e.canonical_name, e.type,
       count(DISTINCT ca.assertion_id) AS assertion_count
  FROM knowledge.entity e
  LEFT JOIN wiki.current_assertion ca ON ca.subject_ref = 'entity:' || e.entity_id
 GROUP BY e.entity_id, e.canonical_name, e.type;

-- Timeline: events (accepted) ordered by story time, with assertion count.
CREATE OR REPLACE VIEW wiki.timeline AS
SELECT ev.event_id,
       ev.story_time_start,
       ev.story_time_end,
       ev.status,
       count(DISTINCT ca.assertion_id) AS assertion_count
  FROM knowledge.event ev
  LEFT JOIN wiki.current_assertion ca ON ca.object_ref = 'event:' || ev.event_id
 GROUP BY ev.event_id, ev.story_time_start, ev.story_time_end, ev.status
 ORDER BY ev.story_time_start NULLS LAST;

-- Spoiler-aware search: a proposition is searchable at position P only when a
-- clue/reveal event for it exists at order_index <= P (N2-04 reveal boundary).
CREATE OR REPLACE FUNCTION wiki.lg_search(p_query text, p_position int)
RETURNS TABLE(kind text, item_key text, title text, snippet text, visible_from int)
LANGUAGE sql STABLE AS $$
  WITH visible AS (
    SELECT re.proposition_key, min(re.order_index) AS visible_from
      FROM narrative.reveal_event re
     WHERE re.order_index <= p_position
     GROUP BY re.proposition_key
  )
  SELECT 'entity'::text, e.entity_id::text, e.canonical_name, e.type, 0
    FROM knowledge.entity e
   WHERE e.canonical_name ILIKE '%' || p_query || '%'
  UNION ALL
  SELECT 'assertion'::text, a.assertion_id::text,
         a.subject_ref || ' ' || a.predicate_id || ' ' || coalesce(a.object_ref, ''),
         a.modality, v.visible_from
    FROM knowledge.assertion a
    JOIN visible v ON v.proposition_key = a.assertion_id::text
   WHERE (a.subject_ref || ' ' || a.predicate_id || ' ' || coalesce(a.object_ref, '')) ILIKE '%' || p_query || '%'
   ORDER BY 5, 1, 2;
$$;

COMMIT;
