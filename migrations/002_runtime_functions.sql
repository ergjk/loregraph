-- LoreGraph Next — runtime operations（N3，PL/pgSQL；真实 PostgreSQL）
-- 目的：在无应用依赖条件下，以 DB API 形式实现/验收运行状态机（PG-01…12 的运行时语义）。
-- 约定：所有函数 SET search_path=runtime,public；调用方为 harness/后续应用层；不删除业务数据。

BEGIN;

-- 启动 run：CREATED → QUEUED
CREATE OR REPLACE FUNCTION runtime.lg_start_run(p_run_id uuid, p_kind text, p_trigger text DEFAULT NULL)
RETURNS void LANGUAGE plpgsql AS $$
BEGIN
  INSERT INTO runtime.processing_run(run_id, kind, trigger_ref, status)
  VALUES (p_run_id, p_kind, p_trigger, 'QUEUED');
END $$;

-- 领取 run（租约+fencing）：仅 QUEUED/ORPHANED 或租约过期可领取；返回新 fencing_token
CREATE OR REPLACE FUNCTION runtime.lg_claim_run(p_run_id uuid, p_owner text, p_ttl_seconds int DEFAULT 60)
RETURNS bigint LANGUAGE plpgsql AS $$
DECLARE
  v_run runtime.processing_run%ROWTYPE;
  v_token bigint;
BEGIN
  SELECT * INTO v_run FROM runtime.processing_run WHERE run_id=p_run_id FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'run % not found', p_run_id; END IF;
  IF v_run.status IN ('DONE','FAILED','CANCELLED') THEN
    RAISE EXCEPTION 'run % is terminal (%)', p_run_id, v_run.status;
  END IF;
  IF v_run.status='RUNNING' AND v_run.lease_expires_at IS NOT NULL AND v_run.lease_expires_at > now() THEN
    RETURN NULL; -- 仍被有效持有
  END IF;
  v_token := v_run.fencing_token + 1;
  UPDATE runtime.processing_run
     SET status='RUNNING', owner=p_owner, fencing_token=v_token,
         lease_expires_at=now()+make_interval(secs=>p_ttl_seconds), updated_at=now()
   WHERE run_id=p_run_id;
  INSERT INTO runtime.lease(resource_key, run_id, fencing_token, expires_at)
  VALUES ('run:'||p_run_id::text, p_run_id, v_token, now()+make_interval(secs=>p_ttl_seconds))
  ON CONFLICT (resource_key) DO UPDATE
    SET run_id=EXCLUDED.run_id, fencing_token=EXCLUDED.fencing_token,
        expires_at=EXCLUDED.expires_at, updated_at=now();
  INSERT INTO runtime.audit_event(actor, action, target_ref, after_ref)
  VALUES (p_owner,'claim_run',p_run_id::text,v_token::text);
  RETURN v_token;
END $$;

-- 心跳/续租（fencing 校验）
CREATE OR REPLACE FUNCTION runtime.lg_heartbeat(p_run_id uuid, p_owner text, p_token bigint, p_ttl_seconds int DEFAULT 60)
RETURNS boolean LANGUAGE plpgsql AS $$
DECLARE v_ok boolean := false;
BEGIN
  UPDATE runtime.processing_run
     SET lease_expires_at=now()+make_interval(secs=>p_ttl_seconds), updated_at=now()
   WHERE run_id=p_run_id AND owner=p_owner AND fencing_token=p_token
     AND status IN ('RUNNING','COMMITTING');
  GET DIAGNOSTICS v_ok = ROW_COUNT; v_ok := v_ok;
  RETURN v_ok;
END $$;

-- 提交一个 job（检查点 + token 记录；fencing 校验）
CREATE OR REPLACE FUNCTION runtime.lg_commit_job(
  p_run_id uuid, p_owner text, p_token bigint, p_job_id uuid,
  p_batch_no int, p_committed_ref text, p_tokens bigint DEFAULT 0
) RETURNS boolean LANGUAGE plpgsql AS $$
DECLARE v_job runtime.job%ROWTYPE; v_ok boolean := false;
BEGIN
  PERFORM 1 FROM runtime.processing_run
   WHERE run_id=p_run_id AND owner=p_owner AND fencing_token=p_token
     AND status IN ('RUNNING','COMMITTING');
  IF NOT FOUND THEN RETURN false; END IF; -- fencing 失效
  SELECT * INTO v_job FROM runtime.job WHERE job_id=p_job_id AND run_id=p_run_id FOR UPDATE;
  IF NOT FOUND THEN RETURN false; END IF;
  IF v_job.status NOT IN ('CLAIMED','RUNNING') THEN RETURN false; END IF;
  INSERT INTO runtime.checkpoint(job_id, batch_no, committed_ref, token_used)
  VALUES (p_job_id, p_batch_no, p_committed_ref, p_tokens)
  ON CONFLICT (job_id, batch_no) DO NOTHING;
  UPDATE runtime.job SET status='COMMITTED', updated_at=now() WHERE job_id=p_job_id;
  INSERT INTO runtime.token_usage(run_id, job_id, uncached_input, output)
  VALUES (p_run_id, p_job_id, p_tokens, 0);
  INSERT INTO runtime.audit_event(actor, action, target_ref, after_ref)
  VALUES (p_owner,'commit_job',p_job_id::text,p_committed_ref);
  v_ok := true; RETURN v_ok;
END $$;

-- 未知结果登记（不盲重试）
CREATE OR REPLACE FUNCTION runtime.lg_mark_unknown(
  p_run_id uuid, p_owner text, p_token bigint, p_job_id uuid, p_call_ref text
) RETURNS uuid LANGUAGE plpgsql AS $$
DECLARE v_item uuid;
BEGIN
  PERFORM 1 FROM runtime.processing_run
   WHERE run_id=p_run_id AND owner=p_owner AND fencing_token=p_token;
  IF NOT FOUND THEN RAISE EXCEPTION 'fencing check failed'; END IF;
  INSERT INTO runtime.unknown_result_queue(run_id, job_id, call_ref)
  VALUES (p_run_id, p_job_id, p_call_ref) RETURNING item_id INTO v_item;
  UPDATE runtime.job SET status='NEEDS_REVIEW', error_class='UNKNOWN_RESULT', updated_at=now()
   WHERE job_id=p_job_id;
  RETURN v_item;
END $$;

-- 对账未知结果（唯一使 UNKNOWN 转为确定态的路径）
CREATE OR REPLACE FUNCTION runtime.lg_reconcile_unknown(p_item_id uuid, p_outcome text)
RETURNS boolean LANGUAGE plpgsql AS $$
DECLARE v_ok boolean := false;
BEGIN
  UPDATE runtime.unknown_result_queue
     SET status='reconciled', outcome=p_outcome, updated_at=now()
   WHERE item_id=p_item_id AND status='pending';
  GET DIAGNOSTICS v_ok = ROW_COUNT;
  RETURN v_ok;
END $$;

-- 预算预留/释放（D8）
CREATE OR REPLACE FUNCTION runtime.lg_budget_reserve(p_job_id uuid, p_tokens bigint, p_ttl_seconds int DEFAULT 3600)
RETURNS uuid LANGUAGE plpgsql AS $$
DECLARE v_id uuid; v_active int;
BEGIN
  SELECT count(*) INTO v_active FROM runtime.budget_reservation
   WHERE job_id=p_job_id AND status='active' AND (expires_at IS NULL OR expires_at > now());
  IF v_active > 0 THEN RAISE EXCEPTION 'active reservation exists for job %', p_job_id; END IF;
  INSERT INTO runtime.budget_reservation(job_id, reserved_tokens, status, expires_at)
  VALUES (p_job_id, p_tokens, 'active', now()+make_interval(secs=>p_ttl_seconds))
  RETURNING reservation_id INTO v_id;
  RETURN v_id;
END $$;

CREATE OR REPLACE FUNCTION runtime.lg_budget_release(p_reservation_id uuid, p_status text DEFAULT 'released')
RETURNS boolean LANGUAGE plpgsql AS $$
DECLARE v_ok boolean := false;
BEGIN
  IF p_status NOT IN ('released','expired') THEN RAISE EXCEPTION 'invalid status %', p_status; END IF;
  UPDATE runtime.budget_reservation SET status=p_status, released_at=now()
   WHERE reservation_id=p_reservation_id AND status='active';
  GET DIAGNOSTICS v_ok = ROW_COUNT;
  RETURN v_ok;
END $$;

-- 阈值/档位终结（D1：终局前置校验）
CREATE OR REPLACE FUNCTION runtime.lg_stage_terminal(p_run_id uuid, p_stage_key text)
RETURNS boolean LANGUAGE plpgsql AS $$
BEGIN
  UPDATE runtime.threshold_stage
     SET stage_status='terminal', terminal_at=now()
   WHERE run_id=p_run_id AND stage_key=p_stage_key;
  IF NOT FOUND THEN RETURN false; END IF;
  -- D1：终结必须触发下一档重算（由 lg_ensure_next_stage 承接）；标记待触发
  UPDATE runtime.threshold_stage SET recompute_triggered=true
   WHERE run_id=p_run_id AND stage_key=p_stage_key;
  RETURN true;
END $$;

CREATE OR REPLACE FUNCTION runtime.lg_ensure_next_stage(p_run_id uuid, p_from_key text, p_next_key text)
RETURNS boolean LANGUAGE plpgsql AS $$
BEGIN
  INSERT INTO runtime.threshold_stage(run_id, stage_key, stage_status)
  VALUES (p_run_id, p_next_key, 'pending')
  ON CONFLICT (run_id, stage_key) DO NOTHING;
  RETURN true;
END $$;

-- 完成 run：终局前置校验 = 所有 job 均 COMMITTED（无待审/未决）
CREATE OR REPLACE FUNCTION runtime.lg_complete_run(p_run_id uuid, p_owner text, p_token bigint)
RETURNS boolean LANGUAGE plpgsql AS $$
DECLARE v_bad int;
BEGIN
  PERFORM 1 FROM runtime.processing_run
   WHERE run_id=p_run_id AND owner=p_owner AND fencing_token=p_token;
  IF NOT FOUND THEN RETURN false; END IF;
  SELECT count(*) INTO v_bad FROM runtime.job
   WHERE run_id=p_run_id AND status <> 'COMMITTED';
  IF v_bad > 0 THEN RETURN false; END IF; -- 终局前置校验失败
  UPDATE runtime.processing_run SET status='DONE', owner=NULL, lease_expires_at=NULL, updated_at=now()
   WHERE run_id=p_run_id AND status IN ('RUNNING','COMMITTING');
  RETURN FOUND;
END $$;

-- 失败：只标记失败，不降级已提交
CREATE OR REPLACE FUNCTION runtime.lg_fail_run(p_run_id uuid, p_owner text, p_token bigint, p_error_class text)
RETURNS boolean LANGUAGE plpgsql AS $$
BEGIN
  UPDATE runtime.processing_run
     SET status='FAILED', updated_at=now()
   WHERE run_id=p_run_id AND owner=p_owner AND fencing_token=p_token
     AND status NOT IN ('DONE','CANCELLED');
  RETURN FOUND;
END $$;

COMMIT;
