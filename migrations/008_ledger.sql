-- LoreGraph Next - migration ledger (T-093). Additive/idempotent.
BEGIN;
CREATE SCHEMA IF NOT EXISTS admin;
CREATE TABLE IF NOT EXISTS admin.schema_migration (
  version    text PRIMARY KEY,
  filename   text NOT NULL,
  checksum   text NOT NULL,
  applied_at timestamptz NOT NULL DEFAULT now()
);
CREATE OR REPLACE FUNCTION admin.lg_record_migration(p_version text, p_filename text, p_checksum text)
RETURNS boolean LANGUAGE plpgsql AS $$
BEGIN
  INSERT INTO admin.schema_migration(version, filename, checksum)
  VALUES (p_version, p_filename, p_checksum)
  ON CONFLICT (version) DO UPDATE
    SET filename = EXCLUDED.filename, checksum = EXCLUDED.checksum, applied_at = now();
  RETURN true;
END $$;
COMMIT;
