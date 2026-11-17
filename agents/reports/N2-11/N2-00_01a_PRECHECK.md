# N2-00 / N2-01a 架构预评审（PRECHECK）

| 项 | 值 |
|---|---|
| 评审者 | **fresh 只读子代理**（非作者；独立上下文；未参与 N2-00/01a 编写） |
| 日期 | 2026-11-16 |
| 被评 1 | `agents/reports/N2-00/CONSTRAINTS_CHECKLIST.md`（10,783 B / 140 行）SHA256 `3C9C644DC1C69700CF56B5E86C29C96A67976F6D11E4738BD022078D3D9C353B` |
| 被评 2 | `docs/architecture/DOMAIN_MODEL.md`（13,114 B / 152 行）SHA256 `3031E1902A3F8F336BE3A385E98CD4A32B2FB59C42A4F403113B070F6F57A0A1` |
| 依据 | N2 计划 §2.1/§5/§6/§7；N1 v0.3 §5.1/§6；`DECISIONS.md` §1.1–§1.4；`architecture-reviewer-qa.md` R-01…R-12；N2-00 输入文档 |
| 结论 | **PASS WITH ISSUES**；P0=0，P1=4，P2=7；**可作为 N2-01 定稿输入**（P1 须先关闭） |

## 1. 必查项（PASS/ISSUE）

| # | 核查项 | 判定 | 证据（文件:行） |
|---|---|---|---|
| 1 | N2-00 任务定义：可引用编号、无新事实、来源正确、关键硬约束 | **ISSUE** | 编号/来源主体齐全 `CONSTRAINTS_CHECKLIST.md:15-130`（抽查 C-P01–03/C-P08/P15/D04/C-P04/P11/P12/D03/C-R01–R07/C-A01/A02/C-T01–T05/R-01–R-12 均在）；但 §9 漏 Q-09/Q-02/D-01 谓词归属（`N1…:233,240`；`DECISIONS.md:32,38`）；`C-P14:30` 称"8 条"仅列 6 组；`C-A06:57`/`C-R07:70` 有轻微新增断言（P1-01、P2-01…03） |
| 2 | N2-01a 覆盖：对象、四栏、基线/禁止合并、不变量、U-* | **PASS** | O-01…O-20 四栏齐 `DOMAIN_MODEL.md:50-71`；关系/基数 `:77-89`；禁止合并 `:91`；不变量 `:95-105`；U 清单 `:111-118`；质量缺陷见 P1-02/03/04 |
| 3 | 越界：D-04/Q-01/技术/DB/API/代码/基线 | **PASS** | `DOMAIN_MODEL.md:5` 明确 DRAFT/非基线；U-01/U-02 只列选项 `:111-112`；无表/DDL/API/技术选型；N1 哈希一致；DECISIONS 无登记哈希（见 §5） |
| 4 | RKS 服从 N1 §5.1.2；Event/NU 服从 §5.1.1 | **ISSUE** | RKS 两轴/MISLED/单读者见 `N1…:169-187`；O-12 `:63` 定义 `(document_version, order_index)` 合规；O-13 `:64` 未写"首次阅读"与轴名；Event↔NU 写 N:M `:83`，N1 为 1:N `:152,159`（P1-03、P2-04） |
| 5 | 引用准确性（C-*/U-*、行号、哈希） | **ISSUE** | U-05 冲突 `DOMAIN_MODEL.md:115` vs `CONSTRAINTS_CHECKLIST.md:129`；O-04 `:55` 误引 U-05；其余 C-*/U-01…04、U-06 可解析、无悬空；C-P06 `:22` 行号 `:162-184` 属 v0.2（v0.3 为 `:167-189`）；N2-00 哈希与 `FILE_MAP.md:133` 一致，DOMAIN 未登记 |
| 6 | 边界/计数：无安装/DB/Docker/外部模型/Git 写；计数 | **ISSUE**（边界合规） | `src/` 不存在；无 node_modules/.venv/Docker/SQL；Git 无 HEAD/提交；N1 `229CB4F7…` 与 `FILE_MAP.md:90`（#52）、N2 计划 `0B803180…` 与 `FILE_MAP.md:91`（#53）一致；DECISIONS/TASKS/PROJECT_STATE 无登记哈希，未改标 `UNVERIFIED`（§5）；但登记 80/磁盘 87 已滞后（87 未计 23:47 新增 DOMAIN_MODEL）：本报告落盘前 88（不含 `.bak`；含 89），落盘后 89/90，见 P2-07 |
| 7 | 结论/门禁 | **PASS WITH ISSUES** | P0=0；无阻断性越界；P1 可在 N2-01 关闭，不触发"P0 未关闭不得 PASS" |

## 2. P1（须在 N2-01 定稿前关闭）

| ID | 位置 | 证据/问题 | 最小修订建议 |
|---|---|---|---|
| P1-01 | `CONSTRAINTS_CHECKLIST.md:121-130`；`DOMAIN_MODEL.md:55,57-58,63` | N2-00 §9 未列 Q-09（切分/稳定坐标，N1:240 标"N2"）、Q-02（Blueprint 分层/并行版本，N1:233）、D-01 谓词归属（DECISIONS:32,38）；N2-01a O-04/O-12/O-06/O-07 也未承接 | N2-00 增补 U-07/U-08（Q-09、Q-02/D-01）；N2-01a 用 DM-U-* 引用并在上述对象标注待决，不得静默固化 |
| P1-02 | `DOMAIN_MODEL.md:115`；`CONSTRAINTS_CHECKLIST.md:129`；`DOMAIN_MODEL.md:55,85` | checklist U-05=语义真值 vs 认识状态；DOMAIN U-05=命题身份/覆盖语义；O-04 Span 引 U-05 无关；自增 U-07/U-08 未在 N2-00 登记 | U-05 保留 checklist 原义；新增 DM-U-05（命题身份）；O-04 改引 Q-09/D-03；U-07/U-08 改 DM-U-07/08 或登记 |
| P1-03 | `DOMAIN_MODEL.md:83`（另 `:60,:62`） | Event↔NarrativeUnit 写 N:M（NU 可呈现多个 Event）；N1 §5.1.1 表 `:152` 与硬规则 3 `:159` 为 Event 1:N NU | 改为 Event 1:N NU；若保留 N:M，标为偏离 N1 的提案并列入 U-*，N2-01 正式收敛 |
| P1-04 | `DOMAIN_MODEL.md:56`（O-05）、`:61`（O-10）、`:80`（§4） | O-05 "N:1 Assertion"、O-10 "N:1 Evidence"、§4 "Assertion→Evidence N:1" 三处方向互相矛盾；N1 `:158` 只规定绑定陈述 | 统一为 Assertion 1:N Evidence（或明确 N:M），三处同向；写入 N2-01 验收 |

## 3. P2（记录/建议）

| ID | 位置 | 证据/问题 | 最小修订建议 |
|---|---|---|---|
| P2-01 | `CONSTRAINTS_CHECKLIST.md:22` C-P06 | 行号 `:162-184` 对应 N1 v0.2（`v0.2:162-184`）；输入为 v0.3，§5.1.2 在 `:167-189`、MISLED 在 `:185` | 改为 `N1 v0.3 §5.1.2:167-189` |
| P2-02 | `CONSTRAINTS_CHECKLIST.md:30` C-P14 | 标"8 条"但列 6 组；漏 N1 §1.1 #5（无约束全书多智能体反复分析），#4 漏 CLI | 按 N1 §1.1 八条逐条列，或改称"主要非目标"并补 #5/CLI |
| P2-03 | `CONSTRAINTS_CHECKLIST.md:57,64,65,70` | C-A06"缓存/索引均为派生"未见于 N1 §6-2/架构草案 §10；C-R07"不可逆操作"未见于 N1 S10（`N1:76` 仅预算出口）；C-R01/R-02"Legacy R-03/R-04"实为 `N0_ASSET_CLASSIFICATION.md:54,65`，非 Legacy 文档编号 | 删除/限定 C-A06/C-R07 或补来源；C-R01/R-02 改引 `N0_ASSET_CLASSIFICATION.md`；维持"无新增结论"自检 |
| P2-04 | `DOMAIN_MODEL.md:64`（O-13）、`:115`（U-05）、`:103`（6b） | O-13 未写"首次阅读"及 `epistemic_status`/`believed_value`（N1 `:169-187`）；U-05 将 N1 `:187` 已定义的覆盖/历史保留重新标为待决；6b 写"待 D-04 细化"，D-04 已裁定（DECISIONS:35），仅细化项待 N2 | 补首次阅读+轴名；U-05 只保留"命题身份"开放点；6b 改"D-04 细化项待 N2" |
| P2-05 | `DOMAIN_MODEL.md:85`（RKS 基数）、`:68`（O-17）、`:87`（Canonical→DerivedView）、`:66`（O-15 来源） | "N:1×1"不明确；DerivedView 是权威库单快照的视图，不是单个 Canonical 的 N:1；O-15 以 C-R01 作修订依据不贴切（应为 C-D03/C-P12） | 写 RKS 1:1 per (position, proposition)；KB snapshot 1:N views；O-15 改引 C-D03/C-P12 |
| P2-06 | `DOMAIN_MODEL.md`（全文）；`CONSTRAINTS_CHECKLIST.md:134` | N2-00 §10 要求设计文档有"约束对照"节；DOMAIN 只有逐对象 C-* 列与 §5 不变量，未逐条说明满足/偏离/待决/N/A；C-S/C-T/C-G 等未引用 | 增补约束对照表（C-* → 满足/偏离/待决/N/A），N2-01 定稿时逐条勾选 |
| P2-07 | `FILE_MAP.md:23`、`PROJECT_STATE.md:35`、`README.md:10`；`FILE_MAP.md:144`；`PROJECT_STATE.md:264-268,276`；`README.md:179`；`TASKS.md:86`；`docs/architecture/README.md:23` | 仍写登记 80/磁盘 87（另 PROJECT_STATE:276 写 72，内部不一致）；本报告落盘前 88（不含 `.bak`；含 89），落盘后 89/90；DOMAIN_MODEL 未登记，FILE_MAP:144 仍列"计划"；状态仍 M6/M7、README 称 N2 未启动、T-057 称 M7 进行中、架构索引仍列计划 | 登记 DOMAIN_MODEL #81，登记计数 81、落盘后磁盘 89/90；同步 PROJECT_STATE §9.1/T-057/README/docs/architecture/README；本次只记录不改 |

## 4. 结论

- **结论：PASS WITH ISSUES**（P0=0；P1=4；P2=7）。
- **可进入 N2-01 定稿：是**——N2-00/01a 可作为输入；P1-01…P1-04 必须在 N2-01 定稿前关闭或在 N2-01 中转为显式 U-*，P2 至少记录/分配；不得把 P1 静默带入基线。
- N2-00 的约束编号体系、N2-01a 的对象清单/反例/关系/不变量映射总体可用；未发现擅自裁决 D-04/Q-01/技术/DB/API/代码或把草案写成基线。

## 5. 未执行事项 / 限制

- 未安装依赖、未连数据库、未启动 Docker、未调用外部模型处理原文、未做 Git 写（`git rev-parse --verify HEAD` 失败=无提交；`src/` 不存在）。
- 未验证 `DECISIONS.md`/`TASKS.md`/`PROJECT_STATE.md` 未被改：无当前登记哈希，仅 mtime；标 `UNVERIFIED`；N1/N2 计划哈希已核对一致。
- 未修改 N1/DECISIONS/PROJECT_STATE/TASKS/N2 计划/README/FILE_MAP；未同步索引（仅记录 P2-07）。
- 未执行 N2-01 定稿、未复核 N2-02…N2-10、未跑构建/测试（无 `src/`）。
- 未复算全部输入文档哈希；仅复算两份被评文件及 N1/N2 计划两个基线。

> 只读命令：`Get-FileHash -Algorithm SHA256`、`[IO.File]::ReadAllLines()`、`Get-ChildItem -Recurse -File`、`git rev-parse --verify HEAD`、`git status --porcelain`。
