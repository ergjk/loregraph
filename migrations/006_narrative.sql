-- LoreGraph Next - N5 narrative / RKS / incremental projection (PostgreSQL)
-- Reference: NARRATIVE_MODEL.md (three time axes, reveal boundary, RKS rules), DATA_ARCHITECTURE narrative domain.
-- Additive and idempotent. No product data seeded.

BEGIN;

-- Proposition: a reader-facing claim whose knowledge state evolves with position.
CREATE TABLE IF NOT EXISTS narrative.proposition (
  proposition_key text PRIMARY KEY,
  statement       text NOT NULL,
  created_at      timestamptz NOT NULL DEFAULT now()
);

-- Reveal event: when a proposition becomes available/misled at a reading position.
CREATE TABLE IF NOT EXISTS narrative.reveal_event (
  reveal_event_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  proposition_key text NOT NULL REFERENCES narrative.proposition(proposition_key),
  nu_id           uuid REFERENCES narrative.narrative_unit(nu_id),
  order_index     int NOT NULL,
  reveal_kind     text NOT NULL CHECK (reveal_kind IN ('clue','reveal','misdirection')),
  evidence_id     uuid REFERENCES evidence.evidence(evidence_id),
  note            text
);
CREATE INDEX IF NOT EXISTS reveal_event_prop_idx ON narrative.reveal_event(proposition_key, order_index);
CREATE INDEX IF NOT EXISTS reveal_event_order_idx ON narrative.reveal_event(order_index);

-- RKS snapshot: add stale/rule version for incremental re-projection (N5).
ALTER TABLE narrative.rks_snapshot
  ADD COLUMN IF NOT EXISTS is_stale boolean NOT NULL DEFAULT false;
ALTER TABLE narrative.rks_snapshot
  ADD COLUMN IF NOT EXISTS recomputed_at timestamptz NOT NULL DEFAULT now();

-- Project RKS at one reading position (idempotent upsert; recompute overwrites current value).
CREATE OR REPLACE FUNCTION narrative.lg_project_rks(p_version_id uuid, p_order_index int)
RETURNS int LANGUAGE plpgsql AS $$
DECLARE
  v_position uuid;
  v_count int := 0;
  r record;
  v_status text;
  v_believed jsonb;
  v_misled boolean;
BEGIN
  SELECT position_id INTO v_position
    FROM narrative.reading_position
   WHERE version_id = p_version_id AND order_index = p_order_index;
  IF v_position IS NULL THEN
    RAISE EXCEPTION 'reading position not found (version=%, order=%)', p_version_id, p_order_index;
  END IF;

  FOR r IN
    SELECT p.proposition_key,
           max(re.order_index) AS last_order,
           bool_or(re.reveal_kind = 'reveal') AS has_reveal,
           bool_or(re.reveal_kind = 'clue') AS has_clue,
           bool_or(re.reveal_kind = 'misdirection') AS has_misdirection,
           (array_agg(re.reveal_kind ORDER BY re.order_index DESC, re.reveal_event_id))[1] AS last_kind
      FROM narrative.proposition p
      JOIN narrative.reveal_event re ON re.proposition_key = p.proposition_key
     WHERE re.order_index <= p_order_index
     GROUP BY p.proposition_key
  LOOP
    IF r.last_kind = 'misdirection' THEN
      v_status := 'MISLED'; v_misled := true; v_believed := jsonb_build_object('value', 'false');
    ELSIF r.has_reveal THEN
      v_status := 'KNOWN_TRUE'; v_misled := false; v_believed := jsonb_build_object('value', 'true');
    ELSIF r.has_clue THEN
      v_status := 'SUSPECTED'; v_misled := false; v_believed := jsonb_build_object('value', 'unknown');
    ELSE
      CONTINUE;
    END IF;
    INSERT INTO narrative.rks_snapshot(position_id, proposition_key, epistemic_status, believed_value,
                                       derived_misled, rule_version, computed_at, is_stale, recomputed_at)
    VALUES (v_position, r.proposition_key, v_status, v_believed, v_misled, 'rks-n5-v1', now(), false, now())
    ON CONFLICT (position_id, proposition_key) DO UPDATE
      SET epistemic_status = EXCLUDED.epistemic_status,
          believed_value   = EXCLUDED.believed_value,
          derived_misled   = EXCLUDED.derived_misled,
          rule_version     = EXCLUDED.rule_version,
          computed_at      = now(),
          is_stale         = false,
          recomputed_at    = now();
    v_count := v_count + 1;
  END LOOP;
  RETURN v_count;
END $$;

-- Incremental: new reveal arrives at p_from_order; invalidate stale snapshots from then on,
-- then caller may re-project. Prior (before p_from_order) must remain untouched.
CREATE OR REPLACE FUNCTION narrative.lg_invalidate_from(p_version_id uuid, p_from_order int)
RETURNS int LANGUAGE plpgsql AS $$
DECLARE v_count int;
BEGIN
  UPDATE narrative.rks_snapshot s
     SET is_stale = true
    FROM narrative.reading_position rp
   WHERE s.position_id = rp.position_id
     AND rp.version_id = p_version_id
     AND rp.order_index >= p_from_order;
  GET DIAGNOSTICS v_count = ROW_COUNT;
  RETURN v_count;
END $$;

COMMIT;
