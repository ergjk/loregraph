\set ON_ERROR_STOP on
-- PG-12: D8 budget reservation release + retry with same idempotency key.
DO $$
DECLARE r uuid := '1a122222-2222-2222-2222-222222222222';
        j uuid := '2a122222-2222-2222-2222-222222222222';
        t bigint; res1 uuid; res2 uuid; blocked boolean := false;
BEGIN
  PERFORM runtime.lg_start_run(r,'import','PG-12');
  t := runtime.lg_claim_run(r,'owner-A',60);
  INSERT INTO runtime.job(job_id, run_id, slice_key, status, idempotency_key)
  VALUES (j,r,'ch1','RUNNING','PG-12-ch1');
  res1 := runtime.lg_budget_reserve(j,50,3600);
  BEGIN
    PERFORM runtime.lg_budget_reserve(j,50,3600);
    RAISE EXCEPTION 'duplicate reservation allowed';
  EXCEPTION WHEN others THEN
    blocked := true;
  END;
  IF NOT blocked THEN RAISE EXCEPTION 'duplicate reservation not blocked'; END IF;
  IF NOT runtime.lg_budget_release(res1,'released') THEN RAISE EXCEPTION 'release failed'; END IF;
  IF runtime.lg_budget_release(res1,'released') THEN RAISE EXCEPTION 'double release allowed'; END IF;
  res2 := runtime.lg_budget_reserve(j,50,3600);
  IF res2 IS NULL THEN RAISE EXCEPTION 'retry after release failed'; END IF;
  IF (SELECT count(*) FROM runtime.budget_reservation WHERE job_id=j AND status='active') <> 1 THEN
    RAISE EXCEPTION 'active reservation leak/mismatch';
  END IF;
  RAISE NOTICE 'PG-12 RESERVATION_OK';
END $$;
SELECT 'PG-12 PASS' AS result;
