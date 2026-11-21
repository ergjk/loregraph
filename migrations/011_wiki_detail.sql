-- LoreGraph Next - N10 wiki detail views (D1/D2). Additive.
BEGIN;

CREATE OR REPLACE FUNCTION wiki.lg_entity_detail(p_entity_id uuid, p_position int)
RETURNS jsonb LANGUAGE sql STABLE AS $$
  SELECT jsonb_build_object(
    'entity', (SELECT jsonb_build_object('id', e.entity_id, 'name', e.canonical_name, 'type', e.type, 'status', e.status)
                 FROM knowledge.entity e WHERE e.entity_id = p_entity_id),
    'aliases', coalesce((SELECT jsonb_agg(a.alias) FROM knowledge.entity_alias a WHERE a.entity_id = p_entity_id), '[]'::jsonb),
    'assertions', coalesce((
      SELECT jsonb_agg(jsonb_build_object(
        'id', a.assertion_id, 'predicate', a.predicate_id, 'object', a.object_ref,
        'modality', a.modality, 'visible_from', v.visible_from))
      FROM knowledge.assertion a
      JOIN governance.canonical_revision cr
        ON cr.target_kind='assertion' AND cr.target_id=a.assertion_id::text AND cr.state='active'
      LEFT JOIN LATERAL (
        SELECT min(re.order_index) AS visible_from
          FROM narrative.reveal_event re
         WHERE re.proposition_key = a.assertion_id::text
      ) v ON true
      WHERE a.subject_ref = 'entity:' || p_entity_id
        AND (v.visible_from IS NULL OR v.visible_from <= p_position)
    ), '[]'::jsonb)
  );
$$;

CREATE OR REPLACE VIEW wiki.assertion_page AS
SELECT a.assertion_id, a.subject_ref, a.predicate_id, a.object_ref, a.modality,
       cr.revision, cr.state,
       (SELECT min(re.order_index) FROM narrative.reveal_event re
         WHERE re.proposition_key = a.assertion_id::text) AS visible_from
  FROM knowledge.assertion a
  JOIN governance.canonical_revision cr
    ON cr.target_kind='assertion' AND cr.target_id=a.assertion_id::text AND cr.state='active';

COMMIT;
