-- LoreGraph Next — derived minimal domain（N3，供 PG-10 派生原子性验收）
-- 范围：单快照 + 原子发布 + 导出清单（D6/D7 的 DB 级最小验证）。
-- 注意：这不是最终派生视图模型；N4+ 按 DATA_ARCHITECTURE derived 域细化。

BEGIN;

CREATE SCHEMA IF NOT EXISTS derived;

CREATE TABLE IF NOT EXISTS derived.derived_snapshot (
  snapshot_id     uuid PRIMARY KEY,
  authoritative_snapshot_ref text NOT NULL,
  status          text NOT NULL CHECK (status IN ('building','current','stale','failed')),
  created_at      timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS derived.derived_item (
  snapshot_id uuid NOT NULL REFERENCES derived.derived_snapshot(snapshot_id),
  item_id     text NOT NULL,
  view_type   text NOT NULL,
  payload_ref text,
  source_authority_refs text,
  PRIMARY KEY (snapshot_id, item_id)
);

CREATE TABLE IF NOT EXISTS derived.export_manifest (
  snapshot_id uuid PRIMARY KEY REFERENCES derived.derived_snapshot(snapshot_id),
  item_count  int NOT NULL,
  manifest    jsonb NOT NULL,
  created_at  timestamptz NOT NULL DEFAULT now()
);

-- 原子发布：建快照+条目+清单+切换 current+旧 current 标 stale，同一事务
CREATE OR REPLACE FUNCTION derived.lg_publish_snapshot(
  p_snapshot_id uuid, p_auth_ref text, p_items jsonb
) RETURNS boolean LANGUAGE plpgsql AS $$
DECLARE v_count int;
BEGIN
  IF p_items IS NULL OR jsonb_typeof(p_items) <> 'array' OR jsonb_array_length(p_items) = 0 THEN
    RAISE EXCEPTION 'items must be a non-empty array';
  END IF;
  INSERT INTO derived.derived_snapshot(snapshot_id, authoritative_snapshot_ref, status)
  VALUES (p_snapshot_id, p_auth_ref, 'building');
  INSERT INTO derived.derived_item(snapshot_id, item_id, view_type, payload_ref, source_authority_refs)
  SELECT p_snapshot_id, x->>'item_id', x->>'view_type', x->>'payload_ref', x->>'source_authority_refs'
  FROM jsonb_array_elements(p_items) x;
  SELECT count(*) INTO v_count FROM derived.derived_item WHERE snapshot_id=p_snapshot_id;
  INSERT INTO derived.export_manifest(snapshot_id, item_count, manifest)
  VALUES (p_snapshot_id, v_count, jsonb_build_object('snapshot_id', p_snapshot_id, 'item_count', v_count, 'auth_ref', p_auth_ref));
  UPDATE derived.derived_snapshot SET status='stale'
   WHERE status='current' AND snapshot_id <> p_snapshot_id;
  UPDATE derived.derived_snapshot SET status='current' WHERE snapshot_id=p_snapshot_id;
  RETURN true;
END $$;

COMMIT;
