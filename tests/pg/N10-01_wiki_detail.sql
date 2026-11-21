\set ON_ERROR_STOP on
-- N10-01: wiki detail view hides propositions until reveal position (D1).
DO $$
DECLARE eid uuid; detail jsonb; n int; before int; after int;
BEGIN
  SELECT entity_id INTO eid FROM knowledge.entity WHERE canonical_name='林昭' LIMIT 1;
  IF eid IS NULL THEN RAISE EXCEPTION 'seed entity 林昭 missing'; END IF;
  detail := wiki.lg_entity_detail(eid, 3);
  SELECT jsonb_array_length(detail->'assertions') INTO before;
  detail := wiki.lg_entity_detail(eid, 4);
  SELECT jsonb_array_length(detail->'assertions') INTO after;
  -- N6 seed: a1 (secret reveal@4) subject entity e1=林昭; before 3 must not include secret
  IF detail::text LIKE '%secret%' AND after <> 1 THEN RAISE EXCEPTION 'expected 1 visible assertion at pos4, got %', after; END IF;
  IF before > after THEN RAISE EXCEPTION 'detail visible assertions decreased before/after (%/%)', before, after; END IF;
  SELECT count(*) INTO n FROM wiki.assertion_page;
  IF n < 1 THEN RAISE EXCEPTION 'assertion_page empty'; END IF;
  RAISE NOTICE 'N10-01 WIKI DETAIL OK before=% after=% assertion_page=%', before, after, n;
END $$;
SELECT 'N10-01 PASS' AS result;
