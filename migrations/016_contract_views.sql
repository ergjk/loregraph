-- LoreGraph Next - M4: contract change cursor over ChangeSet + SourceVersion (016).
-- Additive, idempotent; requires 001-015. Local isolated cluster only.
BEGIN;

-- One globally ordered change stream: ChangeSet.seq and SourceVersion.change_seq.
ALTER TABLE source.source_version
  ADD COLUMN IF NOT EXISTS change_seq bigint;

-- Reserve the existing ChangeSet range before allocating version seqs.
UPDATE governance.change_sequence
   SET last_seq = greatest(last_seq,
         coalesce((SELECT max(seq) FROM governance.change_set), 0));

DO $$
DECLARE
  r record;
BEGIN
  FOR r IN SELECT version_id FROM source.source_version
            WHERE change_seq IS NULL ORDER BY created_at, version_id LOOP
    UPDATE source.source_version
       SET change_seq = governance.next_change_seq()
     WHERE version_id = r.version_id;
  END LOOP;
END $$;

ALTER TABLE source.source_version
  ALTER COLUMN change_seq SET NOT NULL;

CREATE UNIQUE INDEX IF NOT EXISTS source_version_change_seq_uq
  ON source.source_version(change_seq);

CREATE OR REPLACE FUNCTION source.assign_change_seq()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF NEW.change_seq IS NULL THEN
    NEW.change_seq := governance.next_change_seq();
  END IF;
  RETURN NEW;
END $$;

DROP TRIGGER IF EXISTS source_version_assign_change_seq ON source.source_version;
CREATE TRIGGER source_version_assign_change_seq BEFORE INSERT ON source.source_version
FOR EACH ROW EXECUTE FUNCTION source.assign_change_seq();

CREATE OR REPLACE VIEW contract.v_changeset AS
SELECT c.contract_id       AS id,
       r.contract_id       AS change_request_id,
       c.seq,
       c.target_kind,
       coalesce(c.before, '{}'::jsonb) AS before,
       c.after,
       c.revision,
       c.status,
       coalesce(c.applied_by, 'system') AS applied_by,
       c.applied_at,
       rb.contract_id      AS rollback_of
  FROM governance.change_set c
  LEFT JOIN governance.change_request r ON r.request_id = c.request_id
  LEFT JOIN governance.change_set rb ON rb.change_id = c.rollback_of;

-- Commit-visible delta reader. Allocation order is commit order because
-- governance.change_sequence is updated under a row lock; consumers must still
-- tolerate replays (the ChangeCursor contract says so).
CREATE OR REPLACE FUNCTION contract.read_changes(
  p_since bigint DEFAULT 0,
  p_limit integer DEFAULT 100
) RETURNS jsonb LANGUAGE sql STABLE AS $$
  WITH rows AS (
    SELECT s.change_seq AS seq,
           'source_version'::text AS kind,
           s.contract_id AS id,
           NULL::integer AS revision
      FROM source.source_version s
     WHERE s.change_seq > greatest(p_since, 0)
    UNION ALL
    SELECT c.seq,
           'changeset'::text,
           c.contract_id,
           c.revision
      FROM governance.change_set c
     WHERE c.seq > greatest(p_since, 0)
  ), page AS (
    SELECT * FROM rows
     ORDER BY seq, kind, id
     LIMIT greatest(1, least(coalesce(p_limit, 100), 1000))
  )
  SELECT jsonb_build_object(
    'cursor', greatest(p_since, 0),
    'changes', coalesce(
      (SELECT jsonb_agg(
                jsonb_build_object('seq', seq, 'kind', kind, 'id', id)
                || CASE WHEN kind = 'changeset'
                        THEN jsonb_build_object('revision', revision)
                        ELSE '{}'::jsonb END
                ORDER BY seq, kind, id)
         FROM page), '[]'::jsonb),
    'next_cursor', coalesce((SELECT max(seq) FROM page), greatest(p_since, 0))
  );
$$;

COMMIT;
