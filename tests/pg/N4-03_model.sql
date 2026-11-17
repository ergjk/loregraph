\set ON_ERROR_STOP on
-- N4-03: real model extraction run assertions (local isolated PG; no production).
DO $$
DECLARE r record; n_usage bigint; n_ent int; n_arg int; n_cand int; n_canon int; n_link int; n_snap int; n_items int; n_bad int; n_budget bigint;
BEGIN
  SELECT * INTO r FROM runtime.processing_run WHERE kind='model-extract' ORDER BY created_at DESC LIMIT 1;
  IF r.run_id IS NULL THEN RAISE EXCEPTION 'no model-extract run found'; END IF;
  IF r.status <> 'DONE' THEN RAISE EXCEPTION 'run status % (expected DONE)', r.status; END IF;
  SELECT COALESCE(sum(cache_read),0)+COALESCE(sum(uncached_input),0)+COALESCE(sum(output),0) INTO n_usage FROM runtime.token_usage WHERE run_id=r.run_id;
  IF n_usage <= 0 THEN RAISE EXCEPTION 'no token usage recorded'; END IF;
  IF r.budget_limit IS NOT NULL AND n_usage > r.budget_limit THEN RAISE EXCEPTION 'usage % exceeds budget %', n_usage, r.budget_limit; END IF;
  SELECT count(*) INTO n_ent FROM knowledge.entity WHERE status='candidate';
  SELECT count(*) INTO n_arg FROM knowledge.assertion;
  SELECT count(*) INTO n_cand FROM governance.candidate;
  SELECT count(*) INTO n_canon FROM governance.canonical_revision WHERE state='active';
  SELECT count(*) INTO n_link FROM knowledge.evidence_assertion_link;
  SELECT count(*) INTO n_bad FROM knowledge.assertion a WHERE NOT EXISTS (SELECT 1 FROM knowledge.evidence_assertion_link l WHERE l.assertion_id=a.assertion_id);
  SELECT count(*) INTO n_snap FROM derived.derived_snapshot WHERE status='current';
  IF n_ent = 0 THEN RAISE EXCEPTION 'no entities extracted'; END IF;
  IF n_arg = 0 THEN RAISE EXCEPTION 'no assertions extracted'; END IF;
  IF n_bad <> 0 THEN RAISE EXCEPTION '% assertions lack evidence', n_bad; END IF;
  IF n_link <> n_arg THEN RAISE EXCEPTION 'evidence link mismatch link=% arg=%', n_link, n_arg; END IF;
  IF n_cand <> n_arg OR n_canon <> n_arg THEN RAISE EXCEPTION 'governance mismatch cand=% canon=% arg=%', n_cand, n_canon, n_arg; END IF;
  IF n_snap = 0 THEN RAISE EXCEPTION 'no current derived snapshot'; END IF;
  SELECT item_count INTO n_items FROM derived.export_manifest WHERE snapshot_id=(SELECT snapshot_id FROM derived.derived_snapshot WHERE status='current');
  RAISE NOTICE 'N4-03 MODEL OK run=% tokens=% entities=% assertions=% snapshot_items=%', r.run_id, n_usage, n_ent, n_arg, n_items;
END $$;
SELECT 'N4-03 PASS' AS result;
