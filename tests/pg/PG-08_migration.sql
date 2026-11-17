\set ON_ERROR_STOP on
-- PG-08 migration (probe): create a versioned probe table.
CREATE TABLE IF NOT EXISTS runtime.pg08_probe(
  id int PRIMARY KEY,
  note text
);
INSERT INTO runtime.pg08_probe(id, note) VALUES (1, 'migration applied')
ON CONFLICT (id) DO NOTHING;
SELECT 'PG-08_MIGRATION PASS' AS result;
