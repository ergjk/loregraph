# 独立 QA 复核 — LoreGraph Next（2026-12-03 / HEAD `1fcd1c5`）

- **复核者：** fresh independent QA（未参与本次实现；只读复核）
- **时间：** 2026-12-03 21:58–22:10（Asia/Shanghai）
- **仓库：** `D:\loregraph-next`
- **对象：** HEAD `1fcd1c5`（`1fcd1c54f285f7e4c2a5441b426d948aa1022187`，2026-12-03 21:57:46 +0800）
- **结论：** **FAIL**

> 结论只针对“仓库当前状态是否支持其 2026-12-03 的完成声明”。机械门禁（78 单测、precommit、P2/P3 脚本）通过；但 **P1-03 并发证据不成立**，且 **FILE_MAP 哈希门禁在 HEAD 实际失败**。两项都属于被声明为 `VERIFIED`/`DONE` 的核心事实，不能以 `PASS WITH ISSUES` 放过。

## 0. 工作区完整性说明（重要）

- 复核开始时（21:58）`git status --short` 为 clean，HEAD = `1fcd1c5`。
- 复核过程中（约 22:07:39 起），**另一个执行者**先后修改了 `tests/pg/P1-03_review_race.ps1`、`scripts/harness/precommit_check.ps1`、`src/loregraph/release_check.py`（均未提交）。**本复核未修改这些文件**，也未执行 commit/push。HEAD 始终为 `1fcd1c5`，origin/main 未变。
- 本报告写入时（约 22:10），外部执行者已在工作区对 F1/F3 做了响应性修改（P1-03 拆分为 review 后单独 sleep、增加 B 阻塞毫秒断言；precommit 改为 `release_check.py --no-write`），但**均未提交、未经本复核验收**。本报告判定仍针对 HEAD `1fcd1c5`；若 HEAD 变化，本报告失效，需重新复核。
- 因此：本报告的 P1-03 判定以 **HEAD blob** 为准（`git cat-file blob HEAD:tests/pg/P1-03_review_race.ps1` SHA256 = `A680E7AB327CA12922162E9D035093D255982243F337704D8D30F7D521C067D7`，5,690 B）。22:07 之后工作区里的新版本不属于 HEAD，未纳入 HEAD 结论；提交后需重新复核。
- 本报告写入时工作区有 3 个外部未提交修改 + 本报告（新增）：`M scripts/harness/precommit_check.ps1`、`M src/loregraph/release_check.py`、`M tests/pg/P1-03_review_race.ps1`、`?? artifacts/evidence/DB_FIRST/QA_RELEASE_20261203.md`。

## 1. 检查表

| # | 检查 | 命令（摘要） | 退出 | 实际观察 | 文档声明 | 判定 |
|---|---|---|---|---|---|---|
| 1 | Git 状态/HEAD/远端 | `git status --short`; `git rev-parse --short HEAD`; `git ls-remote origin refs/heads/main` | 0 | 起始 clean；HEAD `1fcd1c5`；origin/main `1fcd1c5…`（一致） | `PROJECT_STATE.md:24`、`:36` 写 HEAD `76a8114` | **FAIL（状态陈述陈旧）** |
| 2 | 单元测试 | `python -m unittest discover -s tests\unit -q` | 0 | `Ran 78 tests in 1.052s` + `OK` | 78 单测（`PROJECT_STATE.md:7`、`:283`） | **PASS** |
| 3 | precommit | `powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\harness\precommit_check.ps1` | 0 | `registered=354 disk=361`、四项 OK、`dirty entries: 1`、`PRECOMMIT_OK` | 354/361，precommit PASS（`PROJECT_STATE.md:37`） | **PASS（但会弄脏工作区，见 F3）** |
| 4 | FILE_MAP 哈希 | `python scripts\harness\check_file_hashes.py --check --json` | **1** | `rows=283, mismatches=2, missing=0`；`#1`、`#168` | `TASKS.md:182`、`PROJECT_STATE.md:372`：校准后 0 不一致/0 缺失 | **FAIL** |
| 5 | 恢复 runbook 交叉核对 | 阅读 `docs/operations/RECOVERY_RUNBOOK.md` + 4 份证据 | — | 引用文件均存在；逻辑恢复/019 down/013–018 down 有对应证据；PITR 仅单表 toy 演练；`P1_ACCEPTANCE` 为悬空引用 | runbook 自述 VERIFIED（限本机隔离） | **PASS WITH ISSUES（F4）** |
| 6 | P1-03 并发测试（HEAD） | `powershell -NoProfile -ExecutionPolicy Bypass -File tests\pg\P1-03_review_race.ps1` ×3 | **1,1,1** | A 报 `not open (status=rejected)`；3/3 失败 | 证据 `P1_03_REVIEW_RACE_20261203.md:32-44`：两次 `P1_REVIEW_RACE_OK`、exit 0 | **FAIL** |
| 7a | FILE_MAP `#349–#354` 一致性 | 逐行与文件 SHA256/大小/行数比对 | 0 | 6 行哈希、大小、行数全部匹配 | 声明已登记 | **PASS** |
| 7b | HEAD/计数陈旧声明 | 交叉核对 `PROJECT_STATE.md`/`FILE_MAP.md` | — | `:24`/`:36` HEAD 陈旧；`#1`/`#168` 哈希陈旧；`#349/#350` 描述重复“两次通过”的假声明 | 状态应唯一权威 | **FAIL** |
| 8a | T-156 证据 | 存在性 + 声明核对 | — | 证据与脚本存在，但两次通过不可复现（同 #6） | `TASKS.md:181` DONE、两次 exit 0 | **FAIL** |
| 8b | T-157 证据 | 存在性 + 声明核对 | — | 审计文件存在；HEAD 当前 2 处不一致（同 #4） | `TASKS.md:182` DONE、0 不一致 | **FAIL** |
| 8c | T-158 证据 | 存在性 + 声明核对 | — | runbook 存在且边界基本诚实；PITR 范围需补注 | `TASKS.md:183` DONE | **PASS（F4 注记）** |
| S1 | P2 API 脚本（补充） | `tests\pg\P2-02_api.ps1`（设置 `PGPASSWORD` 后） | 0 | `P2_API_OK objects=8 pages=3 changes=2 contract=1.0.0` | `P2_API_20261203.md:31-33` 同 | **PASS（环境依赖，F5）** |
| S2 | P3 质量门禁（补充） | `tests\pg\P3-01_quality.ps1`；`quality_scan.py --database lg_p1_align --json` | 0 | `P3_QUALITY_OK assertions=81 orphans=77 warnings=4 strict_exit=1`；align `warnings=4` | `P3_QUALITY_SCAN_20261203.md:36-38`、`:60-67` 同 | **PASS** |
| S3 | P1-03 apply 不变量（补充） | 未单独执行 | — | 因 review 阶段抛错，apply 阶段未到达 | 声明“并发 apply 仅一个 ChangeSet” | **NOT_RUN** |

## 2. 发现（Findings）

### F1（Critical）P1-03 并发 review 测试在 HEAD 不成立，且证据中的“两次通过”不可复现

**证据强度与实际相反。** 脚本关键行：

- `tests/pg/P1-03_review_race.ps1:37`：
  ```sql
  BEGIN; SELECT governance.review_change_request('$requestId','accept','qa-a') FROM pg_sleep(3); COMMIT;
  ```
- 在 PostgreSQL 中，`FROM` 先于 target list 求值。实测：
  ```
  SELECT round(extract(epoch from (clock_timestamp() - statement_timestamp()))::numeric,2) FROM pg_sleep(3);
  → 3.01
  ```
  即 A 先睡 3 秒，**之后**才调用 `review_change_request`，并未在睡眠期间持有行锁。
- 脚本 `:39-45` 检测到 A 处于 `review_change_request` 活跃状态后，`:46` 仅等 300 ms 就让 B 执行 reject。B 先拿到行锁并提交，A 醒来后调用 review，得到 `not open (status=rejected)`；`:58` 抛错，测试退出 1。
- 实测 3 次（HEAD blob，`A680E7AB…`，22:00–22:03）：全部 `EXIT=1`，关键输出：
  ```
  P1_REVIEW_RACE_FAIL: A failed: psql:...a1.sql:1: ERROR:
  change request <uuid> is not open (status=rejected)
  ```
- 反向推断：只有当 B 在 A 提交**之后**才启动（没有并发）时，B 的 reject 也会报 `not open (status=accepted)`，脚本才会“通过”。这正是空洞通过（vacuous pass），不能证明并发不变量。

**与声明的冲突：**

- `artifacts/evidence/DB_FIRST/P1_03_REVIEW_RACE_20261203.md:6` 状态 `VERIFIED`；`:13-14` 声称验证“两个并发 review 只有一个生效、后到者被行锁阻塞”；`:32-44` 两次 `P1_REVIEW_RACE_OK review=accept-only revision=2 applies=1`；`:48-52` 的断言链明确写“A 先取得行锁并 `pg_sleep(3)`；B 被阻塞”——与脚本实际执行顺序相反。
- `TASKS.md:181`（T-156）据此标记 `DONE`。
- `PROJECT_STATE.md:7`、`:21`、`:371` 均据此写“P1-03 并发 review/apply 两次通过”。
- `FILE_MAP.md:409`（#349）写“两次 `P1_REVIEW_RACE_OK`”，`:410`（#350）写“两次 exit 0”。

**同时，apply 不变量也没有被证明。** 脚本 `:68-69` 的 A2 是“apply 后 `pg_sleep(2)`”，确实在持锁；但脚本没有断言 B2 被阻塞（只断言最终 count=1 和 B2 文本），且本次 review 阶段先失败，apply 阶段从未执行。因此“并发 apply 仅创建一个 ChangeSet”在我这次复核中是 **NOT_RUN**，不是 VERIFIED。

### F2（High）HEAD 的 FILE_MAP 哈希门禁实际失败，与“0 不一致”声明冲突

命令与结果：

```text
python scripts\harness\check_file_hashes.py --check --json
→ ok:false, rows:283, mismatches:2, missing:0   (exit 1)
```

| 行 | 文件 | 声明 SHA256 | 实际 SHA256 | 声明大小/行数 | 当前 |
|---|---|---|---|---|---|
| #1 | `PROJECT_STATE.md` | `C062C32E1B19F97FA88C07168E52929927F8E936D843F516DA464D624D1E285F` | `226295534F9C1BD6F067501D08C708948B22CC9A5E996C04D992E24C917F428F` | 57,952 B / 371 行 | 59,581 B / 373 行（worktree CRLF）；HEAD blob 59,208 B |
| #168 | `artifacts/evidence/N8/RELEASE_CHECK.json` | `C10547CE6EE1F5D7E5DE3ED4FBB63DA39D67BCF187A9A7395DA55F732E475458` | `D64BAACF2B6817406F000B84D63A83D828CAAB2499B4A92A8370524BFA09251E` | 1,152 B / 32 行 | 1,299 B（HEAD blob）；worktree 1,337 B |

说明：`check_file_hashes.py:58-63` 对工作区原始字节做 SHA256；HEAD blob 的哈希也分别不等于声明值（`PROJECT_STATE.md` = `10551634…`，`RELEASE_CHECK.json` = `A245343A…`），所以这不是单纯 CRLF 差异，而是**声明值对应的是更早的内容**。

**原因（可复现的时序）：**

- `PROJECT_STATE.md:31` 的 `#1` 行在提交 `76a8114` 中写入 `C062C32E…`；随后 `1fcd1c5` 又改了 `PROJECT_STATE.md`（HEAD blob 已变），但没有同步 `#1`。`PROJECT_STATE.md:24`/`:36` 的 HEAD 也停在 `76a8114`，`:286`/`:289` 的下一步仍写“对 `76a8114` 做独立只读 QA”。
- `RELEASE_CHECK.json` 的 `#168` 在 `4eeb92c` 校准；之后提交/运行再次生成该文件，`FILE_MAP.md:224` 未同步。
- 相关声明：`TASKS.md:182`（T-157）`DONE`“校准后 0 不一致/0 缺失”；`PROJECT_STATE.md:372` 同；`FILE_MAP_HASH_AUDIT_20261203.md:89` 的“校准后复验 0 不一致”只是当时点结论，不能作为 HEAD 当前事实。

**覆盖限制：** 脚本只解析带 SHA256 的 283 行（`check_file_hashes.py:25-27`、`:38-55`），FILE_MAP 共 354 行；大小/行数注释不校验（脚本 docstring 与审计 §5 已承认）。这不是本次 FAIL 的主因，但说明“哈希基线”覆盖不等于全表。

### F3（Medium）precommit 通过但会改写受版本控制的证据文件，制造“工作区不干净”

- `scripts/harness/precommit_check.ps1:22` 执行 `python src/loregraph/release_check.py`。
- `src/loregraph/release_check.py:30` 采集当前 `git status`、`:33` 采集 `git log -8`、`:34` 采集 tracked 数；`:89-90` 直接写 `artifacts/evidence/N8/RELEASE_CHECK.json`。
- 在 clean HEAD 上运行 precommit 后，该文件内容变化（git_status/git_log/tracked_files 更新），`git status` 出现 1 条修改；而 precommit 仍打印 `PRECOMMIT_OK`（`:28-31` 的 dirty 计数只是 INFO）。
- 这与 `PROJECT_STATE.md:36-37`“工作区 clean；precommit 2026-12-03 复跑”冲突；也使 F2 的 `#168` 在任何 precommit 后必然漂移。复核时我把该文件恢复为 HEAD 字节（CRLF）以保持工作区与初始一致；之后的外部修改见 §0。

### F4（Low）恢复 runbook 的 PITR 声明强于证据范围；另有一处悬空引用

- `docs/operations/RECOVERY_RUNBOOK.md:3` 把“物理 PITR”列入 VERIFIED；`:36` 用 `BL_027E_PITR_20261203.md` 支撑“集群级”恢复；`:77` 写“已验证一次”。
- 但 `BL_027E_PITR_20261203.md:9-13` 是独立 toy 集群（55434/55435），`:30` 建的是 `marker(id,note)` 单表，`:34` 只查询该表；并未在 LoreGraph schema/真实数据上演练 PITR。证据本身有“仅单次、不含跨机/RTO”的限制（`:18`、`:39`），runbook 的状态行却没有把“单表 marker 演练”这一关键范围写明。RPO/RTO 未建立这一点 runbook `:119-127` 已明确，不存在 RPO/RTO 过度声明。
- 悬空引用：`RECOVERY_RUNBOOK.md:38` 的 `P1_ACCEPTANCE` 不是文件（仓库无此文件；只有 marker `P1_ACCEPTANCE_OK`）。同处 `M2_M6_ACCEPTANCE_20261202.md` 存在。
- 命名漂移：`RECOVERY_RUNBOOK.md:48` 用 `lg_p1_restore_manual`，证据 BL_027C 用 `lg_p1_restore`/`lg_p1_restore2`；不影响结论，但应统一。

### F5（Low）P2/P3 证据里的命令不自包含（依赖 `PGPASSWORD`）

- 直接按证据命令跑（fresh shell，未导出密码）：
  - `tests\pg\P2-02_api.ps1` → `P2_API_FAIL: API did not start: … 503`，exit 1；
  - `tests\pg\P3-01_quality.ps1` → `QUALITY_SCAN_FAILED psql failed (2): … no password supplied`，exit 2。
- 按 runbook `:45` 从 `D:\loregraph-pg-acceptance\pw.txt` 导出 `PGPASSWORD` 后，两者均按证据通过（S1/S2）。`P2_API_20261203.md:27-33`、`P3_QUALITY_SCAN_20261203.md:36-38` 未写该前置条件，属于可复现性缺口，不是结果造假。

### F6（Info）数据库中有一条早于本次复核的遗留测试 CR

- `lg_p1_align` 存在 `governance.change_request`：`0b1c0e15-88a6-4c0b-9140-c762637fa062`，`status=open`，`submitted_by=qa-seed`，`created_at=2026-12-03 21:43:58.443995+08`；关联 review=0、change_set=0。
- 该行早于本复核（我首次运行在 22:00 之后），说明先前某次运行未清理干净；P1-03 的 `finally` 只按本次 `requestId` 删除，不能兜底历史遗留。低风险，但建议清理并补一条“按 `submitted_by=qa-seed` 回收”的清理逻辑。

### F7（Info/Process）复核期间工作区被外部修改

- 见 §0。HEAD 本身未变；但任何依赖工作区字节的检查（哈希、脚本重跑）在 22:07 之后都会看到未提交的新版本（P1-03 脚本、precommit、release_check）。**在提交这些修改前，不能把工作区结果当作 HEAD 结果。** 本报告没有把 22:07 之后的脚本输出用于 HEAD 判定；外部修改的内容与效果未由本复核验收。

## 3. 未验证项（明确声明）

以下内容**未**由本次复核实测，不能视为通过：

1. 生产/staging：未连接；未做任何生产写入或读取。
2. 逻辑恢复演练（BL-027c）：未重跑 `pg_dump`/`pg_restore`；仅阅读证据并用只读查询核对 `lg_p1_align` 的 7 类计数（`1/2/8/8/4/1/0`，与 runbook 基线一致）。
3. 物理 PITR（BL-027e）：未重跑；仅阅读证据，确认其为独立 toy 集群单表 marker 演练。
4. down/重装（BL-027f/027g）：未重跑；仅阅读证据与 runbook。
5. P1-03 apply 并发不变量：未独立执行（review 阶段失败导致未到达；脚本本身也没有阻塞断言）。
6. FILE_MAP 全表：只跑了工具覆盖的 283 行；未逐行核对 354 行的语义/大小/行数，也未做历史证据不可变性审计。
7. P2/P3 的代码覆盖率、故障注入、并发压测、长连接、跨平台：未做；只跑了两个 PG 验收脚本与全量单测。
8. 远端仓库的权限/分支保护/凭据：未验证；只做了 `git ls-remote`。
9. RPO/RTO、跨机恢复、备份保留/加密/密钥轮换：未验证（runbook 也声明未建立）。
10. 本报告没有修改任何代码、schema、数据或状态文件；P1-03 测试产生的临时行由脚本自行清理，遗留行见 F6。

## 4. 建议的修复顺序（供 Lead 参考，不代替状态更新）

1. 修复 P1-03：把 review 与 sleep 拆成两条语句（`SELECT review_change_request(...); SELECT pg_sleep(3);`），并用 `pg_stat_activity` 断言 B 在等待锁；重跑至少 2 次，更新证据、T-156、FILE_MAP #349/#350、PROJECT_STATE。
2. 在最终状态提交后重新校准 FILE_MAP（或在同一提交内先定稿 `PROJECT_STATE.md` 再写哈希）；让 `precommit` 不再改写受版本控制的 `RELEASE_CHECK.json`（写临时文件或先 `git diff --exit-code`）。
3. 把 `PROJECT_STATE.md:24`/`:36` 的 HEAD 更新为 `git rev-parse` 的实际值；修正 `:286`/`:289` 的下一步对象。
4. runbook：在 PITR 段落注明“仅 toy 单表 marker 演练，未在 LoreGraph schema/数据上验证”；修正 `P1_ACCEPTANCE` 引用；统一恢复库名。
5. P2/P3 证据命令补一行 `PGPASSWORD` 前置说明；清理 `qa-seed` 遗留 CR。

## 5. 附录：关键命令与输出（节选）

```text
$ git rev-parse --short HEAD
1fcd1c5
$ git ls-remote origin refs/heads/main
1fcd1c54f285f7e4c2a5441b426d948aa1022187  refs/heads/main
$ python -m unittest discover -s tests\unit -q
Ran 78 tests in 1.052s
OK
$ powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\harness\precommit_check.ps1
[OK] file-count registered=354 disk=361 (expect disk-registered=7 unregistered TECH-AUDIT)
[OK] ai-declaration
[OK] secret/remote scan release_check exit=0
[OK] python syntax compileall exit=0
[INFO] git dirty entries: 1
PRECOMMIT_OK
$ python scripts\harness\check_file_hashes.py --check --json
{ "ok": false, "rows": 283, "mismatches": [ ... #1 ..., #168 ... ], "missing": [] }
exit 1
$ powershell -NoProfile -ExecutionPolicy Bypass -File tests\pg\P1-03_review_race.ps1
P1_REVIEW_RACE_FAIL: A failed: psql:...:1: ERROR: change request <uuid> is not open (status=rejected)
exit 1
```

P1-03 的 3 次 HEAD 运行均为上述结果；证据文件声称的两次 `P1_REVIEW_RACE_OK` 在 HEAD 无法复现。`tests/pg/P1-03_review_race.ps1` 在 22:07:39 后的工作区版本不属于 HEAD（见 §0）。

---

**最终判定：FAIL。** 机械检查（78 单测、precommit 354/361、P2/P3、远端同步）通过，但 P1-03 的核心证据不成立，FILE_MAP 哈希门禁在 HEAD 实际返回 1，且 PROJECT_STATE 的 HEAD/完成声明与仓库事实不一致。上述两项修复并重新复核前，不应把 2026-12-03 的 P1-03 / 哈希校准标记为 `VERIFIED`/`DONE`。
