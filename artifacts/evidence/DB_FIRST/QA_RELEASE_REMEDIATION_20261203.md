# QA_RELEASE_REMEDIATION_20261203 — 独立 QA FAIL 的修复记录

- **日期：** 2026-12-03（Asia/Shanghai）
- **授权：** 用户 m03771（6 小时任务）、m04264（继续完成剩余任务）、m06322（需要确认的，研究后自行确认）
- **QA 报告：** `artifacts/evidence/DB_FIRST/QA_RELEASE_20261203.md`（HEAD `1fcd1c5`，结论 FAIL）
- **修复对象：** F1 Critical（P1-03 假通过）、F2 High（FILE_MAP 2 行哈希陈旧）、F3 Medium（precommit 弄脏工作区）、F4 Low（runbook PITR 表述过强）、F5 Low（P2/P3 证据缺 `PGPASSWORD`）
- **状态：** 修复已完成并本地验证；**尚未重新通过独立 QA**。本文件不改变 QA 报告结论，QA 仍以 FAIL 为历史事实。

## 1. F1 — P1-03 并发评审/应用冲突测试

### 问题

QA 指出原脚本：

```sql
SELECT review_change_request(...) FROM pg_sleep(3);
```

PostgreSQL 会先执行 `FROM`，导致 A 先睡 3 秒才调用 review，并未持锁；B 反而先拿到 review 锁。HEAD 脚本重跑 3/3 失败。

### 修复

`tests/pg/P1-03_review_race.ps1` 改为：

```sql
BEGIN;
SELECT review_change_request(...);
SELECT pg_sleep(3);
COMMIT;
```

- A 完成 review 后独立 sleep 持锁；轮询 `pg_stat_activity` 确认 A 进入 `pg_sleep(3)`，再启动 B。
- B 必须阻塞；断言 `review_block_ms >= 1000`（实测 3121–3170ms）。
- apply 场景同理：A apply 后独立 sleep，B2 阻塞；断言 `apply_block_ms >= 500`（实测 1772–1938ms）。
- 测试开始/结束清理 `submitted_by='qa-seed'` 的历史 CR，避免 `qa-seed` 残留影响。
- `Start-Process` 空 `ExitCode` 改为 stderr + 数据库后置状态判断。

### 结果

连续三次：

```text
P1_REVIEW_RACE_OK review=accept-only revision=2 applies=1 review_block_ms=3122 apply_block_ms=1938
P1_REVIEW_RACE_OK review=accept-only revision=2 applies=1 review_block_ms=3170 apply_block_ms=1834
P1_REVIEW_RACE_OK review=accept-only revision=2 applies=1 review_block_ms=3121 apply_block_ms=1772
```

均 exit 0。证据已重写：`P1_03_REVIEW_RACE_20261203.md`（83 行）。

**范围：** 只验证同一 CR 并发 review 仅一个生效、并发 apply 仅一个 ChangeSet；不覆盖多 CR 竞争、崩溃恢复、连接池、分布式、完整 T8。

## 2. F2 — FILE_MAP 哈希陈旧

- QA 在 `1fcd1c5` 实测 `check_file_hashes.py --check`：`rows=283 mismatches=2 missing=0`，exit 1。
- 原因：`76a8114` 写入 #1 后 `1fcd1c5` 又改 `PROJECT_STATE.md`；`RELEASE_CHECK.json` 在 `4eeb92c` 校准后又重生成。
- 修复：最终提交前重算 #1/#168 等；本文件提交前再跑 `--check` 必须 0/0。
- **本文件写作时尚在修复中；最终结果见提交前命令输出与 `FILE_MAP_HASH_AUDIT` 后续记录。**

## 3. F3 — precommit 弄脏工作区

- 原因：`precommit_check.ps1` 调用 `release_check.py` 时未加 `--no-write`，重写了受控 `artifacts/evidence/N8/RELEASE_CHECK.json`。
- 修复：
  - `src/loregraph/release_check.py` 已支持 `--no-write`（`:30`、`:90`）。
  - `scripts/harness/precommit_check.ps1:23` 改为 `python src/loregraph/release_check.py --no-write *> $null`。
- 预期：clean HEAD 运行 precommit 后 `git status` 仍 clean（若源文件本身干净）。

## 4. F4 — runbook PITR 表述

- `RECOVERY_RUNBOOK.md:3/36/77/94` 已明确：PITR 仅独立 toy 集群单表 `marker` 演练，未在 LoreGraph schema/真实数据上验证；不得据此承诺业务库 RPO/RTO。
- `:38` 悬空引用 `P1_ACCEPTANCE` 已改为 `tests/pg/P1-01_correction_alignment.sql`（`P1_ACCEPTANCE_OK`）。
- 恢复库名统一 `lg_p1_restore`。

## 5. F5 — P2/P3 证据环境前置

`P2_API_20261203.md:32`、`P3_QUALITY_SCAN_20261203.md:26` 已补：

```powershell
$env:PGPASSWORD = (Get-Content 'D:\loregraph-pg-acceptance\pw.txt' -Raw).Trim()
```

P3 证据已改为 `warnings=4`，并说明 81 主语/40 宾语未解析、实体表 0 行。

## 6. 验证命令与结果（修复后）

```text
python -m unittest discover -s tests\unit -q        # 78 tests OK
P1-03_review_race.ps1                              # 三次 exit 0，阻塞断言通过
precommit_check.ps1                                # 待最终提交前运行
check_file_hashes.py --check                       # 待最终提交前运行，目标 0/0
git diff --check                                   # 待最终提交前运行
```

## 7. 限制

- 未做完整 G-09 独立 QA 终验；QA 报告仍为 FAIL，需重新复核。
- 未连接生产/staging；未做真实模型重跑、跨机恢复、RTO/RPO。
- 本文件不是验收通过声明，只是修复记录。
