\set ON_ERROR_STOP on
-- PROBE-01: technical-accumulation probe invariants (P-01; not a product acceptance).
DO $$
DECLARE v uuid; run_status text; evidence_n int; assertion_n int; entity_n int;
        no_link int; dup int; orphan int; budget int; spans_n int;
BEGIN
  SELECT sv.version_id INTO v FROM source.source_version sv
   WHERE sv.novel_id = 'probe-fullbook' LIMIT 1;
  IF v IS NULL THEN RAISE EXCEPTION 'probe source_version missing'; END IF;

  SELECT status, budget_limit INTO run_status, budget
    FROM runtime.processing_run WHERE kind='model-probe' ORDER BY created_at DESC LIMIT 1;
  IF run_status IS NULL THEN RAISE EXCEPTION 'probe run missing'; END IF;
  IF run_status NOT IN ('DONE','BLOCKED') THEN RAISE EXCEPTION 'unexpected probe run status: %', run_status; END IF;
  IF budget IS NULL OR budget <= 0 THEN RAISE EXCEPTION 'probe budget not recorded'; END IF;

  SELECT count(*) INTO evidence_n FROM evidence.evidence WHERE version_id = v;
  SELECT count(*) INTO spans_n FROM source.span WHERE version_id = v;
  SELECT count(*) INTO assertion_n FROM knowledge.assertion WHERE blueprint_version='probe';
  SELECT count(*) INTO entity_n FROM knowledge.entity;
  IF evidence_n = 0 OR spans_n = 0 OR assertion_n = 0 THEN
    RAISE EXCEPTION 'probe produced no data (evidence=% spans=% assertions=%)', evidence_n, spans_n, assertion_n;
  END IF;
  IF evidence_n <> spans_n THEN RAISE EXCEPTION 'span/evidence mismatch %/%', spans_n, evidence_n; END IF;

  SELECT count(*) INTO no_link FROM knowledge.assertion a
   WHERE a.blueprint_version='probe'
     AND NOT EXISTS (SELECT 1 FROM knowledge.evidence_assertion_link l WHERE l.assertion_id=a.assertion_id);
  IF no_link > 0 THEN RAISE EXCEPTION 'probe assertions without evidence link: %', no_link; END IF;

  SELECT count(*) INTO dup FROM (
    SELECT subject_ref, predicate_id, object_kind, coalesce(object_ref,''), modality
    FROM knowledge.assertion WHERE state='accepted'
    GROUP BY 1,2,3,4,5 HAVING count(*) > 1) d;
  IF dup > 0 THEN RAISE EXCEPTION 'duplicate accepted assertions: %', dup; END IF;

  SELECT count(*) INTO orphan FROM governance.canonical_revision cr
   WHERE cr.target_kind='assertion' AND cr.state='active'
     AND NOT EXISTS (SELECT 1 FROM knowledge.assertion a WHERE a.assertion_id::text=cr.target_id);
  IF orphan > 0 THEN RAISE EXCEPTION 'orphan active canonical: %', orphan; END IF;

  RAISE NOTICE 'PROBE-01 OK status=% evidence=% spans=% assertions=% entities=% budget=%',
    run_status, evidence_n, spans_n, assertion_n, entity_n, budget;
END $$;
SELECT 'PROBE-01 PASS' AS result;
