# 本机隔离恢复 Runbook（DB-first）

- **状态：** VERIFIED 的范围仅限 2026-12-03 在本机隔离环境执行过的逻辑恢复、019/013–018 down、以及**独立 toy 集群上的单表 marker PITR 演练**；**不是生产恢复手册，也未在 LoreGraph schema/真实数据上验证 PITR**。
- **适用：** `D:\loregraph-next` 的本机隔离 PostgreSQL 18.6（`127.0.0.1:55432`），以及临时恢复集群。
- **不适用：** 生产、staging、跨机、云托管、未经批准的数据副本。
- **权威：** 具体执行以 `PROJECT_STATE.md` 与当次证据为准；本文件只汇总已验证步骤与边界。

## 1. 环境与前置

| 项 | 值 |
|---|---|
| 主隔离集群 | `D:\loregraph-pg-acceptance\data`，端口 `55432`，超级用户 `loregraph` |
| PG 二进制 | `C:\Program Files\PostgreSQL\18\bin` |
| 密码文件 | `D:\loregraph-pg-acceptance\pw.txt`（本地，已忽略；不得提交） |
| 备份/恢复根 | 建议 `%TEMP%\loregraph-recovery-<timestamp>`，用完删除 |
| 迁移 | `scripts\harness\apply_migrations.ps1 -Database <db>` |
| 逻辑备份 | `pg_dump -Fc` + 独立库 `pg_restore` |
| 物理 PITR | `pg_basebackup -X stream` + WAL 归档 + `recovery_target_time` |

**前置检查：**

```powershell
pg_isready -h 127.0.0.1 -p 55432
git status --short          # 恢复演练不得依赖未提交的业务改动
```

- 先确认目标库名与端口；**不得**把 `55432` 误写成生产端口。
- 恢复必须使用新库名/新数据目录；不得覆盖现有库。
- 任何 `dropdb`/删除目录前，先打印并人工确认绝对路径。

## 2. 选择恢复方式

| 场景 | 方式 | 已验证证据 |
|---|---|---|
| 单库逻辑损坏、需要保留其他库 | `pg_dump -Fc` → 新库 `pg_restore` | `BL_027C_RESTORE_DRILL_20261203.md`（计数 + 13 表内容哈希/序列/约束触发器） |
| 需要回到某个时间点、集群级 | 物理基础备份 + WAL 归档 + `recovery_target_time` | `BL_027E_PITR_20261203.md`（仅独立 toy 集群单表 marker 演练，未在 LoreGraph schema/数据上验证） |
| 迁移本身需要撤销（仅空白库） | 019 down 或 013–018 整体 down | `BL_027F_DOWN_20261203.md`、`BL_027G_DOWN_013_018_20261203.md` |
| 只验证 schema 可重装 | 临时库 001→019 + 验收 SQL | `M2_M6_ACCEPTANCE_20261202.md`、`tests/pg/P1-01_correction_alignment.sql`（`P1_ACCEPTANCE_OK`） |

**不要**把“逻辑恢复成功”当成 PITR/RTO/生产备份验收；两者证据不同。

## 3. 逻辑备份与恢复（已验证）

```powershell
$env:PGPASSWORD = (Get-Content 'D:\loregraph-pg-acceptance\pw.txt' -Raw).Trim()
$pg = 'C:\Program Files\PostgreSQL\18\bin'
$dump = Join-Path $env:TEMP 'loregraph-lg_p1_align.dump'
$restore = 'lg_p1_restore'

& "$pg\pg_dump.exe" -h 127.0.0.1 -p 55432 -U loregraph -Fc -d lg_p1_align -f $dump
& "$pg\dropdb.exe" -h 127.0.0.1 -p 55432 -U loregraph --if-exists --force $restore
& "$pg\createdb.exe" -h 127.0.0.1 -p 55432 -U loregraph $restore
& "$pg\pg_restore.exe" -h 127.0.0.1 -p 55432 -U loregraph -d $restore --no-owner --no-privileges $dump
```

**恢复后最小校验（只读）：**

```sql
SELECT count(*) FROM source.document;
SELECT count(*) FROM source.source_version;
SELECT count(*) FROM source.span;
SELECT count(*) FROM evidence.evidence WHERE validation_status = 'valid';
SELECT count(*) FROM knowledge.assertion;
SELECT count(*) FROM source.version_alignment WHERE status = 'active';
SELECT count(*) FROM governance.change_set;
```

2026-12-03 的实测基线（`lg_p1_align`）：`1 / 2 / 8 / 8 / 4 / 1 / 0`。计数一致后，再对 13 张核心表做逐行 `row_to_json` 聚合 md5 与序列/约束触发器比对（见证据 §5）；仅比计数不足以证明内容一致。

**清理：**

```powershell
& "$pg\dropdb.exe" -h 127.0.0.1 -p 55432 -U loregraph --if-exists --force $restore
Remove-Item $dump -Force
```

## 4. 物理 PITR（仅独立 toy 单表 marker 演练，已验证一次）

前置：独立数据目录（如 `D:\loregraph-pg-pitr`）、独立端口（如 `55434`/`55435`）、WAL 归档目录；**不得**复用主集群目录。

高层步骤：

1. 在源集群启用 WAL 归档（`archive_mode=on`、`archive_command` 指向本地归档目录），`pg_basebackup -X stream` 到 `baseN`。
2. 记录目标时间（含时区），在源库写入可区分标记（例如 `(1,'before')`、`(2,'after')`），`pg_switch_wal()`。
3. 复制 `baseN` 为 `restoreN`；写 `postgresql.auto.conf`：
   - `restore_command = 'copy /Y "<archive>\%f" "%p"'`
   - `recovery_target_time = '<timestamp>'`
   - `recovery_target_inclusive = 'off'`
   - `recovery_target_action = 'promote'`
4. 预置所需 WAL 段到 `restoreN\pg_wal`（Windows `copy` 在目标存在时返回 0 文件，不能只依赖 `restore_command`），启动临时实例。
5. 校验：只能看到目标时间前的标记；日志出现 `archive recovery complete`；时间线切换。
6. 停止并删除临时实例与归档；保留证据。

**范围限制：** 2026-12-03 的演练是独立临时集群上的 `marker(id,note)` 单表 demo，未在 LoreGraph schema/真实数据上执行 PITR；不得据此承诺业务库可恢复到某个时间点。

**已知坑：**

- 目标 LSN 早于 backup 一致点 → `requested recovery stop point is before consistent recovery point`。
- LSN 落在段边界 → `recovery ended before configured recovery target was reached`。
- 只靠 Windows `copy` 的 `restore_command` 可能漏段；需预置。

## 5. 迁移 down/重装（仅空白库）

- `migrations/rollback/019_parent_document_guard_down.sql`：只撤销 019 guard，可重跑；重装 019 后 `P1_PARENT_GUARD_OK`。
- `migrations/rollback/013_018_down.sql`：按 019→018→…→013 整体卸载，**破坏性、不保全数据**；仅用于空白隔离库的 schema 可逆性验证。
- 不可把 down 当成“数据回滚”；数据恢复走逻辑备份/PITR。
- down 后需删除 013–019 的 `admin.schema_migration` 行再重装；脚本示例见 `tests/pg/BL-027_down_full.ps1`。

## 6. 证据与记录

每次演练至少记录：

- 时间、操作者、目标库/端口、命令、退出码；
- dump 大小/哈希、恢复库计数与内容哈希、序列值；
- 失败信息原文与处理；
- 清理结果（库/目录是否删除）；
- 未覆盖项（跨机、RTO、加密、权限、生产）。

证据目录：`artifacts/evidence/DB_FIRST/`。

## 7. 未建立的能力

- 自动备份调度、保留策略、异地副本、加密、密钥轮换。
- RPO/RTO 目标与实测。
- 生产权限/审计/审批流。
- 跨平台恢复与 PostgreSQL 大版本升级。
- 完整 G-09 独立 QA。

在这些建立前，本 runbook 只能作为本机隔离演练记录，不能对外承诺恢复能力。
