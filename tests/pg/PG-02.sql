\set ON_ERROR_STOP on
-- PG-02: lease expiry takeover + fencing rejects stale owner.
DO $$
DECLARE t1 bigint; t2 bigint; r uuid := '12222222-2222-2222-2222-222222222222';
BEGIN
  PERFORM runtime.lg_start_run(r,'import','PG-02');
  t1 := runtime.lg_claim_run(r,'owner-A',60);
  IF t1 IS NULL THEN RAISE EXCEPTION 'first claim failed'; END IF;
  -- holder still valid: second claim must not succeed
  IF runtime.lg_claim_run(r,'owner-B',60) IS NOT NULL THEN RAISE EXCEPTION 'double claim allowed'; END IF;
  -- force expiry
  UPDATE runtime.processing_run SET lease_expires_at=now()-interval '1 min' WHERE run_id=r;
  t2 := runtime.lg_claim_run(r,'owner-B',60);
  IF t2 IS NULL OR t2 <= t1 THEN RAISE EXCEPTION 'takeover failed (t1=%, t2=%)', t1, t2; END IF;
  IF runtime.lg_heartbeat(r,'owner-A',t1,60) THEN RAISE EXCEPTION 'stale owner heartbeat allowed'; END IF;
  IF NOT runtime.lg_heartbeat(r,'owner-B',t2,60) THEN RAISE EXCEPTION 'current owner heartbeat failed'; END IF;
  RAISE NOTICE 'PG-02 FUTURE_OK t1=% t2=%', t1, t2;
END $$;
SELECT 'PG-02 PASS' AS result;
