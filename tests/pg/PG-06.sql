\set ON_ERROR_STOP on
-- PG-06: concurrent double-write; single writer via lease/fencing.
DO $$
DECLARE r uuid := '16666666-6666-6666-6666-666666666666';
        t1 bigint; t2 bigint; n int;
BEGIN
  PERFORM runtime.lg_start_run(r,'import','PG-06');
  t1 := runtime.lg_claim_run(r,'owner-A',60);
  t2 := runtime.lg_claim_run(r,'owner-B',60);
  IF t1 IS NULL THEN RAISE EXCEPTION 'first claim failed'; END IF;
  IF t2 IS NOT NULL THEN RAISE EXCEPTION 'second concurrent claim must fail (got %)', t2; END IF;
  SELECT count(*) INTO n FROM runtime.lease WHERE resource_key='run:'||r::text;
  IF n <> 1 THEN RAISE EXCEPTION 'lease rows should be 1, got %', n; END IF;
  IF runtime.lg_heartbeat(r,'owner-B',t1,60) THEN RAISE EXCEPTION 'wrong owner heartbeat allowed'; END IF;
  RAISE NOTICE 'PG-06 SINGLE_WRITER_OK token=%', t1;
END $$;
SELECT 'PG-06 PASS' AS result;
