\set ON_ERROR_STOP on
-- N4-02: end-to-end pipeline assertions on synthetic sample (deterministic stub, no LLM).
DO $$
DECLARE n_novel int; n_ver int; n_ch int; n_span int; n_ev int; n_ent int; n_event int;
        n_arg int; n_cand int; n_dec int; n_canon int; n_link int; n_snap int; n_items int; n_bad int;
BEGIN
  SELECT count(*) INTO n_novel FROM source.novel WHERE novel_id='sample-story';
  SELECT count(*) INTO n_ver FROM source.source_version WHERE novel_id='sample-story';
  SELECT count(*) INTO n_ch FROM source.chapter WHERE novel_id='sample-story';
  SELECT count(*) INTO n_span FROM source.span;
  SELECT count(*) INTO n_ev FROM evidence.evidence;
  SELECT count(*) INTO n_ent FROM knowledge.entity;
  SELECT count(*) INTO n_event FROM knowledge.event;
  SELECT count(*) INTO n_arg FROM knowledge.assertion;
  SELECT count(*) INTO n_cand FROM governance.candidate;
  SELECT count(*) INTO n_dec FROM governance.review_decision;
  SELECT count(*) INTO n_canon FROM governance.canonical_revision WHERE state='active';
  SELECT count(*) INTO n_link FROM knowledge.evidence_assertion_link;
  SELECT count(*) INTO n_snap FROM derived.derived_snapshot WHERE status='current';
  SELECT count(*) INTO n_items FROM derived.derived_item WHERE snapshot_id=(SELECT snapshot_id FROM derived.derived_snapshot WHERE status='current');
  SELECT count(*) INTO n_bad FROM knowledge.assertion a WHERE NOT EXISTS (SELECT 1 FROM knowledge.evidence_assertion_link l WHERE l.assertion_id=a.assertion_id);
  IF n_novel<>1 OR n_ver<>1 THEN RAISE EXCEPTION 'novel/version mismatch %/%',n_novel,n_ver; END IF;
  IF n_ch<>2 THEN RAISE EXCEPTION 'chapters expected 2, got %',n_ch; END IF;
  IF n_span<>11 OR n_ev<>11 OR n_event<>11 THEN RAISE EXCEPTION 'span/evidence/event expected 11, got %/%/%',n_span,n_ev,n_event; END IF;
  IF n_ent<>3 THEN RAISE EXCEPTION 'entities expected 3, got %',n_ent; END IF;
  IF n_arg<10 THEN RAISE EXCEPTION 'assertions too few: %',n_arg; END IF;
  IF n_cand<>n_arg OR n_dec<>n_arg OR n_canon<>n_arg THEN RAISE EXCEPTION 'governance counts mismatch cand=% dec=% canon=% arg=%',n_cand,n_dec,n_canon,n_arg; END IF;
  IF n_link<>n_arg THEN RAISE EXCEPTION 'evidence links mismatch %/%',n_link,n_arg; END IF;
  IF n_bad<>0 THEN RAISE EXCEPTION '% assertions lack evidence',n_bad; END IF;
  IF n_snap<>1 OR n_items<>3 THEN RAISE EXCEPTION 'derived snapshot mismatch snap=% items=%',n_snap,n_items; END IF;
  RAISE NOTICE 'N4-02 E2E OK chapters=% spans=% ev=% entities=% assertions=% decisions=% snapshot_items=%',n_ch,n_span,n_ev,n_ent,n_arg,n_dec,n_items;
END $$;
SELECT 'N4-02 PASS' AS result;
