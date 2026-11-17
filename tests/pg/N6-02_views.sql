\set ON_ERROR_STOP on
-- N6-02: wiki views + spoiler-aware search boundary.
DO $$
DECLARE n int; found_before int; found_after int;
BEGIN
  SELECT count(*) INTO n FROM wiki.current_assertion;
  IF n <> 2 THEN RAISE EXCEPTION 'current assertions expected 2, got %', n; END IF;
  SELECT count(*) INTO n FROM wiki.entity_page;
  IF n <> 2 THEN RAISE EXCEPTION 'entity pages expected 2, got %', n; END IF;

  -- a1 (reveal at 4) must NOT be searchable at position 3, must be at 4
  SELECT count(*) INTO found_before FROM wiki.lg_search('secret',3) WHERE kind='assertion';
  IF found_before <> 0 THEN RAISE EXCEPTION 'spoiler leak before reveal: %', found_before; END IF;
  SELECT count(*) INTO found_after FROM wiki.lg_search('secret',4) WHERE kind='assertion';
  IF found_after <> 1 THEN RAISE EXCEPTION 'reveal not visible at position 4: %', found_after; END IF;

  -- a2 (clue at 2) visible from position 2
  SELECT count(*) INTO found_before FROM wiki.lg_search('north',1) WHERE kind='assertion';
  IF found_before <> 0 THEN RAISE EXCEPTION 'clue leaked at position 1'; END IF;
  SELECT count(*) INTO found_after FROM wiki.lg_search('north',2) WHERE kind='assertion';
  IF found_after <> 1 THEN RAISE EXCEPTION 'clue not visible at position 2'; END IF;

  -- entity search is not position-gated (entities are page-level)
  SELECT count(*) INTO n FROM wiki.lg_search('林昭',1) WHERE kind='entity';
  IF n <> 1 THEN RAISE EXCEPTION 'entity search failed'; END IF;
  RAISE NOTICE 'N6-02 WIKI OK views=% spoiler-boundary=ok', n;
END $$;
SELECT 'N6-02 PASS' AS result;
