# BL-027 父 Document 数据库约束（P1 隔离库）

**日期：** 2026-12-03（Asia/Shanghai）
**范围：** 本机隔离 PostgreSQL 18.6（127.0.0.1:55432，用户 `loregraph`）。
**授权：** 用户 2026-12-02“需要授权的，你研究后可以直接执行”；2026-12-03 6 小时任务与“接着往下，把剩余任务完成”。
**不包含：** 生产/staging、迁移 down、并发父链修改、UI/API、独立 QA。

## 1. 缺口

`src/loregraph/p1_import.py` 的 `_assert_parent_document` 已在应用层拒绝跨 Document 的 `parent_version_id`，但直接 SQL 仍可插入跨 Document 父链。QA 与代码审查都把“数据库层一致性”列为 BL-027 的残留缺口。

## 2. 实现

`migrations/019_parent_document_guard.sql`：

- `source.ensure_parent_same_document()`：
  - `parent_version_id IS NULL` → 允许；
  - 自父 → `check_violation`；
  - 父不存在 → `foreign_key_violation`；
  - 父的 `document_id` 与新版本不同 → `check_violation`。
- `source_version_parent_same_document`：`BEFORE INSERT OR UPDATE OF parent_version_id, document_id` 触发器。
- 幂等：`CREATE OR REPLACE FUNCTION` + `DROP TRIGGER IF EXISTS`。

## 3. 验证

环境变量 `PGPASSWORD` 从 `D:\loregraph-pg-acceptance\pw.txt` 读取，未写入本文件。

```powershell
# 现有 P1 库
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\harness\apply_migrations.ps1 -Database lg_p1_align
# APPLY 019_parent_document_guard.sql; MIGRATIONS_OK; exit 0

# 全新库 001→019
dropdb --if-exists --force lg_p1_guard_fresh
createdb lg_p1_guard_fresh
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\harness\apply_migrations.ps1 -Database lg_p1_guard_fresh
# APPLY 001…019; MIGRATIONS_OK; exit 0

# 三类库分别执行
psql -d lg_p1_align -v ON_ERROR_STOP=1 -f tests\pg\P1-02_parent_guard.sql
psql -d lg_p1_guard_fresh -v ON_ERROR_STOP=1 -f tests\pg\P1-02_parent_guard.sql
psql -d lg_p1_20261203 -v ON_ERROR_STOP=1 -f tests\pg\P1-02_parent_guard.sql
# 均：NOTICE P1_PARENT_GUARD_OK；exit 0
```

测试覆盖：跨 Document 父链拒绝、同 Document 父链成功、自父拒绝、父不存在拒绝；事务内 `ROLLBACK`，不污染库。

回归：

```text
P1-01_correction_alignment.sql → P1_ACCEPTANCE_OK；exit 0
python -m unittest discover -s tests\unit -q → 63 tests OK；exit 0
```

## 4. 结论

- `VERIFIED`（隔离库、数据库层约束）：跨 Document 父链在直接 SQL 下也会被拒绝；应用层与数据库层一致。
- 019 可从零安装，现有 P1 库应用后 P1-01 与父链测试均通过。
- 未验证：父链并发修改、父版本删除/归档后的语义、迁移 down、生产/staging。
- 这补的是 BL-027 的“跨 Document DB 约束”项，不代表 BL-027 的 down/PITR/完整 QA 完成。

## 5. 文件

- `migrations/019_parent_document_guard.sql`（1,455 B / 52 行，SHA256 `731CE24DB4B57169740B813C28C858B76052FDB73A04A11278F1C04295FCD828`）
- `tests/pg/P1-02_parent_guard.sql`（2,912 B / 90 行，SHA256 `C48AA6C66C0B22EBA1DB9A2C3A24A7035512B622CD7BF04636B81D0AAFEE56E9`）
- 实施环境：PostgreSQL 18.6；Python 3.14.7；无新增依赖。
