# LoreGraph Next

> **AI 生成声明 / AI-Generated Notice：** 本文件由 AI 代理（DeepSeek Harness）在用户授权、评审与登记流程下生成或维护；可能存在未经人工逐字复核的内容。状态事实以 `PROJECT_STATE.md` 为准，决策效力以用户批准与 `DECISIONS.md` 为准；未经用户验收，不构成生产承诺。Content is AI-generated/assisted under user authorization; verify before production use.

## 快速开始（本地隔离验收）

```powershell
# 一次性：初始化隔离集群（工作区外数据目录、localhost、非默认端口）
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\harness\pg_local_acceptance.ps1 -Action init
# 核心验收（每项自建/清理测试库）
... -Action cli     # CLI E2E
... -Action n5      # RKS/冲突
... -Action n6      # Wiki/防剧透
... -Action migrate # 迁移台账
... -Action dq      # 数据质量
... -Action bench   # 合成基准
... -Action n8      # 备份恢复 + 安全扫描
```
`-Action n7` 需 `D:\loregraph-secrets\model.env`（真实模型）；生产库禁止连接。

### 源码模式运行（不安装包）

本仓库是“源码 + 标准库 + psql”模式，没有必须的 `pip install`。直接运行 Python 入口前，把 `src` 加入模块路径：

```powershell
$env:PYTHONPATH = "$PWD\src"
python -m loregraph.contract check-schema
python -m unittest discover -s tests\unit -q
```

冷克隆验证：84 项单测通过；未设 `PYTHONPATH` 时 `python -m loregraph.contract` 会报 `No module named 'loregraph'`，这是预期行为；`check-schema` 在设路径后返回 `{"ok": true}`。

## 仓库地图

- `docs/product/` 需求基线；`docs/architecture/` 架构基线与设计；`docs/decisions/ADR/` 决策
- `src/loregraph/` CLI/DB API/流水线/评测；`migrations/` 迁移；`tests/` 验收；`scripts/harness/` 工具
- `artifacts/evidence/` 证据；`artifacts/wiki/` 静态产物；`artifacts/releases/` 发布候选
> **GitHub：** 私有仓库 [ergjk/loregraph](https://github.com/ergjk/loregraph) · 未解决事项跟踪：[Issues](https://github.com/ergjk/loregraph/issues)（9 项） · 所有重要文档含 AI 生成声明。

**定位（`LOREGRAPH_NEXT_MASTER_PLAN.md` §1）：** 长篇小说知识构建与叙事理解平台——把原文逐步转化为有证据、有来源、有时间、有关系、可审核、可追溯、可持续更新的结构化知识，并派生 Wiki、时间线、关系图、叙事视图与检索能力。不是批量实体抽取脚本，也不是自动 Wiki 生成器。

> 本文件只做**导航与约束索引**，不记录项目进度。**进度、阶段、阻塞与待批准事项一律以 [PROJECT_STATE.md](PROJECT_STATE.md) 为唯一权威。**
> 结构方案见 [PROJECT_STRUCTURE_ALIGNMENT.md](PROJECT_STRUCTURE_ALIGNMENT.md)；路径登记见 [FILE_MAP.md](FILE_MAP.md)；文档区索引见 [docs/README.md](docs/README.md)。

---

## 1. 当前目录包含什么（实测：**404 个受管文件**，磁盘 411；子目录 `.git/`、`docs/`、`agents/`、`artifacts/`、`config/`、`scripts/`、`src/`、`migrations/`、`tests/`；另有被 `.gitignore` 忽略的回滚备份 `PROJECT_STATE.md.bak` 与本地交接 `HANDOFF-新Agent完整说明.md`）

### 1.1 状态、导航与代理契约（9）

| 文件 | 作用 |
|---|---|
| [AGENTS.md](AGENTS.md) | **代理契约（唯一协议载体）**：Part A 最高约束 + Part B 协议 v1.1 原文 + Part C 项目落地层；v1.0.4；由 Harness 自动注入所有本项目 Agent |
| [PROJECT_STATE.md](PROJECT_STATE.md) | **唯一状态权威**：阶段、环境、已批准决策、阻塞、测试状态、下一步 |
| [README.md](README.md) | 本文件：导航、权威层级、硬约束 |
| [FILE_MAP.md](FILE_MAP.md) | 文件 → 目标结构的路径映射与迁移登记 |
| [PROJECT_STRUCTURE_ALIGNMENT.md](PROJECT_STRUCTURE_ALIGNMENT.md) | 目录结构映射、迁移分类与分阶段方案（S0–S6） |
| [AGENTS_MD_PROPOSAL.md](AGENTS_MD_PROPOSAL.md) | `AGENTS.md` 创建方案、内容草案与继承验证方案（已执行） |
| [EVIDENCE_AGENTS_MD_INHERITANCE.md](EVIDENCE_AGENTS_MD_INHERITANCE.md) | 协议继承验证证据报告（V0/V1/V3–V7/V9 `VERIFIED`；其中 V2/V8 `NOT_RUN` 为 **AP-04 前历史状态**；当前以 `PROJECT_STATE.md` §7.1 为准） |
| [PROJECT_STATE_UPDATE_DRAFT.md](PROJECT_STATE_UPDATE_DRAFT.md) | 状态同步草案（**AP-01 已批准并应用；待归档 `archive/superseded/`**） |
| `.gitignore` | Git 忽略规则（本地 HANDOFF/.bak 等不入库） |

### 1.2 项目书（5）

| 文件 | 作用 |
|---|---|
| [LOREGRAPH_NEXT_MASTER_PLAN.md](LOREGRAPH_NEXT_MASTER_PLAN.md) | 产品使命、N0–N6 路线图、治理规则（权威层级 #2） |
| [LOREGRAPH_SYSTEM_ARCHITECTURE.md](LOREGRAPH_SYSTEM_ARCHITECTURE.md) | 系统架构**草案**（非基线） |
| [LOREGRAPH_OVERALL_ARCHITECTURE_DRAFT.md](LOREGRAPH_OVERALL_ARCHITECTURE_DRAFT.md) | 总体架构**草案**（非基线） |
| [LOREGRAPH_NEXT_HARNESS_TASKBOOK.md](LOREGRAPH_NEXT_HARNESS_TASKBOOK.md) | Harness 执行任务书（执行安排） |
| [LOREGRAPH_NEXT_STARTUP_PACKAGE.zip](LOREGRAPH_NEXT_STARTUP_PACKAGE.zip) | 原始启动包（原样存档） |

### 1.3 N0 交付物（6）

| 文件 | 作用 |
|---|---|
| [N0_LEGACY_AUDIT_REPORT.md](N0_LEGACY_AUDIT_REPORT.md) | Legacy 只读审计：范围、方法、证据 |
| [N0_ASSET_CLASSIFICATION.md](N0_ASSET_CLASSIFICATION.md) | 五类资产分类 |
| [N0_TECHNICAL_RISK_REGISTER.md](N0_TECHNICAL_RISK_REGISTER.md) | 技术风险登记册（D1–D14、Schema 缺陷） |
| [N0_PRODUCT_GAP_ANALYSIS.md](N0_PRODUCT_GAP_ANALYSIS.md) | 产品差距分析 |
| [N0_NEXT_ARCHITECTURE_PROPOSAL.md](N0_NEXT_ARCHITECTURE_PROPOSAL.md) | Next 架构**提案**（非基线） |
| [N0_DECISIONS_REQUIRED.md](N0_DECISIONS_REQUIRED.md) | 待裁决 D-01…D-10 |

### 1.4 Harness 工程文档（4）

| 文件 | 作用 |
|---|---|
| [HARNESS_CAPABILITY_AUDIT.md](HARNESS_CAPABILITY_AUDIT.md) | 能力审计（证据层） |
| [HARNESS_CONFIGURATION_PLAN.md](HARNESS_CONFIGURATION_PLAN.md) | 配置方案（Phase B–H、AP/HD/HR 编号） |
| [HARNESS_INVENTORY_REPORT.md](HARNESS_INVENTORY_REPORT.md) | 资产/任务/规则索引（历史全量） |
| [HARNESS_PROTOCOL_ALIGNMENT.md](HARNESS_PROTOCOL_ALIGNMENT.md) | 协议 × 能力差异分析与继承方案 |

### 1.5 根级治理文档（5）

| 文件 | 作用 |
|---|---|
| [TASKS.md](TASKS.md) | 任务台账**索引**（明细 `agents/tasks/`；历史全量见清点报告 §2） |
| [DECISIONS.md](DECISIONS.md) | 决策与审批编号**索引**（ADR 正文 `docs/decisions/ADR/`） |
| [BACKLOG.md](BACKLOG.md) | **持久 backlog**（协议 §9；字段完整） |
| [ENGINEERING_RULES.md](ENGINEERING_RULES.md) | 工程规则（骨架，Phase B/N3 完善） |
| [SECURITY_RULES.md](SECURITY_RULES.md) | 安全规则（骨架，审批并集见 `AGENTS.md` C2） |

### 1.6 证据与工件（`artifacts/`，24）

| 路径 | 作用 |
|---|---|
| [artifacts/README.md](artifacts/README.md) | 工件与证据根索引、证据目录结构 |
| [artifacts/audit/README.md](artifacts/audit/README.md) | 审计工件（N0/Harness 证据迁移计划） |
| [artifacts/evaluation/README.md](artifacts/evaluation/README.md) | 评估工件（N4/N5） |
| [artifacts/releases/README.md](artifacts/releases/README.md) | 发布工件（N6） |
| [artifacts/evidence/AP-04/EVIDENCE_V2_TEAM_INHERITANCE.md](artifacts/evidence/AP-04/EVIDENCE_V2_TEAM_INHERITANCE.md) | **V2 Team 协议继承验证证据**（V2 `VERIFIED`、V8 `NOT_RUN`） |

### 1.7 `docs/` 文档区（43）

| 路径 | 作用 |
|---|---|
| [docs/README.md](docs/README.md) | 文档区索引、放置规则、权威层级 |
| [docs/product/README.md](docs/product/README.md) | 产品文档索引（N1 交付；当前无正文） |
| [docs/architecture/README.md](docs/architecture/README.md) | 架构文档索引（草案/提案现状；N2 基线待建） |
| [docs/decisions/README.md](docs/decisions/README.md) | 决策记录（ADR）索引 |
| [docs/decisions/ADR/README.md](docs/decisions/ADR/README.md) | ADR 正文索引（当前 0 份） |
| [docs/decisions/ADR/ADR-000-template.md](docs/decisions/ADR/ADR-000-template.md) | ADR 模板 |
| [docs/plans/README.md](docs/plans/README.md) | 计划文档索引（主计划/任务书/配置方案） |
| [docs/operations/README.md](docs/operations/README.md) | 代理操作规范索引 |
| [docs/operations/CONTEXT_HANDOFF.md](docs/operations/CONTEXT_HANDOFF.md) | 交接与上下文连续性模板（协议 §11 十二字段） |
| [docs/operations/PROTOCOL_CHANGELOG.md](docs/operations/PROTOCOL_CHANGELOG.md) | `AGENTS.md` 版本与变更记录 |
| [docs/operations/SESSION_PHASES.md](docs/operations/SESSION_PHASES.md) | **会话阶段归属登记**（阶段预算唯一依据；跨阶段会话标 UNKNOWN） |
| [docs/operations/P1_IMPORT.md](docs/operations/P1_IMPORT.md) | P1 导入/版本化 CLI：v1→v2、逐字证据、自动章级对齐、重复导入幂等、隔离库用法 |
| [docs/operations/RECOVERY_RUNBOOK.md](docs/operations/RECOVERY_RUNBOOK.md) | 本机隔离恢复 runbook：逻辑恢复、物理 PITR、迁移 down/重装；仅限已验证的隔离范围 |
| [docs/product/N1_PRODUCT_REQUIREMENTS.md](docs/product/N1_PRODUCT_REQUIREMENTS.md) | **N1 需求基线 v0.4.0（当前批准）**：DB-first 长文本知识库 + AI 接口，维护者/AI 消费者优先，读者可选（`0C15CC3F…`） |
| [docs/product/N1_PRODUCT_REQUIREMENTS_v0.2.md](docs/product/N1_PRODUCT_REQUIREMENTS_v0.2.md) | **历史基线 v0.2**（原样保留；`81557E8B…`） |
| [docs/product/N1_PRODUCT_REQUIREMENTS_v0.1.md](docs/product/N1_PRODUCT_REQUIREMENTS_v0.1.md) | **历史基线 v0.1**（原样保留；`499FAA64…`） |
| [docs/plans/N2_ARCHITECTURE_TASK_PLAN.md](docs/plans/N2_ARCHITECTURE_TASK_PLAN.md) | **N2 架构设计任务计划（v0.2 `ACTIVE`）**：12 任务、依赖图、输出、G1/G2 验收；N2 已启动（仅设计与文档） |
| [docs/plans/N3_PG_ACCEPTANCE_PLAN.md](docs/plans/N3_PG_ACCEPTANCE_PLAN.md) | **N3 PostgreSQL 验收执行方案（P3 设计稿）**：原生 PG 18.6 隔离实例/脚本接口/PG-01…12；未执行（需 N3 批准） |
| [docs/decisions/D01-D05_DECISION_SHEET.md](docs/decisions/D01-D05_DECISION_SHEET.md) | **D-01…D-05 决策单**（推荐/影响/取舍；**已裁定**，见 `DECISIONS.md` §1.1） |
| [docs/plans/N1_5_CONCEPT_STRESS_TEST.md](docs/plans/N1_5_CONCEPT_STRESS_TEST.md) | **N1.5 准备**：三段文本手工建模方案、材料来源与授权（Q-10；**未执行**） |
| [docs/product/N1_PRODUCT_REQUIREMENTS_REVISION_DRAFT.md](docs/product/N1_PRODUCT_REQUIREMENTS_REVISION_DRAFT.md) | **N1 修订草案 REV-DRAFT-3**（Patch 来源；**已应用为 v0.2**，保留不修改） |
| [docs/product/N1_PRODUCT_REQUIREMENTS_v0.3.md](docs/product/N1_PRODUCT_REQUIREMENTS_v0.3.md) | **v0.3 候选稿（历史，已被 v0.4.0 取代）**（`B350C582…`） |
| [docs/plans/LONG_HORIZON_PLANNING_AND_RECOVERY.md](docs/plans/LONG_HORIZON_PLANNING_AND_RECOVERY.md) | **长期规划与恢复能力评估**（原生 vs 插件、方案 A 最低复杂度、总控与职责边界；`PROPOSED`） |
| [docs/architecture/DOMAIN_MODEL.md](docs/architecture/DOMAIN_MODEL.md) | **N2-01/02 领域模型定稿 v1.1**（对象/关系/写入契约/知识基座；待 G1；非基线） |
| [docs/architecture/EVIDENCE_AND_PROVENANCE.md](docs/architecture/EVIDENCE_AND_PROVENANCE.md) | **N2-03 证据与溯源模型 v1.0**（版本/坐标/指纹/失效检测；待 G1；非基线） |
| [docs/architecture/NARRATIVE_MODEL.md](docs/architecture/NARRATIVE_MODEL.md) | **N2-04 叙事模型 v1.0**（Event/NU/RKS、三时间轴、揭示边界、防剧透语义；待 G1/G2） |
| [docs/architecture/MODULE_BOUNDARIES.md](docs/architecture/MODULE_BOUNDARIES.md) | **N2-05 模块边界 v1.0**（M-01…M-10 职责/依赖 DAG/R-07；待 G2） |
| [docs/architecture/DATA_FLOW.md](docs/architecture/DATA_FLOW.md) | **N2-06 数据流 v1.0**（P0–P7、事务/幂等/恢复、LLM 上下文与 token 预算；待 G2） |
| [docs/architecture/INCREMENTAL_UPDATE.md](docs/architecture/INCREMENTAL_UPDATE.md) | **N2-07 增量更新 v1.0**（受影响范围/幂等/恢复/冲突/R-05；待 G2） |
| [docs/architecture/DATA_ARCHITECTURE.md](docs/architecture/DATA_ARCHITECTURE.md) | **N2-08 数据架构（逻辑）v1.0**（逻辑实体/schema 归属/迁移/成本字段；无 DDL；待 G2） |
| [docs/architecture/SYSTEM_ARCHITECTURE.md](docs/architecture/SYSTEM_ARCHITECTURE.md) | **N2-10 架构基线草案 v1.1（`Proposed`）**（合并 N2-01…09；待 N2-11/N2-12 批准；非基线） |
| [docs/decisions/ADR/README.md](docs/decisions/ADR/README.md) | ADR 正文索引（N2-10：8 份 `Proposed`） |
| [docs/decisions/ADR/ADR-001-domain-concepts-candidate-canonical.md](docs/decisions/ADR/ADR-001-domain-concepts-candidate-canonical.md) | ADR-001 三概念分离/候选-权威写入契约（`Proposed`） |
| [docs/decisions/ADR/ADR-002-unified-assertion-controlled-predicates.md](docs/decisions/ADR/ADR-002-unified-assertion-controlled-predicates.md) | ADR-002 统一 Assertion/受控谓词（`Proposed`） |
| [docs/decisions/ADR/ADR-003-evidence-provenance-immutable-versions.md](docs/decisions/ADR/ADR-003-evidence-provenance-immutable-versions.md) | ADR-003 证据/不可变版本（`Proposed`） |
| [docs/decisions/ADR/ADR-004-layered-candidate-canonical-governance.md](docs/decisions/ADR/ADR-004-layered-candidate-canonical-governance.md) | ADR-004 分层候选/权威治理（`Proposed`） |
| [docs/decisions/ADR/ADR-005-reimplement-runtime-pg-acceptance.md](docs/decisions/ADR/ADR-005-reimplement-runtime-pg-acceptance.md) | ADR-005 运行状态机/PG 验收（`Proposed`） |
| [docs/decisions/ADR/ADR-006-modular-monolith-boundaries.md](docs/decisions/ADR/ADR-006-modular-monolith-boundaries.md) | ADR-006 模块化单体/边界（`Proposed`） |
| [docs/decisions/ADR/ADR-007-hybrid-route-pg-candidate.md](docs/decisions/ADR/ADR-007-hybrid-route-pg-candidate.md) | ADR-007 技术路线 B/PG 候选（`Proposed`） |
| [docs/decisions/ADR/ADR-008-reader-first-rks-spoiler-semantics.md](docs/decisions/ADR/ADR-008-reader-first-rks-spoiler-semantics.md) | ADR-008 读者优先/RKS/防剧透（`Proposed`） |
| [docs/decisions/ADR/ADR-009-blueprint-layering-version-governance.md](docs/decisions/ADR/ADR-009-blueprint-layering-version-governance.md) | ADR-009 Blueprint 分层/版本治理（`Proposed`） |

### 1.8 `agents/` 区（28）

| 路径 | 作用 |
|---|---|
| [agents/README.md](agents/README.md) | Agent 治理结构索引与机制说明 |
| [agents/roles/README.md](agents/roles/README.md) | 角色契约索引（7 角色，Phase D 建正文） |
| [agents/tasks/README.md](agents/tasks/README.md) | 单任务工作包规范 |
| [agents/reports/README.md](agents/reports/README.md) | 子代理完成报告规范（协议 §11） |
| [agents/roles/architecture-agent.md](agents/roles/architecture-agent.md) | **Architecture Agent 契约**（需求/领域模型/架构设计；未实例化） |
| [agents/roles/architecture-reviewer-qa.md](agents/roles/architecture-reviewer-qa.md) | **Architecture Reviewer/QA 契约**（独立评审与边界/风险检查；未实例化） |
| [agents/reports/N1-01/REVIEW_PACK.md](agents/reports/N1-01/REVIEW_PACK.md) | **N1 需求评审包**（范围/清单/自检/待裁决；评审进行中） |
| [agents/reports/N1-01/INDEPENDENT_REVIEW.md](agents/reports/N1-01/INDEPENDENT_REVIEW.md) | **N1 独立评审报告**（`PASS WITH ISSUES`；2 项 P0：IR-P0-01 已关闭、IR-P0-02 已由 v0.2 关闭） |
| [agents/reports/N1-01/REVISION_REVIEW.md](agents/reports/N1-01/REVISION_REVIEW.md) | **修订复审 1**（`PASS WITH ISSUES`；5 项 P1 阻断 → 已在 v2 修正） |
| [agents/reports/N1-01/REVISION_REVIEW_ROUND2.md](agents/reports/N1-01/REVISION_REVIEW_ROUND2.md) | **修订复审 2**（无 P0；2 项 P1 残留 → 已在 v3 修正） |
| [agents/reports/N1-01/REVISION_REVIEW_ROUND3.md](agents/reports/N1-01/REVISION_REVIEW_ROUND3.md) | **修订复审 3（delta）**（无 P0/P1；P2 残留已在 v0.2 同批处理） |
| [agents/reports/N1-01/APPLICATION_VERIFICATION.md](agents/reports/N1-01/APPLICATION_VERIFICATION.md) | **v0.2 应用后独立只读验证**（修订完整性/链接/版本/问题关闭） |
| [agents/reports/N1-01/N1_V03_REVIEW.md](agents/reports/N1-01/N1_V03_REVIEW.md) | **v0.3 候选稿 fresh 复核**（`PASS WITH ISSUES`，P0=0/P1=0；支持提交用户批准） |
| [agents/reports/N1-01/N1_EXIT_ACCEPTANCE_v2.md](agents/reports/N1-01/N1_EXIT_ACCEPTANCE_v2.md) | **T-037 N1 出口验收 v2.1-r2**（PASS 7/8 + #1 用户已接受残余；含 M3/M3b 响应） |
| [agents/reports/N1-01/N1_EXIT_ACCEPTANCE_v2_REVIEW.md](agents/reports/N1-01/N1_EXIT_ACCEPTANCE_v2_REVIEW.md) | **T-037 v2 独立复核**（`PASS WITH ISSUES`；P1-01 已关闭） |
| [agents/reports/N1-01/N1_EXIT_ACCEPTANCE_v2_REVIEW_DELTA.md](agents/reports/N1-01/N1_EXIT_ACCEPTANCE_v2_REVIEW_DELTA.md) | **T-037 v2 delta 复核**（P0=0/P1=0；P2 已响应） |
| [agents/reports/N2-00/CONSTRAINTS_CHECKLIST.md](agents/reports/N2-00/CONSTRAINTS_CHECKLIST.md) | **N2-00 约束清单**（C-*/R-*/U-* 编号约束；N2 设计与评审输入） |
| [agents/reports/N2-11/N2-00_01a_PRECHECK.md](agents/reports/N2-11/N2-00_01a_PRECHECK.md) | **N2-00/01a fresh 预评审**（`PASS WITH ISSUES`；P1 已修订） |
| [agents/reports/N2-11/arch-review.md](agents/reports/N2-11/arch-review.md) | **N2-11 独立架构评审**（`PASS WITH ISSUES`；P0=0/P1=6/P2=10） |
| [agents/reports/N2-11/arch-review-delta.md](agents/reports/N2-11/arch-review-delta.md) | **N2-11 delta 1 复核**（P0=0/P1=2/P2=12） |
| [agents/reports/N2-11/arch-review-delta2.md](agents/reports/N2-11/arch-review-delta2.md) | **N2-11 delta 2 最终复核**（**P0=0/P1=0**/P2=10；可条件进入 N2-12） |
| [agents/reports/N2-12/ARCH_REVIEW_PACKAGE.md](agents/reports/N2-12/ARCH_REVIEW_PACKAGE.md) | **N2-12 用户架构评审包**（待用户批准；不请求 Accepted；不启动 N3） |
| [agents/reports/N2-12/PG_NO_DOCKER_ADDENDUM.md](agents/reports/N2-12/PG_NO_DOCKER_ADDENDUM.md) | **无 Docker 原生 PG 验收可行性补充**（P1 实测：PG 18.6 隔离集群；PG-01…12 仍 NOT_RUN） |
| [agents/reports/HARNESS-T050/GOAL_RALPH_EVIDENCE.md](agents/reports/HARNESS-T050/GOAL_RALPH_EVIDENCE.md) | **T-050 证据**：原生 goal-round-driver / tool-ralph 只读实测与差距结论 |
| [agents/reports/N1-01/N1_EXIT_ACCEPTANCE.md](agents/reports/N1-01/N1_EXIT_ACCEPTANCE.md) | **T-037 N1 出口验收报告**（`BLOCKED`：4 项用户决定类缺口；v1.1） |
| [agents/reports/N1-01/N1_EXIT_ACCEPTANCE_REVIEW.md](agents/reports/N1-01/N1_EXIT_ACCEPTANCE_REVIEW.md) | **N1 出口验收独立复核**（`PASS WITH ISSUES`；BLOCKED 判定成立） |
| [agents/reports/N1-01/N1_EXIT_ACCEPTANCE_ADDENDUM.md](agents/reports/N1-01/N1_EXIT_ACCEPTANCE_ADDENDUM.md) | **验收补充记录**：D-01…D-05 已裁定；T-037 仍 BLOCKED（剩余 4 项） |
| [agents/reports/HARNESS-USAGE/TOKEN_USAGE_AUDIT_20261031.md](agents/reports/HARNESS-USAGE/TOKEN_USAGE_AUDIT_20261031.md) | **2026-10-31 Token 用量审计**（26 会话统计、Top10、重复证据、三大来源与缺口） |

### 1.9 `config/` 区（1）

| 路径 | 作用 |
|---|---|
| [config/README.md](config/README.md) | **非运行时配置**声明（设计/登记）；`skills/`、`mcp/` 待 Phase C/E |

### 1.10 `scripts/` 区（8）

| 路径 | 作用 |
|
### 1.11 `src/`、`migrations/`、`tests/` 区（39）

| 文件 | 说明 |
|---|---|
| [src/README.md](src/README.md) | N3 工程骨架说明（无依赖；应用层待 D-10/依赖批准） |
| [migrations/001_runtime.sql](migrations/001_runtime.sql) | runtime schema（真实 PG 已应用；10 表） |
| [migrations/002_runtime_functions.sql](migrations/002_runtime_functions.sql) | runtime PL/pgSQL 操作（12 函数） |
| [tests/README.md](tests/README.md) | PG-01…12 验收矩阵；`tests/pg/*.sql` 17 个场景已全部 PASS（DB 级） |

---|---|
| [scripts/harness/ready_set_check.ps1](scripts/harness/ready_set_check.ps1) | 只读 ready-set 校验（解析 `TASKS.md` §4.3；T-048 第二批） |
| [scripts/harness/budget_warn.ps1](scripts/harness/budget_warn.ps1) | 只读 token 预算预警（解析 §4.4 + 会话 tokenUsage；T-048 第三批） |
| [scripts/harness/token_ledger.ps1](scripts/harness/token_ledger.ps1) | 只读 Token 归属记账汇总 + 基线对照（解析 §4.5；T-052） |

---

## 2. 权威层级

1. 用户最新明确批准的决策。
2. [AGENTS.md](AGENTS.md)（Part A/B/C；自动注入）。
3. [PROJECT_STATE.md](PROJECT_STATE.md) 中有证据支持的当前状态（**状态事实最高权威**）。
4. [LOREGRAPH_NEXT_MASTER_PLAN.md](LOREGRAPH_NEXT_MASTER_PLAN.md)（产品与治理基线）。
5. 已批准 ADR/架构基线（**当前尚无**，待 N2）。
6. 草案/提案/执行安排（两份架构草案、N0 提案、Harness 方案）。
7. Legacy 源码/文档/测试/历史资料：只读证据。

> 冲突时：状态事实以 `PROJECT_STATE.md` 为准，决策效力以用户批准记录 + `DECISIONS.md` 为准；协议层以 `AGENTS.md` 为准。发现冲突须记录并上报（协议 §2）。

---

## 3. 工程硬约束（任何 Agent 必读）

- **Legacy 只读。** 不修改 Legacy 源码/数据库/迁移/历史文件，不在 Legacy 目录开发。
- **高风险操作必须事先批准。** 见 `AGENTS.md` Part C2（协议 §7 为下限）；任务分配**不构成**授权。
- **无证据不宣称。** 状态词见 `AGENTS.md` Part C3。
- **状态单写者。** `PROJECT_STATE.md` 仅由首席工程代理维护；子代理只提案。
- **范围不清即停。** 目标路径/数据库/操作范围有歧义时停止并询问。
- **语言策略。** 文档与沟通中文；协议/标识符/代码/命令英文。

---

## 4. 结构实施进度（摘要，权威见 `PROJECT_STATE.md`）

- **已完成**：S1 根级导航；`AGENTS.md`（AP-17，v1.0.3）；`artifacts/evidence/`（AP-04）；S2 治理结构骨架；N1/N2 准备草案；**AD-07 批准、N1 已启动**；**N1 需求基线 v0.2 已应用**；**D-01…D-05 正式工程裁定**；工程规范 C10/C11；**方案 A 四批落地**；长期规划与恢复评估；T-050 证据；T-037 验收报告（BLOCKED）+ 独立复核 + D 裁定补充记录。剩余：Q-01/S1–S11 审阅/N1.5/阈值。未安装插件。
- **未实施**：Phase C Skills、Phase D 角色正文/权限矩阵、Phase E MCP 设计、Phase F 门禁与证据规范、S3 文档迁移（冻结，待首次提交与 AP-12）。
- **明确延后**：`data/`（N4+）；`src/` 应用层待 D-10/依赖批准（当前仅骨架说明）；`tests/`/`migrations/` 已建（N3）。

---

## 5. 尚未创建（勿误判为已完成）

- **N3 阶段（已启动 2026-11-17）**：工程骨架、`migrations/`、`src/`、`tests/`、`scripts/harness/pg_local_acceptance.ps1` 与 PG-01…PG-12 验收证据待产出；`docs/architecture/*` 与 ADR-001…009 已产出并 `Accepted`（N2 已收口）；Token 成本约束见 `DATA_FLOW.md`/`DATA_ARCHITECTURE.md` 与 TASKS T-031。
- **迁移后文档**：`docs/plans/MASTER_PLAN.md` 等（迁移冻结）。
- **Phase C/E/F**：`.dsh/skills/`、`config/skills/SKILLS_CATALOG.md`、`config/mcp/MCP_DESIGN.md`、`scripts/harness/`、`docs/operations/QUALITY_GATES.md`、`PERMISSION_MATRIX.md`、`TECHNICAL_RISK_REGISTER.md`。
- **归档/工程**：`archive/`、`data/`（`src/` 应用层、`tests/`/`migrations/` 已建骨架）。

---

## 6. 当前有效阅读顺序

> `AGENTS.md` 已自动注入；下列顺序用于深入查阅。

1. [PROJECT_STATE.md](PROJECT_STATE.md) — 现在到哪一步。
2. [TASKS.md](TASKS.md) / [BACKLOG.md](BACKLOG.md) — 在做什么、还欠什么。
3. [DECISIONS.md](DECISIONS.md) — 哪些决策已批准/待批。
4. [docs/README.md](docs/README.md) — 文档区索引与放置规则。
5. [docs/product/N1_PRODUCT_REQUIREMENTS.md](docs/product/N1_PRODUCT_REQUIREMENTS.md) — N1 需求基线 v0.4.0（当前；v0.3 归档、v0.2/v0.1 历史保留）。
6. [docs/plans/N2_ARCHITECTURE_TASK_PLAN.md](docs/plans/N2_ARCHITECTURE_TASK_PLAN.md) — N2 任务与评审门（草案）。
7. [agents/reports/N1-01/REVIEW_PACK.md](agents/reports/N1-01/REVIEW_PACK.md) — N1 评审材料（评审进行中）。
8. [docs/product/N1_PRODUCT_REQUIREMENTS_REVISION_DRAFT.md](docs/product/N1_PRODUCT_REQUIREMENTS_REVISION_DRAFT.md) — N1 修订草案 REV-DRAFT-3（历史 Patch 来源）。
9. [PROJECT_STRUCTURE_ALIGNMENT.md](PROJECT_STRUCTURE_ALIGNMENT.md) — 结构与迁移规则。
10. [HARNESS_PROTOCOL_ALIGNMENT.md](HARNESS_PROTOCOL_ALIGNMENT.md) — 协议要求与继承。
11. [HARNESS_INVENTORY_REPORT.md](HARNESS_INVENTORY_REPORT.md) — 历史资产/任务/规则全量。
12. [LOREGRAPH_NEXT_MASTER_PLAN.md](LOREGRAPH_NEXT_MASTER_PLAN.md) — 产品与治理基线。
13. N0 六份文档 — 按需；Legacy 仅只读。

---

## 7. 维护规则

- 本文件**不记录进度状态**；状态变化只写 `PROJECT_STATE.md`。
- 新增文件/目录须同批登记 `FILE_MAP.md`，并在此补导航行。
- 结构类变更需用户批准；本文件随阶段增量修订，不整体重写。
- **文件身份登记：**
  - PROJECT_STATE.md SHA256 = `33561936B8EC345C1FCD32804D90307296137D05ED4419BC60B03C500D3F6B02`（67,645 B / 424 行）。
  - `AGENTS.md` SHA256 = `2B9BAA63A5A117C11E9FD1B5B5615445DEBFC6CEABC75E55614BD77CDF3A5B3F`（23,047 B / 450 行；v1.0.4，Part C 增加 C12 与阶段预算口径，Part A/B 未变）。
  - `docs/product/N1_PRODUCT_REQUIREMENTS.md`（N1 基线 v0.4.0，当前批准）SHA256 = `0C15CC3F3AB3FDB0075FEFE5FE08FB8327577955469927601F66D3F30FE22FDF`（34,106 B / 315 行；2026-12-02 应用）；v0.3 归档 `N1_PRODUCT_REQUIREMENTS_v0.3_applied.md`（31,121 B / 306 行，`229CB4F7…`）；v0.2/v0.1 原样保留。
  - `docs/contracts/KNOWLEDGE_CONTRACT.md`（契约 v1.0.0 FROZEN）SHA256 = `545B44B6B1512E2777BE2117787B623DE6270EEF54EC0C5E6D4E928E91C24391`（13,195 B / 212 行）。

---

*S1+S2 产物；协议载体 `AGENTS.md` 已建（AG-01…AG-06，v1.0.2）；`PROJECT_STATE.md` 经 AP-01/AP-04、S2、N1 评审与 **v0.2 应用**更新；V2 证据见 [artifacts/evidence/AP-04/](artifacts/evidence/AP-04/EVIDENCE_V2_TEAM_INHERITANCE.md)。*
