# QA 独立复核报告 — SESSION_6H 修复轮（H-1 / M-1 / M-2）

- **角色：** QA（fresh，只读；不接受作者自测）
- **工作目录：** `D:\loregraph-next`
- **复核对象：** `main` HEAD `4edf0cf3de042330dbd3d4c828a179116501b6bf`（复核期间 Lead 于 00:57 提交 `8464bc4`，见 §10）
- **复核时间：** 2026-12-04 00:49–00:55（Asia/Shanghai）
- **权限边界：** 未修改代码、`PROJECT_STATE.md`、`TASKS.md`、`FILE_MAP.md`、`README.md`、`SESSION_6H_20261203.md`、已有 QA/恢复证据；未 commit/push；未连接生产/staging；未安装依赖。唯一新增文件为本报告。
- **结论：** **PASS WITH ISSUES** — 0 Critical / 0 High / 0 Medium / **2 Low** / 4 Info。
- **前轮三项发现：** H-1 **CLOSED**；M-1 **CLOSED（保留 1 项 Low 级证据粒度残留）**；M-2 **CLOSED**。

---

## 1. Git 与提交内容（任务项 1）

### 1.1 命令与结果

| # | 命令 | 退出码 | 关键输出 |
|---|---|---|---|
| 1 | `git rev-parse --abbrev-ref HEAD` | 0 | `main` |
| 2 | `git rev-parse HEAD` | 0 | `4edf0cf3de042330dbd3d4c828a179116501b6bf` |
| 3 | `git rev-parse origin/main` | 0 | `4edf0cf3de042330dbd3d4c828a179116501b6bf` |
| 4 | `git status --porcelain=v1` | 0 | 空（复核开始、门禁后均干净） |
| 5 | `git rev-list --left-right --count origin/main...HEAD` | 0 | `0	0` |
| 6 | `git rev-list --count HEAD` | 0 | `116` |
| 7 | `git show --stat --oneline 4edf0cf` | 0 | 见下 |
| 8 | `git diff --name-status 91a4dea..HEAD` | 0 | 与 4edf0cf 完全相同的 7 个文件 |

以上命令均在 `4edf0cf` 上执行；复核结束时 HEAD 已被 Lead 的 `8464bc4` 前移一格（见 §10），本报告判定仍以 `4edf0cf` 为目标。

`4edf0cf` 提交说明：`docs(qa): register final 6h QA and restore log`，时间 2026-12-04 00:49。

变更文件（7 个，无代码/测试/迁移/SQL/schema）：

```
M FILE_MAP.md
M PROJECT_STATE.md
M README.md
M TASKS.md
A artifacts/evidence/DB_FIRST/QA_SESSION_6H_20261203.md
A artifacts/evidence/DB_FIRST/RESTORE_6H_20261203.log
M docs/operations/SESSION_6H_20261203.md
```

**判定：PASS。** `4edf0cf` 仅含 QA 报告、恢复日志、SESSION 报告、登记/状态/索引文档；未改代码或运行时。HEAD 与 `origin/main` 同步，工作树干净。

### 1.2 提交数说明

- 19:30–00:50 窗口内 `git log --since/--until --oneline` 计得 **62** 个提交（含 `4edf0cf`）；仓库总提交数为 **116**。
- 窗口内截至 `91a4dea` 为 **61** 个（即 `4edf0cf` 之前）；`4edf0cf` 是“状态文件提交后”的那一格。
- 首提交为 19:48（`0e32070`）。SESSION 报告“约 61 个提交”+“HEAD 会再前进一格”的写法与仓库一致，不构成矛盾。

---

## 2. SESSION 报告（任务项 2）

复核文件：`docs/operations/SESSION_6H_20261203.md`（SHA256 `199DD246…12A2`）。

| 检查点 | 实际文本 | 判定 |
|---|---|---|
| 工时 5h18 且未满 6h | 第 4 行：“实际工作约 5 小时 18 分；未满 6 小时”；第 60 行：“约 5h18m” | **PASS** |
| 首轮 QA FAIL 未被 “Critical/High=0” 掩盖 | 第 44 行：“独立 QA \| 首轮 FAIL（F1 Critical/F2 High），修复后复检 PASS WITH ISSUES；末轮 0C/1H/2M/5L” | **PASS** |
| 首轮发现登记 | 同处明确 F1 Critical / F2 High；末轮统计保留 1 High（H-1 已修正） | **PASS** |
| HEAD 与仓库一致 | 第 48 行：`91a4dea`，并注明“状态文件提交后 HEAD 会再前进一格”；实际 `4edf0cf` 正是该下一格 | **PASS（快照口径）** |
| 提交数 | “约 61 个提交（19:30–00:50）”，窗口内截至 `91a4dea` 实为 61（仓库总提交 116） | **PASS** |
| 对象数 | “P2 导出 25 持久对象；临时运行记录在场时 26” | **PASS（25 已复现；26 条件性）** |
| 6h 窗口未完成 | 第 60 行明确写 5h18m；报告 ID/文件名保留“6H”是窗口标签，不构成工时声明 | **PASS** |

**判定：PASS。** H-1 的“6h 完成”错误已改正为 5h18 并显式写“未满 6 小时”；首轮 FAIL 已进入 QA 历史，不再被末轮 `Critical=0/High=0` 文案掩盖。

---

## 3. 恢复日志与数据库计数（任务项 3）

### 3.1 日志存在性与内容

文件：`artifacts/evidence/DB_FIRST/RESTORE_6H_20261203.log`
- 23 行（Python `split('\n')` 口径；`read`/`wc -l` 显示 22 行内容；与 FILE_MAP #368 的 23 行一致）
- SHA256 `24A2C123…7DBF`，765 B
- 头部：`LoreGraph 6h restore verification 2026-12-04T00:48:10.7805932+08:00`
- `SOURCE_DB=lg_6h_final`
- 共 **12** 个 `_EXIT=` 标签，全部为 0：

```
DUMP_EXIT=0
CREATE_EXIT=0
RESTORE_EXIT=0
M1-01.sql_EXIT=0
M2-01.sql_EXIT=0
M3-01.sql_EXIT=0
M4-01.sql_EXIT=0
M5-01.sql_EXIT=0
M6-01.sql_EXIT=0
P1-01_correction_alignment.sql_EXIT=0
P1-02_EXIT=0
DROP_RESTORE_EXIT=0
COUNTS=1/2/8/8/4/1
```

日志还保留了 `dropdb.exe` 的 `NOTICE: database "lg_6h_restore" does not exist, skipping`（PowerShell 把 stderr NOTICE 记为 NativeCommandError 的痕迹），与“先删后建”的脚本顺序相符。

**判定：PASS（按本轮验收口径）。** dump/restore/counts/8 个 SQL 退出码均在留存日志中；`lg_6h_restore` 已删除，无法回放。

### 3.2 `lg_6h_final` 独立计数

命令（只读）：

```
psql -h 127.0.0.1 -p 55432 -U loregraph -d lg_6h_final -tA -c "<单行聚合查询>"
```

退出码 0，结果：

```
active_versions=1
versions=2
spans=8
evidence_all=8
evidence_valid=8
assertions=4
alignments=1
evidence_assertion_link=8
runs=0
change_requests=0
change_sets=0
```

与 `1/2/8/8/4/1`（active/versions/spans/evidence/assertions/alignments）完全一致。

数据库列表（`psql -lqt`，退出码 0）：`lg_6h_final`、`lg_final_e2e`、`lg_m1m6_fresh`、`lg_p1_20261203`、`lg_p1_align`、`lg_p1_guard_fresh`、`postgres`、`template0`、`template1`。**无 `lg_6h_restore`**。

**判定：PASS。** 计数独立复现 1/2/8/8/4/1；恢复副本本身不可复查（见 §6 Low-2）。

---

## 4. 登记、统计与门禁（任务项 4）

### 4.1 FILE_MAP #366/#367/#368

| 条目 | 登记路径 | 登记 SHA256 | 登记大小/行数 | 实测 | 判定 |
|---|---|---|---|---|---|
| #366 | `docs/operations/SESSION_6H_20261203.md` | `199DD246…12A2` | 5,265 B / 84 行 | 一致；`Get-FileHash` 一致；Python 84 行 | PASS |
| #367 | `artifacts/evidence/DB_FIRST/QA_SESSION_6H_20261203.md` | `E62FA659…E68F` | 23,846 B / 421 行 | 一致；Python 421 行 | PASS |
| #368 | `artifacts/evidence/DB_FIRST/RESTORE_6H_20261203.log` | `24A2C123…7DBF` | 765 B / 23 行 | 一致；Python 23 行（与登记一致） | PASS |

- FILE_MAP 受管行数：`^\| \d+ \|` 匹配 **368** 行。
- 头部声明：“**368 个受管文件**，磁盘实际 375”。
- 行数口径说明：项目登记用 Python `split('\n')`（文件以换行结尾时会把末尾空段计入，比 `wc -l` 多 1；本仓库三文件均如此）；本报告沿用该口径，不视为错误。

### 4.2 README / TASKS / PROJECT_STATE

| 检查点 | 实际值 | 判定 |
|---|---|---|
| README 受管文件数 | 第 47 行“**368 个受管文件**，磁盘 375” | PASS |
| TASKS T-172 | 存在，`DONE`；“6h 末轮独立 QA：qa-session 复核 91a4dea”；“PASS WITH ISSUES 0C/1H/2M/5L；M-1 恢复日志、M-2 首轮 FAIL、H-1 工时已修” | PASS（措辞 See Info-1） |
| TASKS T-173 | 存在，`DONE`；“源库 1/2/8/8/4/1；8 SQL exit 0” | PASS |
| PROJECT_STATE 测试数 | 第 283 行“84 tests”；实际 84 | PASS |
| PROJECT_STATE HEAD | 第 24/36 行 `91a4dea`，并注明“本状态文件提交会使 HEAD 再前进一格” | **PASS（快照口径）** |
| PROJECT_STATE 计数 | 第 37 行“368 已登记 / 375 磁盘” | PASS |
| PROJECT_STATE 旧“80 tests”字样 | 同段历史叙事，非当前断言；当前计数 84 | Info |
| `Critical/High=0` 掩盖首轮 FAIL | README/PROJECT_STATE/SESSION/TASKS 均未再以此掩盖；SESSION 第 44 行直述首轮 FAIL | PASS |

### 4.3 门禁命令

| 命令 | 退出码 | 关键输出 |
|---|---|---|
| `python scripts\harness\check_file_hashes.py --check` | **0** | `[OK] rows=297 mismatches=0 missing=0` |
| `powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\harness\precommit_check.ps1` | **0** | `[OK] file-count checked: registered=368 disk=375`（delta 7 = 未登记 TECH-AUDIT）；`[OK] ai-declaration missing=`；secret/remote scan `release_check exit=0`；`compileall exit=0`；`[INFO] git dirty entries: 0`；`PRECOMMIT_OK` |

门禁前后 `git status --porcelain=v1` 均为空（报告创建前、`4edf0cf` 上）；仅生成 ignored 的 `__pycache__`，无 tracked/untracked 残留。`8464bc4` 登记 #369 后工作树出现本报告，门禁需按 §10 重跑。

**判定：PASS（4edf0cf 时点）。** `check_file_hashes` 与 `precommit` 均 0 退出、0 不匹配、0 dirty；368/375 与 README、PROJECT_STATE 一致。

---

## 5. 单元测试（任务项 5）

命令：

```
python -m unittest discover -s tests\unit -q
```

退出码 **0**，关键输出：

```
Ran 84 tests in 0.900s

OK
```

**判定：PASS。** 实际 84 tests / OK / exit 0，与 PROJECT_STATE“84 tests”一致。

---

## 6. 发现（按严重级别）

### Low-1 — PROJECT_STATE HEAD 行把 `91a4dea` 与旧提交说明配对

- 位置：`PROJECT_STATE.md:24`、`PROJECT_STATE.md:36`。
- 原文：
  - 第 24 行：`HEAD \`91a4dea\`（docs(p1): record UUID parent end-to-end probe；…）`
  - 第 36 行：`HEAD \`91a4dea\`（ChangeRequest 导出 + QA CR 报告）`
- 实际提交说明：
  - `91a4dea` = `docs(session): correct elapsed time`
  - `fb87360` = `docs(p1): record UUID parent end-to-end probe`
  - `fd4c382` = `feat(p2): harden ChangeRequest export and record QA CR review`
- 成因：`4edf0cf` 把 HEAD 哈希从 `fb87360`/`fd4c382` 更新为 `91a4dea`，但括号说明未同步替换；两处说明分别属于 `fb87360` 和 `fd4c382`。
- 影响：`PROJECT_STATE.md` 是状态唯一权威；读者若按说明找提交会指向错误对象。哈希本身是“本文件提交前一格”的诚实快照，并有“再前进一格”提示，故不构成 H-1 级别的虚假完成声明。
- 建议：改为 `git show -s --format=%s 91a4dea` 的实际文本，或删除括号说明，仅保留哈希。
- 是否本轮引入：**是**（`4edf0cf` 的 `PROJECT_STATE.md` 编辑）。
- post-target：`8464bc4` 已修正（24/36 行改为 `docs(session): correct elapsed time`，与 `91a4dea` 匹配）。

### Low-2 — 恢复证据可留存、但不可独立回放

- `RESTORE_6H_20261203.log` 只有标签与退出码/计数，没有实际命令、dump 文件路径/大小、逐 SQL 原始输出。
- `lg_6h_restore` 已删除；本轮只能在源库 `lg_6h_final` 复核计数与契约导出，无法在恢复副本上重跑 M1–M6/P1-01/P1-02。
- 对 M-1 的影响：按本轮验收口径（“包含 dump/restore/counts/8 SQL 退出码”）**已关闭**；但“恢复库执行链”仍属 `DOCUMENTED`，不是本轮的 `VERIFIED` 重放。
- 建议：以后保留 dump 文件、`pg_dump -Fc` 的 SHA256/大小，或把每条 psql 的原始输出重定向进日志；至少保留可重建的脚本路径与参数。

### Info-1 — TASKS T-172 的“复核 91a4dea”省略了任务指定目标

- 前轮 QA 报告第 4 行写明“任务指定 HEAD `af2b2fd`；最终工作树 HEAD `91a4dea`”。
- T-172 只写“复核 91a4dea”，不影响结论，但会让台账读者误以为指定目标就是 `91a4dea`。
- 建议：写“复核 `af2b2fd`（最终树 `91a4dea`）”。
- post-target：`8464bc4` 已修（T-172 改为“复核 `af2b2fd`（最终树 `91a4dea`）”）。

### Info-2 — 84 tests 与历史“80 tests”同段出现

- `PROJECT_STATE.md` 第 283 行先写“84 tests”，后文历史叙事仍出现“80 tests”。
- 当前实际为 84，且“80”处于历史叙述中；不构成当前计数矛盾，但可读性差。建议把历史计数改为“当时 80”。
- post-target：`8464bc4` 已修（`PROJECT_STATE.md:283` 加“历史叙事中的 80 为当时计数”）。

### Info-3 — 行数口径差 1 属已知约定

- FILE_MAP 的 84/421/23 与 `read`/`wc -l` 的 83/420/22 相差 1，原因是 Python `split('\n')` 计数含末尾空段。
- 三个文件均与登记口径一致；不是哈希/尺寸错误。

### Info-4 — PROJECT_STATE 变更历史多出一个重复表头

- `PROJECT_STATE.md` 第 305/309/314 行出现三个 `| 日期 | 变更 |` 表头；`4edf0cf` 在插入“6h 末轮 QA/恢复日志”行后，又为“6h 会话报告”行补了一个表头，形成两个连续表格（原第 310 行表头顺移到 314）。
- Markdown 渲染不受影响，属格式冗余，不是事实错误。
- 建议：合并为一张表，删除第 309 行的重复表头。
- post-target：`8464bc4` **未修**；305/309/314 仍为三个表头。`8464bc4` 正文自身又新增了一个“QA 会话”行，但未合并表头。

---

## 7. 未验证范围（明确声明）

以下项目**本轮未验证**，不得据此声称通过：

1. **恢复副本上的实际执行**：`lg_6h_restore` 已删除，日志为摘要而非原始输出；无法重放 dump→restore→8 SQL。`UNVERIFIED`。
2. **冷克隆（cold clone）**：本轮无冷克隆日志/数据库；`UNVERIFIED`。
3. **001–019 全量 fresh migration/seed**：无本轮日志；`UNVERIFIED`。
4. **8 个 SQL 在恢复副本上的退出码**：仅见日志 `_EXIT=0`，未独立重跑；`UNVERIFIED`（源库计数与契约导出已复核）。
5. **P2 契约 API 32/32**、**P3 warnings=4**：引用前轮结果，本轮未重跑；`UNVERIFIED`。
6. **P1-03 并发一致性**：无本轮结果；`UNVERIFIED`。
7. **26 个对象（含临时 ExtractionRun）**：本轮只复现 25 持久对象；26 为条件性 `NOT_MEASURED`。
8. **GitHub 远端网络/推送/cold-clone 成功**：未做网络操作；`NOT_RUN`。
9. **生产/staging/Legacy**：按指令完全未触碰；`NOT_RUN`。
10. **`lg_6h_final` 之外的数据库内容**：未审计其他库的数据状态；`NOT_RUN`。

---

## 8. 复核边界与过程说明

- QA 自身为 **read-only**：未修改任何代码/状态/现有证据，唯一写入为本报告。但本报告在复核期间已被 Lead 以 `8464bc4` 提交（中间版本 280 行 / 14,388 B，SHA256 `4145442…00DB`）；QA 随后对报告的修正是**未暂存**修改，未由 QA commit。
- `git status --porcelain` 当前应仅显示：
  ` M artifacts/evidence/DB_FIRST/QA_SESSION_6H_VERIFY_20261203.md`
- 门禁（precommit/check_file_hashes）在**本报告创建前**、`4edf0cf` 上运行，当时 368/375、0/0。`8464bc4` 已把报告登记为 #369 并更新为 369/376；但 #369 登记的是中间版本，当前工作树报告已修正，故现在 `check_file_hashes --check` 会对 #369 报哈希/尺寸/行数不匹配，`precommit` 也不会是 0/0。接收修正版后必须重登 #369（hash/size/line/统计）并重跑门禁。
- 临时文件 `%TEMP%\qa_export_verify.json`、`%TEMP%\qa_ut_err.txt` 位于仓库外，可由 Lead/下一轮清理。

---

## 9. 结论

| 维度 | 结论 |
|---|---|
| 任务项 1（git/提交内容） | **PASS** |
| 任务项 2（SESSION 报告） | **PASS**（H-1 CLOSED） |
| 任务项 3（恢复日志/计数） | **PASS**（M-1 CLOSED；Low-2 残留） |
| 任务项 4（登记/门禁） | **PASS WITH ISSUES**（Low-1 为 `PROJECT_STATE` 说明不匹配；门禁本身 0/0） |
| 任务项 5（单测） | **PASS**（84/OK/0） |
| 任务项 6（未验证范围） | 已列于 §7 |
| 前轮 M-2（QA 历史掩盖） | **CLOSED** |

**总体判定：PASS WITH ISSUES — 0 Critical / 0 High / 0 Medium / 2 Low / 4 Info。**

上轮 H-1、M-2 已实质关闭；M-1 已按本轮验收口径关闭，保留“恢复链不可独立回放”的 Low 级证据粒度问题。未发现新的代码/功能/门禁阻断，也未发现首轮 FAIL 被再次掩盖。

截至 `8464bc4`（复核期间 Lead 提交）：Low-1/Info-1/Info-2 已修，未关闭项为 **Low-2 + Info-4（1 Low / 1 Info）**；`4edf0cf` 判定仍为 2 Low/4 Info。

---

## 10. 复核期间 HEAD 移动（post-target 观察，不计入 `4edf0cf` 判定）

- 2026-12-04 00:57:14，Lead 提交 `8464bc4`（docs-only，5 files：`FILE_MAP.md`、`PROJECT_STATE.md`、`README.md`、`TASKS.md`、本报告），把本报告登记为 #369，并新增 T-174。
- `8464bc4` 已修：Low-1（`PROJECT_STATE.md:24/36` 改为 `docs(session): correct elapsed time`）、Info-1（T-172 改为“复核 `af2b2fd`（最终树 `91a4dea`）”）、Info-2（`PROJECT_STATE.md:283` 加“历史叙事中的 80 为当时计数”）。
- `8464bc4` 未修：Low-2（恢复日志仍为摘要，`lg_6h_restore` 仍不存在）、Info-4（305/309/314 仍三个表头）。
- #369 登记的是中间版本：SHA256 `4145442D2549E79888235A67662C5150E5AAB59C102A10ED6F79A44614CC00DB`，14,388 B / 281 行，描述 2L/3I；本报告当前工作树为修正版（2L/4I，含 Info-4 与行数更正），二者不一致。
- 截至 `8464bc4`：未关闭 **Low-2 + Info-4（1L/1I）**；T-174 仍写“2L/3I”，需随 #369 重登一起更正。
- 处理建议：Lead 决定接收修正版并重登 #369（hash/size/line/369→376 统计、T-174 2L/4I），或回退 QA 的未暂存修改；在决定前不要直接 commit 当前工作树。

**QA 签署：** qa-session（fresh，只读）  
**证据路径：** `artifacts/evidence/DB_FIRST/QA_SESSION_6H_VERIFY_20261203.md`  
**时间：** 2026-12-04 01:00 +08:00
