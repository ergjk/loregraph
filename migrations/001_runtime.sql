-- LoreGraph Next — runtime schema（N3，真实 PostgreSQL）
-- 范围：运行状态机/租约/检查点/预算/未知结果/成本（对应 DATA_ARCHITECTURE runtime 域）
-- 不含产品知识表（source/evidence/knowledge/narrative/governance/derived），N4 起迁移。
-- 约定：本文件可重复执行（IF NOT EXISTS）；不删除数据；不依赖扩展。

BEGIN;

CREATE SCHEMA IF NOT EXISTS runtime;

-- 项目级 revision（D9 跨 run 漂移防护）
CREATE TABLE IF NOT EXISTS runtime.project_meta (
  project_id        text PRIMARY KEY,
  registry_revision bigint NOT NULL DEFAULT 1,
  data_snapshot_ref text,
  updated_at        timestamptz NOT NULL DEFAULT now()
);

-- 运行
CREATE TABLE IF NOT EXISTS runtime.processing_run (
  run_id          uuid PRIMARY KEY,
  kind            text NOT NULL,
  trigger_ref     text,
  status          text NOT NULL CHECK (status IN
    ('CREATED','QUEUED','RUNNING','COMMITTING','WAITING_RETRY','ORPHANED','CANCEL_REQUESTED','BLOCKED','DONE','FAILED','CANCELLED')),
  owner           text,
  fencing_token   bigint NOT NULL DEFAULT 0,
  lease_expires_at timestamptz,
  revision_pin    jsonb,
  budget_limit    bigint,
  created_at      timestamptz NOT NULL DEFAULT now(),
  updated_at      timestamptz NOT NULL DEFAULT now()
);

-- 任务
CREATE TABLE IF NOT EXISTS runtime.job (
  job_id          uuid PRIMARY KEY,
  run_id          uuid NOT NULL REFERENCES runtime.processing_run(run_id),
  slice_key       text NOT NULL,
  status          text NOT NULL CHECK (status IN ('PENDING','CLAIMED','RUNNING','COMMITTED','FAILED','DEFERRED','NEEDS_REVIEW')),
  attempts        int NOT NULL DEFAULT 0,
  idempotency_key text NOT NULL UNIQUE,
  error_class     text,
  created_at      timestamptz NOT NULL DEFAULT now(),
  updated_at      timestamptz NOT NULL DEFAULT now()
);

-- 检查点（只追加）
CREATE TABLE IF NOT EXISTS runtime.checkpoint (
  checkpoint_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  job_id        uuid NOT NULL REFERENCES runtime.job(job_id),
  batch_no      int NOT NULL,
  committed_ref text,
  token_used    bigint,
  created_at    timestamptz NOT NULL DEFAULT now(),
  UNIQUE (job_id, batch_no)
);

-- 租约（资源级单写者；fencing_token 单调）
CREATE TABLE IF NOT EXISTS runtime.lease (
  resource_key  text PRIMARY KEY,
  run_id        uuid NOT NULL REFERENCES runtime.processing_run(run_id),
  fencing_token bigint NOT NULL DEFAULT 1,
  expires_at    timestamptz NOT NULL,
  updated_at    timestamptz NOT NULL DEFAULT now()
);

-- 预算预留（D8：有释放路径、同幂等键可重试）
CREATE TABLE IF NOT EXISTS runtime.budget_reservation (
  reservation_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  job_id         uuid NOT NULL REFERENCES runtime.job(job_id),
  reserved_tokens bigint NOT NULL,
  status         text NOT NULL CHECK (status IN ('active','released','expired')),
  expires_at     timestamptz,
  created_at     timestamptz NOT NULL DEFAULT now(),
  released_at    timestamptz
);

-- 未知结果队列（C-R02）
CREATE TABLE IF NOT EXISTS runtime.unknown_result_queue (
  item_id     uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  run_id      uuid NOT NULL REFERENCES runtime.processing_run(run_id),
  job_id      uuid REFERENCES runtime.job(job_id),
  call_ref    text,
  status      text NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','reconciled','abandoned')),
  outcome     text,
  created_at  timestamptz NOT NULL DEFAULT now(),
  updated_at  timestamptz NOT NULL DEFAULT now()
);

-- 阈值/档位（D1）
CREATE TABLE IF NOT EXISTS runtime.threshold_stage (
  run_id      uuid NOT NULL REFERENCES runtime.processing_run(run_id),
  stage_key   text NOT NULL,
  stage_status text NOT NULL DEFAULT 'pending' CHECK (stage_status IN ('pending','reviewing','terminal')),
  terminal_at timestamptz,
  recompute_triggered bool NOT NULL DEFAULT false,
  PRIMARY KEY (run_id, stage_key)
);

-- token/成本（TC-4；区分 cacheRead/uncached/output）
CREATE TABLE IF NOT EXISTS runtime.token_usage (
  usage_id       uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  run_id         uuid NOT NULL REFERENCES runtime.processing_run(run_id),
  job_id         uuid REFERENCES runtime.job(job_id),
  cache_read     bigint NOT NULL DEFAULT 0,
  uncached_input bigint NOT NULL DEFAULT 0,
  output         bigint NOT NULL DEFAULT 0,
  budget_hit     text,
  created_at     timestamptz NOT NULL DEFAULT now()
);

-- 审计（最小）
CREATE TABLE IF NOT EXISTS runtime.audit_event (
  audit_id   bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  actor      text,
  action     text NOT NULL,
  target_ref text,
  before_ref text,
  after_ref  text,
  at         timestamptz NOT NULL DEFAULT now()
);

COMMIT;
