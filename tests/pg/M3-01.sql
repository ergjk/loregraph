-- M3-01: correction workflow acceptance (isolated PG, rolled back).
BEGIN;

DO $$
DECLARE
  req uuid;
  cr text;
  rev uuid;
  chg uuid;
  rb uuid;
  n int;
  seq1 bigint;
  seq2 bigint;
  c governance.change_set%ROWTYPE;
BEGIN
  INSERT INTO governance.change_request(
    target_kind, target_refs, kind, proposed, reason, submitted_by)
  VALUES (
    'assertion', ARRAY['asr_m3'], 'correct',
    '{"op":"replace_field","field":"state","value":"accepted"}'::jsonb,
    'M3 correction', 'submitter')
  RETURNING request_id, contract_id INTO req, cr;

  IF cr NOT LIKE 'crq_%' THEN
    RAISE EXCEPTION 'M3 change request contract_id not auto-assigned: %', cr;
  END IF;
  IF (SELECT status FROM governance.change_request WHERE request_id = req) <> 'open' THEN
    RAISE EXCEPTION 'M3 request status not open';
  END IF;
  IF (SELECT target_id FROM governance.change_request WHERE request_id = req) <> 'asr_m3' THEN
    RAISE EXCEPTION 'M3 target_id not derived from target_refs';
  END IF;

  rev := governance.review_change_request(req, 'accept', 'reviewer', 'looks right');
  IF rev IS NULL THEN
    RAISE EXCEPTION 'M3 review did not return id';
  END IF;
  IF (SELECT status FROM governance.change_request WHERE request_id = req) <> 'accepted' THEN
    RAISE EXCEPTION 'M3 accepted review did not set status';
  END IF;
  IF (SELECT contract_id FROM governance.change_review WHERE review_id = rev) NOT LIKE 'crv_%' THEN
    RAISE EXCEPTION 'M3 review contract_id not auto-assigned';
  END IF;

  chg := governance.apply_change_request(
    req, '{"state":"pending"}'::jsonb, '{"state":"accepted"}'::jsonb, 'applier');
  SELECT * INTO c FROM governance.change_set WHERE change_id = chg;
  seq1 := c.seq;
  IF c.status <> 'applied' OR c.before <> '{"state":"pending"}'::jsonb
     OR c.after <> '{"state":"accepted"}'::jsonb THEN
    RAISE EXCEPTION 'M3 change set content/status wrong';
  END IF;
  IF c.contract_id NOT LIKE 'chg_%' THEN
    RAISE EXCEPTION 'M3 change set contract_id not auto-assigned';
  END IF;

  BEGIN
    PERFORM governance.apply_change_request(
      req, '{"state":"pending"}'::jsonb, '{"state":"again"}'::jsonb, 'applier');
    RAISE EXCEPTION 'M3 second apply accepted';
  EXCEPTION WHEN raise_exception THEN NULL;
  END;

  rb := governance.rollback_change_set(chg, 'rollbacker', 'test rollback');
  IF (SELECT status FROM governance.change_set WHERE change_id = chg) <> 'rolled_back' THEN
    RAISE EXCEPTION 'M3 original change set not rolled_back';
  END IF;
  SELECT * INTO c FROM governance.change_set WHERE change_id = rb;
  seq2 := c.seq;
  IF c.rollback_of <> chg OR c.before <> '{"state":"accepted"}'::jsonb
     OR c.after <> '{"state":"pending"}'::jsonb THEN
    RAISE EXCEPTION 'M3 rollback change set content wrong';
  END IF;
  IF seq2 <= seq1 THEN
    RAISE EXCEPTION 'M3 rollback seq not increasing (% <= %)', seq2, seq1;
  END IF;

  BEGIN
    PERFORM governance.review_change_request(req, 'accept', 'reviewer2', 'again');
    RAISE EXCEPTION 'M3 re-review accepted';
  EXCEPTION WHEN raise_exception THEN NULL;
  END;

  BEGIN
    INSERT INTO governance.change_request(
      target_kind, target_refs, kind, proposed, reason, submitted_by, status)
    VALUES ('assertion', ARRAY['asr_m3'], 'correct', '{}'::jsonb, 'bad', 'x', 'submitted');
    RAISE EXCEPTION 'M3 legacy status accepted';
  EXCEPTION WHEN check_violation THEN NULL;
  END;

  SELECT count(*) INTO n FROM governance.change_review WHERE request_id = req;
  IF n <> 1 THEN
    RAISE EXCEPTION 'M3 review row count expected 1, got %', n;
  END IF;

  RAISE NOTICE 'M3_ACCEPTANCE_OK request=% change=% rollback=%', req, chg, rb;
END $$;

ROLLBACK;
