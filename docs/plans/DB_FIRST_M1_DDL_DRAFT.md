# P0.2 M1 DDL 设计与实现记录（已实现，仅隔离验证）

> AI 生成声明 / AI-Generated Notice：本文最初是 M1 设计草案；2026-12-02 经用户 AP-07-M1 批准，已实现为 `migrations/013_work_document_version.sql` 并在本机隔离集群验证（`D:\loregraph-pg-acceptance`，127.0.0.1:55432）。M2–M6 后续已实现为 `014`–`018`（见 `M2_M6_ACCEPTANCE_20261202.md`）；本文只记录 M1。**未连接生产/staging**。设计示意（§3）与最终 DDL 的差异见 §9。

## 1. 目标与边界

**目标：** 为契约中的 Work / Document / SourceVersion / Chapter / Span / Evidence 及纠错链路提供 PostgreSQL 落点，使 P1 垂直切片可以开始。

**M1 范围：**

- `source.document` 新建；
- `source.source_version` 增文档/父版本/来源/规范化/状态字段；
- `source.chapter_version` 新建（同一章在不同版本中的文本定位）；
- `source.span`、`evidence.evidence` 增 `contract_id` 与引文字段；
- `governance.change_request`、`governance.change_set` 新建；
- `knowledge.interpretation` 新建；
- 新增 `contract` schema 与只读适配视图（最小集）。

**M1 不做：**

- 不重命名/删除 `source.novel`、`source.chapter`、`knowledge.*` 既有表；
- 不做 RKS/读者视图（冻结可选）；
- 不做全文检索/向量索引；
- 不做多用户协作、权限系统；
- 不改 `migrations/001–012`；
- 设计阶段不执行 SQL；2026-12-02 仅按 AP-07-M1 在隔离库执行 `013_work_document_version.sql`。

**与既有事实的冲突处理：** `source.chapter` 是“作品内稳定章节身份”，没有版本维度；契约 Chapter 需要 `version_id`。因此 M1 新增 `source.chapter_version`，不把 `version_id` 硬塞进既有 `source.chapter`。

## 2. 契约对象 → 关系映射

| 契约对象 | 现状 | M1 动作 |
|---|---|---|
| Work | `source.novel` | 增 `contract_id`；用 `contract.v_work` 适配标题/作者/语言/`recorded_at`；不重命名 |
| Document | 无 | 新建 `source.document` |
| SourceVersion | `source.source_version` | 增 `document_id`、`parent_version_id`、`contract_id`、`raw_ref`、`normalization_version`、`change_reason`、`created_by` |
| Chapter | `source.chapter`（作品级） | 保留；新建 `source.chapter_version` 承载版本级章序/字符范围/内容哈希 |
| Span | `source.span` | 增 `contract_id`；保留 `start_offset/end_offset` |
| Evidence | `evidence.evidence` | 增 `contract_id`、`quote`、`validation_status`、`validated_at` |
| Entity / Assertion / Event | `knowledge.*` | M2 再补 `contract_id` 与契约字段适配；M1 只读视图可先返回现有列 |
| Interpretation | 无 | 新建 `knowledge.interpretation` |
| Alignment | `evidence.version_span_map` | M2 做章/段级契约视图；M1 不扩表 |
| ChangeRequest / ChangeSet | 无（仅有 candidate/review/canonical） | 新建 `governance.change_request` / `governance.change_set` |
| ExtractionRun | `runtime.processing_run` | M6 增 `prompt_hash/schema_version/params`；M1 用适配视图 |
| ChangeCursor | 无 | 不建表；M4 用 `change_set.seq` 生成只读游标视图 |

> 说明：M1 的目标是“可写入、可回滚、可验收”的最小闭环，不追求一次覆盖 16 类对象。Entity/Assertion/Event 的 `contract_id` 在 M2 与知识写入路径一起做，避免 M1 同时改治理与抽取。

## 3. DDL 示意（非完整脚本）

以下 SQL 仅表达约束与关系，**不要直接执行**；正式迁移需补 `IF NOT EXISTS`、权限、注释、回滚脚本与验证。

### 3.1 通用约定

```sql
CREATE SCHEMA IF NOT EXISTS contract;

-- 契约 ID：前缀 + 稳定业务键；只允许 ASCII 字母/数字/下划线/连字符。
-- 正式实现应使用 immutable 函数并在所有契约表统一调用。
CREATE OR REPLACE FUNCTION contract.lg_make_id(p_prefix text, p_raw text)
RETURNS text LANGUAGE sql IMMUTABLE AS $$
  SELECT p_prefix || '_' || regexp_replace(p_raw, '[^A-Za-z0-9_-]', '', 'g')
$$;

-- 示例检查：contract_id 必须匹配契约 ID 正则
-- CHECK (contract_id ~ '^(wrk|doc|ver|chp|spn|evd|ent|asr|evt|col|aln|int|chg|crq|run|cur)_[A-Za-z0-9][A-Za-z0-9_-]*$')
```

### 3.2 Work 适配（不重命名）

```sql
ALTER TABLE source.novel
  ADD COLUMN IF NOT EXISTS contract_id text;

-- 回填：优先使用已有 novel_id；不合法时改用 'wrk_' || md5(novel_id)。
UPDATE source.novel
   SET contract_id = 'wrk_' || regexp_replace(novel_id, '[^A-Za-z0-9_-]', '', 'g')
 WHERE contract_id IS NULL;

CREATE UNIQUE INDEX IF NOT EXISTS novel_contract_id_uq ON source.novel(contract_id);
```

### 3.3 Document

```sql
CREATE TABLE IF NOT EXISTS source.document (
  document_id     uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  contract_id     text NOT NULL UNIQUE,
  work_id         text NOT NULL REFERENCES source.novel(novel_id),
  title           text NOT NULL,
  doc_type        text NOT NULL DEFAULT 'book'
                  CHECK (doc_type IN ('book','chapter','letter','note','other')),
  language        text,
  status          text NOT NULL DEFAULT 'active'
                  CHECK (status IN ('active','archived')),
  created_at      timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS document_work_idx ON source.document(work_id, status);
```

### 3.4 SourceVersion 扩展

```sql
ALTER TABLE source.source_version
  ADD COLUMN IF NOT EXISTS document_id uuid REFERENCES source.document(document_id),
  ADD COLUMN IF NOT EXISTS parent_version_id uuid REFERENCES source.source_version(version_id),
  ADD COLUMN IF NOT EXISTS contract_id text,
  ADD COLUMN IF NOT EXISTS raw_ref text,
  ADD COLUMN IF NOT EXISTS normalization_version text NOT NULL DEFAULT 'N-1',
  ADD COLUMN IF NOT EXISTS change_reason text,
  ADD COLUMN IF NOT EXISTS created_by text;

-- 回填：每部 novel 建一个默认 Document，再把该 novel 的版本指向它。
INSERT INTO source.document (contract_id, work_id, title, doc_type)
SELECT 'doc_' || regexp_replace(n.novel_id, '[^A-Za-z0-9_-]', '', 'g'), n.novel_id, n.title, 'book'
  FROM source.novel n
 WHERE NOT EXISTS (SELECT 1 FROM source.document d WHERE d.work_id = n.novel_id);

UPDATE source.source_version v
   SET document_id = d.document_id
  FROM source.document d
 WHERE v.document_id IS NULL AND d.work_id = v.novel_id;

-- 回填 contract_id 后再加 NOT NULL/UNIQUE（正式脚本分步执行）
UPDATE source.source_version
   SET contract_id = 'ver_' || replace(version_id::text, '-', '')
 WHERE contract_id IS NULL;

CREATE UNIQUE INDEX IF NOT EXISTS source_version_contract_id_uq
  ON source.source_version(contract_id);

-- 每个 Document 只能有一个 active 版本；历史版本保留为 superseded/archived。
CREATE UNIQUE INDEX IF NOT EXISTS source_version_active_uq
  ON source.source_version(document_id) WHERE status = 'active';

-- 父链不得自指；跨 Document 的父链由触发器/应用层拒绝（M1 先加自指检查）。
ALTER TABLE source.source_version
  ADD CONSTRAINT source_version_parent_not_self
  CHECK (parent_version_id IS NULL OR parent_version_id <> version_id) NOT VALID;
```

### 3.5 ChapterVersion

```sql
CREATE TABLE IF NOT EXISTS source.chapter_version (
  chapter_version_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  contract_id        text NOT NULL UNIQUE,
  version_id         uuid NOT NULL REFERENCES source.source_version(version_id) ON DELETE CASCADE,
  chapter_id         uuid NOT NULL REFERENCES source.chapter(chapter_id),
  order_index        int NOT NULL,
  title              text,
  char_start         int,
  char_end           int,
  content_hash       text,
  status             text NOT NULL DEFAULT 'mapped'
                     CHECK (status IN ('mapped','unmapped','changed')),
  UNIQUE (version_id, chapter_id),
  UNIQUE (version_id, order_index),
  CHECK (char_start IS NULL OR char_end IS NULL OR char_end > char_start)
);
CREATE INDEX IF NOT EXISTS chapter_version_version_idx
  ON source.chapter_version(version_id, order_index);
```

### 3.6 Span / Evidence

```sql
ALTER TABLE source.span ADD COLUMN IF NOT EXISTS contract_id text;
UPDATE source.span
   SET contract_id = 'spn_' || replace(span_id::text, '-', '')
 WHERE contract_id IS NULL;
CREATE UNIQUE INDEX IF NOT EXISTS span_contract_id_uq ON source.span(contract_id);

ALTER TABLE evidence.evidence
  ADD COLUMN IF NOT EXISTS contract_id text,
  ADD COLUMN IF NOT EXISTS quote text,
  ADD COLUMN IF NOT EXISTS quote_hash text,
  ADD COLUMN IF NOT EXISTS validation_status text NOT NULL DEFAULT 'pending',
  ADD COLUMN IF NOT EXISTS validated_at timestamptz;

UPDATE evidence.evidence
   SET contract_id = 'evd_' || replace(evidence_id::text, '-', '')
 WHERE contract_id IS NULL;

ALTER TABLE evidence.evidence
  ADD CONSTRAINT evidence_validation_status_chk
  CHECK (validation_status IN ('valid','pending','invalid')) NOT VALID;
-- 旧记录无逐字引文：保持 pending，不得因回填失败而伪造 valid。
```

### 3.7 ChangeRequest / ChangeSet

```sql
CREATE TABLE IF NOT EXISTS governance.change_request (
  request_id   uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  contract_id  text NOT NULL UNIQUE,
  target_kind  text NOT NULL CHECK (target_kind IN
               ('entity','assertion','event','interpretation','alignment','document','source_version')),
  target_id    text NOT NULL,
  operation    text NOT NULL CHECK (operation IN ('correct','merge','split','add','remove')),
  proposed     jsonb NOT NULL,
  reason       text NOT NULL,
  status       text NOT NULL DEFAULT 'submitted'
               CHECK (status IN ('draft','submitted','approved','rejected','applied','withdrawn')),
  requested_by text,
  created_at   timestamptz NOT NULL DEFAULT now(),
  updated_at   timestamptz NOT NULL DEFAULT now(),
  revision     int NOT NULL DEFAULT 1 CHECK (revision >= 1)
);
CREATE INDEX IF NOT EXISTS change_request_target_idx
  ON governance.change_request(target_kind, target_id, status);

CREATE TABLE IF NOT EXISTS governance.change_set (
  change_id     uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  contract_id   text NOT NULL UNIQUE,
  seq           bigint GENERATED ALWAYS AS IDENTITY UNIQUE,
  request_id    uuid REFERENCES governance.change_request(request_id),
  target_kind   text NOT NULL,
  target_id     text NOT NULL,
  before        jsonb,
  after         jsonb NOT NULL,
  status        text NOT NULL DEFAULT 'applied'
                CHECK (status IN ('applied','rolled_back')),
  applied_by    text,
  applied_at    timestamptz NOT NULL DEFAULT now(),
  revision      int NOT NULL DEFAULT 1 CHECK (revision >= 1),
  rollback_of   uuid REFERENCES governance.change_set(change_id)
);
CREATE INDEX IF NOT EXISTS change_set_seq_idx ON governance.change_set(seq);
CREATE INDEX IF NOT EXISTS change_set_target_idx ON governance.change_set(target_kind, target_id);
```

> `seq` 用 identity 保证单调分配；对外游标只读，不暴露“下一个值”的写权限。ChangeSet 的 `seq` 在回滚时也不删除/复用。

### 3.8 Interpretation

```sql
CREATE TABLE IF NOT EXISTS knowledge.interpretation (
  interpretation_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  contract_id       text NOT NULL UNIQUE,
  work_id           text NOT NULL REFERENCES source.novel(novel_id),
  claim             text NOT NULL,
  about_refs        text[] NOT NULL DEFAULT '{}',
  evidence_ids      uuid[] NOT NULL DEFAULT '{}',
  confidence        text NOT NULL CHECK (confidence IN ('low','medium','high')),
  provenance        text NOT NULL CHECK (provenance IN ('human','model','import')),
  status            text NOT NULL DEFAULT 'candidate'
                    CHECK (status IN ('candidate','accepted','rejected','superseded')),
  revision          int NOT NULL DEFAULT 1 CHECK (revision >= 1),
  created_at        timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS interpretation_work_idx ON knowledge.interpretation(work_id, status);
```

### 3.9 只读适配视图（M1 最小）

```sql
CREATE OR REPLACE VIEW contract.v_work AS
SELECT contract_id,
       title,
       metadata->>'author'   AS author,
       metadata->>'language' AS language,
       created_at            AS recorded_at
  FROM source.novel
 WHERE contract_id IS NOT NULL;
-- 其余对象视图在 M4 统一生成；M1 只做 Work/Document/Version/ChapterVersion/Evidence 五类。
```

> 视图必须显式列字段，避免 `SELECT *` 随表结构漂移；契约导出走这些视图，不直接暴露内部表。

## 4. 回填顺序（幂等）

1. 备份/快照 + 记录行数/哈希；
2. 建 `contract` schema、`source.document`、`source.chapter_version`、`governance.*`、`knowledge.interpretation`；
3. 加可空列与索引；
4. 每 novel 建默认 Document（跳过已存在）；
5. 回填 `source_version.document_id`；
5b. **active 唯一性预清理**：每个 Document 只保留一条 `status='active'`（按 `version_no` 最大或用户确认的版本），其余改 `superseded`；此步必须先在隔离克隆上输出清单并由用户确认，禁止静默选择；
6. 回填各表 `contract_id`（冲突时报错，不覆盖）；
7. 回填 `chapter_version`：能定位的标 `mapped`，不能定位的标 `unmapped` 且范围留空；
8. 旧 evidence 引文不伪造，标 `pending`；能由脚本逐字校验的再升 `valid`；
9. 加 `NOT NULL`/唯一索引/`NOT VALID` 约束，再单独 `VALIDATE CONSTRAINT`；
10. 重跑计数、父链、active 唯一、ID 正则、证据哈希校验。

## 5. 回滚

- 仅在隔离环境、迁移前快照可用时执行；
- 先删视图/新表，再删新增列；不得删既有表/历史数据；
- 回滚后跑 `migrations/001–012` 回归（N4-01/N5-01/N5-02/N6-01/N6-02）；
- 回滚脚本与正向脚本同批评审，禁止“只写正向”。

## 6. 验收矩阵（M1）

| ID | 检查 | 期望 | 对应契约/验收 |
|---|---|---|---|
| M1-V1 | 在全新隔离库执行 001–012 + M1 | exit 0；无 error | 迁移基线 |
| M1-V2 | M1 重复执行 | 不重复建对象/不重复回填 | 幂等 |
| M1-V3 | 行数与 `contract_id` 空值 | 0 空 `contract_id`；Document 数=novel 数 | 回填 |
| M1-V4 | 每 Document active 版本 | 最多 1 条；冲突插入失败 | T1/T8 |
| M1-V5 | `parent_version_id` 自指/跨文档 | 自指被拒；跨文档由触发器拒绝 | 版本链 |
| M1-V6 | Evidence 错误引文 | `validation_status` 不得为 valid | T6 |
| M1-V7 | ChangeRequest→ChangeSet | 一条请求最多一条 applied；回滚留 before/after | T3 |
| M1-V8 | 旧数据回归 | N4/N5/N6 测试不破坏 | RKS 冻结 |

## 7. AP-07 申请前置（已按 AP-07-M1 满足）

- [x] 用户批准 N1/ADR 修订（G-01/G-02/G-03；2026-12-02）；
- [x] G-04 契约冻结 v1.0.0（D-C01…D-C05 已裁定）；
- [x] 本草案评审并转成 `migrations/013_work_document_version.sql`；
- [x] 隔离集群路径/端口确认：`D:\loregraph-pg-acceptance\data`，127.0.0.1:55432；
- [x] 迁移前快照/回滚演练：本轮为新建空集群，无生产数据；回滚以删新增对象为准（§5）；
- [x] 明确 QA 限制：无独立 QA，结论为 Lead 复核（G-09 缺失）。

## 8. 已裁定项（原未决）

- D-C01=C：`source_version` 增 `content`/`content_policy`；默认 `ref_only`，授权文本 `stored_authorized`；
- D-C03=A：`chapter_version` 仅章级；不建 token/段表；
- D-C05=A：JSONL 先行；M1 视图仅作只读适配；
- `source.source_version.content_hash` 全局 UNIQUE **已删除**，改为非唯一 `(document_id, content_hash)` 索引；跨作品同文不再冲突。

## 9. 实现记录（2026-12-02）

**文件：** `migrations/013_work_document_version.sql`（单文件、`BEGIN/COMMIT`、可重复执行；未改 001–012）。

**实现与 §3 示意的关键差异：**

1. `change_set.seq` 不用 identity，改为 `governance.change_sequence` 单行 + `next_change_seq()` 行锁；`BEFORE INSERT` 触发器统一赋值，保证分配顺序=提交可见顺序（D-C04）；
2. `source_version` 增加 `char_count/content/content_policy` 与内容授权 CHECK；
3. 增加 `contract.v_document`、`v_source_version`、`v_chapter_version`、`v_evidence`（不只 `v_work`）；
4. active 唯一性预清理按 `created_at DESC, version_id DESC` 保留最新；迁移不删除任何行；
5. `contract.make_id` 对原始键做短 slug + md5 后缀，避免仅清洗后碰撞。

**执行（隔离库，命令可复现）：**

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\harness\pg_local_acceptance.ps1 -Action init
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\harness\pg_local_acceptance.ps1 -Action start
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\harness\apply_migrations.ps1 -Database postgres
$env:PGPASSWORD=(Get-Content 'D:\loregraph-pg-acceptance\pw.txt' -Raw).Trim()
& 'C:\Program Files\PostgreSQL\18\bin\psql.exe' -h 127.0.0.1 -p 55432 -U loregraph -d postgres -w -v ON_ERROR_STOP=1 -f tests\pg\M1-01.sql
```

**结果：**

- `apply_migrations.ps1`：APPLY 001…013，`MIGRATIONS_OK`（VERIFIED，exit 0）；
- `tests/pg/M1-01.sql`：`M1_ACCEPTANCE_OK`；works=2/documents=2/versions=2/evidence=1/sequence_last=2；覆盖默认 Document、contract_id、跨作品同哈希、active 唯一、`ref_only` 内容拒绝、seq 连续、视图；
- 重复执行 013：exit 0（幂等，VERIFIED）；
- 旧库夹具 `M1-02_legacy_setup.sql` → 013 → `M1-02_verify.sql`：`M1_LEGACY_OK`（默认 Document、重复 active 预清理、旧 evidence 保持 quote NULL/pending）；
- 未验证：并发 ChangeSet 提交顺序（单会话仅验证 seq 连续/触发器和结构）、跨 Document 父链拒绝（仅有自指 CHECK）、M2–M6（已由 `014`–`018` 单独实现/验证）、生产/staging、独立 QA。

**状态：** IMPLEMENTED + 隔离 DB 验证（VERIFIED 范围内的命令/退出码见上）；**未提交，未推送**。
