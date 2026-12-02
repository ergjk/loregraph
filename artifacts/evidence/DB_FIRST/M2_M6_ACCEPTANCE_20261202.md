# DB-first M2–M6 隔离验收证据（2026-12-02）

> AI 生成声明 / AI-Generated Notice：本文件由 AI 代理在用户授权下生成，记录本机隔离 PostgreSQL 的迁移与 SQL 验收结果；不构成生产、质量或独立 QA 验收。

## 1. 目标与授权

- 目标：实现 DB-first 迁移批次 M2–M6（014–018），并在本机隔离 PostgreSQL 18.6 上执行正向/负向/幂等验收。
- 用户授权（2026-12-02）："需要授权的，你研究后可以直接执行"。
- 范围：仅 `127.0.0.1:55432` 的本机隔离集群；不连接生产/staging；不写 Legacy。
- 环境：Windows + PowerShell 7；PostgreSQL 18.6（原生，非 Docker）；Python 3.14.7；集群数据目录 `D:\loregraph-pg-acceptance\data`。

## 2. 迁移文件

| 迁移 | 内容 | 字节/行 | SHA256 |
|---|---|---:|---|
| `migrations/014_version_alignment.sql` | 通用 contract ID 触发器、`source.version_alignment`、mapping 校验、`contract.v_alignment` | 5,563 / 132 | `E0EAA910…9E6F62` |
| `migrations/015_correction_workflow.sql` | CR 扩展、review 表、prepare/review/apply/rollback 函数 | 8,272 / 234 | `E681CF72…D3C17D496` |
| `migrations/016_contract_views.sql` | `source_version.change_seq` 共享序号、`contract.v_changeset`、`contract.read_changes` | 3,471 / 101 | `0AF0CB9A…E78E30C29` |
| `migrations/017_evidence_quote.sql` | 引文切片/hash 校验函数、evidence 触发器 | 2,504 / 81 | `078E5146…25EDE2E11E` |
| `migrations/018_extraction_run_versions.sql` | processing_run 版本字段、`runtime.mark_run_finished`、`contract.v_extraction_run` | 2,484 / 67 | `FFEC27D2…AF061C2699` |

## 3. 执行记录

### 3.1 现有隔离库（`postgres`）

```text
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\harness\apply_migrations.ps1 -Database postgres
APPLY 014_version_alignment.sql
APPLY 015_correction_workflow.sql
APPLY 016_contract_views.sql
APPLY 017_evidence_quote.sql
APPLY 018_extraction_run_versions.sql
MIGRATIONS_OK
exit 0
```

### 3.2 迁移验收（`postgres`）

```text
psql -h 127.0.0.1 -p 55432 -U loregraph -d postgres -v ON_ERROR_STOP=1 -f .\tests\pg\M1-01.sql
M1_ACCEPTANCE_OK works=2 documents=2 versions=2 evidence=1 sequence_last=4
exit 0

psql ... -f .\tests\pg\M2-01.sql  -> NOTICE: M2_ACCEPTANCE_OK ...; exit 0
psql ... -f .\tests\pg\M3-01.sql  -> NOTICE: M3_ACCEPTANCE_OK ...; exit 0
psql ... -f .\tests\pg\M4-01.sql  -> NOTICE: M4_ACCEPTANCE_OK cursor_next=2 v2_seq=3; exit 0
psql ... -f .\tests\pg\M5-01.sql  -> NOTICE: M5_ACCEPTANCE_OK valid_and_pending_checks; exit 0
psql ... -f .\tests\pg\M6-01.sql  -> NOTICE: M6_ACCEPTANCE_OK ...; exit 0
```

测试脚本均为单事务并把结果 `ROLLBACK`；不留下夹具数据。

### 3.3 全新库从零安装（`lg_m1m6_fresh`）

```text
psql ... -c "CREATE DATABASE lg_m1m6_fresh;"
apply_migrations.ps1 -Database lg_m1m6_fresh
APPLY 001_runtime.sql ... APPLY 018_extraction_run_versions.sql
MIGRATIONS_OK
exit 0

M1-01 ... M6-01 全部 exit 0
schema_migration = 18 rows, max version = 018
```

再次执行同一 `apply_migrations.ps1 -Database lg_m1m6_fresh` 仍 `MIGRATIONS_OK`、exit 0；001–007 按脚本顺序重放，均由 SQL 的 `IF NOT EXISTS` 保持幂等，008–018 由 ledger 跳过。

## 4. 验收覆盖

| 批次 | 覆盖 |
|---|---|
| M2 | 自动 `aln_` ID、active 对齐唯一、from=to 拒绝、非法 mapping/status 拒绝、`contract.v_alignment` 可读 |
| M3 | CR 提交→review→apply→rollback；重复 apply/重复 review 拒绝；旧 status 拒绝；CR/CS/review 自动 ID |
| M4 | ChangeSet + SourceVersion 共用 seq；全量/增量读取；重放不丢；`next_cursor` 为已见最大 seq |
| M5 | 正确 quote→valid；错误切片/错误 hash/跨版本→异常；ref-only→pending |
| M6 | 运行版本/prompt/schema/params/token_usage 写入；DONE/BLOCKED 映射；legacy 无版本行排除 |

## 5. 限制与未验证

- `NOT_RUN`：M1 回滚演练（删新增对象后跑 001–012 回归）；M2–M6 回滚脚本/演练。
- `NOT_RUN`：并发 ChangeSet 提交序实测；跨 Document 父链拒绝；真实 app 写入路径。
- `NOT_RUN`：独立 QA（G-09 缺失）；生产/staging 验收。
- 测试只证明隔离库行为，不等同产品质量或完整 API 验收。
- 脚本以 psql 退出码与 `ON_ERROR_STOP=1` 判定；未做 SQL 注入/权限边界测试。

## 6. 结论

- 迁移 014–018 在隔离库可应用；M1–M6 验收脚本全部 exit 0；全新库 001–018 可一次安装。
- 状态：`IMPLEMENTED` + `DB_ACCEPTED`（仅本机隔离范围）；不是 `ACCEPTED`，不是生产验收。
