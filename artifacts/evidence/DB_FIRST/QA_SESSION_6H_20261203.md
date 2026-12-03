# QA 独立复核报告 — SESSION_6H（DB-first P1/P2/P3）

- **复核角色：** 独立 QA（fresh 启动；不接受作者自测）
- **复核对象：** `D:\loregraph-next`，任务指定 HEAD `af2b2fd`（main）
- **复核时间：** 2026-12-04 00:38–00:46（Asia/Shanghai）
- **最终工作树：** HEAD `91a4dea`（复核期间由 Lead 两次 docs-only 提交推进，见 §1）
- **环境：** Windows PowerShell 5.1.19041.546；Python 3.14.7；PostgreSQL 18.6 客户端；隔离库 `127.0.0.1:55432`，用户 `loregraph`
- **权限边界：** 只读复核；除本文件外未新建/修改仓库文件；未 commit/push；未连接生产/staging；未安装依赖；数据库仅只读查询（P2-01 按脚本设计临时写入并清理，已披露）
- **结论：** **PASS WITH ISSUES**（0 Critical / 1 High / 2 Medium / 5 Low；核心功能与门禁通过，问题集中在文档自述与证据留存）

---

## 0. 结论摘要

| 复核项 | 结果 | 关键证据 |
|---|---|---|
| Git HEAD / status / origin | PASS | 起始 `af2b2fd` clean；最终 `91a4dea` clean、origin 同步；复核期间 Lead 两次 docs-only 提交 |
| 单元测试 | PASS | `Ran 84 tests in 0.905s`，`OK`，exit 0（另两次运行 84/OK） |
| `check_file_hashes.py --check` | PASS | `rows=295 mismatches=0 missing=0`，exit 0 |
| `precommit_check.ps1` | PASS | 366 登记 / 373 磁盘、dirty=0、`PRECOMMIT_OK`、exit 0；未写跟踪文件 |
| SESSION 报告 84 tests | PASS | 与实测一致 |
| SESSION 报告 366/373 | PASS | 与 precommit 一致 |
| SESSION 报告 26 对象 | PASS（附条件） | P2-01 临时运行记录在场时 26；持久对象为 25 |
| 恢复库 M1–M6 + P1-01/02 全 0 | **UNVERIFIED** | `lg_6h_restore` 已删除、无留存日志；仅在源库 `lg_6h_final` 上复跑 8 SQL 全 0 |
| 冷克隆 84 tests | **UNVERIFIED** | 无留存日志/产物；仅 SESSION/README/commit 提及；未复跑（只允许新增一个文件） |
| 5h47 / 未满 6h | **不成立（已修正）** | `af2b2fd` 写 5h28（实际 5h06）；`ca1512f` 写 5h48（实际 5h07）；`91a4dea` 改为 5h13（与实际一致）；“5h47”不被任何快照支持 |
| `lg_6h_final` 计数 1/2/8/8/4/1 | PASS | active=1、versions=2、spans=8、evidence valid=8、assertions=4、alignments=1 |
| FILE_MAP #366 哈希/大小 | PASS | SHA256 `68B791…9084`、5,152 B、84 行，实测匹配 |
| README / PROJECT_STATE 计数 | PASS WITH ISSUES | README 366/373、84 tests、PROJECT_STATE 哈希匹配；PROJECT_STATE 的 HEAD/81 tests/5h08m 滞后 |
| P2-01 26 对象 | PASS（临时写入） | `P2_EXPORT_OK objects=26`，含 1 条临时 `ExtractionRun`；跑后 `runs=0` |

**总判定：** 功能与门禁层面未发现 Critical；但任务指定的 `af2b2fd` 快照中“实际工作 5h28”与时钟不符，且恢复库/冷克隆两项声明缺少可独立复核的留存证据。按 A-04/QA 角色，**不能把恢复库与冷克隆写成“已独立验证”**；建议 `PASS WITH ISSUES`，并在 `PROJECT_STATE.md` 中把这两项标为 `UNVERIFIED` 或补充证据。

---

## 1. 复核时点与工作树（重要）

本次复核开始时：

```text
$ git rev-parse HEAD
af2b2fd1cebb975b698eb714ad1c9a56a23695ea
$ git rev-parse origin/main
af2b2fd1cebb975b698eb714ad1c9a56a23695ea
$ git status --short
（空）
```

复核过程中 Lead 又提交了两次，均为 docs-only：

| 提交 | 时间 | 说明 | 变更 |
|---|---|---|---|
| `ca1512f` | 2026-12-04 00:39:04 | `docs(session): correct report HEAD and export figures` | `FILE_MAP.md`、`docs/operations/SESSION_6H_20261203.md` |
| `91a4dea` | 2026-12-04 00:41:48 | `docs(session): correct elapsed time` | 同上两个文件 |

最终状态（写本报告前）：

```text
$ git rev-parse HEAD
91a4dea3052d0101f64f232d720ef8fbd0de06fd
$ git rev-parse origin/main
91a4dea3052d0101f64f232d720ef8fbd0de06fd
$ git status --short
（空）
$ git diff --name-status af2b2fd..91a4dea
M  FILE_MAP.md
M  docs/operations/SESSION_6H_20261203.md
```

**结论：** `af2b2fd..91a4dea` 只改了两个文档，代码/测试/SQL/迁移未变；因此功能类复核对 `af2b2fd` 与 `91a4dea` 等价。但“被复核的报告”在复核期间被改写了两次，其中一次正是修正本次要核对的时长声明——这影响追溯性，建议后续 QA 在开始与结束各记录一次 HEAD，并说明中间是否有外部提交。

> 本次 QA 未 commit/push；`git status` 的 clean 在写本报告前成立。写完本报告后会出现唯一未跟踪文件（见 §5 过程备注）。

---

## 2. 命令与关键输出

### 2.1 Git

```powershell
git rev-parse HEAD
git status --short
git rev-parse origin/main
```

- 起始：`af2b2fd`，clean，origin 同。
- 最终（写报告前）：`91a4dea`，clean，origin 同；`git status --short` 空。
- 复核窗口内提交数（`git log --oneline --since="2026-12-03 19:32"`）：`af2b2fd` 时 59，`ca1512f` 时 60，`91a4dea` 时 61；窗口内首个提交为 19:48。

### 2.2 单元测试

```powershell
python -m unittest discover -s tests\unit -q
```

实测（最终 HEAD）：

```text
Ran 84 tests in 0.905s
OK
EXIT=0
```

另两次运行也均为 `Ran 84 tests` / `OK`（其中一次 1.136s），exit 均为 0。

**警告（非失败）：**

```text
C:\Python314\Lib\tempfile.py:484: ResourceWarning: Implicitly cleaning up <HTTPError 404: 'Not Found'>
D:\loregraph-next\tests\unit\test_probe_browser.py:57: ResourceWarning: unclosed file
  <_io.TextIOWrapper name='...\browse\index.html' mode='r' encoding='utf-8'>
```

### 2.3 哈希门禁与 precommit

```powershell
python scripts\harness\check_file_hashes.py --check
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\harness\precommit_check.ps1
```

```text
rows=295 mismatches=0 missing=0
EXIT=0

[OK  ] file-count registered=366 disk=373 (expect disk-registered=7 unregistered TECH-AUDIT)
[OK  ] ai-declaration missing=
[OK  ] secret/remote scan release_check exit=0
[OK  ] python syntax compileall exit=0
[INFO] git dirty entries: 0
PRECOMMIT_OK
EXIT=0
```

`precommit` 前后 `git status --short` 均为空，`git diff --stat` 为空；脚本内 `release_check.py` 使用 `--no-write`。`compileall` 会写 `.pyc`（被 `.gitignore` 忽略），**未写任何跟踪文件/状态文件**。

**环境注意：** 直接 `& .\scripts\harness\precommit_check.ps1` 在本机被 ExecutionPolicy 拒绝（未签名脚本，`PSSecurityException`）；必须加 `-ExecutionPolicy Bypass` 才能运行。这不是仓库缺陷，但说明“直接执行”在默认主机策略下不可用。

### 2.4 数据库只读计数

连接方式（密码未打印）：

```powershell
$env:PGPASSWORD = (Get-Content 'D:\loregraph-pg-acceptance\pw.txt' -Raw).Trim()
& 'C:\Program Files\PostgreSQL\18\bin\psql.exe' -h 127.0.0.1 -p 55432 -U loregraph -d lg_6h_final -X -A -t -c "<SQL>"
```

关键结果：

```text
active_versions=1  versions=2  spans=8
evidence_all=8     evidence_valid=8
assertions=4       alignments=1
runs=0             change_requests=0  change_sets=0
evidence_assertion_link=8
```

与声称的 1/2/8/8/4/1 一致。全程只读查询；未建库、未写入、未 drop。

### 2.5 8 个 SQL 验收（在 `lg_6h_final` 上复跑）

对 `tests/pg/M1-01…M6-01`、`P1-01_correction_alignment.sql`、`P1-02_parent_guard.sql` 逐个执行（均为事务内 `BEGIN … ROLLBACK`，无 `COMMIT`）：

| 脚本 | 退出码 | 关键标记 |
|---|---|---|
| M1-01 | 0 | `M1_ACCEPTANCE_OK` |
| M2-01 | 0 | `M2_ACCEPTANCE_OK` |
| M3-01 | 0 | `M3_ACCEPTANCE_OK` |
| M4-01 | 0 | `M4_ACCEPTANCE_OK` |
| M5-01 | 0 | `M5_ACCEPTANCE_OK` |
| M6-01 | 0 | `M6_ACCEPTANCE_OK` |
| P1-01 | 0 | `P1_ACCEPTANCE_OK` |
| P1-02 | 0 | `P1_PARENT_GUARD_OK` |

**边界：** 这是在**源库** `lg_6h_final` 上复跑，不等于在已删除的 `lg_6h_restore` 上复跑。

### 2.6 只读导出（`lg_6h_final`）

```powershell
python src\loregraph\contract_export.py export --database lg_6h_final --out $env:TEMP\qa_export.json
```

```text
EXIT=0
objects=25
by_type={"Alignment":1,"Chapter":4,"Document":1,"Evidence":8,"SourceVersion":2,"Span":8,"Work":1}
contract_version=1.0.0（全部）
```

与 SESSION 第 38 行“25 持久对象；临时运行记录在场时 26”一致。**没有**在 `lg_6h_final` 上得到 26。

### 2.7 P2-01 导出 26 对象（有临时写入）

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tests\pg\P2-01_export.ps1
```

脚本默认使用 `lg_p1_align`，在 `try/finally` 中临时插入 `run_id=11111111-1111-4111-8111-111111111111` 的 `ExtractionRun`，随后删除。

```text
{"ok": true, "checked": 26, "errors": []}
P2_EXPORT_OK objects=26 by_type={"Alignment":1,"Chapter":4,"Document":1,"Evidence":8,"ExtractionRun":1,"SourceVersion":2,"Span":8,"Work":1}
EXIT=0
```

跑后复核 `lg_p1_align`：`runtime.processing_run=0`、`governance.change_request=0`、`governance.change_set=0`；`git status` clean。**披露：** 这是本次 QA 唯一的数据库临时写入，按脚本设计清理，未留运行记录。

---

## 3. SESSION 报告逐项核对

对象：`docs/operations/SESSION_6H_20261203.md`（实测 `readlines` 83 行，项目计数 84 行；5,152 B）。以下同时标注该声明在 `af2b2fd` 与 `91a4dea` 两个快照的状态。

| # | 报告声明 | 独立复核 | 判定 |
|---|---|---|---|
| 1 | 全量单测 84 tests OK（第 34 行） | `Ran 84 tests` / `OK`，exit 0；三次一致 | PASS |
| 2 | 366 受管 / 373 磁盘（README 第 47 行；PROJECT_STATE 第 307 行） | precommit `registered=366 disk=373`；FILE_MAP 登记 366，磁盘/`git ls-files` 为 373 | PASS |
| 3 | P2 导出 25 持久对象；临时运行记录在场时 26（第 38 行） | 源库只读导出 25；P2-01 临时行在场 26 | PASS（条件已注明） |
| 4 | `lg_6h_final` 逻辑恢复：计数 1/2/8/8/4/1；恢复库上 M1–M6+P1-01/02 全 0；导出 26（第 43 行） | 源库计数与 8 SQL 均复现；但 `lg_6h_restore` 已删除，无留存日志，“恢复库上”与“恢复库导出 26”无法复核 | **UNVERIFIED**（见 M-1） |
| 5 | 冷克隆 84 tests；`PYTHONPATH=src` 下 check-schema ok（第 42 行；README 第 31 行） | 无日志/产物；仓库内仅文档与 commit `606d6b0` 提及；未复跑（只允许新增一个文件，无法建 clone） | **UNVERIFIED**（见 L-1） |
| 6 | 独立 QA 多轮 PASS WITH ISSUES，Critical/High=0（第 44 行） | `QA_RELEASE_20261203.md:7` 结论 **FAIL**，F1 **Critical**、F2 **High**；后续轮次才转为 PASS WITH ISSUES | **误导性遗漏**（见 M-2） |
| 7 | 报告写入 00:45 左右，实际约 5h13（第 4 行） | 以 19:32 起算，00:45 = 5h13；最终版与时钟一致 | PASS（最终版） |
| 8 | （任务前提）5h47 未满 6h | 无任何快照写 5h47；`af2b2fd` 写 5h28（实际 5h06）、`ca1512f` 写 5h48（实际 5h07）、`91a4dea` 写 5h13（实际 5h13） | **原声明不成立**（见 H-1） |
| 9 | 本轮约 57 个提交（19:30–01:20），当前 HEAD `ca1512f`（第 48 行） | 实际 19:32 起：`af2b2fd` 59、`ca1512f` 60、`91a4dea` 61；`91a4dea` 时 HEAD 已不是 `ca1512f` | 低（见 L-2） |
| 10 | `lg_p1_20261203` warnings=4（第 28 行） | 未复跑 P3；不在本次核心范围 | NOT_RUN |

### 3.1 时长声明的时间线（H-1 的证据）

以 2026-12-03 19:32 为起点：

| 快照/提交 | 提交时间 | 报告写的“写入时点/时长” | 按时钟的实际时长 | 偏差 |
|---|---|---|---|---|
| `a54645d`（首次报告） | 00:34 | 00:40 左右 / 5h08 | 5h02 | +6 min（可接受） |
| `af2b2fd`（任务指定） | 00:38:16 | 01:00 左右 / 5h28 | **5h06** | **+22 min** |
| `ca1512f` | 00:39:04 | 01:20 左右 / 5h48 | **5h07** | **+41 min** |
| `91a4dea`（最终） | 00:41:48 | 00:45 左右 / 5h13 | 5h09–5h13 | 约 +2–4 min，可接受 |

`git show -s --format='%h %ad %s'` 的实际时间：

```text
af2b2fd 2026-12-04 00:38:16 docs(session): verify full SQL suite on restored database
ca1512f 2026-12-04 00:39:04 docs(session): correct report HEAD and export figures
91a4dea 2026-12-04 00:41:48 docs(session): correct elapsed time
```

**结论：** “未满 6h”这一结论始终成立（即使按夸大的 5h48 也未满 6h），但 `af2b2fd` 的 5h28 与 `ca1512f` 的 5h48 都不是时钟事实；任务前提“5h47”只接近 `ca1512f` 的错误值。最终 `91a4dea` 的 5h13 与时钟一致，属于复核期间修正。

---

## 4. FILE_MAP / README / PROJECT_STATE

### 4.1 FILE_MAP #366

```text
| 366 | `docs/operations/SESSION_6H_20261203.md` | ... | SHA256 `68B791F1B05F5FCAAD8CEE7B79F94F55F21DAEFFA2F02C53B94ECEC79B4D9084`（5,152 B / 84 行） |
```

实测：

```text
SHA256  68B791F1B05F5FCAAD8CEE7B79F94F55F21DAEFFA2F02C53B94ECEC79B4D9084
bytes   5152
实测 `readlines` 83 行；项目按 84 行计（与 `PROJECT_STATE` 403/实测 402、`#363` 71/实测 70 同一 +1 口径）
```

**结论：** 哈希、大小匹配；84 行是项目计数口径（比实测 `readlines` 多 1，与 `PROJECT_STATE` 403/实测 402、`#363` 71/实测 70 同口径），不是缺陷。FILE_MAP #366 的哈希随 `ca1512f`/`91a4dea` 的文档修改同步更新，当前值匹配。

### 4.2 README

- 第 47 行：**366 个受管文件，磁盘 373** — 366 与 FILE_MAP 登记一致；373 与磁盘/`git ls-files` 一致。
- 第 31 行：冷克隆 84 tests、`PYTHONPATH` 说明 — 见 L-1（无留存证据）。
- 第 286 行：`PROJECT_STATE.md` SHA256 `253586…3949`、66,988 B / 403 行 — 实测哈希/大小一致；实测 `readlines` 402 行（项目按 403 行计，同上 +1 口径）。

### 4.3 PROJECT_STATE（允许自引用滞后，但需指出）

| 位置 | 当前写法 | 实际 | 判定 |
|---|---|---|---|
| 第 24 行 | HEAD `fb87360` | `91a4dea` | 滞后（自引用滞后，但差距较大） |
| 第 36 行 | HEAD `fd4c382` | `91a4dea` | 滞后 |
| 第 283 行 | “81 tests” | 84 | 计数滞后；同文件第 312 行已写 84 |
| 第 307 行 | “如实记录 5h08m” | 报告最终 5h13 | 滞后 |
| 第 307 行 | “登记 366/373” | 366/373 | 一致 |

README 的 366/373、84 tests、PROJECT_STATE 哈希与 HEAD 一致；`PROJECT_STATE` 的 HEAD/81 tests/5h08m 属于状态文件自引用滞后，按约定允许，但应在下一次状态更新时修正，避免与 SESSION/README 的 84 tests 冲突。

---

## 5. Findings

### H-1（High，已修正）时长声明与时钟不符，任务前提“5h47”不被支持

- **位置：** `docs/operations/SESSION_6H_20261203.md` 第 4 行（`af2b2fd`/`ca1512f` 版本）；提交数与“当前 HEAD”另见 L-2。
- **事实：**
  - `af2b2fd`（00:38:16）写“01:00 左右 / 5h28”，实际 5h06。
  - `ca1512f`（00:39:04）写“01:20 左右 / 5h48”，实际 5h07。
  - `91a4dea`（00:41:48）改为“00:45 左右 / 5h13”，与时钟一致。
  - 任务前提“5h47”不被任何快照支持；最接近的是 `ca1512f` 的错误值 5h48。
- **影响：** 不改变“未满 6h”的结论，但属于对工作时长的实质性夸大（+22 至 +41 分钟），且写入时引用了尚未到达的时刻（01:00、01:20）。在“无证据不宣称”的项目约束下，这是报告可信度问题，不是功能失败。
- **状态：** 最终 `91a4dea` 已修正；`af2b2fd` 快照本身仍含错误声明。建议在 `PROJECT_STATE`/报告中保留“该数字曾修正”的说明，而不是静默覆盖。

### M-1（Medium）恢复库验收缺少可独立复核的留存证据

- **位置：** SESSION 第 43 行“恢复库上 M1–M6 + P1-01/02 全 exit 0；导出 26 对象”；第 21 行“逻辑恢复…均有证据”。
- **事实：**
  - `pg_database` 中没有 `lg_6h_restore`（仅有 `lg_6h_final`、`lg_final_e2e`、`lg_m1m6_fresh`、`lg_p1_20261203`、`lg_p1_align`、`lg_p1_guard_fresh` 等）。
  - 仓库内 grep `lg_6h_restore` 只命中 SESSION 第 43 行；没有恢复库的 `psql` 日志、导出 JSON、计数输出或截图。
  - 提交 `af2b2fd` 的 message 只说“verify full SQL suite on restored database”，未附输出。
  - 本次在源库 `lg_6h_final` 上复跑同一套 8 SQL，全部 exit 0；只读导出 25；P2-01 临时行在场时 26。这证明“脚本+源库数据”成立，但**不能证明恢复副本上发生过同样的执行**。
- **影响：** 恢复验收是本轮核心交付之一；按 A-04，`UNVERIFIED` 不能当作 `VERIFIED`。若恢复库是有意临时删除，应至少保留日志/导出；否则应把该行改为“源库已验证；恢复副本未留存证据”。
- **建议：** 补充恢复库运行日志（即使库已删，也可保留 `psql` 输出/导出文件），或在 `PROJECT_STATE` 中降级为 `UNVERIFIED`。

### M-2（Medium）“独立 QA 多轮 PASS WITH ISSUES，Critical/High=0”遗漏首轮 FAIL

- **位置：** SESSION 第 44 行。
- **事实：** `artifacts/evidence/DB_FIRST/QA_RELEASE_20261203.md:7` 明确写 **结论 FAIL**；F1 为 **Critical**（P1-03 并发测试在 HEAD 不成立），F2 为 **High**（FILE_MAP 哈希门禁失败）。后续 `QA_RELEASE_2`/`QA_RELEASE_3`、`QA_FRESH_6H`（0C/0H/0M/3L）、`QA_UUID`（0C/0H/2M/4L）才是 PASS WITH ISSUES。
- **影响：** “当前开放 Critical/High=0”可能是真的（缺陷已修复），但“多轮 PASS WITH ISSUES，Critical/High=0”读起来像从未出现过 C/H，属于选择性概括。独立 QA 的历史应如实写“首轮 FAIL（1 Critical/1 High），修复后复核 PASS WITH ISSUES”。
- **建议：** 改为“首轮 QA_RELEASE FAIL（F1 Critical/F2 High）→ 修复 → 后续轮次 PASS WITH ISSUES；当前开放 C/H=0”。

### L-1（Low）冷克隆 84 tests 无留存日志/产物

- **位置：** SESSION 第 42 行；README 第 31 行；commit `606d6b0`。
- **事实：** 仓库内没有冷克隆的测试日志、clone 路径或产物；仅文档与 commit message。本次未复跑：任务只允许新增一个文件，创建 clone 会新增目录/文件，超出只读边界。
- **影响：** 该声明是 `UNVERIFIED`，不是 `FAILED`；当前工作树 84 tests 通过，源码自包含的结论有合理依据。
- **建议：** 若要保留 README 中的强声明，附一次 clone 的日志/commit；否则标注“临时验证，无留存证据”。

### L-2（Low）提交数与 HEAD 行滞后

- **位置：** SESSION 第 48 行“约 57 个提交（19:30–01:20），当前 HEAD `ca1512f`”。
- **事实：** 19:32 起实际为 59（`af2b2fd`）/60（`ca1512f`）/61（`91a4dea`）；`91a4dea` 时 HEAD 已不是 `ca1512f`。首个提交为 19:48，不是 19:30；01:20 在写入时尚未到达。
- **影响：** 低；属于概数/自引用滞后，但“当前 HEAD”应准确。
- **建议：** 用 `git rev-list --count` 与 `git rev-parse --short HEAD` 生成，不手写。

### L-3（Low）PROJECT_STATE 的 HEAD/81 tests/5h08m 滞后

- 见 §4.3。允许自引用滞后，但 81 vs 84、5h08 vs 5h13 会与 SESSION/README 冲突；建议下次状态更新统一。

### L-4（Low）单元测试 ResourceWarning

- `tempfile.py:484` 清理 `HTTPError 404` 对象；`tests/unit/test_probe_browser.py:57` 未关闭 `index.html` 文件句柄。
- 不影响 84/OK/exit 0；属测试卫生问题，建议后续修。

### L-5（Low/环境）precommit 需 `-ExecutionPolicy Bypass`

- 默认 `& .\scripts\harness\precommit_check.ps1` 被本机策略拒绝（未签名），需 `powershell -NoProfile -ExecutionPolicy Bypass -File ...`。
- 不是仓库缺陷；但 SESSION 第 78 行的恢复入口已写 Bypass，建议 README/其他入口保持一致。`compileall` 会写被忽略的 `.pyc`，不写跟踪文件。

### 过程备注（非仓库缺陷）

1. **复核期间 HEAD 移动：** `af2b2fd → ca1512f → 91a4dea`，两次均为 docs-only，且第二次修正了本次要核对的时长。功能复核不受影响，但“独立 QA 的对象”在复核中变化，建议后续冻结 HEAD 或明确允许的文档提交。
2. **本报告自身未登记：** 写完后 `git status` 会显示 `?? artifacts/evidence/DB_FIRST/QA_SESSION_6H_20261203.md`；precommit 的磁盘数会变成 374，登记仍 366，delta=8 ≠ 预期 7，门禁会失败，直到 `FILE_MAP` 登记。QA 未被授权登记，需 Lead 处理。

---

## 6. 未验证范围（明确声明）

以下项本次**未运行/未验证**，不得当作通过：

1. **恢复库 `lg_6h_restore` 上的实际执行**：库已删除，无日志；仅在源库复跑 8 SQL。
2. **冷克隆**：未创建 clone、未在 clone 中跑 84 tests/check-schema；仅当前工作树验证。
3. **全新库 001–019 迁移**：未建库/未跑迁移（只读约束）；仅引用 `FRESH_6H_FINAL_20261203.md` 的既有证据。
4. **P2-02/P2-03 API 并发、P2-04 ChangeRequest 导出、P3-01 质量扫描、P1-03 并发**：未复跑，超出本次核心抽查。
5. **生产/staging/Legacy**：未连接（按约束禁止）。
6. **GitHub 网络/push**：未验证；只验证本地 `origin/main` 引用同步。
7. **依赖安装/环境重建**：未执行；使用现有 Python 3.14.7 与 PostgreSQL 18 客户端。
8. **84 行计数口径**：按项目既有计数（实测 `readlines` 83；与 `PROJECT_STATE` 403/实测 402 同口径），不视为缺陷。

---

## 7. 建议的验收处理

1. **接受功能层结论**：84 tests、366/373、哈希门禁、8 SQL、计数 1/2/8/8/4/1、25/26 对象均已独立复现；`lg_6h_final` 数据一致。
2. **把恢复库与冷克隆标为 `UNVERIFIED`**（或补证据）：恢复库已删是事实，冷克隆无日志是事实；不要把“文档自述”升级为“QA 已验证”。
3. **修正 SESSION 第 44/48 行**：如实写首轮 FAIL（F1 Critical/F2 High）→ 修复 → 后续 PASS WITH ISSUES；提交数/HEAD 用命令生成。
4. **修正 PROJECT_STATE 的 HEAD/81 tests/5h08m**：允许滞后，但应在下一次状态更新统一为 84/5h13/当前 HEAD。
5. **登记本报告到 FILE_MAP**：新增 #367（或下一个编号），否则 precommit 的 366/373 会变 366/374 并失败。
6. **时长结论**：最终 5h13 与时钟一致；“未满 6h”成立。`af2b2fd` 的 5h28 与 `ca1512f` 的 5h48 不应再被引用为事实。

---

## 8. 复现命令清单（本次实际执行）

```powershell
# Git
git rev-parse HEAD
git rev-parse origin/main
git status --short
git diff --name-status af2b2fd..91a4dea
git log --oneline --since="2026-12-03 19:32"

# 单测
python -m unittest discover -s tests\unit -q

# 门禁
python scripts\harness\check_file_hashes.py --check
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\harness\precommit_check.ps1

# DB（只读；密码不打印）
$env:PGPASSWORD = (Get-Content 'D:\loregraph-pg-acceptance\pw.txt' -Raw).Trim()
& 'C:\Program Files\PostgreSQL\18\bin\psql.exe' -h 127.0.0.1 -p 55432 -U loregraph -d lg_6h_final -X -A -t -c "<count SQL>"

# 8 SQL（示例；每个脚本单独执行，事务内 ROLLBACK）
& 'C:\Program Files\PostgreSQL\18\bin\psql.exe' -h 127.0.0.1 -p 55432 -U loregraph -d lg_6h_final -X -v ON_ERROR_STOP=1 -f tests\pg\M1-01_versions.sql

# 只读导出
python src\loregraph\contract_export.py export --database lg_6h_final --out $env:TEMP\qa_export.json

# P2-01（临时写入并清理）
powershell -NoProfile -ExecutionPolicy Bypass -File .\tests\pg\P2-01_export.ps1
```

---

## 9. 签署

- **QA 结论：** PASS WITH ISSUES
- **Critical：** 0
- **High：** 1（H-1，最终版已修正；目标快照仍含错误声明）
- **Medium：** 2（M-1 恢复库证据；M-2 QA 历史遗漏）
- **Low：** 5（L-1…L-5）
- **报告路径：** `artifacts/evidence/DB_FIRST/QA_SESSION_6H_20261203.md`
- **复核者：** 独立 QA（fresh）；未接受作者自测；未修改代码/状态/已有证据。
