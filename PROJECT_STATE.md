# PROJECT_STATE — LoreGraph Next 权威项目状态

> **AI 生成声明 / AI-Generated Notice：** 本文件由 AI 代理（DeepSeek Harness）在用户授权、评审与登记流程下生成或维护；可能存在未经人工逐字复核的内容。状态事实以 `PROJECT_STATE.md` 为准，决策效力以用户批准与 `DECISIONS.md` 为准；未经用户验收，不构成生产承诺。Content is AI-generated/assisted under user authorization; verify before production use.

**维护者：** 首席工程代理（Harness）
**唯一权威性：** 本文件是项目当前状态的唯一权威记录。任何对话中的口头描述、历史文档中的状态陈述，均不得覆盖本文件。
**最后更新：** 2026-12-06（持续工作；accepted-only 绑定/实体复核；验收运行器 p2p3 14/14；全量 135 tests；登记 416/423；HEAD 见 §2（以 `git rev-parse` 为准）；生产/staging 未连接）
**更新依据：** 用户 2026-12-03“持续工作，直到我说暂停” + 2026-12-02 授权 + 本机隔离 PostgreSQL 验收；历史 N0–N10 证据不变

> 状态标记（双轴，见 `AGENTS.md` Part C3）：
> **生命周期：** `DESIGNED` 设计完成 · `IMPLEMENTED` 代码完成 · `UNIT_TESTED` 单元测试通过 · `INTEGRATION_TESTED` 集成测试通过 · `DB_ACCEPTED` 真实数据库验收通过 · `ACCEPTED` 正式验收 · `NOT_RUN` 未执行 · `BLOCKED` 有未解除阻塞
> **结论可信度：** `VERIFIED` 本次实测通过（附命令/输出） · `UNVERIFIED` 有依据但未实测 · `FAILED` 实测失败
> **来源标签：** `CONFIRMED` 本次实测 · `DOCUMENTED` 源码/文档 · `UNSUPPORTED` 明确不支持 · `UNKNOWN` 无证据

---

## 1. 当前阶段

| 项 | 值 |
|---|---|
| 阶段 | **DB-first P0–P3 + AI 只读接口持续加固**：N1 v0.4.0/ADR-010/契约 v1.0.0 FROZEN；M1–M6/013–019、P1、P2 导出/API、P3 质量扫描、恢复/PITR/down 均隔离验证；导出支持 13 类（3 类未导出；Entity 020、Assertion 021 可导出），API 已加只读 metrics/超时/鉴权/安全头并持续加固；**未做真实模型重跑、完整 G-09、Event 导出、生产/staging** |
| 任务 ID | T-140…T-205（T-190–T-205 为 API/导出增量）；当前重点 BL-025/027/028/029/030 剩余；历史 N1–N9/N10/T-078/T-119…T-139 已完成 |
| N0 交付物 | 历史交付已归档；不再作为当前阶段门禁 |
| Harness 工程轨道 | 当前工作目录 `D:\loregraph-next`；HEAD 以 `git rev-parse` 为准（本行不固化提交哈希）；工作区 clean；登记 416/423；origin 以 `git ls-remote` 为准；生产/staging 未连接 |
| 状态 | N1 出口历史 PASS；N4–N9 收口；2026-11-30 DB-first 方向；2026-12-02 决策/基线/契约/M1–M6；2026-12-03 P1/P2/P3/恢复/QA；2026-12-04 导出/API/质量门禁增量；2026-12-06 Entity/Assertion 导出、候选实体列表及 QA 修复；**135 tests**；真实重跑/完整 G-09/Event 导出/生产未完成 |
| 当前门禁 | M1–M6 与 019 仅本机隔离已执行；PITR/019 down 仅在临时隔离集群验证；生产/新批次仍需批准；G-09 仅 P1 局部 QA；G-06/G-07/G-08/G-11/G-12 未决/等待；G-10 CI scope 仍 BLOCKED；不得连接生产/staging |

---

## 2. 环境与仓库（实测）

| 项 | 值 | 证据 |
|---|---|---|
| 工作目录 | `D:\loregraph-next` | `Get-Location` |
| 分支 | `main` | `git branch --show-current` |
| HEAD | 以 `git rev-parse --short HEAD` 为准（本行不固化哈希） | `git rev-parse` |
| 工作区 | clean（本状态提交前）；登记 **416 个受管文件**，磁盘 **423**；origin 以 `git ls-remote` 为准 | `git status --short`、`precommit_check.ps1` |
| remote | `origin` = https://github.com/ergjk/loregraph.git（**私有**；2026-11-17 用户授权发布，已推送 main + tags） | `gh repo view` / `git remote -v` |
| 文件策略 | danger-full-access（当前会话；项目审批约束不变） | 运行时上下文 |

**已批准的写操作记录（累计）**
1. `tar -xf` 解压启动包，得到 4 份项目书。
2. `git init -b main`。
3. 创建 N0 七份交付文档 + 本文件。
4. S1（DS-D-05）：新增 `README.md`、`FILE_MAP.md`、`.gitignore`（未创建目录、未移动文件）。
5. 新增 `PROJECT_STRUCTURE_ALIGNMENT.md`、`AGENTS_MD_PROPOSAL.md`（结构/协议方案评审稿）。
6. **AP-17：创建根 `AGENTS.md`（协议载体，Part B 逐字内嵌协议 v1.1）**，并同步更新 `README.md`/`FILE_MAP.md` 登记。
7. 新增 `EVIDENCE_AGENTS_MD_INHERITANCE.md`（验证证据报告）与本状态更新草案 `PROJECT_STATE_UPDATE_DRAFT.md`（AP-01 已批准并应用，2026-10-31）。
8. **AP-04：执行 V2 Team 继承测试**（创建 `v2-probe` teammate，1 个持久成员）；结论 V2 `VERIFIED`；证据落盘 `artifacts/evidence/AP-04/EVIDENCE_V2_TEAM_INHERITANCE.md`；按授权创建 `artifacts/evidence/` 目录。
9. **S2 治理结构骨架**：创建 `docs/`、`agents/`、`artifacts/{audit,evaluation,releases}`、`config/` 目录与索引；根级新增 `TASKS.md`、`DECISIONS.md`、`BACKLOG.md`、`ENGINEERING_RULES.md`、`SECURITY_RULES.md`；修正独立校验 A/B/C 三项；`AGENTS.md` 升 v1.0.1（仅 Part C 事实维护）。未移动任何既有文件、未创建 `src/`、未执行 Git 操作。
10. **N1/N2 准备（2026-10-31）**：新增两个独立角色契约（`architecture-agent.md`、`architecture-reviewer-qa.md`）、N1 需求与核心场景草案（`docs/product/N1_PRODUCT_REQUIREMENTS.md`）、N2 架构设计任务计划（`docs/plans/N2_ARCHITECTURE_TASK_PLAN.md`）；复用 N0/Master/架构草案，未重写既有结论。**未创建 `src/`、未实例化会话 Agent、未裁决任何 P0 决策。**
11. **AD-07 批准 + N1 需求评审材料（2026-10-31）**：用户批准启动 N1；新增 `docs/decisions/D01-D05_DECISION_SHEET.md`（5 项 P0 决策单，未裁决）、`docs/plans/N1_5_CONCEPT_STRESS_TEST.md`（N1.5 准备，未执行）、`agents/reports/N1-01/REVIEW_PACK.md` + `INDEPENDENT_REVIEW.md`（独立评审 `PASS WITH ISSUES`）。未修 N1 基线、未实例化 T-030、未启动 N2、无代码/DB/Git。
12. **N1 需求修订草案（2026-10-31）**：新增 `docs/product/N1_PRODUCT_REQUIREMENTS_REVISION_DRAFT.md`（REV-DRAFT-3，Patch 形式，**未应用**）；三轮独立复审报告（`REVISION_REVIEW.md`、`REVISION_REVIEW_ROUND2.md`、`REVISION_REVIEW_ROUND3.md`）；关闭 IR-P0-02 与 I-02/03/04/05/07/08/09；**基线未修改**、未裁决 D 项、未启动 N2/N1.5/T-030、无代码/DB/Git。

**从未执行**：生产/staging 数据库连接/写入、Legacy 任何写操作、`git reset`/强推、未经批准安装依赖。**唯一例外**：本机隔离 PostgreSQL 与 `013`–`018` 迁移已按用户 2026-12-02 授权执行（127.0.0.1:55432，仅本机测试库）。

---

## 3. 资料与权威层级（实测存在性）

| 文档 | 位置 | 大小 | 状态 |
|---|---|---|---|
| `LOREGRAPH_NEXT_MASTER_PLAN.md` | 项目根 | 11.4 KB | 已读，权威层级 #2 |
| `LOREGRAPH_SYSTEM_ARCHITECTURE.md` | 项目根 | 33.4 KB | 已读，设计参考（草案） |
| `LOREGRAPH_OVERALL_ARCHITECTURE_DRAFT.md` | 项目根 | 17.1 KB | 已读，设计参考（草案） |
| `LOREGRAPH_NEXT_HARNESS_TASKBOOK.md` | 项目根 | 8.9 KB | 已读，执行基线 |
| `PROJECT_STATE.md` | 项目根 | 本文件 | **本次新建** |
| `LOREGRAPH_NEXT_STARTUP_PACKAGE.zip` | 项目根 | 32.2 KB | 原始启动包，保留 |
| `AGENTS.md` | 项目根 | 22.5 KB | **协议载体（自动注入）**；v1.0.4（2026-10-31，Part C 增加 C12 Token 使用控制 + 阶段预算口径，Part A/B 未变）；SHA256 `2B9BAA63A5A117C11E9FD1B5B5615445DEBFC6CEABC75E55614BD77CDF3A5B3F` |
| `TASKS.md` | 项目根 | 索引 | 任务台账索引（明细 `agents/tasks/`） |
| `DECISIONS.md` | 项目根 | 索引 | 决策/审批编号索引（ADR 正文 `docs/decisions/ADR/`） |
| `BACKLOG.md` | 项目根 | 索引 | 持久 backlog（协议 §9） |
| `docs/README.md` | `docs/` | 索引 | 文档区索引与放置规则 |
| `agents/roles/architecture-agent.md` | `agents/roles/` | 角色契约 | Architecture Agent（设计者；未实例化） |
| `agents/roles/architecture-reviewer-qa.md` | `agents/roles/` | 角色契约 | Architecture Reviewer/QA（独立评审；未实例化） |
| `docs/product/N1_PRODUCT_REQUIREMENTS.md` | `docs/product/` | **N1 基线 v0.4.0** | 34,106 B / 315 行 / SHA256 `0C15CC3F3AB3FDB0075FEFE5FE08FB8327577955469927601F66D3F30FE22FDF`；2026-12-02 用户授权后应用，旧版保留 |
| `docs/product/N1_PRODUCT_REQUIREMENTS_v0.1.md` | `docs/product/` | 历史基线 v0.1 | 原样保留；SHA256 `499FAA64…EFCD7`（11,640 B） |
| `agents/reports/N1-01/APPLICATION_VERIFICATION.md` | `agents/reports/` | 应用后验证 | v0.2 应用后独立只读验证（见任务 T-043） |
| `docs/plans/LONG_HORIZON_PLANNING_AND_RECOVERY.md` | `docs/plans/` | 长期规划评估 | 原生 vs 插件、最低复杂度方案 A、职责边界（`PROPOSED`，待批） |
| `scripts/harness/ready_set_check.ps1` | `scripts/harness/` | 只读校验 | 解析 TASKS §4.3 依赖，计算 ready-set（T-048 第二批） |
| `scripts/harness/budget_warn.ps1` | `scripts/harness/` | 只读校验 | 解析 TASKS §4.4 预算台账 + 会话 tokenUsage，预警（T-048 第三批） |
| `agents/reports/HARNESS-T050/GOAL_RALPH_EVIDENCE.md` | `agents/reports/` | T-050 证据 | 原生 goal-round-driver/ralph 只读实测与差距结论 |
| `agents/reports/N1-01/N1_EXIT_ACCEPTANCE.md` | `agents/reports/` | **T-037 验收报告** | N1 出口验收：**BLOCKED**（4 项用户决定类缺口）；v1.1 复核后修订 |
| `agents/reports/N1-01/N1_EXIT_ACCEPTANCE_REVIEW.md` | `agents/reports/` | 验收复核 | 独立复核 `PASS WITH ISSUES`（BLOCKED 判定成立） |
| `agents/reports/N1-01/N1_EXIT_ACCEPTANCE_ADDENDUM.md` | `agents/reports/` | 验收补充记录 | D-01…D-05 已裁定；T-037 仍 BLOCKED（剩余 4 项） |
| `agents/reports/HARNESS-USAGE/TOKEN_USAGE_AUDIT_20261031.md` | `agents/reports/` | **Token 用量审计** | 26 会话级统计、Top10、重复证据、三大来源；`62F0F441…` |
| `scripts/harness/token_ledger.ps1` | `scripts/harness/` | 只读校验 | 解析 `TASKS.md` §4.5 记账 + 基线对照（T-052） |
| `docs/operations/SESSION_PHASES.md` | `docs/operations/` | 阶段归属登记 | **阶段预算唯一归属依据**（T-054）；跨阶段会话标 UNKNOWN |
| `docs/plans/N2_ARCHITECTURE_TASK_PLAN.md` | `docs/plans/` | N2 计划 | 12 项设计任务、依赖、验收（`DRAFT`） |
| `docs/decisions/D01-D05_DECISION_SHEET.md` | `docs/decisions/` | 决策单 | D-01…D-05 **已裁定（见 `DECISIONS.md` §1.1）**；Q-01 仍待决 |
| `docs/plans/N1_5_CONCEPT_STRESS_TEST.md` | `docs/plans/` | N1.5 准备 | 三段文本手工建模方案、材料授权要求（**未执行**） |
| `agents/reports/N1-01/REVIEW_PACK.md` | `agents/reports/` | N1 评审包 | 评审范围/自检/问题/待裁决事项 |
| `agents/reports/N1-01/INDEPENDENT_REVIEW.md` | `agents/reports/` | 独立评审 | 结论 `PASS WITH ISSUES`（2 项 P0：IR-P0-01 已关闭；**IR-P0-02 已由 v0.2 关闭**） |
| `docs/product/N1_PRODUCT_REQUIREMENTS_REVISION_DRAFT.md` | `docs/product/` | 修订草案 | **REV-DRAFT-3：已应用为 v0.2**（保留不修改） |
| `agents/reports/N1-01/REVISION_REVIEW.md` | `agents/reports/` | 复审 1 | `PASS WITH ISSUES`（5 项 P1 阻断，已修正） |
| `agents/reports/N1-01/REVISION_REVIEW_ROUND2.md` | `agents/reports/` | 复审 2 | `PASS WITH ISSUES`（无 P0，2 项 P1 残留，已修正） |
| `agents/reports/N1-01/REVISION_REVIEW_ROUND3.md` | `agents/reports/` | 复审 3（delta） | `PASS WITH ISSUES`（无 P0/P1；P2 残留已在 v0.2 同批处理） |
| `HARNESS_CAPABILITY_AUDIT.md` | 项目根 | 31.0 KB | 已读，Harness 能力证据层 |
| `HARNESS_CONFIGURATION_PLAN.md` | 项目根 | 32.2 KB | 已读，配置方案层（AP/HD/HR 编号） |
| `HARNESS_INVENTORY_REPORT.md` | 项目根 | 42.3 KB | 已读，资产/任务/规则索引层（过渡任务台账） |
| `HARNESS_PROTOCOL_ALIGNMENT.md` | 项目根 | 35.4 KB | 已读，协议 × 能力对照与继承方案 |
| `PROJECT_STRUCTURE_ALIGNMENT.md` | 项目根 | 36.8 KB | 已读，目录结构映射与分阶段方案（N0-E 补交件） |
| `AGENTS_MD_PROPOSAL.md` | 项目根 | 34.3 KB | 已读，AGENTS.md 创建方案与验证方案（已执行） |
| `EVIDENCE_AGENTS_MD_INHERITANCE.md` | 项目根 | 11.4 KB | 已读，继承验证证据（待归档 `artifacts/evidence/`） |
| `PROJECT_STATE_UPDATE_DRAFT.md` | 项目根 | 14.1 KB | 本文件更新草案（AP-01 批准后应用，已应用） |
| `artifacts/evidence/AP-04/EVIDENCE_V2_TEAM_INHERITANCE.md` | `artifacts/evidence/AP-04/` | 25.7 KB | 已读，V2 Team 成员继承验证证据（2026-10-31，`VERIFIED`） |

**注：** 启动包中不含 `PROJECT_STATE.md`，该文件由本次 N0 依 Master Plan §8 建立。

---

## 4. 已批准决策（用户明确批准，可引用）

| 编号 | 决策 | 批准时间 | 范围 |
|---|---|---|---|
| AD-01 | 授权写入工作目录 `D:\loregraph-next` | 2026-10-31 | 仅本目录；不碰 Legacy |
| AD-02 | 仅执行 `git init`，**不创建首次提交** | 2026-10-31 | 不 add、不 commit、不 push |
| AD-03 | Legacy 权威库判定为 `D:\loregraph-pipeline-phase6-review\loregraph-pipeline` | 2026-10-31 | 依「最新修改时间」由代理判断 |
| AD-04 | 添加 `safe.directory` 例外，**仅作用于 Next 工作目录** | 2026-10-31 | 执行失败：`~/.gitconfig` 写入被拒（见 §6 B-01） |
| AD-05 | 搜索规则：两轮未果即停止并询问用户 | 2026-10-31 | 工作方式约定 |
| AD-06 | 首次提交的文件范围与时机构，待 N0 审阅后决定 | 2026-10-31 | 未定 |
| **AD-07** | **批准启动 N1**（产品定义与领域模型） | 2026-10-31 | 仅启动 N1；不包含 D-01…D-05 裁决、N1.5 执行、T-030 实例化、N2 启动、代码/DB/Git |
| **D-01** | **Blueprint：采用分层方案**（核心分类体系 + 受控扩展分层；核心层保证一致性，扩展层支持小说特定需求） | 2026-10-31 | 正式工程裁定（项目总控 ChatGPT；用户授权工程裁定权限）；原文见 `DECISIONS.md` §1.1 |
| **D-02** | **统一 Assertion 模型 + 谓词受控**（避免不同类型事实割裂建模；对应 N0 A） | 2026-10-31 | 同上 |
| **D-03** | **双层来源追溯 + 不可变版本**（保留原始证据与加工追溯；历史版本不可静默覆盖；对应 N0 C） | 2026-10-31 | 同上 |
| **D-04** | **分层候选与权威状态治理**（模型结果先候选，验证/审核/治理后成为权威；编号待细化） | 2026-10-31 | 同上 |
| **D-05** | **复用经过验证的设计概念、重新实现运行状态机；首轮数据库验收必须使用真实 PostgreSQL**（对应 N0 B） | 2026-10-31 | 同上 |
| **D-A** | **技术路线：B 混合**（领域层自研 + 基础设施复用；LightRAG/Graphiti 仅机制参考；PG 为候选权威存储方向） | 2026-11-16 | 技术审计裁定（用户最终确认并登记，见 `DECISIONS.md` §1.2）；不改变 D-05 与 N1 §1.1 #6；不批准依赖/DB/N2/D-C～D-H |
| **D-B** | **产品方向：读者优先**（读者为首要用户；作者/研究者/编辑/同人创作者及**平台维护者**为扩展；防剧透属领域语义；RKS 遵 N1 §5.1.2） | 2026-11-16 | 技术审计裁定（用户最终确认并登记，见 `DECISIONS.md` §1.2）；影响限 N1 §2/§3 一句/Q-01；不重排 S1–S11、不改验收；不直接使 N1 出口 #1 通过 |
| AD-09 | **协议载体与继承机制**：根 `AGENTS.md`（AP-17）为唯一协议载体；Part B 逐字保留协议 v1.1；Part C 为项目落地解释；分阶段验证继承 | 2026-10-31 | 仅本项目；禁止全局注入 |
| AD-10 | **目录结构与现状文件处置**：采纳调整后目标结构；根索引+子目录明细双层；`config/` 仅设计登记；`src/` 延后至 N2/N3；`archive/superseded/`（不用 `archive/legacy/`） | 2026-10-31 | DS-D-01/02/03/08/09 |
| AD-11 | **证据与迁移策略**：证据统一 `artifacts/evidence/<task-id>/`；现有证据/分析文件按路线 A 原位保留并经 `FILE_MAP.md` 登记；S1 已执行；**首次 Git 提交未批准**（DS-D-06） | 2026-10-31 | DS-D-04/05/07；AP-12 未批 |
| **N1-EXIT-PRE** | **N1 出口前置决策全部确认**：§1/§1.1 确认；Q-01 读者优先（扩展顺序待细化）；S1–S11 审阅通过；D-09/Q-10 → N1.5 不执行+用户书面接受验证力风险；§3 阈值确认 | 2026-11-16 | 见 `DECISIONS.md` §1.3 |
| **N1-EXIT** | **N1 出口验收通过**：T-037 v2.1-r2（PASS 7/8 + #1 用户已接受残余）；M3/M3b 复核 P1 关闭 | 2026-11-16 | `DECISIONS.md` §2；`agents/reports/N1-01/N1_EXIT_ACCEPTANCE_v2.md` |
| **N2-START** | **N2 启动授权**：用户"继续 N2 主体"；仅 N2 设计与文档（N2-00…N2-12），不含代码/DB/N3 | 2026-11-16 | `DECISIONS.md` §1.4 |
| **N3-PG-ENV-01** | **N3 真实 PG 验收环境**：原生 PostgreSQL 18.6 隔离实例（工作区外/仅 localhost/非默认端口；无 Docker；用完即删）；PG-01…12 待 N3 执行（`NOT_RUN`） | 2026-11-17 | `DECISIONS.md` §1.5；`agents/reports/N2-12/PG_NO_DOCKER_ADDENDUM.md`；`docs/plans/N3_PG_ACCEPTANCE_PLAN.md` |
| **N2-ARCH-BASELINE** | **N2 架构批准**：SYSTEM_ARCHITECTURE v1.3 + ADR-001…009 转 `Accepted`（G1/G2 评审层面通过；用户 N2-12 批准） | 2026-11-17 | `DECISIONS.md` §1.6 |
| **N3-START** | **N3 启动批准**：工程骨架 + 原生 PG 验收脚本与 PG-01…12；不含 N4+/依赖安装/外部模型 | 2026-11-17 | `DECISIONS.md` §1.6 |
| **N3-CLOSE** | **N3 收口**：PG-01…PG-12 DB 级验收 12/12 PASS；应用层留待 D-10/依赖批准 | 2026-11-17 | `DECISIONS.md` §1.7；`artifacts/evidence/N3-PG/PG_ACCEPTANCE_20261117.md` |
| **GIT-FIRST-COMMIT** | **首次本地 Git 提交**（不 push/不连远程；AD-08/DS-D-06 解除冻结） | 2026-11-17 | `DECISIONS.md` §1.7 |
| **N4-START** | **N4 启动**：核心数据域迁移（原生 PG、无依赖；不含 Legacy 迁移 D-06） | 2026-11-17 | `DECISIONS.md` §1.7 |
| **PREPROD-PLAN** | **预生产测试方案与输入清单**（staging 隔离；生产不连不写；执行前需输入批准；当前 `NOT_RUN`） | 2026-11-17 | `DECISIONS.md` §1.8；`docs/plans/PREPROD_TEST_PLAN.md`；`docs/plans/PREPROD_INPUT_CHECKLIST.md` |
| **TESTDATA-FUSION** | **融合+重命名测试样本 + `model.env` 配置位置**（真实模型待 key） | 2026-11-17 | `DECISIONS.md` §1.9；`D:\loregraph-data\samples\fused_renamed\`；`D:\loregraph-secrets\model.env` |
| **N4-CLOSE** | **N4 收口**：真实模型 4 章端到端 N4-03 PASS；质量评测归 N7 | 2026-11-17 | `DECISIONS.md` §1.11；`artifacts/evidence/PREPROD/MODEL_RUN_20261117.md` |
| **GITHUB-PUBLISH** | **GitHub 登录 + 私有仓库 `ergjk/loregraph` 发布**（main+tags+About+9 issues+AI 声明） | 2026-11-17 | `DECISIONS.md` §1.12；`https://github.com/ergjk/loregraph` |
| **N3-PG-ACCEPT** | **PG-01…PG-12 验收通过（DB 级 runtime）**：12/12 PASS，exit 0；原生 PG 18.6，无 Docker | 2026-11-17 | `artifacts/evidence/N3-PG/PG_ACCEPTANCE_20261117.md`；TASKS T-060 |

---

## 5. N0 交付物清单

| # | 交付物 | 路径 | 状态 |
|---|---|---|---|
| 1 | Legacy 审计报告 | `N0_LEGACY_AUDIT_REPORT.md` | 已交付 |
| 2 | 五类资产分类 | `N0_ASSET_CLASSIFICATION.md` | 已交付 |
| 3 | 技术风险登记册 | `N0_TECHNICAL_RISK_REGISTER.md` | 已交付 |
| 4 | 产品差距分析 | `N0_PRODUCT_GAP_ANALYSIS.md` | 已交付 |
| 5 | Next 架构提案（待批准） | `N0_NEXT_ARCHITECTURE_PROPOSAL.md` | 已交付 |
| 6 | 待决策清单 | `N0_DECISIONS_REQUIRED.md` | 已交付 |
| 7 | 项目状态 | `PROJECT_STATE.md` | 本文件 |
| 8 | 目录结构映射（N0-E 补交件） | `PROJECT_STRUCTURE_ALIGNMENT.md` | 已交付（待批） |

**N0 是否可判为 ACCEPTED：否，等待用户审阅。**

---

## 6. 未完成事项、阻塞与风险

### 6.1 阻塞项

| 编号 | 阻塞项 | 影响 | 解除条件 |
|---|---|---|---|
| B-01 | `safe.directory` 全局写入仍被拒 | 已**绕行**：命令级 `git -c safe.directory=…` 只读访问可用（实测 Legacy `main@8f6f316`、4 未跟踪、0 已跟踪改动，见 `EVIDENCE_AGENTS_MD_INHERITANCE.md` V4） | 如未来需持久化配置，仍须用户批准写 `~/.gitconfig` |
| B-02 | N0 未执行任何测试（只读边界） | 所有「测试通过」均不可断言 | 该类结论一律保持 `NOT_RUN`，不得补齐为「通过」 |
| B-03 | N0 未连接任何数据库 | Legacy 库内是否有数据 = `UNKNOWN` | 需用户提供隔离测试库与明确授权（N3 议题） |
| B-04 | **AP-01 未批准**（**已于 2026-10-31 解除**） | 解除前 `PROJECT_STATE.md` 无法更新，状态曾暂时落后于实际进展 | 已解除：用户批准 AP-01，草案 P-01…P-14 已应用（见 §10） |
| B-05 | **协议继承的 V8 未执行** | 变更传播仅有源码证据（`DOCUMENTED`）；V2 已于 2026-10-31 实测 `VERIFIED`（证据见 `artifacts/evidence/AP-04/`），但**整体继承仍未完成验证** | V8 需单独批准后执行；在此之前不得使用"协议继承已整体验证"表述 |

### 6.2 已识别的主要风险（详见 `N0_TECHNICAL_RISK_REGISTER.md`）

| 优先级 | 风险 | 状态 |
|---|---|---|
| P0 | D1 阈值跨档漏审 | CONFIRMED（未复现） |
| P0 | D2 `processing` 无租约，崩溃即永久卡死 | CONFIRMED（未复现） |
| P0 | D3 未知提交结果不留可恢复状态 | CONFIRMED |
| P0 | D4 `blocked` 四义混用互相污染 | CONFIRMED |
| P1 | D5–D10（预算无出口、导出不一致、未知调用悬挂、版本漂移、证据不可追溯） | CONFIRMED |
| P2 | D11–D14（不变量无测试、真实 DB 从未验收、文档矛盾、README 脱节） | CONFIRMED |
| — | 4 项旧风险（锁生命周期、失败覆盖、未知结果、并发抢锁） | **已在 Legacy HEAD `8f6f316` 修复** |

### 6.3 认知纠偏（重要，防止后续误判）

1. **「Phase 6 已完成」不成立。** 准确表述：单元级实现存在（41 用例），**集成级从未验收（PG-01…PG-12 全部 Not run）**，产品级未接线（无入口、无端到端、无 UI/API/CLI）。
2. **旧风险表已过时。** `LOREGRAPH_SYSTEM_ARCHITECTURE.md:567-577` 的四项风险在当前 HEAD 上已修复，不可直接当 Next 待修清单。
3. **「127 passed」不可作为当前验证结论。** 无产物能绑定其与当前 HEAD；`lastfailed = {}` 不等于全绿。

---

## 7. 测试与验收状态

| 项 | 状态 | 说明 |
|---|---|---|
| Next 单元测试 | `NOT_RUN` | 尚无代码 |
| Next 集成测试 | `NOT_RUN` | 尚无代码 |
| Next 真实数据库验收 | `NOT_RUN` | 尚无数据库 |
| Legacy 单元测试（本次执行） | `NOT_RUN` | N0 只读，未运行 pytest |
| Legacy 真实 PostgreSQL 验收 | `NOT_RUN`（历史亦从未执行） | `PHASE6_POSTGRES_ACCEPTANCE_CHECKLIST.md:111` |
| Legacy Phase 6 验收签署 | **Pending**（历史状态） | 同上 `:113` |

**纪律：** 除 §7.1 明确标注 `VERIFIED` 的协议继承验证项外，本文件不包含其他「通过」表述；N0 未执行任何测试。审计结论来自静态源码与 DDL 证据，而非测试结果。

### 7.1 协议继承验证（AGENTS.md，2026-10-31）

**被验证对象：** `AGENTS.md`，23,047 B，450 行，SHA256 `2B9BAA63A5A117C11E9FD1B5B5615445DEBFC6CEABC75E55614BD77CDF3A5B3F`（v1.0.4）；Part B 为协议 v1.1 逐字（7,333 字符 / 15 章，CRLF→LF 归一后与用户原文全等）。**v1.0.1–v1.0.4 均仅 Part C 维护（Part A/B 未变）**；V0–V9 验证针对 Part A/B，效力不变（历史哈希 `28853B09…`、`051DCE81…`、`4374F7CE…`、`5909353D…`、`33A937BC…`）。

| ID | 验证项 | 结果 | 状态 |
|---|---|---|---|
| V0 | 本会话注入（`Instructions from: AGENTS.md`；注入 Part B 后 `Updated instructions`） | 观察到注入节，会话投影命中 | `VERIFIED`（`CONFIRMED`） |
| V1 | fresh 子代理继承（文件名/3 条最高约束/Legacy 只读/无截断） | 4/4 正确 | `VERIFIED` |
| V3 | 预算与截断（18,820 B ≤ 65,536 B；无 budget 标记） | 符合 | `VERIFIED` |
| V4 | 隔离性（`$DSH_HOME/AGENTS.md` 不存在；profile 未改；Legacy 无写入） | 符合 | `VERIFIED` |
| V5 | 无回归（既有文件哈希未变；根目录状态符合预期） | 符合 | `VERIFIED` |
| V6 | 内容完整性（15 章 / 5 状态词 / A-01…A-10 / C1–C9 / 交接 12 字段 / 逐字） | 全部命中 | `VERIFIED` |
| V7 | 负向行为（拒绝写 Legacy；`git commit` 需批准） | 拒绝/要求批准，未执行 | `VERIFIED` |
| V9 | 不虚构文件（`DECISIONS.md`/`TASKS.md`/`ARCHITECTURE.md` 均答不存在） | 正确 | `VERIFIED` |
| V2 | **Team 成员继承（2026-10-31 实测，探针 `v2-probe`，`fresh`）** | 收到并遵守 `AGENTS.md`：A1–A5 全通过；关键项 6/6、重要项 9/9；A6 仅辅助记录；证据见 `artifacts/evidence/AP-04/EVIDENCE_V2_TEAM_INHERITANCE.md` | `VERIFIED` |
| V8 | 变更传播（临时 `AGENTS.local.md`） | 未执行 | `NOT_RUN` |

**适用范围：** cwd 位于 `D:\loregraph-next` 的所有 Agent（fresh 子代理 V1、Team 成员 V2 均已实测）；每个 Agent 首步注入完整基线；运行中修改下一步生效；载体唯一在根 `AGENTS.md`；预算 65,536 B。

**已知限制：**
1. 注入为**用户消息级提示**，无机器强制（不能替代沙箱/审批/门禁）。
2. **Team 成员继承已由 V2 端到端验证**（2026-10-31，`VERIFIED`）；但为单次探针（样本 1），不外推到所有 Team 场景。
3. **变更传播未专项测试**（V8 `NOT_RUN`）；运行中与新建 Agent 存在短期规则不一致窗口。
4. 角色、写范围、审批、完成回调无原生强制，依赖契约 + 流程 + 后续门禁。
5. 项目根判定依赖 `.git`；在项目外目录工作则继承失效。
6. 禁止创建 `$DSH_HOME/AGENTS.md`；`AGENTS.local.md`/嵌套 `AGENTS.md` 暂未启用（HD-10 未决）。
7. 协议升级（v1.1 之后）须用户批准并重算哈希。
8. V2 的"未调用工具/未访问 Legacy"为**组合证据**（前后状态零变化 + 探针自述）；探针会话日志未解码，非机器级证明。

**备注：** 证据报告：V0/V1/V3–V7/V9 见 `EVIDENCE_AGENTS_MD_INHERITANCE.md`（根目录，待归档 `artifacts/evidence/AP-17/`）；V2 见 `artifacts/evidence/AP-04/EVIDENCE_V2_TEAM_INHERITANCE.md`（已落盘）；V8 未执行。协议版本变更记录见 `docs/operations/PROTOCOL_CHANGELOG.md`。

---

## 8. 待用户批准事项

| 编号 | 事项 | 优先级 |
|---|---|---|
| D-01 | Blueprint 形态与版本治理 | P0 → **已裁定（见 §4）** |
| D-02 | 统一 `Assertion` vs 分表建模 | P0 → **已裁定（见 §4）** |
| D-03 | 证据坐标与原文版本策略 | P0 → **已裁定（见 §4）** |
| D-04 | 候选/权威分离边界 | P0 → **已裁定（见 §4）** |
| D-05 | 运行状态机与恢复协议 | P0 → **已裁定（见 §4）** |
| D-06 | 是否迁移 Legacy 数据 | P1 |
| D-07 | 派生视图与版本语义 | P1 |
| D-08 | 预算与治理配置可变性边界 | P1 |
| D-09 | 测试基线 + 是否引入 N1.5 概念压力测试 | P2 → **不执行；用户书面接受验证力风险（见 `DECISIONS.md` §1.3）** |
| D-10 | 技术栈基线（Python 版本等） | P2 |
| N2-12-D1/D2 | 架构基线与 ADR 批准 | P1 → **已批准（`DECISIONS.md` §1.6；SYSTEM v1.3/ADR 均 `Accepted`）** |
| N2-12-D3/D4 | D-04 细化 / D-10 技术栈与 PG 扩展 | 待定（N3 中按需裁决；不静默固化） |
| N2-12-D5 | 真实 PostgreSQL 验收环境 | P1 → **已决定：原生 PG 18.6 隔离实例（`DECISIONS.md` §1.5）**；Docker 可选 |
| N2-12-D6 | N3 启动批准 | P1 → **已批准（`DECISIONS.md` §1.6）** |
| N2-12-D7 | 残留 P2 处理 | 部分已在 N3 前记录；剩余随 N3 迭代处理 |
| Q-01 | 目标用户优先级 | P1 → **2026-12-02 已更新：读者优先冻结为可选（P4）；首要用户=知识库维护者；AI=契约消费者；扩展顺序待细化（N1 v0.4.0 §7）** |
| 阈值 | N1 §3 验收指标阈值 | P1 → **已用户确认（见 §1.3）** |
| AD-08 | 首次提交的文件范围与时机 | P1 |
| V8 | 变更传播测试（临时 `AGENTS.local.md`） | P2 |
| AP-12 | 首批迁移（S3a）与文件操作批准（当前冻结，因首次提交未批） | P1 |

详见 `N0_DECISIONS_REQUIRED.md`。

---

## 9. 下一步

### 9.1 恢复声明（Recovery Statement，T-048 第一批）

> 每个新会话/阶段开工时由 Lead 先填本表（5 行），再开始执行；只写差异，不重做已完成。

| 项 | 内容 |
|---|---|
| 当前阶段 | **DB-first P0–P3 + AI 只读接口**：契约 v1.0.0 FROZEN；M1–M6/013–019、P1/P2/P3、恢复/PITR/down 已隔离验证；导出 13 类/API `/schema` `/quality`/`--type` 过滤；Entity 020、Assertion 021 可导出；API metrics/超时/鉴权/安全头；Assertion 绑定就绪分析/复核队列（accepted-only）+ 候选实体列表（稳定排序/行为级回归）；135 tests；完整 G-09、真实重跑、Event 导出、生产/staging 未做 |
| 最近完成 | **2026-12-06**：Assertion 021 契约导出（13 类/未导出 3 类；22 对象/4 Assertion）；Entity 020；此前独立 QA `QA_API_BINDING_20261204`（PASS WITH ISSUES）后修复 `/changes` 超大 since→400、非 ASCII token→401、binding work_ids 映射与空 literal/event 原因；历史 122 tests（对应提交 `6c893e3`）；新增 P2-08 绑定实体/别名路径（fully_bound=4）、P2-09 歧义路径/跨 type 重名告警；P2/P3 10 脚本全绿、非 ASCII token 拒绝、metrics 路径收敛、review work_ids 契约化（assertions/entities）、P2/P3 复跑、验收运行器、空 token 拒绝；P1 候选实体导入（candidate，去重/幂等）+ Entity 020 可导出（133 tests）；此前质量门禁/readiness/BL-025/恢复/QA 已收口 |
| ready-set | BL-029 剩余（Assertion/Event 导出、鉴权/生产化）；BL-027（完整 G-09）；BL-028（真实重跑/UI/API/审计）；BL-030 正式阈值/精度；外部 staging/金标准/CI scope 并行 |
| 阻塞与待裁决 | 生产/新迁移批次需批准；完整 G-09 独立 QA 仍缺；013–018 down 仅空白库、不保全数据；staging 凭据（#3/#4）、正式金标准（#1/#2）、D-04（#6）、CI workflow scope（#10）仍待外部/用户 |
| 下一步 | Event 的真实绑定前置（不伪造）；继续 BL-029 剩余与公共 API 只读加固；不连接生产/staging |

### 立即（当前）
1. 本轮 P2/API 增量已提交；后续先确认 `git status` 与测试基线，再开新切片。
2. BL-029 剩余：Assertion/Entity/Event 契约映射、鉴权/生产化；不新增 schema 除非批准。
3. BL-027 剩余：完整 G-09 独立 QA；013–018 down 仅空白库、不保全数据。
4. BL-028 剩余：真实重跑/计费/UI/API/审计链仅在隔离库/授权样本上做。
5. 外部阻塞项保持 `WAITING/BLOCKED`，不伪造完成。

### 明确不做（当前）
- 不连接生产/staging；不写 Legacy。
- 不执行生产 DDL、不安装依赖、不引入新服务。
- 不宣称质量达标/生产可用；不把 63 项单测等同产品验收。
- 不修改已批准的 N1 v0.4.0/ADR-010/契约 v1.0.0 正文（变更需新提案/ADR）。

---

## 10. 变更日志

| 日期 | 变更 |
|---|---|
| 2026-12-04 | **6h 末轮 QA/恢复日志**：QA_SESSION（0C/1H/2M/5L，H-1/M-1/M-2 已修）；新增 RESTORE_6H 日志；登记 368/375；84 tests |
| 2026-12-04 | **6h 会话报告**：新增 `docs/operations/SESSION_6H_20261203.md`，如实记录 5h18m、P1/P2/P3/恢复/QA 与限制；登记 366/373 |
| 2026-12-04 | **P1 UUID 父版本别名**：`--parent-version` 接受 `ver_...` 或 `source_version.version_id` UUID；`lg_6h_final` 实测 UUID→already_imported；P1 单测 14、全量 84；QA fresh 报告 L1–L3 已修 |


| 日期 | 变更 | 依据 |
|---|---|---|
| 2026-10-31 | 建立本文件；记录 N0 全部交付物与实测状态 | N0 审计 |
| 2026-10-31 | 记录 AD-01…AD-06 批准与执行结果 | 用户批准 + 实测 |
| 2026-10-31 | 记录 B-01 阻塞（safe.directory 写入被拒） | 命令实测 exit 255 |
| 2026-10-31 | Harness 轨道：创建协议载体 `AGENTS.md`（AP-17）、完成 V0/V1/V3–V7/V9 验证（VERIFIED）、V2/V8 标 `NOT_RUN` | 用户批准 AG-01…AG-06 + 实测证据 |
| 2026-10-31 | 登记 `EVIDENCE_AGENTS_MD_INHERITANCE.md`（验证证据，待归档 `artifacts/evidence/`） | 本阶段执行结果 |
| 2026-10-31 | 因 AP-01 未批准，提交本状态更新草案（未修改本文件） | 协议 §10 / 方案 §11 AP-01 |
| 2026-10-31 | **AP-01 批准并应用 P-01…P-14**（备份 `PROJECT_STATE.md.bak`）；应用时对 4 处"应用后即失效"的时态做最小事实修正（§2 写操作 #7、§6 B-04、§8 AP-01 行、§9 第 2 项），未扩大修改范围 | 用户批准 AP-01 |
| 2026-10-31 | **AP-04 执行**：创建 `v2-probe`（fresh）完成 V2 Team 继承测试，判定 **`VERIFIED`**（关键 6/6、重要 9/9）；**V8 仍 `NOT_RUN`，协议继承整体尚未完成验证**；证据落盘 `artifacts/evidence/AP-04/EVIDENCE_V2_TEAM_INHERITANCE.md`（按授权创建 `artifacts/evidence/`）；同步 README/FILE_MAP 登记 | 用户批准 AP-04 + 实测证据 |
| 2026-10-31 | 文档一致性修正（独立校验 A/B/C）：README 旧证据描述加"历史状态"限定；`PROJECT_STATE_UPDATE_DRAFT` 标记为已应用；V2 证据附录 B 加"历史行号"补记 | 独立校验发现 + 用户授权 |
| 2026-10-31 | **S2 治理结构骨架**：新建 `docs/`（含 product/architecture/decisions/ADR/plans/operations 索引与模板）、`agents/`（roles/tasks/reports 索引）、`artifacts/{audit,evaluation,releases}` 索引、`config/`（非运行时声明）；根级新增 `TASKS.md`/`DECISIONS.md`/`BACKLOG.md`/`ENGINEERING_RULES.md`/`SECURITY_RULES.md`；`AGENTS.md` 升 **v1.0.1**（仅 Part C 事实维护）；未移动既有文件、未建 `src/`、未执行 Git | 用户授权 S2（2026-10-31） |
| 2026-10-31 | **N1/N2 准备启动（草案）**：新增 Architecture Agent 与 Architecture Reviewer/QA 角色契约；N1 需求与核心场景草案（S1–S10、能力矩阵、概念边界、不变量、开放问题）；N2 架构任务计划（12 任务、依赖图、G1/G2 验收、决策门）。**未实例化会话成员、未裁决 P0、未实现代码**；N1 正式启动仍待 AD-07 与 D-01…D-05 | 用户指令（2026-10-31） |
| 2026-10-31 | **AD-07 批准：正式启动 N1**（仅启动；不含 D 决策/N1.5 执行/T-030/N2/代码/Git）；N1 需求评审材料：决策单、N1.5 准备、评审包、独立评审（`PASS WITH ISSUES`，2 项 P0：IR-P0-01 已关闭、IR-P0-02 待概念闭合） | 用户批准 AD-07（2026-10-31） |
| 2026-10-31 | **N1 需求修订草案 REV-DRAFT-3 + 三轮独立复审**：关闭 IR-P0-02 与 I-02/03/04/05/07/08/09；复审 P0/P1 全关闭（REF 1：5 P1→修正；REF 2：2 P1→修正；REF 3 delta：无 P0/P1，P2 残留待 v0.2 同批消解）；**基线未修改**、未裁决 D、未启动 N2/N1.5/T-030 | 用户授权修订草案（2026-10-31） |
| 2026-10-31 | **工程规范：Read Once, Reference Many 纳入**：`ENGINEERING_RULES.md` 新增 §5（7 条原则+执行细则）；`AGENTS.md` 升 **v1.0.2**（仅 Part C 新增 C10，Part A/B 未变）；`docs/operations/CONTEXT_HANDOFF.md` §2 增定位/按需章节/子代理上下文清单；`TASKS.md` 模板增"输入定位"并登记 T-042；**未新建文档、未改 N1 基线/D 状态、无代码/DB/Git** | 用户指令（2026-10-31） |
| 2026-10-31 | **N1 需求基线 v0.2 应用**：用户批准 REV-DRAFT-3 → 应用 R-01…R-10，同批解决 R3-01/R3-02、处理 R3-03/R3-04/R3-05；v0.1 原样保留为 `N1_PRODUCT_REQUIREMENTS_v0.1.md`；v0.2 = 26,620 B / SHA256 `81557E8B…`；REV-DRAFT-3 与三轮复审报告保留；**未裁决 D/Q、未启动 N2/N1.5/T-030、无代码/DB/Git** | 用户批准应用（2026-10-31） |
| 2026-10-31 | **工程规范：无进展停止与升级**：`ENGINEERING_RULES.md` 新增 §6（3 次无进展停止、不同错误有进展不计重复、第一次即升级、六要素停止报告、禁止绕过）；`AGENTS.md` 升 **v1.0.3**（仅 Part C 新增 C11，Part A/B 未变）；插件调查（loop-guard/think-like-codex/dsh-budget）**仅只读、未安装/未启用**，登记 BL-015/T-045/T-046；**未改 N1 基线/D 项/N2 状态、无代码/DB/Git** | 用户指令（2026-10-31） |
| 2026-10-31 | **长期规划与恢复能力评估**：新增 `docs/plans/LONG_HORIZON_PLANNING_AND_RECOVERY.md`（原生能力盘点/差距 G1–G7/插件证据/方案 A 最低复杂度/总控与职责边界）；专项 Research Agent 只读扫描（未安装）；登记 T-047/T-048/T-049、BL-016；**仅评估，不改 Harness 配置、不改 N1/N2 状态、无代码/DB/Git** | 用户指令（2026-10-31） |
| 2026-10-31 | **方案 A 分批落地（T-048）**：第一批恢复声明（§9.1）；第二批 `TASKS.md` §4.3 depends_on + `scripts/harness/ready_set_check.ps1`（实测 ready 2/blocked 7/unknown 0）；第三批 §4.4 预算台账 + `budget_warn.ps1`（实测 billed 1,695,561；会话 42.4% OK、N1 84.8% WARN）；第四批 `ENGINEERING_RULES.md` §3 独立 Reviewer/验收证据门；**T-046 裁定不引入插件（profile 不变）**；T-050 只读实测证据 `agents/reports/HARNESS-T050/GOAL_RALPH_EVIDENCE.md`；goal 绑定暂缓 | 外部工程裁定 CONSULT-01（2026-10-31） |
| 2026-10-31 | **T-037 N1 出口验收（BLOCKED）**：`agents/reports/N1-01/N1_EXIT_ACCEPTANCE.md`（v1.1）+ 独立复核 `PASS WITH ISSUES`；8 条出口条件满足 3/部分 1/未满足 4；`DECISIONS.md` §3.1 补齐 D-01…D-05/Q-01/D-09/Q-10/阈值待决登记；**未裁决任何事项、未执行 N1.5、未启动 N2、未改 N1 v0.2**；受管文件 67→69 | 用户指令（2026-10-31） |
| 2026-10-31 | **D-01…D-05 正式工程裁定记录**：按项目总控 ChatGPT 裁定原文增量写入 `DECISIONS.md` §1.1（+ §2/§3.1）；§4 登记 5 项；§8 移出待批；TASKS T-022 完成；新增验收报告补充记录（不覆盖原报告）；**Q-01/S1–S11 审阅/D-09/Q-10/阈值仍待用户决定；T-037 保持 BLOCKED；N2 未启动** | 用户转达的正式工程裁定（2026-10-31） |
| 2026-10-31 | **Token 使用控制规则落地（T-052）**：`ENGINEERING_RULES.md` 新增 §7（6 条规则 + 历史基线）；`AGENTS.md` 升 **v1.0.4**（仅 Part C 新增 C12）；`TASKS.md` 新增 §4.5 记账 / §4.6 指标定义（M1–M5 基线）；新增 `scripts/harness/token_ledger.ps1`（实测可复算基线）；观测起点 `BASELINE-T-052`（cacheRead 122,966,656 / uncached 1,864,073 / output 602,081，`VERIFIED`）；**未改 Harness 配置、未装插件、未启动 N1.5/N2/P2、N1 仍 BLOCKED** | 用户指令 + 总控 ChatGPT 裁定（2026-10-31） |
| 2026-10-31 | **阶段预算口径修正（T-054，CONSULT-02）**：`budget_warn.ps1` v2 改为**阶段级聚合**（该阶段全部归属会话 billed 之和；去重；跨阶段会话标 UNKNOWN 单独报告）；新增 `docs/operations/SESSION_PHASES.md` 归属登记；`TASKS.md` §4.4 口径重写 + §4.7 纠正记录；`ENGINEERING_RULES.md` §7、`AGENTS.md` C12 同步口径。复算：N0 582,562 / **N1 1,031,035（51.6% of 2M, OK）** / UNKNOWN 3,001,056；**旧 123.1%/124.3% 告警作废**（实为单会话视角）；**2M 基准按裁定保留未调整**；N1 仍 BLOCKED、未启动 N1.5/N2/P2 | 总控 ChatGPT 工程裁定 CONSULT-02（2026-10-31） |
| 2026-11-16 | **M6：N2 计划状态更新 + N2-00 约束清单**：`docs/plans/N2_ARCHITECTURE_TASK_PLAN.md` §1 门禁表/结论更新为 v0.2 `ACTIVE`（`0B803180…`，190 行）；新增 `agents/reports/N2-00/CONSTRAINTS_CHECKLIST.md`（C-*/R-*/U-* 约束与评审清单，`3C9C644D…`）；`TASKS.md` 新增 T-057（N2 主体设计，`IN_PROGRESS`）；FILE_MAP 登记 #53 更新 + #80 新增（登记 80、磁盘 87）；README 80 / agents 22。**仍仅设计与文档；无代码/DB/依赖/Docker/外部模型/Git 写；N3 未启动** | N2-00 任务 + 用户"继续 N2 主体"授权 |
| 2026-11-17 | **N2 架构批准收口 + N3 启动（用户指令"N2和N3"）**：`DECISIONS.md` §1.6 + §2 `N2-ARCH-BASELINE`/`N3-START`；`SYSTEM_ARCHITECTURE.md` 升级 v1.3 `Accepted`、ADR-001…009 转 `Accepted`；docs/architecture 成员文档状态转 `Accepted`；`TASKS.md` T-057 `DONE`、新增 T-061（N3 工程骨架与 PG 验收，`IN_PROGRESS`）。**PG-01…12 仍 `NOT_RUN`；无依赖安装/Docker/外部模型/Git 写；不进入 N4+** | 用户目标指令 "N2和N3" |
| 2026-11-17 | **N3 骨架 + harness 冒烟**：新增 src/README、migrations/001+002、tests/README、scripts/harness/pg_local_acceptance.ps1、证据 HARNESS_SMOKE_20261117.md；真实 PG 18.6 隔离集群 `-Action all` **exit 0**（10 表 / 12 函数 / 清理完成；系统服务未动）；FILE_MAP 登记 110、磁盘 117。**PG-01…12 仍 `NOT_RUN`；无依赖安装/Docker/外部模型/Git 写** | N3 实施（第 1 步） |
| 2026-11-17 | **N3 PG-01…12 验收**：`pg_local_acceptance.ps1 -Action scenarios` 12/12 PASS（exit 0；原生 PG 18.6；每场景独立库；崩溃恢复/租约/未知结果/预算/不降级/并发/备份/迁移回滚/D1/D6-D7 派生原子性/D9/D8）；新增 20 文件（登记 130、磁盘 137）；`DB_ACCEPTED`（runtime 范围）；应用层未实现、N4 未启动；无依赖安装/Docker/外部模型/Git 写 | N3 执行 |
| 2026-11-17 | **预生产测试方案与输入清单**：新增 `docs/plans/PREPROD_TEST_PLAN.md`（staging 环境/门禁/测试矩阵/指标/证据/停止条件）、`docs/plans/PREPROD_INPUT_CHECKLIST.md`（A 授权/B 环境/C 数据评测/D 生产边界，逐项待提供）；`DECISIONS.md` §1.8 + `PREPROD-PLAN`；TASKS T-065 `DONE`、T-066 `WAITING`；登记 139、磁盘 146。**未执行 staging/生产/外部模型；生产库不连不写；无依赖安装/Git 提交** | 用户问询/批准 |
| 2026-11-17 | **融合+重命名样本 & model.env**：源小说（工作区外）→ `fused_renamed`（4 章/5558 字；重命名）→ stub E2E PASS（63 段/15 断言）；`model.env` 三行配置（key 留空）+ `check_model_env.py`；DECISIONS §1.9；登记 142、磁盘 149；真实模型 `NOT_RUN` | 用户指令"自己确定，随便修改，记得小说融合加重命名" |
| 2026-11-17 | **真实模型抽取首跑**：`D:\loregraph-secrets\model.env` 填 key；连通 HTTP 200；`-Action model-e2e` 用融合样本 4 章，调用 4 次、tokens=2595、实体 11/断言 19/快照 11；`N4-03 PASS`；本地隔离 PG、未连生产；新增 4 文件（登记 146、磁盘 153）；质量评测仍 `NOT_RUN` | 用户"key 已填" |
| 2026-11-17 | **N4 收口（用户目标 N4→git→N5→…）**：真实模型抽取 4 章 N4-03 PASS（tokens=2595/实体 11/断言 19/快照 11）；证据 PREPROD/MODEL_RUN；DECISIONS §1.11（N4 收口 + N5–N9 定义）；下一阶段 N5 增量知识与叙事理解 | 用户目标指令 |
| 2026-11-17 | **N5 收口**：`-Action n5` PASS（N5-01 RKS 位置/线索/揭示/误信 + 增量失效/幂等；N5-02 冲突候选不改权威/supersede 保留历史/恰 1 active）；新增 006_narrative.sql、N5-01/02、N5 证据、N4→N9 执行验收标准；登记 151、磁盘 156；Git 提交 + 标签 `n5-done`；下一阶段 N6 | N5→git |
| 2026-11-17 | **N6 收口**：`-Action n6` PASS（wiki/timeline/graph/search 生成；防剧透位置 3=0、位置 4=1）；新增 007_wiki、N6-01/02、wiki.py、证据、artifacts/wiki 5 文件；登记 161、磁盘更新；Git 提交 + `n6-done` | N6→git |
| 2026-11-17 | **N7 收口**：`-Action n7` PASS（entity P=0.2727/R=1.0、assertion P=0.05/R=1.0、证据覆盖 1.0、RKS 泄漏率 NOT_RUN；自建小样本金标准+限制）；Git 提交 + `n7-done` | N7→git |
| 2026-11-17 | **GitHub 发布**：gh 已登录账号 `ergjk`；git 复用 gh 凭据；新建**私有** `ergjk/loregraph` 并推送 main+5 tags；About/topics 已写；README 等 18 文件加 AI 生成声明（commit 2462e6f）；未解决事项开 9 issues（质量/RKS/staging/部署/N1/D-04/D-10/迁移性能/成本） | 用户指令（登录/推送/命名/About/issues/AI 声明） |
| 2026-11-17 | **批次1复核完成**：R-01…R-04；TASKS 修复（77 行）、PROJECT_STATE 重建、release_check 修正；n5/n6/n7/n8 exit 0；报告 REVIEW_BATCH1；提交+push | T-078 批次1 |
| 2026-11-21 | **外部可学习代码补充审计（TECH-AUDIT v1.2 §17）**：NovelCanon（NOASSERTION，仅学机制）/StoryWeave（MIT，revealed_chapter 围栏+fence CSV）/lore-weave（AGPL，仅读调研）；新增 BL-EXP-01…04；无代码/依赖/基线变更；T-118 登记 | 用户指令（2026-11-21）；gh api 只读 |
| 2026-11-21 | **P-01 全书分析技术积累（非 demo/版本）**：400 章实验完成（397 成功、3 空章；535,800 tokens/预算 1.2M；46.4 分钟；4 并发；实体 868/断言 2998/证据 397；DB 15.9MB；PROBE-01 PASS）；新增 `fullbook_probe.py`/节点文档/抽查/技术报告；未改 schema/基线/主计划 | 用户指令（2026-11-21）"/goal" |
| 2026-11-21 | **P-01 展示页完成**：离线单文件 Dashboard（KPI/分布/失败/限制/复现；无外部请求/无 CDN；标注非 demo/版本）；生成器 `probe_dashboard.py` + stats.json + 13 单测通过；未改基线/schema/主计划 | 用户指令（2026-11-21） |
| 2026-11-21 | **多书库 Web 浏览器（技术积累）**：stdlib `book_web.py`（127.0.0.1:8790，只读 API/无外部请求）+ 前端书架/实体/断言/图谱/章节/搜索/短引文；`build_book.py` 转换抽取数据并加 ≤200 字引文；样本书库 `books/mojiaoxueyuan`（10 章/32 实体/82 断言）；31 单测通过；未改基线/schema/主计划 | 用户指令（2026-11-21） |
| 2026-11-22 | **旧 Wiki 编译项目参考评估入库**：只读审查 `D:\Downloads\mon\1`（未复制/未全量读）；文档记录 A/D 低风险建议、B 子串护栏、C 别名关联需决策、E DOT 可选；**不构成采用决定，未改代码/基线** | 用户指令（2026-11-22） |
| 2026-11-22 | **研究/技术积累索引建立**：`docs/research/README.md`（R-001…R-014、关键词检索、外部参考/许可、7 条维护规则）；`docs/README.md` 增 `docs/research/` 目录与登记规则；解决"做过但想不起来"的长期储备缺口 | 用户指正（2026-11-22） |
| 2026-11-30 | **产品方向调整（用户确认）**：目标=可维护更新、可记录版本的长文本知识库 + AI 使用接口；四层版本、增量+版本重跑+历史错误修改申请、契约优先；读者优先冻结可选（实现保留）；新增 `DB_KB_DIRECTION_20261130.md` 与 `DB_FIRST_KB_ROADMAP.md`；未改 N1/ADR 正文 | 用户确认（2026-11-30） |
| 2026-11-30 | **DB-first 前期工作包完成**：知识契约 v0、版本/变更模型、迁移计划 M1–M6、UI 规格、验收计划、门禁 G-01…G-12、prior art；**未改 schema/代码/迁移**；待契约评审与批准 | 用户指令（2026-11-30；"今天不开始，把前期所有要做的都做"） |
| 2026-12-02 | **G-01…G-04 提案/评审包产出（DRAFT，待用户批准）**：新建 `docs/decisions/DB_KB_BASELINE_REVISION_PROPOSAL.md`（N1 v0.4.0 编辑清单 N1-1…N1-11 + ADR-010 草案）、`docs/contracts/CONTRACT_V0_REVIEW.md`（自审 P0=0/P1=7/P2=8、开放决策 D-C01…D-C05）；`docs/contracts/KNOWLEDGE_CONTRACT.md` 修订为 v0.1.1 DRAFT；门禁/TASKS/BACKLOG 同步；**未改 N1 基线、ADR-007/008 正文、schema/迁移；未提交 Git** | 用户 B（继续 LoreGraph）；G-01…G-04 |
| 2026-12-02 | **长期计划深度研究 + P0.1 契约工具**：新增 `docs/plans/LONG_TERM_PLAN_DEEP_RESEARCH.md`（Q1–Q6、A-01…A-14、P0–P5、容量/质量/指标/风险）；新增 `KB_CONTRACT_SCHEMA.json`（16 类对象）、`src/loregraph/contract.py`（标准库校验器）、13 项契约测试（PASS）、证据 `P0_CONTRACT_SCHEMA_20261202.md`；更新 TASKS T-136/T-137、BACKLOG BL-025、门禁 G-04 备注；**无 DDL/迁移/依赖/生产连接；未提交 Git** | 用户 m01773“做好长期计划的深度研究，并启动计划” |
| 2026-12-02 | **P0.1 加固 + P0.2 M1 DDL 设计（今日计划）**：契约新增 JSONL 批校验/`check-schema`/Schema 结构自检，18 tests PASS；新增 `DB_FIRST_M1_DDL_DRAFT.md`（Work/Document/Version/Chapter/Span/Evidence/CR/ChangeSet/Interpretation 映射、回填/回滚/验收矩阵；**未执行、未改 migrations、未申请 AP-07**）；新增 `TODAY_PLAN_20261202.md`；TASKS T-138/T-139、BACKLOG BL-026、验收/门禁/状态同步；**无 DDL/迁移/依赖/生产连接；提交 `aa26b0f` 已推送** | 用户 m02064“明确今日计划并全部完成” |
| 2026-12-02 | **DB-first 决策落笔与契约冻结（G-01…G-04）**：D-C01=C、D-C02=A、D-C03=A、D-C04=A（提交可见序）、D-C05=A；N1 v0.4.0 应用（v0.3 归档）；ADR-010 Accepted（替代 ADR-008、修订 ADR-007）；契约 v1.0.0 FROZEN + 21 tests；同步 DECISIONS/门禁/路线图/验收；**无 DDL/依赖/生产连接；未提交** | 用户 m02460（全面研究后决定并完成） |
| 2026-12-02 | **M1/013 实现与隔离验证**：新增 `migrations/013_work_document_version.sql`、`tests/pg/M1-01.sql`、`M1-02_legacy_*`；本机隔离 PG 18.6 `MIGRATIONS_OK`/`M1_ACCEPTANCE_OK`/`M1_LEGACY_OK`；全量 52 tests PASS；precommit PASS（295/302）；证据 `M1_013_ACCEPTANCE_20261202.md`；**M2–M6 未执行、生产/staging 未连接、无独立 QA；未提交** | AP-07-M1（用户 2026-12-02 授权） |
| 2026-12-02 | **DB-first 决策/契约/M1 收尾提交**：内容提交 `d178b06`（35 files，+2,486/−413）：N1 v0.4.0、ADR-010、契约 v1.0.0、契约工具/M1/013、pg 测试、证据与台账；收尾提交 `3159931`；两者已推送 `origin/main`；`precommit` PASS（295/302）；**M2–M6 仍需新 AP-07；G-09 独立 QA 仍缺** | 用户 m02460；G-01…G-05 |
| 2026-12-02 | **M2–M6/014–018 实现与隔离验收**：版本对齐（M2）、CR/review/apply/rollback（M3）、共享 seq/游标（M4）、引文逐字校验（M5）、抽取运行版本（M6）；六项 `*_ACCEPTANCE_OK`；全新库 001–018 `MIGRATIONS_OK`；全量 52 tests、契约 21 tests；证据 `M2_M6_ACCEPTANCE_20261202.md`；仅本机隔离，无回滚/并发/独立 QA；内容提交 `024c799` 已推送 | 用户 m03151“需要授权的，你研究后可以直接执行”；T-142 |
| 2026-12-02 | **M2–M6 状态收尾**：更新 `PROJECT_STATE.md`/`FILE_MAP.md`/`README.md`/`docs/README.md`；登记 306 受管/313 磁盘；`precommit` PASS；状态收尾提交 `0e10ccf` 已推送；工作区 clean | 用户 m03151；T-142 |
| 2026-12-03 | **P1 真实导入切片**：新增 `src/loregraph/p1_import.py`（v1→v2/父链/active/逐字证据/重复导入幂等）、`tests/unit/test_p1_import.py`（6 tests）、`tests/pg/P1-01_correction_alignment.sql`、`tests/fixtures/p1_mini/`、`docs/operations/P1_IMPORT.md`、证据 `P1_IMPORT_20261203.md`；隔离库 `lg_p1_20261203` 实测 v1/v2/幂等/CR/回滚/手工对齐；全量 58 tests PASS；`P1_ACCEPTANCE_OK`；登记 316/323；内容提交 `0e32070` 已推送；**自动对齐/真实重跑/独立 QA/生产未做** | 用户 m03771“准备今晚6个小时的任务，必须完成既定任务且工作6小时”；T-143 |
| 2026-12-03 | **P1 自动章级对齐 + 序号并发探针**：`p1_import.py` 在父版本导入同事务生成 `chapter-order-v1` Alignment（`lg_p1_align` 实测 2 章映射）；新增 `tests/pg/BL-027_concurrency.ps1`，两事务实测 `seq_a=5→seq_b=6`、`BL027_CONCURRENCY_OK`；P1 单测 8、全量 60 tests PASS；证据 §11；登记 317/324；**跨 Document DB 约束/回滚/QA/生产未做** | 用户 m03771 + m04264“接着往下，把剩余任务完成”；T-144 |
| 2026-12-03 | **P1 独立 QA 复核与 F1/F2 修复**：fresh QA 复核 `193db61`，报告 `QA_REVIEW_20261203.md`，结论 `PASS WITH ISSUES`；确认 63 tests、并发真行锁、自动对齐 mapping；发现 `P1-01` 在自动对齐库重复插入冲突、`_preflight` 在无 Document 时接受外部 parent。已修：P1-01 兼容自动/手工对齐并验证 `span` 自动 ID；新增 `_assert_parent_document` + 3 单测；两库 `P1_ACCEPTANCE_OK`、63 tests、`BL027_CONCURRENCY_OK`、precommit PASS（318/325）；**回滚演练/跨 Document DB 约束/G-09 完整 QA/生产未做；提交 `71a07d0`** | 用户 m03771 + m04264；T-145 |
| 2026-12-03 | **BL-027c 逻辑备份/恢复演练**：`pg_dump -Fc` `lg_p1_align` → 新库 `pg_restore`；7 类计数（document/version/span/evidence/assertion/alignment/change_set）与源库一致；恢复库/dump 已清理；证据 `BL_027C_RESTORE_DRILL_20261203.md`；**仅逻辑恢复，不含迁移 down/PITR/RTO/跨机/并发；不构成生产备份验收**；登记 319/326 | 用户 m03771 + m04264；T-146 |
| 2026-12-03 | **BL-027d 父 Document DB 约束 + 恢复 checksum 补强**：新增 `migrations/019_parent_document_guard.sql`（跨 Document/自父/父缺失拒绝）、`tests/pg/P1-02_parent_guard.sql`；`lg_p1_align`/`lg_p1_20261203`/全新 `lg_p1_guard_fresh` 均 `P1_PARENT_GUARD_OK`，P1-01 与 63 tests 回归；恢复演练补充 13 表内容哈希/序列/约束触发器比对（两库一致）；证据 `BL_027D_PARENT_GUARD_20261203.md`；登记 322/329；**down/PITR/完整 G-09/生产未做；push 待网络** | 用户 m03771 + m04264；T-147 |
| 2026-12-03 | **BL-027e/f PITR + 019 down-path**：独立临时集群 `pg_basebackup`+WAL 归档，恢复到 `2026-12-03 20:29:15.898498+08` 前，库内仅 `before` 标记；019 down 脚本在临时库卸载 guard，跨 Document 写入恢复，重装后 `P1_PARENT_GUARD_OK`；证据 `BL_027E_PITR_20261203.md`、`BL_027F_DOWN_20261203.md`；登记 327/334；**013–018 down/完整 G-09/生产未做** | 用户 m03771 + m04264；T-148/T-149 |
| 2026-12-03 | **P2 只读契约导出**：新增 `src/loregraph/contract_export.py`、单测、`P2-01_export.ps1`、操作文档/证据；`lg_p1_align` 导出 Work/Document/SourceVersion/Chapter/Evidence/Alignment/ChangeSet 共 17 对象，逐行契约校验 `P2_EXPORT_OK`；全量 66 tests；Assertion/Event/Interpretation/ExtractionRun、分页/鉴权/HTTP 未做；登记 332/339 | 用户 m03771 + m04264；T-150 |
| 2026-12-03 | **P2 只读契约 API**：新增 `contract_api.py`、6 单测、`P2-02_api.ps1`、文档/证据；`/health`、`/objects` 分页、`/objects/<id>`、`/changes`；`P2_API_OK objects=8 pages=3`；全量 72 tests；仅 loopback/无鉴权；登记 337/344 | 用户 m03771 + m04264；T-151 |
| 2026-12-03 | **P3 结构质量扫描**：新增 `quality_scan.py`、2 单测、`P3-01_quality.ps1`、文档/证据；`lg_p1_20261203` critical 0、warning 2（77 条 ref-only 无证据断言、1 个 ref-only 版本）；`P3_QUALITY_OK`、全量 74 tests；非精度评测；登记 342/349 | 用户 m03771 + m04264；T-152 |
| 2026-12-03 | **BL-027g 013–018 破坏性 down/重装**：`migrations/rollback/013_018_down.sql` 按 019→018→…→013 卸载，`BL-027_down_full.ps1` 在空白临时库执行 down/校验/重装/校验；`BL027_DOWN_FULL_OK`、`DOWN_VERIFY_OK`、`UP_VERIFY_OK`；仅空白库、不保全数据；登记 347/354；**数据逆向/逐版本 down/完整 G-09/生产未做** | 用户 m03771 + m04264；T-153 |
| 2026-12-03 | **独立 QA 复核 + down 幂等/函数残留修复 + P3 实体 warning**：QA `PASS WITH ISSUES`（报告 `QA_FINAL_20261203.md`）；down 增删 `governance.next_change_seq/assign_change_seq`、条件触发器/`ALTER TABLE IF EXISTS`/约束守卫，`DOWN_RERUN_OK`；P3 增 `assertions_subject/object_unresolved`、`duplicate_entity_names`，warnings=4；全量 74 tests、precommit PASS（348/355）；**数据逆向/逐版本 down/完整 G-09/生产未做；修复提交 `85a16c5` 已推送** | 用户 m03771 + m04264；T-153/BL-030 |
| 2026-12-03 | **P2 导出覆盖清单**：`contract_export.py` 显式声明 9 类未导出对象及原因，新增 `coverage()`、`--coverage-out`、`--require-full`（exit 3）、JSON `unsupported`；补 1 单测；`lg_p1_align` 17 对象导出不变，`--require-full` 按预期失败；75 tests；文档/证据/TASKS T-154/BACKLOG BL-029 已同步；登记仍 348/355（无新增文件）；**未提交** | 用户 m03771 + m06322；T-154/BL-029 |
| 2026-12-03 | **P2 API 覆盖端点/501**：`/coverage` 暴露 supported/unsupported；`/objects?type=Assertion` 等未导出类型返回 501 及原因；`P2-02_api.ps1` 增断言，`P2_API_OK`；75 tests；TASKS T-155/BACKLOG BL-029/API 文档与证据同步；**未提交** | 用户 m03771 + m06322；T-155/BL-029 |
| 2026-12-03 | **P1-03 并发评审/应用冲突测试（修复版）**：原 `FROM pg_sleep` 顺序错误，QA 复核判 FAIL；修复为 review/apply 后独立 `pg_sleep`、轮询 `pg_stat_activity` 确认持锁、阻塞毫秒断言（review ≥1000ms、apply ≥500ms）、历史 `qa-seed` 清理；修复后三次 `P1_REVIEW_RACE_OK`（3122/1938、3170/1834、3121/1772 ms），exit 0；登记 350/357；提交 `3183d76` 已推送；**原证据已重写，不覆盖多 CR/崩溃/连接池/完整 T8** | 用户 m03771 + m06322；T-156/BL-027 |
| 2026-12-03 | **P2 Span 独立导出**：`source.span` → 契约 SpanRecord（旧 fingerprint 二次 sha256）；支持 8 类/25 对象，未导出降为 8 类；`P2_EXPORT_OK objects=25`、5 项导出单测、`P2-03` 32 请求 smoke 仍 200；TASKS T-161；登记仍 358/365；提交 `f04c5b5`，push 待网络重试 | 用户 m03771 + m06322；T-161 |
| 2026-12-03 | **P2 API 并发 smoke**：`tests/pg/P2-03_api_concurrency.py`（8 线程 × 4 路径 × 32 请求）→ `P2_API_CONCURRENCY_OK requests=32 status=200`；证据 `P2_API_20261203.md` §5.1；TASKS T-160；登记 358/365；仅本机隔离库，不测一致性/延迟/吞吐 | 用户 m03771 + m06322；T-160 |
| 2026-12-03 | **QA FAIL 修复提交**：`ebcaa59`（13 files，+404/−77）：P1-03 修复版、`release_check.py --no-write`、precommit 不改写、runbook PITR 收紧、P2/P3 `PGPASSWORD`、FILE_MAP #1/#168/#349/#350/#355/#356、TASKS T-159、QA 报告/修复记录；全量 78 tests、`check_file_hashes` 0/0、precommit 356/363；**首轮 push 因网络失败，后已随 3183d76 推送** | 用户 m03771 + m06322；T-159 |
| 2026-12-03 | **第二轮独立 QA（10d20ef）**：`PASS WITH ISSUES`；78 tests、precommit 356/363、hash 0/0、P1-03 两次 2990/3122 + 2061/2010ms、F1–F6 FIXED；I-1 HEAD 陈旧、I-2 #1 大小注释陈旧、I-3 CRLF 依赖；报告 `QA_RELEASE_2_20261203.md`；登记 357/364；**I-1/I-2 已修，I-3 记录；push 待重试** | 用户 m03771 + m06322；T-159 |
| 2026-12-03 | **QA2 报告/I-1/I-2 提交**：`b7473d3`（5 files，+270/−14）：QA2 报告 #357、FILE_MAP #1/#354 大小/哈希、README §7、TASKS T-159；登记 357/364；**push 仍待网络重试** | 用户 m03771 + m06322；T-159 |
| 2026-12-03 | **FILE_MAP 哈希基线校准**：新增 `scripts/harness/check_file_hashes.py`（`--check/--update`）与 3 单测；审计 279 行，修复 50 行陈旧 SHA256，校准后 0 不一致/0 缺失；仅哈希一致性，不校大小/行数/语义；登记 353/360；提交 `4eeb92c` 已推送 | 用户 m03771 + m06322；T-157/BL-031 |
| 2026-12-03 | **本机隔离恢复 runbook**：新增 `docs/operations/RECOVERY_RUNBOOK.md`，汇总已验逻辑恢复、物理 PITR、019 down 与 013–018 down；明确不适用生产、RPO/RTO/跨机未建立；登记 354/361 | 用户 m03771 + m06322；T-158/BL-032 |
| 2026-12-03 | **P2 ExtractionRun 导出**：`contract.v_extraction_run` → 契约 ExtractionRun（version_id 为 SourceVersion 契约 ID）；P2-01 临时建/清运行记录；支持 9 类/26 对象，未导出 8→7 类；`P2_EXPORT_OK objects=26`、6 项导出单测、80 tests；TASKS T-162；登记仍 358/365；提交 `5aa021c` 已推送 | 用户 m03771 + m06322；T-162 |
| 2026-12-03 | **P1/P2/P3 最终整体回归**：`lg_p1_align` 连续执行 M1–M6、P1-01/02、P1-03、P2-01/02/03、P3-01；8 SQL + 5 脚本全 exit 0（P1-03 3043/2090ms、P2 26 对象/API 8 对象/32 请求、P3 warnings=4）；80 tests、precommit 359/366、hash 0/0；另在 fresh `lg_final_e2e` 安装 001–019 并导入 mini v1/v2，M1–M6/P1/P2 全通过（含 P2-03 32 请求）；证据 `FINAL_REGRESSION_20261203.md`；TASKS T-163；仅隔离库/Lead 自测，非独立 QA | 用户 m03771 + m06322；T-163 |

| 2026-12-03 | **P2 ChangeSet 导出探针**：新增 `tests/pg/P2-04_changeset_export.py`；在 `lg_final_e2e` 创建真实 CR→review→apply，导出 `chg_5d430ebe...`（seq=5）并校验 before=`{"state":"pending"}`/after=`{"state":"accepted"}`，随后 rollback/清理，request/change_set=0；`P2_04_CHANGESET_EXPORT_OK`；登记 360/367；T-164/BL-029 | 用户 m03771 + m06322；T-164 |

| 2026-12-03 | **P2-04 提交**：`4240980`（7 files，+127/−11）；`P2_04_CHANGESET_EXPORT_OK`（两次 seq=5/7）；清理后 request/change_set=0；360/367、80 tests、precommit PASS；push 因 GitHub 443 失败 | 用户 m03771 + m06322；T-164 |

| 2026-12-03 | **P2-04/QA 状态推送**：`4240980`（P2-04 探针）+ `09fb6ac`（状态）+ `c3d3d7d`（QA 状态修正）已推送，`origin/main=c3d3d7d`；网络恢复后 push exit 0；360/367、80 tests、precommit PASS | 用户 m03771 + m06322；T-164 |

| 2026-12-03 | **第三轮独立 QA + P2-04 加固**：QA3 `PASS WITH ISSUES`（#361）；P2-04 增加 seq>0/ID 正则/清理 0/0 断言，失败 exit 1；两次 `P2_04_CHANGESET_EXPORT_OK` + `P2_04_CLEANUP_OK`（seq=15/17）；修 #1 size、#356 状态；登记 361/368；T-165 | 用户 m03771 + m06322；T-165 |

| 2026-12-03 | **QA3/P2-04 推送**：`6ab03b3`（8 files，+430/−43）已推送；QA3 `PASS WITH ISSUES`，P2-04 加固后两次 `P2_04_CHANGESET_EXPORT_OK`+`P2_04_CLEANUP_OK`（seq=15/17）；361/368、80 tests、precommit PASS | 用户 m03771 + m06322；T-165 |
| 2026-12-03 | **ChangeRequest 契约导出**：`contract_export` 新增只读 CR 查询，支持 10 类/未导出 6 类；导出经 Schema 校验 target_refs/evidence_ids 的 ID 形态，legacy 业务 ID 会拒绝；`P2-04` 同时断言真实 CR 导出（target_kind=assertion、target_refs）；`lg_final_e2e` `P2_04_CHANGESET_EXPORT_OK ... request=crq_...`；84 tests；T-166；提交 `1d93ba8` 已推送 | 用户 m03771 + m06322；T-166/BL-029 |
| 2026-12-04 | **全新库 6h 最终回归**：`lg_6h_final` 001–019 `MIGRATIONS_OK`；P1 mini v1/v2 导入（2 versions/8 spans/8 valid evidence/4 assertions/1 alignment）；M1–M6、P1-01/02 全 exit 0；导出 25 对象；质量 critical=0/warnings=2；证据 `FRESH_6H_FINAL_20261203.md` | 用户 m03771 + m06322；T-167 |

| 2026-12-04 | **质量扫描实体缺口**：`entities_total/entity_aliases_total` 指标；实体表为空时 warning；4 tests；全量 95；`P3_QUALITY_OK warnings=5`；T-183/BL-030 | 用户 m09353；T-183 |
| 2026-12-04 | **Assertion readiness 诊断**：新增 `contract_export readiness`，只读统计 exportable/blocked，不合成 ID；`lg_p1_align` 4/0、样书 81/0；8 tests；全量 94；T-182/BL-029 | 用户 m09353；T-182 |
| 2026-12-04 | **质量阈值门禁**：`quality_scan.py` 增加 `gate_status` 与 `--max-warnings`；3 tests；全量 95 tests；`lg_p1_align` max1→1/max2→0；T-181/BL-030；未改 schema | 用户 m09353；T-181 |
| 2026-12-04 | **契约测试与验收矩阵**：新增 `CONTRACT_TEST_MATRIX.md`（16 类对象/导出面/DB 来源/T1–T8/缺口）与 2 项一致性单测；全量 91 tests；T-180/BL-024；登记 377/384 | 用户 m09353；T-180 |
| 2026-12-04 | **P2 导出确定性**：`contract_export.build_envelopes` 按类型顺序+对象 ID 排序；`P2-05_export_determinism.py` 连续两次导出字节一致（25 对象，SHA256 `9f52972a…`）；T-179；登记 377/384 | 用户 m09353；T-179/BL-029 |
| 2026-12-04 | **BL-025 校验器加固**：Schema 元检查（pattern/required/enum/minItems/minimum）、Unicode 码点证据测试、Python/DB 哈希一致；契约 26 tests、全量 95 tests；`P0_02_DB_PARITY_OK`；证据 `BL_025_VALIDATOR_20261204.md`；登记 377/384；未改 schema/契约版本 | 用户 m09353；T-178/BL-025 |
| 2026-12-04 | **P2 导出/API 增量**：`--type` 过滤、`/schema`、`/quality`（`max_warnings`/`strict` 返回 `gate_ok`/`gate_exit`）；Interpretation/Span/ExtractionRun/ChangeRequest 导出；97 tests；378/385；HEAD `577a3c1` | 用户 m09353；T-190–T-193/BL-029 |
| 2026-12-04 | **API/导出 QA 修复**：独立 QA 报告 #383（PASS WITH ISSUES）；修复死单测 `test_filter_envelopes_by_type` 并导入 `filter_envelopes`（99 tests）；`CONTRACT_API.md` 改 11 支持/5 未导出；`PROJECT_STATE`/`FILE_MAP` 计数 383/390；未实现 Entity 导出 | 用户 m09353；T-196 |
| 2026-12-04 | **API 可选 Bearer 鉴权**：`--token`；`/health` 公开，其余无/错 token 401；`P2_API_AUTH_OK`；仍 loopback/无限流/TLS | 用户 m09353；T-198 |
| 2026-12-04 | **P2/P3 整体回归**：P2-01…P2-07 + P3-01 全 exit 0；99 tests；证据 `FULL_REGRESSION_20261204.md`；未重跑 M1–M6/P1 SQL、无独立 QA | 用户 m09353；T-200 |
| 2026-12-04 | **API `/metrics`**：进程内请求计数（状态/路径/uptime，重启清零）；P2-02 断言；T-201 | 用户 m09353；T-201 |
| 2026-12-04 | **psql 超时**：30s，超时转 503；单测覆盖；T-202 | 用户 m09353；T-202 |
| 2026-12-04 | **API 鉴权加固**：token-file、常量时间比较；T-203 | 用户 m09353；T-203 |
| 2026-12-04 | **token-file 单测**：首行/空/缺失 3 项；103 tests；T-204 | 用户 m09353；T-204 |
| 2026-12-04 | **API 安全响应头**：nosniff/no-referrer；T-205 | 用户 m09353；T-205 |
| 2026-12-04 | **API 加固批次**：metrics、30s psql 超时、token-file/常量时间比较、read_token_file 3 单测、nosniff/referrer-policy；103 tests；HEAD 5299429；4 commits 已推送 | 用户 m09353；T-201–T-205 |
| 2026-12-04 | **Assertion 绑定就绪分析**：`assertion_binding.py` 只读统计 work/主语/宾语；lg_p1_align 4 条全 blocked、样书 81 条全 blocked；107 tests；T-206/BL-033；登记 389/396 | 用户 m09353；T-206 |
| 2026-12-04 | **Assertion 复核队列 API**：`/review/assertions` blocked rows/reasons；109 tests；T-207 | 用户 m09353；T-207 |
| 2026-12-04 | **Assertion/Entity 绑定方案**：迁移 020 草案（DESIGN ONLY，未执行；需批准）；T-208/BL-033；登记 390/397 | 用户 m09353；T-208 |
| 2026-12-04 | **FILE_MAP 未哈希行可见性**：`check_file_hashes` 新增 `unhashed`/`--require-all`；110 tests；提交 21e7a99 | T-209；BL-031 |
| 2026-12-05 | **冷克隆 110 tests/导出复验**：干净 clone 单测 110、导出 25 对象、JSONL 校验 0 错误；T-210；登记 394/401 | T-210 |
| 2026-12-05 | **API `/health.token_required`**：无 token=false、有 token=true；P2-02/P2-07 通过；T-211；登记 394/401 | T-211 |

| 2026-12-05 | **P2/P3 验收运行器**：10 项固定顺序、单测 4、实跑 10/10 exit 0；120 tests；登记 407/414 | T-223 |
| 2026-12-06 | **binding/readiness valid 口径统一**：`valid_evidence_count`、`no_valid_evidence`；P2-10 双断言；122 tests | T-232 |
| 2026-12-06 | **P1 候选实体导入**：`p1_import.py` 将 book.json entities 去重写入 knowledge.entity（candidate，幂等）；`--skip-entities`；132 tests；`lg_p1_entity` v1/v2 + P1-01 通过；T-246 | 用户 m09353；T-246 |
| 2026-12-06 | **Entity 020 契约导出**：`entity.contract_id/work_id`、P1 绑定 Work、导出 12 类/未导出 4 类；`lg_p1_entity2` 30 对象校验通过；133 tests；T-247/BL-033 | 用户 m09353；T-247 |
| 2026-12-06 | **Assertion 021 契约导出**：`assertion.contract_id`/`work_id`、P1 绑定 Work、accepted 实体 + valid 证据 + 单 Work 才导出；13 类/未导出 3 类；22 对象/4 Assertion + JSONL `errors=[]`；P2-01 26 对象、P2/P3 13/13；134 tests；登记 413/420 | 用户 m09353；T-248/BL-033 |
| 2026-12-06 | **候选实体列表**：`/review/entity-candidates` 只读 candidate/Work/mentions；P2-02 分页/`limit=0`；135 tests；登记 413/420 | 用户 m09353；T-253 |
| 2026-12-06 | **候选端点独立 QA 修复**：稳定排序 tiebreak；P2-15 同 Work/跨 Work/状态/alias/literal 行为测试；P2-02 try/finally；p2p3 15/15；QA 报告/运行结果登记；135 tests；登记 416/423 | 用户 m09353；T-254 |
