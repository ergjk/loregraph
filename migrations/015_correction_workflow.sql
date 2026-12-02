-- LoreGraph Next - M3: correction workflow (review / apply / rollback) (015).
-- Additive, idempotent; requires 001-014. Local isolated cluster only.
BEGIN;

-- ------------------------------------------------ change_request contract fields
ALTER TABLE governance.change_request
  ADD COLUMN IF NOT EXISTS kind text,
  ADD COLUMN IF NOT EXISTS target_refs text[],
  ADD COLUMN IF NOT EXISTS evidence_ids uuid[] NOT NULL DEFAULT '{}',
  ADD COLUMN IF NOT EXISTS submitted_by text,
  ADD COLUMN IF NOT EXISTS reviewed_by text,
  ADD COLUMN IF NOT EXISTS review_note text,
  ADD COLUMN IF NOT EXISTS reviewed_at timestamptz,
  ADD COLUMN IF NOT EXISTS legacy_status text;

ALTER TABLE governance.change_request
  ADD COLUMN IF NOT EXISTS status_contract text;

-- Preserve the legacy status, then map it to the contract lifecycle.
UPDATE governance.change_request
   SET legacy_status = coalesce(legacy_status, status),
       kind = coalesce(kind, operation),
       target_refs = coalesce(target_refs, ARRAY[target_id]),
       submitted_by = coalesce(submitted_by, requested_by, 'legacy');

UPDATE governance.change_request
   SET status = CASE status
     WHEN 'draft' THEN 'open'
     WHEN 'submitted' THEN 'open'
     WHEN 'approved' THEN 'accepted'
     WHEN 'applied' THEN 'accepted'
     WHEN 'rejected' THEN 'rejected'
     WHEN 'withdrawn' THEN 'rejected'
     ELSE 'open'
   END
 WHERE status NOT IN ('open','accepted','rejected','needs_more');

ALTER TABLE governance.change_request
  DROP CONSTRAINT IF EXISTS change_request_status_check;
ALTER TABLE governance.change_request
  ADD CONSTRAINT change_request_status_check
  CHECK (status IN ('open','accepted','rejected','needs_more'));

ALTER TABLE governance.change_request
  ALTER COLUMN status SET DEFAULT 'open',
  ALTER COLUMN kind SET NOT NULL,
  ALTER COLUMN target_refs SET NOT NULL,
  ALTER COLUMN submitted_by SET NOT NULL,
  DROP COLUMN IF EXISTS status_contract;

ALTER TABLE governance.change_request
  DROP CONSTRAINT IF EXISTS change_request_kind_check;
ALTER TABLE governance.change_request
  ADD CONSTRAINT change_request_kind_check
  CHECK (kind IN ('correct','merge','split','add','remove'));
ALTER TABLE governance.change_request
  DROP CONSTRAINT IF EXISTS change_request_target_refs_check;
ALTER TABLE governance.change_request
  ADD CONSTRAINT change_request_target_refs_check
  CHECK (cardinality(target_refs) > 0);

-- One apply per request; rollback rows carry rollback_of and are excluded.
CREATE UNIQUE INDEX IF NOT EXISTS change_set_one_apply_per_request
  ON governance.change_set(request_id)
  WHERE request_id IS NOT NULL AND rollback_of IS NULL;

CREATE OR REPLACE FUNCTION governance.prepare_change_request()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF NEW.contract_id IS NULL THEN
    NEW.contract_id := contract.make_id('crq', coalesce(NEW.request_id::text, gen_random_uuid()::text));
  END IF;
  IF NEW.kind IS NULL THEN NEW.kind := NEW.operation; END IF;
  IF NEW.operation IS NULL THEN NEW.operation := NEW.kind; END IF;
  IF NEW.target_refs IS NULL OR cardinality(NEW.target_refs) = 0 THEN
    NEW.target_refs := ARRAY[NEW.target_id];
  END IF;
  IF NEW.target_id IS NULL THEN NEW.target_id := NEW.target_refs[1]; END IF;
  IF NEW.submitted_by IS NULL THEN
    NEW.submitted_by := coalesce(NEW.requested_by, 'system');
  END IF;
  IF NEW.status IS NULL THEN NEW.status := 'open'; END IF;
  RETURN NEW;
END $$;

DROP TRIGGER IF EXISTS change_request_prepare ON governance.change_request;
CREATE TRIGGER change_request_prepare BEFORE INSERT ON governance.change_request
FOR EACH ROW EXECUTE FUNCTION governance.prepare_change_request();

DROP TRIGGER IF EXISTS change_set_set_contract_id ON governance.change_set;
CREATE TRIGGER change_set_set_contract_id BEFORE INSERT ON governance.change_set
FOR EACH ROW EXECUTE FUNCTION contract.set_contract_id('chg', 'change_id');

-- ---------------------------------------------------------------- review rows
CREATE TABLE IF NOT EXISTS governance.change_review (
  review_id   uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  contract_id text NOT NULL UNIQUE,
  request_id  uuid NOT NULL REFERENCES governance.change_request(request_id),
  decision    text NOT NULL CHECK (decision IN ('accept','reject','needs_more')),
  actor       text NOT NULL,
  note        text,
  decided_at  timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS change_review_request_idx
  ON governance.change_review(request_id, decided_at);

DROP TRIGGER IF EXISTS change_review_set_contract_id ON governance.change_review;
CREATE TRIGGER change_review_set_contract_id BEFORE INSERT ON governance.change_review
FOR EACH ROW EXECUTE FUNCTION contract.set_contract_id('crv', 'review_id');

CREATE OR REPLACE FUNCTION governance.review_change_request(
  p_request uuid,
  p_decision text,
  p_actor text,
  p_note text DEFAULT NULL
) RETURNS uuid LANGUAGE plpgsql AS $$
DECLARE
  r governance.change_request%ROWTYPE;
  v_review uuid;
  v_status text;
BEGIN
  IF p_decision NOT IN ('accept','reject','needs_more') THEN
    RAISE EXCEPTION 'invalid review decision: %', p_decision;
  END IF;
  IF p_actor IS NULL OR p_actor = '' THEN
    RAISE EXCEPTION 'review actor is required';
  END IF;

  SELECT * INTO r FROM governance.change_request
   WHERE request_id = p_request FOR UPDATE;
  IF NOT FOUND THEN
    RAISE EXCEPTION 'change request % not found', p_request;
  END IF;
  IF r.status <> 'open' THEN
    RAISE EXCEPTION 'change request % is not open (status=%)', p_request, r.status;
  END IF;

  v_status := CASE p_decision
    WHEN 'accept' THEN 'accepted'
    WHEN 'reject' THEN 'rejected'
    ELSE 'needs_more'
  END;

  INSERT INTO governance.change_review(request_id, decision, actor, note)
  VALUES (p_request, p_decision, p_actor, p_note)
  RETURNING review_id INTO v_review;

  UPDATE governance.change_request
     SET status = v_status,
         reviewed_by = p_actor,
         review_note = p_note,
         reviewed_at = now(),
         revision = revision + 1,
         updated_at = now()
   WHERE request_id = p_request;

  RETURN v_review;
END $$;

CREATE OR REPLACE FUNCTION governance.apply_change_request(
  p_request uuid,
  p_before jsonb,
  p_after jsonb,
  p_actor text
) RETURNS uuid LANGUAGE plpgsql AS $$
DECLARE
  r governance.change_request%ROWTYPE;
  v_change uuid;
BEGIN
  IF p_actor IS NULL OR p_actor = '' THEN
    RAISE EXCEPTION 'apply actor is required';
  END IF;
  IF p_after IS NULL THEN
    RAISE EXCEPTION 'change_set.after is required';
  END IF;

  SELECT * INTO r FROM governance.change_request
   WHERE request_id = p_request FOR UPDATE;
  IF NOT FOUND THEN
    RAISE EXCEPTION 'change request % not found', p_request;
  END IF;
  IF r.status <> 'accepted' THEN
    RAISE EXCEPTION 'change request % is not accepted (status=%)', p_request, r.status;
  END IF;

  INSERT INTO governance.change_set(
    request_id, target_kind, target_id, before, after, applied_by)
  VALUES (
    r.request_id, r.target_kind, r.target_refs[1], p_before, p_after, p_actor)
  RETURNING change_id INTO v_change;

  RETURN v_change;
EXCEPTION
  WHEN unique_violation THEN
    RAISE EXCEPTION 'change request % has already been applied', p_request;
END $$;

CREATE OR REPLACE FUNCTION governance.rollback_change_set(
  p_change uuid,
  p_actor text,
  p_reason text DEFAULT NULL
) RETURNS uuid LANGUAGE plpgsql AS $$
DECLARE
  c governance.change_set%ROWTYPE;
  v_new uuid;
BEGIN
  IF p_actor IS NULL OR p_actor = '' THEN
    RAISE EXCEPTION 'rollback actor is required';
  END IF;

  SELECT * INTO c FROM governance.change_set
   WHERE change_id = p_change FOR UPDATE;
  IF NOT FOUND THEN
    RAISE EXCEPTION 'change set % not found', p_change;
  END IF;
  IF c.status <> 'applied' THEN
    RAISE EXCEPTION 'change set % is not applied (status=%)', p_change, c.status;
  END IF;

  INSERT INTO governance.change_set(
    request_id, target_kind, target_id, before, after, applied_by, rollback_of)
  VALUES (
    c.request_id, c.target_kind, c.target_id,
    c.after, coalesce(c.before, '{}'::jsonb), p_actor, c.change_id)
  RETURNING change_id INTO v_new;

  UPDATE governance.change_set
     SET status = 'rolled_back', revision = revision + 1
   WHERE change_id = c.change_id;

  RETURN v_new;
END $$;

COMMIT;
