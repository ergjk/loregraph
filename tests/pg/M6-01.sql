-- M6-01: extraction-run versioning acceptance (rollback-only).
BEGIN;

DO $$
DECLARE
  w text := 'm6-' || substr(md5(random()::text), 1, 12);
  d uuid;
  v uuid;
  vc text;
  run1 uuid := gen_random_uuid();
  run2 uuid := gen_random_uuid();
  run3 uuid := gen_random_uuid();
  n int;
  rc text;
BEGIN
  INSERT INTO source.novel(novel_id, title) VALUES (w, 'M6 Work');
  INSERT INTO source.document(work_id, title) VALUES (w, 'M6 Doc') RETURNING document_id INTO d;
  INSERT INTO source.source_version(novel_id, version_no, content_hash, document_id, raw_ref)
  VALUES (w, 1, 'm6-hash-1', d, 'm6/raw/1')
  RETURNING version_id, contract_id INTO v, vc;

  INSERT INTO runtime.processing_run(
    run_id, kind, status, version_id, model, prompt_hash, schema_version,
    params, token_usage, failures)
  VALUES (
    run1, 'extract', 'DONE', v, 'deepseek-test',
    'sha256:' || repeat('a', 64), '1.0.0',
    '{"temperature":0.1}'::jsonb, '{"input":10,"output":20}'::jsonb,
    '[]'::jsonb)
  RETURNING contract_id INTO rc;

  IF rc NOT LIKE 'run_%' THEN
    RAISE EXCEPTION 'M6 run contract_id not auto-assigned: %', rc;
  END IF;
  IF (SELECT finished_at FROM runtime.processing_run WHERE run_id = run1) IS NULL THEN
    RAISE EXCEPTION 'M6 finished_at not set for DONE';
  END IF;

  SELECT count(*) INTO n FROM contract.v_extraction_run
   WHERE id = rc AND version_id = vc AND status = 'done'
     AND model = 'deepseek-test' AND params->>'temperature' = '0.1';
  IF n <> 1 THEN
    RAISE EXCEPTION 'M6 extraction run view mismatch';
  END IF;

  INSERT INTO runtime.processing_run(run_id, kind, status, version_id, model, failures)
  VALUES (run2, 'extract', 'BLOCKED', v, 'deepseek-test', '[{"code":"quota"}]'::jsonb);

  INSERT INTO runtime.processing_run(run_id, kind, status)
  VALUES (run3, 'legacy', 'DONE');

  SELECT count(*) INTO n FROM contract.v_extraction_run WHERE id IN (
    SELECT contract_id FROM runtime.processing_run WHERE run_id IN (run2, run3));
  IF n <> 1 THEN
    RAISE EXCEPTION 'M6 legacy/incomplete runs leaked into contract view';
  END IF;

  SELECT count(*) INTO n FROM contract.v_extraction_run
   WHERE id = (SELECT contract_id FROM runtime.processing_run WHERE run_id = run2)
     AND status = 'blocked' AND failures->0->>'code' = 'quota';
  IF n <> 1 THEN
    RAISE EXCEPTION 'M6 blocked run view mismatch';
  END IF;

  RAISE NOTICE 'M6_ACCEPTANCE_OK run=% version=%', rc, vc;
END $$;

ROLLBACK;
