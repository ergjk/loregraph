-- LoreGraph Next - N10 audit triggers (C2). Additive.
BEGIN;

CREATE SCHEMA IF NOT EXISTS audit;

CREATE OR REPLACE FUNCTION audit.lg_audit_row()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  INSERT INTO runtime.audit_event(actor, action, target_ref, before_ref, after_ref)
  VALUES (coalesce(current_setting('loregrap.actor', true), 'db-trigger'),
          TG_TABLE_SCHEMA || '.' || TG_TABLE_NAME || '.' || TG_OP,
          coalesce(NEW::text, OLD::text),
          CASE WHEN TG_OP = 'UPDATE' THEN OLD::text ELSE NULL END,
          NEW::text);
  RETURN NEW;
END $$;

DROP TRIGGER IF EXISTS canonical_revision_audit ON governance.canonical_revision;
CREATE TRIGGER canonical_revision_audit
AFTER INSERT OR UPDATE ON governance.canonical_revision
FOR EACH ROW EXECUTE FUNCTION audit.lg_audit_row();

DROP TRIGGER IF EXISTS assertion_state_audit ON knowledge.assertion;
CREATE TRIGGER assertion_state_audit
AFTER UPDATE OF state ON knowledge.assertion
FOR EACH ROW EXECUTE FUNCTION audit.lg_audit_row();

COMMIT;
