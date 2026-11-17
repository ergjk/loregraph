-- LoreGraph Next — runtime guards（N3）：预算守卫（TC-4/D5）与 revision pin（D9）
-- 追加式迁移；可重复执行（CREATE OR REPLACE）；不删除数据。

BEGIN;

-- 项目级 revision 初始化（D9 载体）
INSERT INTO runtime.project_meta(project_id, registry_revision)
VALUES ('default', 1)
ON CONFLICT (project_id) DO NOTHING;

CREATE OR REPLACE FUNCTION runtime.lg_set_project_revision(p_project text, p_rev bigint)
RETURNS bigint LANGUAGE plpgsql AS $$
DECLARE v bigint;
BEGIN
  INSERT INTO runtime.project_meta(project_id, registry_revision, updated_at)
  VALUES (p_project, p_rev, now())
  ON CONFLICT (project_id) DO UPDATE
    SET registry_revision=EXCLUDED.registry_revision, updated_at=now()
  RETURNING registry_revision INTO v;
  RETURN v;
END $$;

-- 记录 token 并检查预算（超限返回 false，并写 budget_hit；不删除已记录用量）
CREATE OR REPLACE FUNCTION runtime.lg_budget_record(
  p_run_id uuid, p_job_id uuid, p_cache bigint, p_uncached bigint, p_output bigint
) RETURNS boolean LANGUAGE plpgsql AS $$
DECLARE v_run runtime.processing_run%ROWTYPE; v_used bigint; v_ok boolean := true;
BEGIN
  SELECT * INTO v_run FROM runtime.processing_run WHERE run_id=p_run_id;
  IF NOT FOUND THEN RAISE EXCEPTION 'run not found'; END IF;
  INSERT INTO runtime.token_usage(run_id, job_id, cache_read, uncached_input, output)
  VALUES (p_run_id, p_job_id, p_cache, p_uncached, p_output);
  SELECT COALESCE(cache_read,0)+COALESCE(uncached_input,0)+COALESCE(output,0)
    INTO v_used FROM (
      SELECT sum(cache_read) AS cache_read, sum(uncached_input) AS uncached_input, sum(output) AS output
      FROM runtime.token_usage WHERE run_id=p_run_id
    ) s;
  IF v_run.budget_limit IS NOT NULL AND v_used > v_run.budget_limit THEN
    v_ok := false;
    UPDATE runtime.token_usage SET budget_hit='exceeded'
     WHERE run_id=p_run_id AND budget_hit IS NULL;
    UPDATE runtime.processing_run SET status=CASE WHEN status='RUNNING' THEN 'BLOCKED' ELSE status END,
           updated_at=now()
     WHERE run_id=p_run_id AND status IN ('RUNNING','QUEUED');
    INSERT INTO runtime.audit_event(actor, action, target_ref, after_ref)
    VALUES ('runtime','budget_exceeded',p_run_id::text,'BLOCKED');
  END IF;
  RETURN v_ok;
END $$;

CREATE OR REPLACE FUNCTION runtime.lg_budget_continue(p_run_id uuid)
RETURNS boolean LANGUAGE plpgsql AS $$
DECLARE v_limit bigint; v_used bigint;
BEGIN
  SELECT budget_limit INTO v_limit FROM runtime.processing_run WHERE run_id=p_run_id;
  SELECT COALESCE(sum(cache_read),0)+COALESCE(sum(uncached_input),0)+COALESCE(sum(output),0)
    INTO v_used FROM runtime.token_usage WHERE run_id=p_run_id;
  IF v_limit IS NULL THEN RETURN true; END IF;
  RETURN v_used <= v_limit;
END $$;

-- D9：写入前校验 revision pin 与项目级 revision 一致
CREATE OR REPLACE FUNCTION runtime.lg_assert_revision_pin(p_run_id uuid)
RETURNS boolean LANGUAGE plpgsql AS $$
DECLARE v_run runtime.processing_run%ROWTYPE; v_rev bigint; v_pin bigint;
BEGIN
  SELECT * INTO v_run FROM runtime.processing_run WHERE run_id=p_run_id;
  IF NOT FOUND THEN RETURN false; END IF;
  SELECT registry_revision INTO v_rev FROM runtime.project_meta
   WHERE project_id=COALESCE(v_run.revision_pin->>'project_id','default');
  IF v_rev IS NULL THEN RETURN false; END IF;
  BEGIN
    v_pin := (v_run.revision_pin->>'registry_revision')::bigint;
  EXCEPTION WHEN others THEN
    RETURN false;
  END;
  RETURN v_pin = v_rev;
END $$;

COMMIT;
