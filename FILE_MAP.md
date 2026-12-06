# FILE_MAP — 路径映射与文件位置登记

> **AI 生成声明 / AI-Generated Notice：** 本文件由 AI 代理（DeepSeek Harness）在用户授权、评审与登记流程下生成或维护；可能存在未经人工逐字复核的内容。状态事实以 `PROJECT_STATE.md` 为准，决策效力以用户批准与 `DECISIONS.md` 为准；未经用户验收，不构成生产承诺。Content is AI-generated/assisted under user authorization; verify before production use.

| 项 | 值 |
|---|---|
| 用途 | 登记**现有文件 → 目标结构**的路径映射与迁移状态，保护历史报告引用与证据链 |
| 依据 | DS-D-01/03/04/05/07/08/09（结构目标、双层索引、证据根、S1、路线 A、`src/` 延后、`archive/superseded/`）；AD-10/AD-11 |
| 性质 | **路径登记表**，不是资产/任务/规则索引（见 `HARNESS_INVENTORY_REPORT.md`），也不记录项目进度（唯一状态权威 `PROJECT_STATE.md`） |
| 迁移前置 | **DS-D-06（首次 Git 提交）未获批准 → 所有迁移动作冻结**；迁移另需 AP-12（批量文件操作）批准 |
| 哈希基线 | 关键文件 SHA256 已登记于本表与 `README.md` §7；迁移前后必须比对 |

---

## 1. 登记原则

1. **路线 A（已批准）**：N0 证据组与 Harness 分析组**原位保留**，不改正文、不改哈希。
2. **只迁移非证据组（S3a）**：项目书 4 份 + 启动包 zip；迁移时**同批**更新本表、`README.md` 与 `PROJECT_STATE.md`（AP-01）。
3. **S2（2026-10-31）已创建治理结构**：`docs/`、`agents/`、`artifacts/`、`config/` 与根级治理文档；**未移动任何既有文件**。
4. **不改历史报告正文**：如需更新超链接，须用户单独授权"仅超链接更新"（DS-D-07 路线 B）。
5. **状态词**：`已落地`｜`原位保留`｜`待迁移`｜`待批准`｜`冻结`｜`计划创建`。

---

## 2. 当前实际存在的文件登记（**413 个受管文件**；另有 1 个被 `.gitignore` 忽略的回滚备份 `PROJECT_STATE.md.bak`、1 个本地交接文件 `HANDOFF-新Agent完整说明.md`；另有 7 份未登记 TECH-AUDIT 材料，磁盘实际 420）

### 2.1 根目录：状态/导航/项目书/N0/Harness（25）

| # | 文件 | 类别 | 当前路径 | 目标路径 | 动作/状态 | 批次 | 保留原因 / 备注 |
|---|---|---|---|---|---|---|---|
| 1 | `PROJECT_STATE.md` | 权威项目状态 | 根 | 同 | **已更新（2026-12-06；候选端点 QA/135 tests/416 登记）** | DB-first P0–P3 + API；SHA256 `6C8D5F17E85A1F3C41F576C01BC54CA6AD47E8BCF39F55273F576B915BBD19F5`（68,976 B / 430 行） |
| 2 | `README.md` | 导航 | 根 | 根 | **已落地（S1/S2 更新）** | — | 项目入口与导航；文件身份登记见 §7 |
| 3 | `FILE_MAP.md` | 登记 | 根 | 根 | **已落地（S1/S2 更新）** | — | 本文件 |
| 4 | `.gitignore` | 工程配置 | 根 | 根 | **已落地（S1）** | — | 仓库尚无提交；待决项以注释占位 |
| 5 | `LOREGRAPH_NEXT_MASTER_PLAN.md` | 项目书 | 根 | `docs/plans/MASTER_PLAN.md` | **待迁移 · 冻结** | S3a | 迁移后对齐协议 §2 命名；需更新引用 |
| 6 | `LOREGRAPH_SYSTEM_ARCHITECTURE.md` | 项目书（草案） | 根 | `docs/architecture/SYSTEM_ARCHITECTURE.md` | **待迁移 · 冻结** | S3a | 仍为**草案**；N2 前不得称基线 |
| 7 | `LOREGRAPH_OVERALL_ARCHITECTURE_DRAFT.md` | 项目书（草案） | 根 | `docs/architecture/OVERALL_ARCHITECTURE_DRAFT.md` | **待迁移 · 冻结** | S3a | 同上 |
| 8 | `LOREGRAPH_NEXT_HARNESS_TASKBOOK.md` | 执行基线（旧） | 根 | `docs/operations/HARNESS_TASKBOOK.md` | **待迁移 · 冻结** | S3a | 部分被 `AGENTS.md`/配置方案取代，后续转 `archive/superseded/` |
| 9 | `LOREGRAPH_NEXT_STARTUP_PACKAGE.zip` | 原始包 | 根 | `archive/startup_package/` | **待迁移 · 冻结** | S3a | 原样归档；更新 `PROJECT_STATE` §3 |
| 10 | `N0_LEGACY_AUDIT_REPORT.md` | N0 证据 | 根 | `artifacts/audit/n0/`（规划） | **原位保留** | S3b | DS-D-07：证据链/哈希 |
| 11 | `N0_ASSET_CLASSIFICATION.md` | N0 证据 | 根 | `artifacts/audit/n0/`（规划） | **原位保留** | S3b | 同上；清点报告有相对链接 |
| 12 | `N0_PRODUCT_GAP_ANALYSIS.md` | N0 证据 | 根 | `artifacts/audit/n0/`（规划） | **原位保留** | S3b | DS-D-07 |
| 13 | `N0_TECHNICAL_RISK_REGISTER.md` | 活文档（风险） | 根 | `docs/operations/TECHNICAL_RISK_REGISTER.md`（规划） | **原位保留** | S3b | DS-D-07；持续维护 |
| 14 | `N0_NEXT_ARCHITECTURE_PROPOSAL.md` | 提案 | 根 | `docs/architecture/N0_ARCHITECTURE_PROPOSAL.md`（规划） | **原位保留** | S3b | N2 输入，提案态 |
| 15 | `N0_DECISIONS_REQUIRED.md` | 待决策 | 根 | `docs/decisions/PENDING_DECISIONS.md`（规划） | **原位保留** | S3b | 裁决后迁 `DECISIONS.md` |
| 16 | `HARNESS_CAPABILITY_AUDIT.md` | Harness 证据 | 根 | `artifacts/audit/harness/`（规划） | **原位保留** | S3b | 证据层，§1–§8 禁改 |
| 17 | `HARNESS_CONFIGURATION_PLAN.md` | Harness 方案 | 根 | `docs/plans/HARNESS_CONFIGURATION_PLAN.md`（规划） | **原位保留** | S3b | 整组保留避免断链 |
| 18 | `HARNESS_INVENTORY_REPORT.md` | Harness 索引 | 根 | `docs/operations/harness/`（规划） | **原位保留** | S3b | 自身含 4 处相对链接 |
| 19 | `HARNESS_PROTOCOL_ALIGNMENT.md` | Harness 分析 | 根 | `docs/operations/harness/`（规划） | **原位保留** | S3b | DS-D-07 |
| 20 | `PROJECT_STRUCTURE_ALIGNMENT.md` | 结构方案 | 根 | 根（规划 `docs/operations/`） | **原位保留** | S3b | 结构层；被 README/FILE_MAP 引用 |
| 21 | `AGENTS_MD_PROPOSAL.md` | 协议创建方案 | 根 | 根（规划 `docs/operations/`） | **原位保留** | S3b | 评审稿；已据此创建 `AGENTS.md` |
| 22 | `AGENTS.md` | **代理契约（协议载体）** | 根 | 根 | **原位保留 · 已落地（AP-17，v1.0.4）** | — | **禁止移动**（原生发现）；SHA256 `2B9BAA63A5A117C11E9FD1B5B5615445DEBFC6CEABC75E55614BD77CDF3A5B3F`（23,047 B / 450 行）；Part A/B 变更需用户批准 |
| 23 | `EVIDENCE_AGENTS_MD_INHERITANCE.md` | 验证证据 | 根 | `artifacts/evidence/AP-17/`（规划） | **原位保留（待归档）** | S3b | 归档前不得删除/改动 |
| 24 | `PROJECT_STATE_UPDATE_DRAFT.md` | 状态同步草案 | 根 | `archive/superseded/`（规划） | **已应用（AP-01）；待归档** | — | 迁移冻结中 |
| 25 | `artifacts/evidence/AP-04/EVIDENCE_V2_TEAM_INHERITANCE.md` | 验证证据（V2） | `artifacts/evidence/AP-04/` | 同 | **已落地（AP-04）** | — | V2 `VERIFIED`、V8 `NOT_RUN`；含逐字回答/矩阵/快照/限制 |

### 2.2 S2 新增治理结构（24）

| # | 文件 | 类别 | 当前路径 | 目标路径 | 动作/状态 | 备注 |
|---|---|---|---|---|---|---|
| 26 | `TASKS.md` | 任务索引 | 根 | 根 | **已落地（S2）** | 明细 `agents/tasks/`；历史全量见清点 §2 |
| 27 | `DECISIONS.md` | 决策索引 | 根 | 根 | **已落地（S2）** | ADR 正文 `docs/decisions/ADR/` |
| 28 | `BACKLOG.md` | 持久 backlog | 根 | 根 | **已落地（S2）** | 协议 §9 八字段 |
| 29 | `ENGINEERING_RULES.md` | 工程规则 | 根 | 根 | **已落地（S2，骨架）** | Phase B/N3 完善 |
| 30 | `SECURITY_RULES.md` | 安全规则 | 根 | 根 | **已落地（S2，骨架）** | 审批并集见 `AGENTS.md` C2 |
| 31 | `docs/README.md` | 文档区索引 | `docs/` | 同 | **已落地（S2）** | 放置规则与权威层级 |
| 32 | `docs/product/README.md` | 产品索引 | `docs/product/` | 同 | **已落地（S2）** | 正文 N1 交付 |
| 33 | `docs/architecture/README.md` | 架构索引 | `docs/architecture/` | 同 | **已落地（S2）** | 草案/提案现状；N2 基线待建 |
| 34 | `docs/decisions/README.md` | ADR 索引 | `docs/decisions/` | 同 | **已落地（S2）** | 双层：根索引 + 正文 |
| 35 | `docs/decisions/ADR/README.md` | ADR 正文索引 | `docs/decisions/ADR/` | 同 | **已落地（Accepted：9 份；2026-11-17）** | SHA256 `FF6252BAE32679500BD96538EC65B5DE7F6D7776DC4EA1B00CAAAC10AFDCB59B`（2,458 B / 32 行） |
| 36 | `docs/decisions/ADR/ADR-000-template.md` | ADR 模板 | `docs/decisions/ADR/` | 同 | **已落地（S2）** | 命名 ADR-NNN |
| 37 | `docs/plans/README.md` | 计划索引 | `docs/plans/` | 同 | **已落地（S2）** | 正文暂在根（迁移冻结） |
| 38 | `docs/operations/README.md` | 操作索引 | `docs/operations/` | 同 | **已落地（S2）** | 门禁/权限矩阵/风险册待建/迁移 |
| 39 | `docs/operations/CONTEXT_HANDOFF.md` | 交接模板 | `docs/operations/` | 同 | **已落地（S2）** | 协议 §11 十二字段 |
| 40 | `docs/operations/PROTOCOL_CHANGELOG.md` | 协议变更记录 | `docs/operations/` | 同 | **已落地（S2）** | v1.0.0/v1.0.1 |
| 41 | `agents/README.md` | Agent 区索引 | `agents/` | 同 | **已落地（S2）** | 机制说明（无原生角色） |
| 42 | `agents/roles/README.md` | 角色索引 | `agents/roles/` | 同 | **已落地（S2）** | 7 角色正文待 Phase D |
| 43 | `agents/tasks/README.md` | 工作包规范 | `agents/tasks/` | 同 | **已落地（S2）** | 模板与命名 |
| 44 | `agents/reports/README.md` | 报告规范 | `agents/reports/` | 同 | **已落地（S2）** | 协议 §11 报告 |
| 45 | `artifacts/README.md` | 工件根索引 | `artifacts/` | 同 | **已落地（S2）** | 证据/审计/评估/发布 |
| 46 | `artifacts/audit/README.md` | 审计工件索引 | `artifacts/audit/` | 同 | **已落地（S2）** | 内容迁移待 AP-12 |
| 47 | `artifacts/evaluation/README.md` | 评估工件索引 | `artifacts/evaluation/` | 同 | **已落地（S2）** | N4/N5 |
| 48 | `artifacts/releases/README.md` | 发布工件索引 | `artifacts/releases/` | 同 | **已落地（S2）** | N6 |
| 49 | `config/README.md` | 配置登记说明 | `config/` | 同 | **已落地（S2）** | **非运行时配置**；skills/mcp 待 Phase C/E |

### 2.3 N1/N2 准备新增（4）

| # | 文件 | 类别 | 当前路径 | 目标路径 | 动作/状态 | 备注 |
|---|---|---|---|---|---|---|
| 50 | `agents/roles/architecture-agent.md` | 角色契约 | `agents/roles/` | 同 | **已落地（2026-10-31）** | Architecture Agent；**会话成员未实例化**（需批准） |
| 51 | `agents/roles/architecture-reviewer-qa.md` | 角色契约 | `agents/roles/` | 同 | **已落地（2026-10-31）** | Architecture Reviewer/QA；独立评审；未实例化 |
| 52 | `docs/product/N1_PRODUCT_REQUIREMENTS.md` | **N1 基线 v0.3（当前批准）** | `docs/product/` | 同 | **已落地（v0.3，已批准应用 2026-11-16）** | SHA256 `0C15CC3F3AB3FDB0075FEFE5FE08FB8327577955469927601F66D3F30FE22FDF`（34,106 B / 315 行）；v0.2 见 #74，v0.1 见 #62 |
| 53 | `docs/plans/N2_ARCHITECTURE_TASK_PLAN.md` | N2 计划 | `docs/plans/` | 同 | **已落地（v0.2 `ACTIVE`，2026-11-16 状态更新）** | 12 任务、依赖、G1/G2 验收；SHA256 `0B803180B84EF…FC8C`（14,059 B / 190 行） |

### 2.4 AD-07 / N1 需求评审材料（4）

| # | 文件 | 类别 | 当前路径 | 目标路径 | 动作/状态 | 备注 |
|---|---|---|---|---|---|---|
| 54 | `docs/decisions/D01-D05_DECISION_SHEET.md` | 决策单 | `docs/decisions/` | 同 | **已落地（待用户裁决）** | D-01…D-05 推荐/影响/取舍；**未裁决** |
| 55 | `docs/plans/N1_5_CONCEPT_STRESS_TEST.md` | N1.5 方案 | `docs/plans/` | 同 | **已落地（未执行）** | 三段文本手工建模；材料授权 Q-10 |
| 56 | `agents/reports/N1-01/REVIEW_PACK.md` | 评审包 | `agents/reports/N1-01/` | 同 | **已落地（评审中）** | 范围/清单/自检/待裁决 |
| 57 | `agents/reports/N1-01/INDEPENDENT_REVIEW.md` | 独立评审 | `agents/reports/N1-01/` | 同 | **已落地** | `PASS WITH ISSUES`；IR-P0-01 已关闭、IR-P0-02 已由 v0.2 关闭 |

### 2.5 N1 需求修订草案与复审（4）

| # | 文件 | 类别 | 当前路径 | 目标路径 | 动作/状态 | 备注 |
|---|---|---|---|---|---|---|
| 58 | `docs/product/N1_PRODUCT_REQUIREMENTS_REVISION_DRAFT.md` | 修订草案 | `docs/product/` | 同 | **已落地（REV-DRAFT-3，已应用为 v0.2）** | Patch 来源；保留不修改；基线 v0.1 未覆盖 |
| 59 | `agents/reports/N1-01/REVISION_REVIEW.md` | 复审 1 | `agents/reports/N1-01/` | 同 | **已落地** | `PASS WITH ISSUES`；5 项 P1 → 已在 v2 修正 |
| 60 | `agents/reports/N1-01/REVISION_REVIEW_ROUND2.md` | 复审 2 | `agents/reports/N1-01/` | 同 | **已落地** | 无 P0；2 项 P1 → 已在 v3 修正 |
| 61 | `agents/reports/N1-01/REVISION_REVIEW_ROUND3.md` | 复审 3（delta） | `agents/reports/N1-01/` | 同 | **已落地** | 无 P0/P1；P2 残留已在 v0.2 同批处理 |

### 2.6 N1 v0.2 应用与验证（2）

| # | 文件 | 类别 | 当前路径 | 目标路径 | 动作/状态 | 备注 |
|---|---|---|---|---|---|---|
| 62 | `docs/product/N1_PRODUCT_REQUIREMENTS_v0.1.md` | 历史基线 | `docs/product/` | 同 | **已落地（只读保留）** | v0.1 原样副本；SHA256 `499FAA6470D83F86052649D825F5AA8B1C287357485AF89B232149E8414EFCD7`（11,640 B / 162 行） |
| 63 | `agents/reports/N1-01/APPLICATION_VERIFICATION.md` | 应用后验证 | `agents/reports/N1-01/` | 同 | **已落地（v0.2 应用后）** | 独立只读验证：修订完整性/链接/版本/问题关闭 |
| 64 | `docs/plans/LONG_HORIZON_PLANNING_AND_RECOVERY.md` | 长期规划评估 | `docs/plans/` | 同 | **已落地（`PROPOSED`，待批准）** | 原生能力盘点/G1–G7 差距/插件证据/方案 A/职责边界；未安装插件 |
| 65 | `scripts/harness/ready_set_check.ps1` | 只读校验脚本 | `scripts/harness/` | 同 | **已落地（T-048 第二批）** | 解析 TASKS §4.3 depends_on，计算 ready-set/blocked/unknown |
| 66 | `scripts/harness/budget_warn.ps1` | 只读校验脚本 | `scripts/harness/` | 同 | **已落地（T-048 第三批）** | 解析 TASKS §4.4 + 会话 tokenUsage，输出预算预警 |
| 67 | `agents/reports/HARNESS-T050/GOAL_RALPH_EVIDENCE.md` | T-050 证据 | `agents/reports/` | 同 | **已落地** | goal-round-driver / tool-ralph 只读实测与差距结论 |
| 68 | `agents/reports/N1-01/N1_EXIT_ACCEPTANCE.md` | T-037 验收报告 | `agents/reports/N1-01/` | 同 | **已落地（`BLOCKED`，v1.1）** | N1 出口验收：8 条条件满足 3/部分 1/未满足 4 |
| 69 | `agents/reports/N1-01/N1_EXIT_ACCEPTANCE_REVIEW.md` | 验收复核 | `agents/reports/N1-01/` | 同 | **已落地** | 独立复核 `PASS WITH ISSUES`（BLOCKED 判定成立） |
| 70 | `agents/reports/N1-01/N1_EXIT_ACCEPTANCE_ADDENDUM.md` | 验收补充记录 | `agents/reports/N1-01/` | 同 | **已落地** | D-01…D-05 已裁定；T-037 仍 BLOCKED（剩余 4 项）；不覆盖原报告 |
| 71 | `agents/reports/HARNESS-USAGE/TOKEN_USAGE_AUDIT_20261031.md` | Token 审计 | `agents/reports/` | 同 | **已落地** | 26 会话统计/Top10/重复证据/缺口；`62F0F441…` |
| 72 | `scripts/harness/token_ledger.ps1` | 只读校验脚本 | `scripts/harness/` | 同 | **已落地（T-052）** | 解析 §4.5 记账 + 基线对照 |
| 73 | `docs/operations/SESSION_PHASES.md` | 阶段归属登记 | `docs/operations/` | 同 | **已落地（T-054）** | 阶段预算唯一归属依据；跨阶段会话标 UNKNOWN |
| 74 | `docs/product/N1_PRODUCT_REQUIREMENTS_v0.2.md` | 历史基线 v0.2 | `docs/product/` | 同 | **已落地（只读保留）** | v0.3 批准后原样保留；SHA256 `81557E8B23BF6C642F6AF2FF53DE3236F3CA9696C312ECE454CC0ADA2BA9B2E1`（26,620 B / 293 行） |
| 75 | `docs/product/N1_PRODUCT_REQUIREMENTS_v0.3.md` | v0.3 候选稿（应用来源） | `docs/product/` | 同 | **已落地（应用来源保留，已应用为 v0.3 基线）** | SHA256 `B350C582E1130781B221F722456190EEB2FAF4B120529A5C9081E97F6291ED91`（29,988 B / 302 行） |
| 76 | `agents/reports/N1-01/N1_V03_REVIEW.md` | v0.3 fresh 复核 | `agents/reports/N1-01/` | 同 | **已落地（`PASS WITH ISSUES`，P0=0/P1=0）** | 建议提交用户批准；SHA256 `8CCA4BA61B5A45E1BE79F7EDB445055C869B4C31B4F59FE1DEB38C799721E759`（5,571 B / 44 行） |
| 77 | `agents/reports/N1-01/N1_EXIT_ACCEPTANCE_v2.md` | T-037 N1 出口验收 v2 | `agents/reports/N1-01/` | 同 | **已落地（PASS 7/8 + #1 用户已接受残余）** | 不覆盖 v1.1；SHA256 `D1D2F63385E88AEE33A0C4146214AADD9A137C4E3BBEB7D0158B631FE7C6713C`（13,190 B / 133 行） |
| 78 | `agents/reports/N1-01/N1_EXIT_ACCEPTANCE_v2_REVIEW.md` | T-037 v2 独立复核 | `agents/reports/N1-01/` | 同 | **已落地（`PASS WITH ISSUES`，P0=0/P1=1/P2=4；P1-01 已关闭）** | SHA256 `DF8999C037F53DBEE23E97678E5200B1DCB7AD967A442C2C7543B134FDC3780A`（5,904 B / 44 行） |
| 79 | `agents/reports/N1-01/N1_EXIT_ACCEPTANCE_v2_REVIEW_DELTA.md` | T-037 v2 delta 复核 | `agents/reports/N1-01/` | 同 | **已落地（delta `PASS WITH ISSUES`，P0=0/P1=0；P2-03/04/05 已响应）** | SHA256 `3B6EAE8DC7DC2D85D433AC7E042B2FBA341D7A845D2256F01774630C8FD9D723`（4,353 B / 41 行） |
| 80 | `agents/reports/N2-00/CONSTRAINTS_CHECKLIST.md` | N2-00 约束清单 | `agents/reports/N2-00/` | 同 | **已落地（M6，2026-11-16）** | C-*/R-*/U-* 编号约束与评审清单；SHA256 `DE28499B46E1DFD6FA77EB62F458D37FBE8DF87D308F09F96805C292A6947776`（11,530 B / 145 行） |
| 81 | `docs/architecture/DOMAIN_MODEL.md` | N2-01/02 领域模型（Accepted v1.2） | `docs/architecture/` | 同 | **已落地（Accepted，2026-11-17；并入 N2-10 基线）** | O-01…O-20、写入契约、知识基座 §13；SHA256 `347B471CD19D2E2FA710B80DC19A8C5CAC68270758DF4A971C37A807AD2CC54C`（23,681 B / 259 行） |
| 82 | `agents/reports/N2-11/N2-00_01a_PRECHECK.md` | N2-00/01a 预评审 | `agents/reports/N2-11/` | 同 | **已落地（`PASS WITH ISSUES`，P0=0/P1=4/P2=7；P1 已按 M8b 修订）** | SHA256 `27AAB7C7DDC980CEED1592AA0F5464E3AE24C4681CAB4ED2DD34DDF4680EA326`（8,657 B / 59 行） |
| 83 | `docs/architecture/EVIDENCE_AND_PROVENANCE.md` | N2-03 证据与溯源模型（Accepted v1.0） | `docs/architecture/` | 同 | **已落地（Accepted，2026-11-17；并入 N2-10 基线）** | 原文版本/坐标/指纹/失效检测/证据链；SHA256 `49FFB46EED21AB899E4A2BA02C222EDD280328E1C54BC16D0D23A9B587A1172A`（10,893 B / 164 行） |
| 84 | `docs/architecture/NARRATIVE_MODEL.md` | N2-04 叙事模型（Accepted v1.1） | `docs/architecture/` | 同 | **已落地（Accepted，2026-11-17；并入 N2-10 基线）** | Event/NU/RKS、三时间轴、揭示边界、防剧透语义；SHA256 `FA6BC5BBAC22BB7ADB54B757324BC39A7B828E637D64699B9D6648A61A9B45D7`（12,444 B / 177 行） |
| 85 | `docs/architecture/MODULE_BOUNDARIES.md` | N2-05 模块边界（Accepted v1.0） | `docs/architecture/` | 同 | **已落地（Accepted，2026-11-17；并入 N2-10 基线）** | M-01…M-10 职责/禁止职责/依赖 DAG/R-07；SHA256 `263C9DCEE0DB04C29659E714ED0497892391965CBA28E97076B0054F0CC05C2C`（9,184 B / 133 行） |
| 86 | `docs/architecture/DATA_FLOW.md` | N2-06 数据流（Accepted v1.1） | `docs/architecture/` | 同 | **已落地（Accepted，2026-11-17；并入 N2-10 基线）** | P0–P7 阶段/事务/幂等/恢复、LLM 上下文与 token 预算；SHA256 `0658C3B624A2AB908CC09EA5C14AE46DF243E26D01E06F350FDCCC24983C390A`（10,480 B / 140 行） |
| 87 | `docs/architecture/INCREMENTAL_UPDATE.md` | N2-07 增量更新（Accepted v1.0） | `docs/architecture/` | 同 | **已落地（Accepted，2026-11-17；并入 N2-10 基线）** | 受影响范围/幂等/恢复/冲突、R-05 自评；SHA256 `92A5F1B55DE32227C7830560D12D83F0C5D87FC5D303F0B4391AE2CA27DFBEC1`（9,157 B / 130 行） |
| 88 | `docs/architecture/DATA_ARCHITECTURE.md` | N2-08 数据架构（逻辑）（Accepted v1.1） | `docs/architecture/` | 同 | **已落地（Accepted，2026-11-17；并入 N2-10 基线）** | 逻辑实体/schema 归属/迁移/成本字段；无 DDL；SHA256 `FF7DCD4980BB6CF94CCE264EA5C4DD0A383B39AB1BCAF7913EE5A73B58FF93D2`（14,283 B / 192 行） |
| 89 | `docs/architecture/SYSTEM_ARCHITECTURE.md` | N2-10 架构基线（Accepted v1.3） | `docs/architecture/` | 同 | **已落地（Accepted，2026-11-17；用户 N2-12 批准）** | 合并清单/自评/运行与恢复/PG-01…12；SHA256 `126427728FBC8F2E36B3A78F4392D908C410CD568A239B4D6A4233729F634C93`（16,009 B / 216 行） |
| 90 | `docs/decisions/ADR/ADR-001-domain-concepts-candidate-canonical.md` | ADR-001 三概念分离/写入契约 | `docs/decisions/ADR/` | 同 | **`Accepted`（用户 N2-12 批准，2026-11-17）** | SHA256 `7C1D2EEDAEC23A020B26601DF117CDCE91D4C92E511DFCD7C8F33B548A0058A9`（2,440 B / 46 行） |
| 91 | `docs/decisions/ADR/ADR-002-unified-assertion-controlled-predicates.md` | ADR-002 统一 Assertion/受控谓词 | `docs/decisions/ADR/` | 同 | **`Accepted`（用户 N2-12 批准，2026-11-17）** | SHA256 `4CB1DDAF77E39841C1CEC0D0838AF8D5A297CB1832AC6E1691AE076FE11843FF`（2,354 B / 46 行） |
| 92 | `docs/decisions/ADR/ADR-003-evidence-provenance-immutable-versions.md` | ADR-003 证据/不可变版本 | `docs/decisions/ADR/` | 同 | **`Accepted`（用户 N2-12 批准，2026-11-17）** | SHA256 `4EC8537E9277F2CEEDD9B51BDEB3D9EEB16649D9DC56CC671D8B0683B62165D4`（2,305 B / 46 行） |
| 93 | `docs/decisions/ADR/ADR-004-layered-candidate-canonical-governance.md` | ADR-004 分层候选/权威治理 | `docs/decisions/ADR/` | 同 | **`Accepted`（用户 N2-12 批准，2026-11-17）** | SHA256 `A76C5165F6A35B399BAC5E1D480E6BEDEEA822F4C826300EC7A052D30524F8CD`（2,334 B / 46 行） |
| 94 | `docs/decisions/ADR/ADR-005-reimplement-runtime-pg-acceptance.md` | ADR-005 运行状态机/PG 验收 | `docs/decisions/ADR/` | 同 | **`Accepted`（用户 N2-12 批准，2026-11-17）** | SHA256 `F732AAAF989B18B241B5C1B55923D9BD539715CF5A2FE2F44FA78D12F955AB63`（2,324 B / 45 行） |
| 95 | `docs/decisions/ADR/ADR-006-modular-monolith-boundaries.md` | ADR-006 模块化单体/边界 | `docs/decisions/ADR/` | 同 | **`Accepted`（用户 N2-12 批准，2026-11-17）** | SHA256 `4F60025D7094377D4ECC1EE99F1C99AD9E94213A135127699A9F207468090B15`（2,103 B / 45 行） |
| 96 | `docs/decisions/ADR/ADR-007-hybrid-route-pg-candidate.md` | ADR-007 技术路线 B/PG 候选 | `docs/decisions/ADR/` | 同 | **`Accepted`（用户 N2-12 批准，2026-11-17）** | SHA256 `2A313990AC7C483F4A2C843186E98E53E73D0AE4D193E8A29C81B8480E8B1B1D`（2,417 B / 46 行） |
| 97 | `docs/decisions/ADR/ADR-008-reader-first-rks-spoiler-semantics.md` | ADR-008 读者优先/RKS/防剧透 | `docs/decisions/ADR/` | 同 | **`Accepted`（用户 N2-12 批准，2026-11-17）** | SHA256 `D253C67E067D14A3B79643FD239F0FFD293E60633ADD9C95E0A82BA7DB3274C5`（2,395 B / 46 行） |
| 98 | `docs/decisions/ADR/ADR-009-blueprint-layering-version-governance.md` | ADR-009 Blueprint 分层/版本治理 | `docs/decisions/ADR/` | 同 | **`Accepted`（用户 N2-12 批准，2026-11-17）** | SHA256 `17C788157DA04BBCD889C04F31E5F7B05F64C2277D96C30A7F6FFFE67F50DA22`（2,527 B / 46 行） |
| 99 | `agents/reports/N2-11/arch-review.md` | N2-11 独立架构评审 | `agents/reports/N2-11/` | 同 | **已落地（PASS WITH ISSUES；P0=0/P1=6/P2=10）** | SHA256 `F5DEC1B8742529561D8D165BC2D4A6FFC8D15C9C7CA7D694B7917C729524F2A9`（9,941 B / 92 行） |
| 100 | `agents/reports/N2-11/arch-review-delta.md` | N2-11 delta 1 复核 | `agents/reports/N2-11/` | 同 | **已落地（P0=0/P1=2/P2=12）** | SHA256 `9DFAE4ABC9B248B9E868B0E372B018AAE3BE31F158924480682012BC7467FF0B`（6,792 B / 49 行） |
| 101 | `agents/reports/N2-11/arch-review-delta2.md` | N2-11 delta 2 最终复核 | `agents/reports/N2-11/` | 同 | **已落地（P0=0/P1=0/P2=10；可条件进入 N2-12）** | SHA256 `28EDE3019D4610E7E1CCE2A6C0F362D609BF5C5315737B4B81CC873DAC6EE4C7`（7,319 B / 58 行） |
| 102 | `agents/reports/N2-12/ARCH_REVIEW_PACKAGE.md` | N2-12 用户架构评审包 | `agents/reports/N2-12\` | 同 | **已提交；用户 2026-11-17 批准（N2-12-D1/D2/D6）** | 提交清单/评审结论/决策请求；SHA256 `4B3A6F801DDCE2F97EAB417D7ABFD0AAFE2AEE59CEEF4D8109143EC9EC6BB687`（7,913 B / 104 行） |
| 103 | `agents/reports/N2-12/PG_NO_DOCKER_ADDENDUM.md` | 无 Docker 原生 PG 验收补充 | `agents/reports/N2-12\` | 同 | **已落地（P1 实测；N3-PG-ENV-01 已采纳）** | 原生 PG 18.6 隔离集群冒烟证据；SHA256 `CD06ADC1EBC2B3D4D494ADCA1284207F35EA0B641000BB29679FC54BAAFC881A`（4,513 B / 56 行） |
| 104 | `docs/plans/N3_PG_ACCEPTANCE_PLAN.md` | N3 PG 验收执行方案（P3 设计稿） | `docs/plans/` | 同 | **已落地（设计稿；N3 已启动，PG-01…12 待执行）** | 原生 PG 环境/脚本接口/PG-01…12/证据/验收/风险；SHA256 `455BD535EF967A5CE8F59E79B2AD2F63B576A9D912D3A0742E5759F9A59FA523`（8,536 B / 99 行） |
| 105 | `src/README.md` | N3 工程骨架说明 | `src/` | 同 | **已落地（N3 骨架；无依赖）** | 目录规划/状态机落地/边界；SHA256 `F2036651C8290807DC759F5F9FB1C06151C75463F0F579A62EE2478E704DA46D`（2,456 B / 35 行） |
| 106 | `migrations/001_runtime.sql` | runtime schema 迁移（真实 PG） | `migrations/` | 同 | **已落地（N3；10 表；已真实 PG 应用）** | run/job/checkpoint/lease/budget/unknown/stage/token/audit；SHA256 `5947F1FAC30CCE539C45FFECC8FA6BF9B67AE1114475C6E057424264F879176B`（4,742 B / 123 行） |
| 107 | `migrations/002_runtime_functions.sql` | runtime PL/pgSQL 操作 | `migrations/` | 同 | **已落地（N3；12 函数；已真实 PG 应用）** | claim/heartbeat/commit/unknown/reconcile/budget/stage/complete/fail；SHA256 `751F694524F7890746827E43BE6AEAB4809BD14C4C8D5EE605FEE6AB8648D21B`（8,499 B / 186 行） |
| 108 | `tests/README.md` | N3 验收矩阵说明 | `tests/` | 同 | **已落地（N3 骨架）** | PG-01…12 矩阵与证据约定；SHA256 `F7748045FFCDD24C02D97AD4ADF5607AB2ACABC14C8037CD18C5222C98EFEE69`（1,980 B / 29 行） |
| 109 | `scripts/harness/pg_local_acceptance.ps1` | 原生 PG 验收 harness（无 Docker） | `scripts/harness/` | 同 | **已落地并冒烟通过（exit 0）** | init/start/stop/status/apply/smoke/cleanup；SHA256 `C7F92687040F8A932B4B05D13D1541362C388BF492EED91E34C278C9B0D54928`（25,581 B / 623 行） |
| 110 | `artifacts/evidence/N3-PG/HARNESS_SMOKE_20261117.md` | N3 harness 端到端冒烟证据 | `artifacts/evidence/N3-PG/` | 同 | **已落地（exit 0；10 表/12 函数）** | 命令/环境/结果/清理/修复记录；SHA256 `A2B2BFDDEA47644542A326E33EA35BBB5081CF0390493D046492FCF3418328C9`（1,890 B / 25 行） |

| 111 | `migrations/003_runtime_guards.sql` | runtime 预算守卫/revision pin | `migrations/` | 同 | **已落地（N3；PG 验收 PASS；2026-11-17）** | N3 验收场景/证据；SHA256 `0EAAC13D1CCC6DB37EC1BCE209E0E2C0E4D7CBB6702F4CEA9E31C355319BFB23`（3,484 B / 80 行） |
| 112 | `migrations/004_derived.sql` | derived 最小域 | `migrations/` | 同 | **已落地（N3；PG 验收 PASS；2026-11-17）** | N3 验收场景/证据；SHA256 `387EAA8CF9BAF0D76A4338B1BF16191028062C77A680E9EDA97DD71BF62C648E`（2,468 B / 55 行） |
| 113 | `tests/pg/PG-01a.sql` | PG-01 崩溃前 A | `tests\pg/` | 同 | **已落地（N3；PG 验收 PASS；2026-11-17）** | N3 验收场景/证据；SHA256 `F7E003FE90C99366ABB1CD10CD2216CE6A49463289D5CADD4E5CFF2EE71CA8FA`（825 B / 16 行） |
| 114 | `tests/pg/PG-01b.sql` | PG-01 崩溃恢复 B | `tests\pg/` | 同 | **已落地（N3；PG 验收 PASS；2026-11-17）** | N3 验收场景/证据；SHA256 `1FC857CA03DDECDA415AE0AB8010202B84E9D30C55920AEDBE6C6FA2CBEF00CE`（1,523 B / 25 行） |
| 115 | `tests/pg/PG-02.sql` | PG-02 租约接管/fencing | `tests\pg/` | 同 | **已落地（N3；PG 验收 PASS；2026-11-17）** | N3 验收场景/证据；SHA256 `D7A634E7E17C444E5CA72D475CF8C88D9317E0AAB3CE76F3632CC4F5D30595AC`（1,067 B / 19 行） |
| 116 | `tests/pg/PG-03.sql` | PG-03 未知结果对账 | `tests\pg/` | 同 | **已落地（N3；PG 验收 PASS；2026-11-17）** | N3 验收场景/证据；SHA256 `F7E34E36EAF58D4A136902E9672B8F61071767E6A4ED9AC017C0A85F32D392C8`（1,293 B / 27 行） |
| 117 | `tests/pg/PG-04.sql` | PG-04 预算超限出口 | `tests\pg/` | 同 | **已落地（N3；PG 验收 PASS；2026-11-17）** | N3 验收场景/证据；SHA256 `F9F8DDF98FBAC5F2281070B10A2D218927B5856F8A49E0917D8339379BC3AF6E`（1,560 B / 30 行） |
| 118 | `tests/pg/PG-05.sql` | PG-05 失败不降级 | `tests\pg/` | 同 | **已落地（N3；PG 验收 PASS；2026-11-17）** | N3 验收场景/证据；SHA256 `F1DF82E2D9D488BBD6274CC29C5FEA7FC40ECC23E69C576C5FAFC57BEF1C2E8E`（1,075 B / 21 行） |
| 119 | `tests/pg/PG-06.sql` | PG-06 并发单写者 | `tests\pg/` | 同 | **已落地（N3；PG 验收 PASS；2026-11-17）** | N3 验收场景/证据；SHA256 `FD9A40AA659DD27EDCE3B4516C8001C842859F04BA7B5298AEE4E21B8A21D3E7`（862 B / 17 行） |
| 120 | `tests/pg/PG-07_setup.sql` | PG-07 备份前数据 | `tests\pg/` | 同 | **已落地（N3；PG 验收 PASS；2026-11-17）** | N3 验收场景/证据；SHA256 `99D168056107E89957C0BFA69451228966A269B46975820FF83D4C7A58553FAC`（587 B / 15 行） |
| 121 | `tests/pg/PG-07_verify.sql` | PG-07 恢复后校验 | `tests\pg/` | 同 | **已落地（N3；PG 验收 PASS；2026-11-17）** | N3 验收场景/证据；SHA256 `77A305F36A43451C61A2B2368E329E6E0AC74B07657E6D10BD19FA566519BD47`（686 B / 14 行） |
| 122 | `tests/pg/PG-08_migration.sql` | PG-08 探针迁移 | `tests\pg/` | 同 | **已落地（N3；PG 验收 PASS；2026-11-17）** | N3 验收场景/证据；SHA256 `2573FF78FB96C633D9336AC97E7191AEF4FB24359E24A6CA2AB4A5E9CA702A68`（309 B / 9 行） |
| 123 | `tests/pg/PG-08_rollback.sql` | PG-08 回滚 | `tests\pg/` | 同 | **已落地（N3；PG 验收 PASS；2026-11-17）** | N3 验收场景/证据；SHA256 `78EE61D4F46CBFD041C1E0B33798C9D086527D8ABA6027389541F9FB867AC7F2`（171 B / 4 行） |
| 124 | `tests/pg/PG-08_verify_applied.sql` | PG-08 迁移后校验 | `tests\pg/` | 同 | **已落地（N3；PG 验收 PASS；2026-11-17）** | N3 验收场景/证据；SHA256 `CA46DBF10F0624AC74212CD90209672C2288D8B76D4D94A8243DC0DD500B40B9`（353 B / 9 行） |
| 125 | `tests/pg/PG-08_verify_rolledback.sql` | PG-08 回滚后校验 | `tests\pg/` | 同 | **已落地（N3；PG 验收 PASS；2026-11-17）** | N3 验收场景/证据；SHA256 `FC70585C378568CE6F552ADF72BB95561B31DAB2666628F3832A75EE05732B7B`（415 B / 9 行） |
| 126 | `tests/pg/PG-09.sql` | PG-09 D1 阈值/终局门 | `tests\pg/` | 同 | **已落地（N3；PG 验收 PASS；2026-11-17）** | N3 验收场景/证据；SHA256 `DB4A840060A0AC98C316F97200BDC1B0CA368548AD4FC611077B1995AFAAF429`（1,353 B / 25 行） |
| 127 | `tests/pg/PG-10.sql` | PG-10 派生原子性 | `tests\pg/` | 同 | **已落地（N3；PG 验收 PASS；2026-11-17）** | N3 验收场景/证据；SHA256 `81E77F9E2C29D3B86D3FF5437B7D9C4A969CEB603702D89993657C38E5C4DFF4`（1,891 B / 29 行） |
| 128 | `tests/pg/PG-11.sql` | PG-11 D9 revision pin | `tests\pg/` | 同 | **已落地（N3；PG 验收 PASS；2026-11-17）** | N3 验收场景/证据；SHA256 `27A9B791E08212A93322DC935E96DC0BFCE4C72C4BEB5D81DE105B17B92BD27B`（963 B / 17 行） |
| 129 | `tests/pg/PG-12.sql` | PG-12 D8 预留释放 | `tests\pg/` | 同 | **已落地（N3；PG 验收 PASS；2026-11-17）** | N3 验收场景/证据；SHA256 `B19527707A5BF11A2CCAF62AE2D41B4B8CCE2EFFE4174031CD13E4388B1D0F5B`（1,380 B / 29 行） |
| 130 | `artifacts/evidence/N3-PG/PG_ACCEPTANCE_20261117.md` | PG-01…12 验收汇总报告 | `artifacts\evidence\N3-PG/` | 同 | **已落地（12/12 PASS；DB 级）** | PG-01…12 验收汇总；SHA256 `703FD048F9080559012C15CB160720377E8FA93FBDA3BBCD61B3B381E8B34CBC`（3,635 B / 49 行） |
| 131 | `migrations/005_domain.sql` | N4 核心数据域迁移（24 表/6 schema） | `migrations/` | 同 | **已落地（N4；真实 PG 校验 PASS）** | N4 数据域；SHA256 `16A0CB5A7D910A51A3995C5A4B47840FF26E81242F11CB60C83D134819A38422`（11,530 B / 282 行） |
| 132 | `tests/pg/N4-01_schema.sql` | N4 数据域 schema 校验与功能冒烟 | `tests\pg/` | 同 | **已落地（N4；真实 PG 校验 PASS）** | N4 数据域；SHA256 `C61D29E64DCE636AAFE9902ED738F40B1773C51C016A056CC70D0BF114F21292`（3,935 B / 51 行） |
| 133 | `artifacts/evidence/N4/DOMAIN_SCHEMA_20261117.md` | N4 数据域迁移证据 | `artifacts\evidence\N4/` | 同 | **已落地（N4；真实 PG 校验 PASS）** | N4 数据域；SHA256 `A1DD3D2A3C65776A95A1F46FC92E9197B944099FDB0BA049EF5D889F09017124`（1,878 B / 19 行） |
| 134 | `src/loregraph/pipeline.py` | N4 确定性 stub 抽取流水线（仅标准库+psql） | `src\loregraph/` | 同 | **已落地（N4；E2E PASS）** | N4 流水线；SHA256 `4B0E339E25610F85957A0D394829B16EF8B14A025CA5D728EFD2212521389865`（8,605 B / 163 行） |
| 135 | `tests/data/sample_story.txt` | N4 自撰合成样本（2 章 11 段） | `tests\data/` | 同 | **已落地（N4；E2E PASS）** | N4 流水线；SHA256 `9E01B510EB98489CF66AE67EF040709C295727E4283B91F362FBA1B1E493F133`（744 B / 27 行） |
| 136 | `tests/pg/N4-02_e2e.sql` | N4 端到端 SQL 断言 | `tests\pg/` | 同 | **已落地（N4；E2E PASS）** | N4 流水线；SHA256 `B68BC4DD94B06FD0C9F324E5D38A73AACACDED8DB963A76AA4EF46FE131CA58B`（2,608 B / 33 行） |
| 137 | `artifacts/evidence/N4/PIPELINE_E2E_20261117.md` | N4 流水线端到端证据 | `artifacts\evidence\N4/` | 同 | **已落地（N4；E2E PASS）** | N4 流水线；SHA256 `3FDD77B178B2DABE010F79F3AA7570D9366C58BA2F8A998C78C6E519F9FD8E0A`（2,675 B / 30 行） |
| 138 | `docs/plans/PREPROD_TEST_PLAN.md` | 预生产测试方案（PROPOSED，待输入） | `docs/plans/` | 同 | **已落地（PROPOSED；未执行；待输入批准）** | 预生产 staging 方案/清单；SHA256 `348BF2939BEE1361005011F4E44F88475B10474B2A785D63E710296942E9A7EF`（5,676 B / 83 行） |
| 139 | `docs/plans/PREPROD_INPUT_CHECKLIST.md` | 预生产测试输入清单（待提供） | `docs/plans/` | 同 | **已落地（PROPOSED；未执行；待输入批准）** | 预生产 staging 方案/清单；SHA256 `15101843A8B9AACD7DACD624934E1BDB212FF297F18C07C74E0D10BD58DFE208`（7,272 B / 114 行） |
| 140 | `scripts/harness/prepare_fusion_sample.py` | 融合+重命名样本生成器（仅标准库） | `scripts\harness/` | 同 | **已落地（本地/stub 验证 PASS）** | N4 数据准备/模型配置；SHA256 `D64CF79836FB159F678AC5B59B4C91397F3F7810A43ED05448F58325B22D2530`（5,427 B / 148 行） |
| 141 | `scripts/harness/check_model_env.py` | model.env 检查/连通性测试（不打印 key） | `scripts\harness/` | 同 | **已落地（本地/stub 验证 PASS）** | N4 数据准备/模型配置；SHA256 `94710D46351E89971D0E5317DC7DDF74E2B075139148D37D6D3D3BB82D89EF2D`（2,876 B / 73 行） |
| 142 | `artifacts/evidence/N4/FUSED_SAMPLE_20261117.md` | 融合样本 E2E 证据 | `artifacts\evidence\N4/` | 同 | **已落地（本地/stub 验证 PASS）** | N4 数据准备/模型配置；SHA256 `F79AEB13D6F3CEE09887B0E5115978AE2332963D7A93C3B578417AF03F382164`（1,707 B / 17 行） |
| 143 | `src/loregraph/llm.py` | OpenAI 兼容 LLM 客户端（标准库，不打印 key） | `src\loregraph/` | 同 | **已落地（真实模型首跑 PASS；非质量验收）** | 模型抽取/证据；SHA256 `17B8A975A5239AB568197754288C5D50B45605BE76B06D75219D6869B84C9BC8`（2,331 B / 62 行） |
| 144 | `src/loregraph/model_extract.py` | 真实模型抽取脚本（evidence/治理/派生） | `src\loregraph/` | 同 | **已落地（真实模型首跑 PASS；非质量验收）** | 模型抽取/证据；SHA256 `39B688D62F41B5029E1EF40D95D4330FA9246BB04915B4B386E209A2A4C05340`（10,688 B / 190 行） |
| 145 | `tests/pg/N4-03_model.sql` | N4-03 真实模型运行断言 | `tests\pg/` | 同 | **已落地（真实模型首跑 PASS；非质量验收）** | 模型抽取/证据；SHA256 `41B0561D4B6F20426389F64FDACD6BF12225773226A72C530FC519D8AAA42F2F`（2,375 B / 28 行） |
| 146 | `artifacts/evidence/PREPROD/MODEL_RUN_20261117.md` | 真实模型首跑证据（tokens/结果/限制） | `artifacts\evidence\PREPROD/` | 同 | **已落地（真实模型首跑 PASS；非质量验收）** | 模型抽取/证据；SHA256 `B5B6656D64EA463A0FEA87583BBDA0EDB664BF2447369A41158C7C6422735D7A`（2,505 B / 34 行） |
| 147 | `migrations/006_narrative.sql` | N5 叙事/RKS 迁移（proposition/reveal/RKS 投影） | `migrations/` | 同 | **已落地（N5 PASS；2026-11-17）** | N5/验收标准；SHA256 `B836FBCD8F5EAC4D1FBF6E37ABB128AE1D609602EF2D08D356AAD0FD298ABF80`（4,590 B / 104 行） |
| 148 | `tests/pg/N5-01_rks.sql` | N5-01 RKS 位置/增量断言 | `tests\pg/` | 同 | **已落地（N5 PASS；2026-11-17）** | N5/验收标准；SHA256 `F6FE2E64D9A44FC826BE3382316CF51D9F7E2DD354973B7A13404F4B09A1028C`（3,573 B / 53 行） |
| 149 | `tests/pg/N5-02_conflict.sql` | N5-02 冲突治理断言 | `tests\pg/` | 同 | **已落地（N5 PASS；2026-11-17）** | N5/验收标准；SHA256 `37E04CE4B448EF2ABFD7EA207ABC43833A240AF134F8B26F5C1BCF266438A154`（4,141 B / 51 行） |
| 150 | `artifacts/evidence/N5/NARRATIVE_RKS_20261117.md` | N5 验收证据（RKS/冲突） | `artifacts\evidence\N5/` | 同 | **已落地（N5 PASS；2026-11-17）** | N5/验收标准；SHA256 `57F8902A541EB6B73B40A71BF4DA2E828055D41FC661C4CB769484D8511B8465`（2,055 B / 34 行） |
| 151 | `docs/plans/N4_N9_EXECUTION_AND_ACCEPTANCE.md` | N4→N9 执行与验收标准 | `docs\plans/` | 同 | **已落地（N5 PASS；2026-11-17）** | N5/验收标准；SHA256 `257EA1DD79E9AF0EAAE4B1E92BC71FE6F79FC8BE126854658E7CDA9CD0C7E55B`（4,518 B / 55 行） |
| 152 | `migrations/007_wiki.sql` | N6 wiki 派生视图/防剧透搜索迁移 | `migrations/` | 同 | **已落地（N6 PASS；2026-11-17）** | N6 Wiki/产品化；SHA256 `7EA27CF968230FAFD2FA31457284BEBF3317636413F957999489A9AD338738F9`（2,755 B / 69 行） |
| 153 | `tests/pg/N6-01_seed.sql` | N6 seed 数据 | `tests\pg/` | 同 | **已落地（N6 PASS；2026-11-17）** | N6 Wiki/产品化；SHA256 `C3A145FC7E19FED959FA503743861C2F5605AAF37863D7C31536405F9FB9E50F`（2,370 B / 32 行） |
| 154 | `tests/pg/N6-02_views.sql` | N6-02 视图/搜索断言 | `tests\pg/` | 同 | **已落地（N6 PASS；2026-11-17）** | N6 Wiki/产品化；SHA256 `59D2FC46B702A7BD3D1087764909F29CEBB5F7F7B16545D1FF2175BD536C1A15`（1,566 B / 28 行） |
| 155 | `src/loregraph/wiki.py` | N6 静态 Wiki 生成器 | `src\loregraph/` | 同 | **已落地（N6 PASS；2026-11-17）** | N6 Wiki/产品化；SHA256 `990CEDAE037FD477E55FF4BA63402AC7D3DA59F7A6851495FD25166334214DF9`（4,330 B / 79 行） |
| 156 | `artifacts/evidence/N6/WIKI_20261117.md` | N6 验收证据 | `artifacts\evidence\N6/` | 同 | **已落地（N6 PASS；2026-11-17）** | N6 Wiki/产品化；SHA256 `496C284FFC2C41D877B5740BDFE1CDBF59C3427CB8A599239F14D226285D462D`（2,012 B / 28 行） |
| 157 | `artifacts/wiki/wiki.json` | N6 生成物：wiki | `artifacts\wiki/` | 同 | **已落地（N6 PASS；2026-11-17）** | N6 Wiki/产品化；SHA256 `1102C79924B68BF8621F8623E16428EE3EF3544EECB18B36321AE4FEA7E5A5A4`（305 B / 14 行） |
| 158 | `artifacts/wiki/timeline.json` | N6 生成物：timeline | `artifacts\wiki/` | 同 | **已落地（N6 PASS；2026-11-17）** | N6 Wiki/产品化；SHA256 `1360145C8CAD10190FC499D408296C1E38C92BF3D8B2F06310563FA2CA5DBC35`（184 B / 9 行） |
| 159 | `artifacts/wiki/graph.json` | N6 生成物：graph | `artifacts\wiki/` | 同 | **已落地（N6 PASS；2026-11-17）** | N6 Wiki/产品化；SHA256 `CCE15D2E86A030D616A38283671FE1E45F1E8BB4B5621B2AB8C31D69B49BD3D7`（560 B / 26 行） |
| 160 | `artifacts/wiki/search_demo.json` | N6 生成物：search demo | `artifacts\wiki/` | 同 | **已落地（N6 PASS；2026-11-17）** | N6 Wiki/产品化；SHA256 `6E7D8AF47E78B026CD7CFF57F6786AD3A363AC961B1DDFC950790561207C39D9`（284 B / 12 行） |
| 161 | `artifacts/wiki/index.html` | N6 生成物：index | `artifacts\wiki/` | 同 | **已落地（N6 PASS；2026-11-17）** | N6 Wiki/产品化；SHA256 `96F2CEB4FF79C668F06F93A7F4F0D6F5B498E32998C5D50A3042ADB44B54B992`（446 B / 1 行） |
| 162 | `src/loregraph/eval.py` | N7 评测脚本（P/R/证据覆盖/RKS 占位） | `src\loregraph/` | 同 | **已落地（N7 PASS；2026-11-17）** | N7 质量评测；SHA256 `408445D9B8AED01026EE0BF3612DBC16D09B7933670510910F1ECDF570116ED7`（4,764 B / 114 行） |
| 163 | `tests/data/gold_fused_mini.json` | N7 自建小样本金标准 | `tests\data/` | 同 | **已落地（N7 PASS；2026-11-17）** | N7 质量评测；SHA256 `E43F2D21B1FFA822BCAEBDD668C1D3D4C7033C925D22E5C3E8E04FA52847A19B`（334 B / 9 行） |
| 164 | `artifacts/evidence/N7/metrics.json` | N7 指标结果 | `artifacts\evidence\N7/` | 同 | **已落地（N7 PASS；2026-11-17）** | N7 质量评测；SHA256 `C9323600A3D877ACBC55411FDBDED92F59E372BF3010A28B52572C810FD3F11F`（840 B / 32 行） |
| 165 | `artifacts/evidence/N7/QUALITY_20261117.md` | N7 评测证据 | `artifacts\evidence\N7/` | 同 | **已落地（N7 PASS；2026-11-17）** | N7 质量评测；SHA256 `2B555123C7FE3543D41D2F4403BACC118942D389BC8059320306EB50FF4B2790`（1,837 B / 27 行） |
| 166 | `src/loregraph/release_check.py` | N8 安全/release 检查 | `src\loregraph/` | 同 | **已落地（N8 安全/release 检查；2026-11-17）** | 阶段证据；SHA256 `5F1F14D153EBAB9A4C7317B108AD4A7FC142500598D7D1E464B35AACDB178F9B`（4,488 B / 101 行） |
| 167 | `docs/plans/N8_RELEASE_PLAN.md` | N8 发布与回滚计划 | `docs\plans/` | 同 | **已落地（N8 发布与回滚计划；2026-11-17）** | 阶段证据；SHA256 `2397BE6F1F8D8A52CD62DEE4A2E8F2DF1CDD70ED72D28A03B7A4C6FB6B0317CE`（2,143 B / 36 行） |
| 168 | `artifacts/evidence/N8/RELEASE_CHECK.json` | N8 release_check 结果 | `artifacts\evidence\N8/` | 同 | **已落地（N8 release_check 结果；2026-12-03 刷新）** | 阶段证据；SHA256 `D64BAACF2B6817406F000B84D63A83D828CAAB2499B4A92A8370524BFA09251E`（1,337 B / 39 行） |
| 169 | `artifacts/evidence/N8/RELEASE_20261117.md` | N8 证据（备份恢复+安全） | `artifacts\evidence\N8/` | 同 | **已落地（N8 证据（备份恢复+安全）；2026-11-17）** | 阶段证据；SHA256 `688DFECB7B60C1D714EAD3A02EA9CA9BBAA2363BF4E35C09962F4AC890914512`（1,192 B / 17 行） |
| 170 | `artifacts/evidence/N9/ACCEPTANCE_REPORT.md` | N9 N4–N8 验收报告 | `artifacts\evidence\N9/` | 同 | **已落地（N9 N4–N8 验收报告；2026-11-17）** | 阶段证据；SHA256 `48EF0204476072DBDE8A46A4AE23C209B15FAECCF569399FB95DE9AB916744F4`（2,766 B / 36 行） |
| 171 | `docs/plans/NEXT_TASK_GROUP_26.md` | 下一任务群 26 项（批准版） | `docs\plans/` | 同 | **已落地（批次1复核；2026-11-17）** | 复核/任务群；SHA256 `138AB1765E7CFD9D02E1A42EAB72788464AEFDB715DFFFC45E7DB65CB9131690`（1,426 B / 15 行） |
| 172 | `artifacts/evidence/AUDIT/REVIEW_BATCH1_20261117.md` | 批次1复核报告（R-01…R-04 合并） | `artifacts\evidence\AUDIT/` | 同 | **已落地（批次1复核；2026-11-17）** | 复核/任务群；SHA256 `F7DC8ED6107119D7D399E04890AD7FF2C17E7DDACB382AA78C6AD13468A310DF`（2,479 B / 39 行） |
| 173 | `docs/plans/CI_DESIGN.md` | CI 设计（T-080） | `docs\plans/` | 同 | **已落地（T-080…083；2026-11-17）** | 工程化；SHA256 `208D7A2B862D9B8626A8EE38572D129971617B1FC0CD4EF8211ABF9B229B09D4`（1,212 B / 13 行） |
| 174 | `docs/plans/ci.yml.template` | GitHub Actions CI 模板（T-081 BLOCKED） | `docs/plans/` | 同 | **已落地（模板；待 workflow scope）** | 工程化；SHA256 `FABF196C5D06D2673F3D7081CAC67957662C0A0D749D00E046CC0678B9C66BE8`（1,652 B / 55 行） |
| 175 | `scripts/harness/build_release.ps1` | 离线发布包脚本（T-082） | `scripts\harness/` | 同 | **已落地（T-080…083；2026-11-17）** | 工程化；SHA256 `791EA28F2B764692980324511A23A466F489FA4CE0A7CFA22A78C5429DBB2198`（2,000 B / 36 行） |
| 176 | `scripts/harness/precommit_check.ps1` | 预提交检查脚本（T-083） | `scripts\harness/` | 同 | **已落地（T-080…083；2026-11-17）** | 工程化；SHA256 `8E2F66D100EAF8D35804B8EF35FFD56339755F5B6C350EABF4BE16FD88C240E9`（1,991 B / 32 行） |
| 177 | `artifacts/releases/loregraph-v0.1.0-20261117-220500.zip` | 发布候选 zip v0.1.0 | `artifacts\releases/` | 同 | **已落地（T-080…083；2026-11-17）** | 工程化；SHA256 `EE3FE137351AE324AD94433EB19B7DF9489F0105D7BEFA7C45DCA01C9858AFEC`（309,062 B / 1134 行） |
| 178 | `artifacts/releases/RELEASE_NOTES.md` | 发布说明 | `artifacts\releases/` | 同 | **已落地（T-080…083；2026-11-17）** | 工程化；SHA256 `D82EC8622A29F1B65A2731A43E5D6F08A7BA4D7DA193CE9A6230E20A35231E5D`（332 B / 7 行） |
| 179 | `artifacts/evidence/ENGINEERING_20261117.md` | 批次2工程化证据 | `artifacts\evidence/` | 同 | **已落地（T-080…083；2026-11-17）** | 工程化；SHA256 `B728FBF367FAAE39C21C2EB340E7BC180BDD3A89D86CB982066B640A45CEC658`（1,683 B / 26 行） |
| 180 | `src/loregraph/config.py` | 配置加载/脱敏（T-087） | `src\loregraph/` | 同 | **已落地（T-084…088；2026-11-17）** | 应用层；SHA256 `A15E66B43AE2B50EDE950AE01C14F904A41ADAD9366A8BB4D4B44E7F2C68CC14`（1,661 B / 57 行） |
| 181 | `src/loregraph/db.py` | DB API 封装（T-085） | `src\loregraph/` | 同 | **已落地（T-084…088；2026-11-17）** | 应用层；SHA256 `B9B601CEDA9EA68412E94EF7ABED5B5EE3375D646F93E3689BD453A06158E31B`（1,576 B / 55 行） |
| 182 | `src/loregraph/cli.py` | CLI 入口（T-084） | `src\loregraph/` | 同 | **已落地（T-084…088；2026-11-17）** | 应用层；SHA256 `962F44ED8B74C8BBFE3C5F174B74275FD75075C12DEA761ED08B79DA212F56DC`（6,650 B / 159 行） |
| 183 | `tests/cli/test_cli.py` | CLI E2E 测试（T-086） | `tests\cli/` | 同 | **已落地（T-084…088；2026-11-17）** | 应用层；SHA256 `C31C772FCB0FAAD2DAAD77CA91BF4F5C7F8C4F0DF95D2804752E8BD0B9D0244E`（2,178 B / 61 行） |
| 184 | `docs/plans/CLI_CONTRACT.md` | CLI 契约（T-088） | `docs\plans/` | 同 | **已落地（T-084…088；2026-11-17）** | 应用层；SHA256 `8B61732B91E45EA1FC4836A49F41FC790BC127FF321FAC7342F629B48CF1CCA2`（1,493 B / 27 行） |
| 185 | `artifacts/evidence/ENGINEERING_BATCH3_20261117.md` | 批次3证据 | `artifacts\evidence/` | 同 | **已落地（T-084…088；2026-11-17）** | 应用层；SHA256 `FCEAE7905B63ACEA38F3563217F967BA0D309F61A69A0010722F9E1A9C69A810`（1,241 B / 29 行） |
| 186 | `tests/data/gold_fused_4ch.json` | 4章金标准 | `tests\data/` | 同 | **已落地（T-089…092；2026-11-17）** | N7 v2；SHA256 `32876889B3CD4F7149D5B09BB31CEAD40CA694B95D552C274FD0A2C4D2DAB576`（597 B / 13 行） |
| 187 | `tests/data/aliases_fused.json` | 别名归一表 | `tests\data/` | 同 | **已落地（T-089…092；2026-11-17）** | N7 v2；SHA256 `3CD362D1D535E8689CD649D01F7ADB18FA3C98B9CDC77F9F0BEA8009EF8F8BF1`（355 B / 12 行） |
| 188 | `tests/pg/N7-01_rks_leakage.sql` | RKS泄漏率夹具 | `tests\pg/` | 同 | **已落地（T-089…092；2026-11-17）** | N7 v2；SHA256 `DEB8DBA8FAA348895D17D76A2C674EDADB9F0420EFC6E5F523208564309D7A5D`（1,921 B / 33 行） |
| 189 | `artifacts/evidence/N7/QUALITY_V2_20261117.md` | N7评测报告v2 | `artifacts\evidence\N7/` | 同 | **已落地（T-089…092；2026-11-17）** | N7 v2；SHA256 `51E2ADABB4A14A951A11992D464AEE3E78881EBBD018F0E4C7558723A6E766EC`（1,829 B / 22 行） |
| 190 | `migrations/008_ledger.sql` | 迁移台账 | `migrations/` | 同 | **已落地（T-093…096；2026-11-17）** | 数据运维；SHA256 `AD2FAAAE0B74506C834F13B087B5FEEBF373ECCA7E9146FFDF76C9E32060C0A1`（711 B / 19 行） |
| 191 | `scripts/harness/apply_migrations.ps1` | 迁移 runner | `scripts\harness/` | 同 | **已落地（T-093…096；2026-11-17）** | 数据运维；SHA256 `6E1E440EC50886792F9340EA386D11D72D99F77DF4426D91C800A62E0C6CB33D`（1,737 B / 33 行） |
| 192 | `tests/pg/N8-02_bench.sql` | 规模基准 | `tests\pg/` | 同 | **已落地（T-093…096；2026-11-17）** | 数据运维；SHA256 `27E48B36D48A2F44898C74C1A0E68B2EA4A93DBB3E3B9CEF6167CD10A8AE0D61`（1,766 B / 32 行） |
| 193 | `src/loregraph/data_quality.py` | 数据质量检查 | `src\loregraph/` | 同 | **已落地（T-093…096；2026-11-17）** | 数据运维；SHA256 `B7A301CD1B21F4E1E47D50CCBB25EAB1E48C44BD5D198E5B006FB093049BCEAE`（3,849 B / 65 行） |
| 194 | `docs/plans/BACKUP_PITR.md` | 备份/PITR 方案 | `docs\plans/` | 同 | **已落地（T-093…096；2026-11-17）** | 数据运维；SHA256 `2FCE54AB92C00A18EB269452367F39CF773FA56283C29BACCDE8B469F6EEEDFC`（870 B / 12 行） |
| 195 | `artifacts/evidence/DATAOPS/dq.json` | dq 结果 | `artifacts\evidence\DATAOPS/` | 同 | **已落地（T-093…096；2026-11-17）** | 数据运维；SHA256 `BD0E8F0E4BCA3CB84DF592F3B49F3C1FA8FBA089ACF41A7EB6E3698F1E35EE9A`（644 B / 23 行） |
| 196 | `artifacts/evidence/DATAOPS/BATCH5_20261117.md` | 批次5证据 | `artifacts\evidence\DATAOPS/` | 同 | **已落地（T-093…096；2026-11-17）** | 数据运维；SHA256 `DDA9D3DED1DD40BD372FF9FBF83409617FAF7D0BFD3929F34B1A923579E90E36`（1,149 B / 14 行） |
| 197 | `SECURITY.md` | 安全策略（T-097） | `/` | 同 | **已落地（T-097…100；2026-11-17）** | 发布/安全/文档；SHA256 `666C0D1420F854A69903CDE0A0B01021FCE2E6F690DD3FE09579870692CE1D61`（1,074 B / 24 行） |
| 198 | `.github/ISSUE_TEMPLATE/bug_report.md` | bug issue 模板 | `.github\ISSUE_TEMPLATE/` | 同 | **已落地（T-097…100；2026-11-17）** | 发布/安全/文档；SHA256 `90CCA88DF962E1B019D28853D43FBA46102F0F19B737B8000D87800B71988971`（414 B / 24 行） |
| 199 | `.github/ISSUE_TEMPLATE/feature_request.md` | feature issue 模板 | `.github\ISSUE_TEMPLATE/` | 同 | **已落地（T-097…100；2026-11-17）** | 发布/安全/文档；SHA256 `9516DC90EBA78E8D44E5239E534F2D657E5CEE6C2041F1F6342B1C06AAB90032`（359 B / 19 行） |
| 200 | `.github/pull_request_template.md` | PR 模板 | `.github/` | 同 | **已落地（T-097…100；2026-11-17）** | 发布/安全/文档；SHA256 `03BAB7D9D6FC90FCA66E210E2AF8A3F1BD40C1729DF8B6B01E2DDE0EAA3E255A`（329 B / 10 行） |
| 201 | `docs/operations/RUNBOOK.md` | 运行手册（T-099） | `docs\operations/` | 同 | **已落地（T-097…100；2026-11-17）** | 发布/安全/文档；SHA256 `466532FE50609D592DBE91C750082AFC71617F08B9EDF538579D5F0B99272698`（2,123 B / 62 行） |
| 202 | `D:/loregraph-next/artifacts/releases/loregraph-v0.2.0-20261117-222129.zip` | 发布候选包 v0.2.0（T-100） | `D:\loregraph-next\artifacts\releases/` | 同 | **已落地（T-097…100；2026-11-17）** | 发布/安全/文档；SHA256 `62F68C66AAE805114C9284E38810FD4A3DE7F651D0D71401B2B31B4AD1C11BC5`（327,908 B / 1176 行） |
| 203 | `artifacts/evidence/RELEASE_20261117.md` | 批次6证据 | `artifacts\evidence/` | 同 | **已落地（T-097…100；2026-11-17）** | 发布/安全/文档；SHA256 `F3D27C4A2584E59FA7A31F518F62E612978F8232398509CFBD68A791B3B583C5`（894 B / 13 行） |
| 204 | `docs/decisions/D04_AUTO_APPROVAL_PROPOSAL.md` | D-04 自动通过提案 | `docs\decisions/` | 同 | **已落地（T-101…105；2026-11-17；提案/清单）** | 决策提案；SHA256 `1894A6A1669093DB8A9572720CEE72402F35DB5C0B8C1FD57E4DEB34CF49E7AE`（1,386 B / 20 行） |
| 205 | `docs/decisions/D10_TECH_STACK_PROPOSAL.md` | D-10 技术栈提案 | `docs\decisions/` | 同 | **已落地（T-101…105；2026-11-17；提案/清单）** | 决策提案；SHA256 `C16B17B3692356AE3C9E6047DC87DCAD9C92E51AC4C1D5858F1B1A019795ACFF`（1,171 B / 20 行） |
| 206 | `docs/decisions/N1_V031_PATCH_PROPOSAL.md` | N1 v0.3.1 草案 | `docs\decisions/` | 同 | **已落地（T-101…105；2026-11-17；提案/清单）** | 决策提案；SHA256 `D1B1948841F7BC2037AEFB0177BA2E626900476FA1A4FB69AB01254627970A73`（1,382 B / 21 行） |
| 207 | `docs/plans/STAGING_READINESS.md` | staging 接入清单 | `docs\plans/` | 同 | **已落地（T-101…105；2026-11-17；提案/清单）** | 决策提案；SHA256 `A2F0340D05DB8CA1BD9573C981BAF9AF7626F29B0157184956813FEEBC67101D`（931 B / 26 行） |
| 208 | `docs/plans/EVAL_DATASET_INTAKE.md` | 正式评测接入清单 | `docs\plans/` | 同 | **已落地（T-101…105；2026-11-17；提案/清单）** | 决策提案；SHA256 `DF37BD2454EF297743D7C1D1A2CA00B3800E727959F2152932F5669D73641AC9`（1,053 B / 17 行） |
| 209 | `artifacts/evidence/DECISIONS_20261117.md` | 批次7证据 | `artifacts\evidence/` | 同 | **已落地（T-101…105；2026-11-17；提案/清单）** | 决策提案；SHA256 `B68F54A695131F3C9658AE297D304B3A7B05FE9EB0BF6AC19176232B9A8E3B5B`（873 B / 11 行） |
| 210 | `docs/plans/N10_AUTONOMOUS_HARDENING.md` | N10 自主加固 backlog | `docs\plans/` | 同 | **已落地（N10；2026-11-17）** | N10 加固；SHA256 `7643DD3227872B7B68A2297CF01D6A44E847AEFF933E0863A41EC2B11C99B750`（2,023 B / 30 行） |
| 211 | `tests/unit/test_unit.py` | 单元测试（9 用例） | `tests\unit/` | 同 | **已落地（N10；2026-11-17）** | N10 加固；SHA256 `4C4D7F653BF1E9E04DDD69D7AD44271049E3B8BF136D9B270C76A280C66FB443`（2,736 B / 74 行） |
| 212 | `scripts/harness/run_all_checks.ps1` | 全量验证脚本 | `scripts\harness/` | 同 | **已落地（N10；2026-11-17）** | N10 加固；SHA256 `2C3633DA02FCBD13D68682ED834F4DB8729996761A49067B922F4D8477E55647`（1,957 B / 33 行） |
| 213 | `migrations/009_constraints.sql` | 完整性约束迁移 | `migrations/` | 同 | **已落地（N10；2026-11-17）** | N10 加固；SHA256 `5B5A57FA60C3261E4A84500F42AB112768F90834C6E948D9129A50EF23D83EDC`（663 B / 17 行） |
| 214 | `tests/pg/N9-01_constraints.sql` | 约束测试 | `tests\pg/` | 同 | **已落地（N10；2026-11-17）** | N10 加固；SHA256 `06DB71BB1258625BB3CA274597163AE624F09502774825215EBB6E8139E59E06`（2,157 B / 37 行） |
| 215 | `artifacts/evidence/N10/BATCH_A_20261117.md` | 批次A证据 | `artifacts\evidence\N10/` | 同 | **已落地（N10；2026-11-17）** | N10 加固；SHA256 `71255DA14066F9D3217F86CDEFBEE0BA1E046D440C78B6862E17B5F936065B2F`（1,601 B / 21 行） |
| 216 | `migrations/010_audit_triggers.sql` | 审计触发器迁移 | `migrations/` | 同 | **已落地（N10；2026-11-17）** | N10 加固；SHA256 `F5F1AD64EE1585F359A3D3ABF12C41EA5277C0A28294929F684E0D8B742EFDEA`（1,015 B / 28 行） |
| 217 | `tests/pg/N9-02_audit.sql` | 审计测试 | `tests\pg/` | 同 | **已落地（N10；2026-11-17）** | N10 加固；SHA256 `A7AF3C6924150F1ABC49CB797CEA83F907BB1CD59C75B2B5D46503994A9B47C1`（1,476 B / 22 行） |
| 218 | `artifacts/evidence/N10/BATCH_B_20261117.md` | 批次B证据 | `artifacts\evidence\N10/` | 同 | **已落地（N10；2026-11-17）** | N10 加固；SHA256 `E6523E8BA41355F3DD5BAC1F42E665A06FD9BB5259D636BC23A2E8A4F6E2E5FE`（1,172 B / 15 行） |
| 219 | `artifacts/evidence/N10/BATCH_C_20261117.md` | 批次C证据 | `artifacts/evidence/N10/` | 同 | **已落地（N10；2026-11-17）** | N10 加固；SHA256 `05E8FEC5F9D83C9D6C41B7695D506F20549CEB294C2978B5EB912250D64CC5BB`（1,173 B / 20 行） |
| 220 | `migrations/011_wiki_detail.sql` | Wiki 详情迁移 | `migrations/` | 同 | **已落地（N10；2026-11-17）** | N10 加固；SHA256 `FF3ED50FA0A22EB7AF29A08C9998E87B5216C1DB8207CB1A17A0EBD361C15B74`（1,756 B / 37 行） |
| 221 | `tests/pg/N10-01_wiki_detail.sql` | Wiki 详情测试 | `tests\pg/` | 同 | **已落地（N10；2026-11-17）** | N10 加固；SHA256 `5D0CBD49FDD9BB638979539A2CB6664F1183667E610AE5FF20AFC7A16B219DEA`（1,142 B / 19 行） |
| 222 | `artifacts/evidence/N10/BATCH_D_20261117.md` | 批次D证据 | `artifacts\evidence\N10/` | 同 | **已落地（N10；2026-11-17）** | N10 加固；SHA256 `E3A8E6A0BB2BE85F104E1D449B2790D5A7C3AE7258066799D74C91ED174C1EDF`（680 B / 12 行） |
| 223 | `migrations/012_perf_indexes.sql` | 性能索引迁移 | `migrations/` | 同 | **已落地（N10；2026-11-17）** | N10 加固/发布；SHA256 `DFEC097DC096708FFBF8DCCB6DD1B71D38E3C3B5AFB42FDB5AF6AC6032C329AF`（737 B / 20 行） |
| 224 | `tests/pg/N8-03_bench50k.sql` | 50k 基准 | `tests\pg/` | 同 | **已落地（N10；2026-11-17）** | N10 加固/发布；SHA256 `4C60A5E611B830625661A78324B3CFDA5B263DE76ADE0365E40DBBA1F1061438`（2,239 B / 38 行） |
| 225 | `scripts/harness/prepush_check.ps1` | 预推送检查 | `scripts\harness/` | 同 | **已落地（N10；2026-11-17）** | N10 加固/发布；SHA256 `204652D7049FC868E6A97F041FEFF9431C4BAC25B7A3E9CEC3EC4E91C2CD80DC`（1,024 B / 22 行） |
| 226 | `CHANGELOG.md` | CHANGELOG | `/` | 同 | **已落地（N10；2026-11-17）** | N10 加固/发布；SHA256 `D30B684C64F0D168BC7B30FEE91F3324B778DD3BB34B12B8EBB6DF80DCDA6C56`（1,020 B / 19 行） |
| 227 | `docs/operations/IMPLEMENTATION_STATUS.md` | 实现状态映射 | `docs\operations/` | 同 | **已落地（N10；2026-11-17）** | N10 加固/发布；SHA256 `C641C2B96E1DF972DD16982D68AB2D4F0C4D0461AC1829A086BD72904F875176`（1,594 B / 21 行） |
| 228 | `docs/operations/PERFORMANCE_BASELINE.md` | 性能基线 | `docs\operations/` | 同 | **已落地（N10；2026-11-17）** | N10 加固/发布；SHA256 `32EF5ED66A87A8C1A3356795565FEDFF3085B037178A57FC9852476D242D48F0`（876 B / 15 行） |
| 229 | `artifacts/evidence/N10/BATCH_EFH_20261117.md` | 批次EFH证据 | `artifacts\evidence\N10/` | 同 | **已落地（N10；2026-11-17）** | N10 加固/发布；SHA256 `3BEAE759461BB6F1FC6B64E38AE5C81B9C75FD3F6ED16363FD546BF4C1481D86`（1,163 B / 20 行） |
| 230 | `D:/loregraph-next/artifacts/releases/loregraph-v0.3.0-20261121-181639.zip` | 发布包 v0.3.0 | `D:\loregraph-next\artifacts\releases/` | 同 | **已落地（N10；2026-11-17）** | N10 加固/发布；SHA256 `3FEE1C987A528C4252F7C747E80BD0006314FEF77096050A7244DF16917DAA01`（350,131 B / 1324 行） |
| 231 | `artifacts/evidence/N10/variance.json` | 两轮评测方差结果 | `artifacts\evidence\N10/` | 同 | **已落地（N10；2026-11-21）** | N10 收口；SHA256 `D2BDCB6C0C4A5FB17A20B493AC9F336E5C26FFF66C6DC0556E6AEF795EBD2202`（806 B / 2 行） |
| 232 | `artifacts/evidence/N10/BATCH_FINAL_20261121.md` | N10 最终证据 | `artifacts\evidence\N10/` | 同 | **已落地（N10；2026-11-21）** | N10 收口；SHA256 `87BD04335CFA9634223B3BCBD78AB02074088C73DE558E05B3AFA5F3F79AF8BB`（1,981 B / 30 行） |
| 233 | `docs/plans/PROBE_FULLBOOK_ACCUMULATION.md` | P-01 节点定义（技术积累） | `docs\plans/` | 同 | **已落地（P-01；2026-11-21）** | 技术积累（非 demo/版本）；SHA256 `06581C573680F49BA443A934B471FBD538700D9C4E7B0A478250FD95C651691C`（3,825 B / 62 行） |
| 234 | `src/loregraph/fullbook_probe.py` | 全书 probe 运行器 | `src\loregraph/` | 同 | **已落地（P-01；2026-11-21）** | 技术积累（非 demo/版本）；SHA256 `F4594DD10DD5D38B5BC9C2970E1FDE6D0B1EFC2612BA123159F4BEF836A03002`（15,727 B / 290 行） |
| 235 | `tests/pg/PROBE-01.sql` | PROBE-01 抽查 | `tests\pg/` | 同 | **已落地（P-01；2026-11-21）** | 技术积累（非 demo/版本）；SHA256 `045B0F8C01E665B9B80A95CBD0DAF36241E1E04E3B8135A50451BDFFA9DFF13B`（2,589 B / 45 行） |
| 236 | `artifacts/evidence/PROBE/TECH_REPORT.md` | P-01 技术报告 | `artifacts\evidence\PROBE/` | 同 | **已落地（P-01；2026-11-21）** | 技术积累（非 demo/版本）；SHA256 `911FD7939A7544C16A5736B9F8E4B0E0B1F4B9C7FB3C145BCFA5EA902628ED6C`（5,626 B / 76 行） |
| 237 | `artifacts/evidence/PROBE/summary.json` | P-01 运行汇总 | `artifacts\evidence\PROBE/` | 同 | **已落地（P-01；2026-11-21）** | 技术积累（非 demo/版本）；SHA256 `B4787498EEAC125BE1B7CF43BC2B5465BEDB1ED25E0A0FB6301537048E306F2D`（846 B / 39 行） |
| 238 | `artifacts/evidence/PROBE/checkpoint.json` | P-01 断点 | `artifacts\evidence\PROBE/` | 同 | **已落地（P-01；2026-11-21）** | 技术积累（非 demo/版本）；SHA256 `AD2A436C3D0ED97F17D170ECECA3EEC5FB7AC28FB70CB559E8725F7D6B101119`（4,326 B / 423 行） |
| 239 | `artifacts/evidence/PROBE/stats.json` | P-01 分布数据（转录） | `artifacts\evidence\PROBE/` | 同 | **已落地（P-01 展示；2026-11-21）** | 技术积累视图；SHA256 `32B1802870E03D50FFB89E71188B11F0285FB578F8A18DC31DBB2B53C992C27D`（1,346 B / 31 行） |
| 240 | `artifacts/evidence/PROBE/index.html` | P-01 离线展示页 | `artifacts\evidence\PROBE/` | 同 | **已落地（P-01 展示；2026-11-21）** | 技术积累视图；SHA256 `800DD27FB553F0E188C191C16B768F52E8B95783A3328C4041AD5002F40753CB`（11,438 B / 127 行） |
| 241 | `src/loregraph/probe_dashboard.py` | 展示页生成器 | `src\loregraph/` | 同 | **已落地（P-01 展示；2026-11-21）** | 技术积累视图；SHA256 `C9A2354077D6A50B0669BF79228587613ED077A245AA1E2E5684B5970575E7DF`（13,800 B / 291 行） |
| 242 | `tests/unit/test_probe_dashboard.py` | 展示页单测 | `tests\unit/` | 同 | **已落地（P-01 展示；2026-11-21）** | 技术积累视图；SHA256 `4C51E4FFBCE53497D9AA7BFAE5CEE610E9BD1E143586213AB9CB9986918CB135`（3,174 B / 78 行） |
| 243 | `artifacts/evidence/PROBE/browse/index.html` | P-01 单文件浏览页（早期样张） | `artifacts\evidence\PROBE\browse/` | 同 | **已落地（P-01 书库/浏览；2026-11-21）** | 技术积累；SHA256 `D04CB0E40AA6C6E44AA8A435F6918C0B0DA2840636B4B84D870A0492D33CEB48`（45,289 B / 234 行） |
| 244 | `artifacts/evidence/PROBE/sample/summary.json` | 10 章样本运行汇总 | `artifacts\evidence\PROBE\sample/` | 同 | **已落地（P-01 书库/浏览；2026-11-21）** | 技术积累；SHA256 `8F8E1959239DA3563D26EDC496027F09D60D75D7F33720164DFB4164C45425C8`（624 B / 26 行） |
| 245 | `artifacts/evidence/PROBE/sample_book.json` | 10 章样本抽取明细（含实体/断言） | `artifacts\evidence\PROBE/` | 同 | **已落地（P-01 书库/浏览；2026-11-21）** | 技术积累；SHA256 `3507D446B4FFB4AB28D433A38F5581B0A07FDCF959328928BF3FB9A9CAE8103B`（18,647 B / 1 行） |
| 246 | `artifacts/evidence/PROBE/sample_ck.json` | 10 章样本断点 | `artifacts\evidence\PROBE/` | 同 | **已落地（P-01 书库/浏览；2026-11-21）** | 技术积累；SHA256 `59F44B2D2BE22C4823F09612683E99E6CCDBDD6C891776EBC12E61C57597D51A`（303 B / 20 行） |
| 247 | `books/README.md` | 书库目录约定 | `books/` | 同 | **已落地（P-01 书库/浏览；2026-11-21）** | 技术积累；SHA256 `015FFA8D47FF2B2A34BF336B6309E6DE9936DEB3D90356A9B8E8CCAAF7B1A963`（685 B / 14 行） |
| 248 | `books/mojiaoxueyuan/book.json` | 样本书库《魔女学院》10 章数据（含短引文） | `books\mojiaoxueyuan/` | 同 | **已落地（P-01 书库/浏览；2026-11-21）** | 技术积累；SHA256 `4074CCAE0838549B866B7F5C743EFD372BB35480F0D69F54E8553E68E57989D0`（67,775 B / 1 行） |
| 249 | `books/mojiaoxueyuan/meta.json` | 样本书库元数据 | `books\mojiaoxueyuan/` | 同 | **已落地（P-01 书库/浏览；2026-11-21）** | 技术积累；SHA256 `0426B62C1FDB3CF22DDD0CF9CAA007A140736CF37A9DAF34F82251A7510BDD0D`（390 B / 13 行） |
| 250 | `docs/operations/BOOK_WEB.md` | 多书库 Web 使用文档 | `docs\operations/` | 同 | **已落地（P-01 书库/浏览；2026-11-21）** | 技术积累；SHA256 `CCE04025F7F0AD0099D412BD441FA99D0E7DFBC621C2F71F130752AE2FDAB355`（2,516 B / 61 行） |
| 251 | `src/loregraph/book_web.py` | 本地多书库 stdlib 服务 | `src\loregraph/` | 同 | **已落地（P-01 书库/浏览；2026-11-21）** | 技术积累；SHA256 `095CFEED6FE159FA091D2292293E99FD021C6876C6E9B04A4C4DEABA08F68DE3`（5,903 B / 163 行） |
| 252 | `src/loregraph/build_book.py` | 抽取→书库转换器（加短引文） | `src\loregraph/` | 同 | **已落地（P-01 书库/浏览；2026-11-21）** | 技术积累；SHA256 `ECF98B46156ADCC20BEA259ADB8A7CB174737D2759B485C86A28824B2F13E5C4`（5,533 B / 125 行） |
| 253 | `src/loregraph/probe_browser.py` | P-01 单文件书浏览生成器 | `src\loregraph/` | 同 | **已落地（P-01 书库/浏览；2026-11-21）** | 技术积累；SHA256 `8482491FC61F76B8A936C4E2217A7230AF5E95F219A87872248902606A7479AE`（20,279 B / 350 行） |
| 254 | `tests/unit/test_book_web.py` | 书库服务测试 | `tests\unit/` | 同 | **已落地（P-01 书库/浏览；2026-11-21）** | 技术积累；SHA256 `63B1B9392FEBF2B899561F9B30EBDE40D2665EF67854E92FFC2B4083F1178AA5`（3,315 B / 84 行） |
| 255 | `tests/unit/test_build_book.py` | 书库转换测试 | `tests\unit/` | 同 | **已落地（P-01 书库/浏览；2026-11-21）** | 技术积累；SHA256 `DB42721CEC010998C4BD2D49941C2F9EC5430322291CB0763A61F48CDD20A68B`（2,067 B / 46 行） |
| 256 | `tests/unit/test_probe.py` | 全书解析测试 | `tests\unit/` | 同 | **已落地（P-01 书库/浏览；2026-11-21）** | 技术积累；SHA256 `1A935A213509D5C5799E48254A9271D35EA0E60C2DE9E8F3AEAF447AA1A0A4FA`（1,992 B / 50 行） |
| 257 | `tests/unit/test_probe_browser.py` | 单文件浏览生成器测试 | `tests\unit/` | 同 | **已落地（P-01 书库/浏览；2026-11-21）** | 技术积累；SHA256 `CD13001177BF07D688AAFD84AFD01CFDCDA28C9EC847B45795F3FA1A12DDB71A`（2,513 B / 62 行） |
| 258 | `webui/app.js` | 书库前端逻辑 | `webui/` | 同 | **已落地（P-01 书库/浏览；2026-11-21）** | 技术积累；SHA256 `14CDD55B64C3CFE50B9C8E865D26DBA45B0E6B10995F95ACD6FFC2A942A608E1`（15,480 B / 241 行） |
| 259 | `webui/index.html` | 书库前端页面 | `webui/` | 同 | **已落地（P-01 书库/浏览；2026-11-21）** | 技术积累；SHA256 `5E0F6CBCA924A9C4565A429D556510C42EEA69EA0D66DDBFE989F41F85FECA2F`（5,163 B / 123 行） |
| 260 | `webui/style.css` | 书库前端样式 | `webui/` | 同 | **已落地（P-01 书库/浏览；2026-11-21）** | 技术积累；SHA256 `153938C2C7E66168B1713D8DB1B5543008BAC960AB608B5CE0DF8D6894F79357`（5,040 B / 65 行） |
| 261 | `webui/vendor/LICENSE-novel-graph-lab.txt` | novel-graph-lab MIT 许可 | `webui\vendor/` | 同 | **已落地（P-01 书库/浏览；2026-11-21）** | 技术积累；SHA256 `9080B226E3ADCBF9C2CA8A4BA5AD39AA269D4E906FC8689D7AC3018376EB2D3A`（1,148 B / 24 行） |
| 262 | `webui/vendor/graph-utils.js` | vendored MIT 力导向图布局 | `webui\vendor/` | 同 | **已落地（P-01 书库/浏览；2026-11-21）** | 技术积累；SHA256 `94C92D870E107FB4C8DFBB21639FFF9E1DA5957DB53EDE691A3A2C159777B7D6`（3,485 B / 36 行） |
| 263 | `docs/research/OLD_WIKI_COMPILER_VALUE.md` | 旧概念/维基编译项目参考价值评估 | `docs/research/` | 同 | **已落地（研究参考；2026-11-22）** | 只读参考，不构成采纳决定；SHA256 `B8B84B6CF6E6D153A883A33354E413737AA8A4834BC11B864A243C39C8FD5798`（6,619 B / 95 行） |
| 264 | `docs/research/README.md` | **研究/技术积累索引（长期储备入口）** | `docs/research/` | 同 | **已落地（2026-11-22）** | 索引：R-001…R-014 + 关键词 + 外部参考 + 维护规则；SHA256 `5F8D7A56F3D3D8AA09D487A049ED1DAEC690F7C27D78E498B237FDF6B095BA11`（10,492 B / 72 行） |
| 265 | `docs/decisions/DB_KB_DIRECTION_20261130.md` | 产品方向决策记录（DB-first 知识库） | `docs\decisions/` | 同 | **已落地（2026-11-30；方向记录/路线草案）** | DB-first 知识库；SHA256 `914D14594D21E2889E4405A07C60A8EC7320EA15A851852F908F7A6458DAC7CD`（5,426 B / 91 行） |
| 266 | `docs/plans/DB_FIRST_KB_ROADMAP.md` | DB-first 路线图（P0–P4） | `docs\plans/` | 同 | **已落地（2026-11-30；方向记录/路线草案）** | DB-first 知识库；SHA256 `BF65BD3B8B0A0D4B9D63FF05E1EB34458CEEC91AADDD2AE8D44B5917D42F737A`（7,617 B / 109 行） |
| 267 | `docs/contracts/KNOWLEDGE_CONTRACT.md` | 知识库数据契约 v1.0.0（FROZEN） | `docs\contracts/` | 同 | **FROZEN（2026-12-02；D-C01…D-C05 已裁定）** | DB-first P0；SHA256 `CFE95DE1E25E4A5279930DB9CCEFAC45F3DA529867FF483660E155A28FAAA53B`（13,587 B / 213 行） |
| 268 | `docs/architecture/VERSIONING_AND_CHANGESET_MODEL.md` | 四层版本与变更模型 | `docs\architecture/` | 同 | **已落地（2026-11-30；前期 DRAFT）** | DB-first 前期工作；SHA256 `974E86EB6E9452D5F612B215322A3C4B7DE6D77E6670CB6726F9FB6048CBC7CA`（3,912 B / 75 行） |
| 269 | `docs/plans/DB_FIRST_MIGRATION_PLAN.md` | 迁移计划 M1–M6（未执行） | `docs\plans/` | 同 | **已落地（2026-11-30；前期 DRAFT）** | DB-first 前期工作；SHA256 `D88C6EDACBC17C18B3A66C536DB77DA827C523071D78C775BDFE8DAF319B91BA`（6,714 B / 76 行） |
| 270 | `docs/plans/KB_UI_SPEC.md` | 知识库 UI 规格 | `docs\plans/` | 同 | **已落地（2026-11-30；前期 DRAFT）** | DB-first 前期工作；SHA256 `9BCE19812389805A6F439F956434CF8614114D5384A1D67CEF1F10F1FBF27A33`（3,107 B / 53 行） |
| 271 | `docs/plans/KB_ACCEPTANCE_PLAN.md` | 验收计划 P0–P2 | `docs\plans/` | 同 | **已更新（2026-12-03；P0.4 PITR/019 down）** | DB-first P0/P0.2/P0.3/P0.4；SHA256 `687671A527AE70A4C4AED5BF781EE0499B780CBC6B44374DF3CCCF38EA52DB1B`（7,063 B / 94 行） |
| 272 | `docs/plans/DB_FIRST_GATES.md` | 前期门禁 G-01…G-12 | `docs\plans/` | 同 | **已更新（2026-12-03；G-05 019 down/PITR）** | DB-first P0.2；SHA256 `E359105E89E124929C5A2D9B25F0CAED4C36A9B9998A14B061F48CA89E85E227`（5,024 B / 50 行） |
| 273 | `docs/research/PRIOR_ART_KB_WORKFLOWS.md` | Prior art 调研 | `docs\research/` | 同 | **已落地（2026-11-30；前期 DRAFT）** | DB-first 前期工作；SHA256 `0352D51327583825A3020D60B03FF59369C419EB171938BEAC2E0857EFD768D6`（4,503 B / 67 行） |
| 274 | `docs/decisions/DB_KB_BASELINE_REVISION_PROPOSAL.md` | G-01/G-02/G-03 基线修订提案（已批准并应用；历史记录） | `docs/decisions/` | 同 | **APPROVED & APPLIED（2026-12-02；N1 v0.4.0 + ADR-010 已落笔）** | DB-first P0；SHA256 `1A958E6E46E0D231F046BEB6D58547DA7DC0190352EAE9655E6AB9FC58836181`（10,990 B / 157 行） |
| 275 | `docs/contracts/CONTRACT_V0_REVIEW.md` | G-04 知识契约 v0 评审包（自审，非独立） | `docs/contracts/` | 同 | **FROZEN（2026-12-02；D-C01…D-C05 已裁定；G-09 独立复核仍缺）** | DB-first P0；SHA256 `B3DFB6F495CEEDC1AE4A353773AC52E3ABDD5E27B342579ED431F40D08C3F8B0`（10,967 B / 129 行） |
| 276 | `artifacts/evidence/DB_FIRST/DB_KB_PROPOSAL_VERIFY_20261202.md` | G-01…G-04 提案/评审验证证据 | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-02）** | DB-first P0；SHA256 `FBD62FCF771B9F785E5E601A659B84DD4A3735AA09982DFD2E95FB8AD10EFB24`（3,151 B / 47 行） |
| 277 | `docs/plans/LONG_TERM_PLAN_DEEP_RESEARCH.md` | DB-first 长期计划深度研究 | `docs/plans/` | 同 | **DRAFT（2026-12-02；待用户批准）** | DB-first P0；SHA256 `1BEC39843F039C5D33ED118F0374FADF643DD69E11CE98ED1555D009BA5BC53C`（22,695 B / 247 行） |
| 278 | `docs/contracts/KB_CONTRACT_SCHEMA.json` | 知识契约 JSON Schema 2020-12 | `docs\contracts/` | 同 | **FROZEN（2026-12-02；contract_version=1.0.0）** | DB-first P0.1；SHA256 `A8A3D4D3FAE9751F...`（23,942 B / 1,066 行） |
| 279 | `src/loregraph/contract.py` | 知识契约标准库校验器（Schema 子集 + JSONL + 领域不变量 + CLI） | `src/loregraph/` | 同 | **已落地（2026-12-02；21 项测试 PASS）** | DB-first P0.1/P0.2；SHA256 `FBBD5C02DF0B6FF1...`（18,581 B / 451 行） |
| 280 | `tests/unit/test_contract.py` | 契约校验器 24 项正反例/CLI/JSONL/内容策略测试 | `tests/unit/` | 同 | **已落地（2026-12-02；unittest OK）** | DB-first P0.1/P0.2；SHA256 `9CEDC5D3795A27E7...`（8,746 B / 202 行） |
| 281 | `tests/fixtures/contracts/valid_assertion.json` | 契约正例：Assertion | `tests/fixtures/contracts/` | 同 | **已落地（2026-12-02）** | 测试夹具；SHA256 `D89CAEC084D989EF6E559A677EC5F2819D93BAC2F03EB307E99AD9620D701255`（520 B / 25 行） |
| 282 | `tests/fixtures/contracts/invalid_accepted_pending.json` | 契约反例：accepted + pending 证据 | `tests/fixtures/contracts/` | 同 | **已落地（2026-12-02）** | 测试夹具；SHA256 `A934CA6CA4DB9FB29C55B429B1A75353331BEC8C1EB56C8E5ECA2AAF96877F9E`（522 B / 25 行） |
| 283 | `tests/fixtures/contracts/valid_evidence.json` | 契约正例：Evidence + 原文切片 | `tests/fixtures/contracts/` | 同 | **已落地（2026-12-02）** | 测试夹具；SHA256 `E6551D9827C82BEC1140318330A5ADC6199A0B9918594E7B72A870651E25B469`（390 B / 16 行） |
| 284 | `artifacts/evidence/DB_FIRST/P0_CONTRACT_SCHEMA_20261202.md` | P0.1 Schema/校验器验证证据 | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-02；契约 13 tests PASS）** | DB-first P0.1；SHA256 `91A4C68BE2843CF1FD9272CE30EC56EDF0CB199BE1E6559943D9597BBE8EF0B2`（3,119 B / 56 行） |
| 285 | `docs/plans/TODAY_PLAN_20261202.md` | 2026-12-02 今日计划与执行记录 | `docs/plans/` | 同 | **已落地（2026-12-02；DONE）** | 今日范围/完成标准/结果；SHA256 `200855F403D1ACEFB6DD389143C724A54913AC8C8A7985F2A3D9B9A60737CDA0`（4,585 B / 74 行） |
| 286 | `docs/plans/DB_FIRST_M1_DDL_DRAFT.md` | M1 DDL 实现记录与差异（已实现，仅隔离验证） | `docs\plans/` | 同 | **IMPLEMENTED（2026-12-02；M1/013 已执行；M2–M6 见 014–018）** | DB-first P0.2；SHA256 `BED00BB387E2B1491AED82517AF8A28B21A55F7507474247CFCCF713D3ADA90D`（17,947 B / 351 行） |
| 287 | `artifacts/evidence/DB_FIRST/P0_2_M1_DDL_DRAFT_20261202.md` | P0.2 契约加固/M1 草案验证证据 | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-02；49 tests PASS）** | DB-first P0.2；SHA256 `C49C406CD8561B1304EECEB3995E68AE2775CBAA6FC1BA878086936CDD9911D0`（3,370 B / 89 行） |

| 288 | `docs/decisions/DB_KB_DECISIONS_20261202.md` | DB-first 决策记录 D-C01…D-C05 + G-01…G-04 + AP-07-M1 | `docs/decisions/` | 同 | **APPROVED（2026-12-02；Lead 按用户授权裁定）** | DB-first P0；SHA256 `1A4E997365B1B4AE872B7414C584EE5697E6CF8E88E43A6BAA82896CFD2A5B95`（11,854 B / 188 行） |
| 289 | `docs/decisions/ADR/ADR-010-db-first-authoritative-kb.md` | ADR-010：PG 唯一权威/契约优先/四层版本 | `docs/decisions/ADR/` | 同 | **Accepted（2026-12-02；替代 ADR-008、修订 ADR-007）** | DB-first P0；SHA256 `D7019A8826750EE61056D0471A6CC4C811BD07095E7F588B857F8B4CD4D87FAB`（5,199 B / 104 行） |
| 290 | `docs/product/N1_PRODUCT_REQUIREMENTS_v0.3_applied.md` | N1 v0.3 已应用版归档（修订前基线） | `docs/product/` | 同 | **已归档（只读；2026-12-02）** | 历史基线；SHA256 `229CB4F7E7A3CE101E89FBC59CEB33748FBCC1FEDB7705EBF82F67937F813A03`（31,121 B / 306 行） |
| 291 | `migrations/013_work_document_version.sql` | M1：document/version/chapter_version/CR/ChangeSet/Interpretation/契约视图 | `migrations/` | 同 | **IMPLEMENTED（2026-12-02；已应用于本机隔离库）** | DB-first M1；SHA256 `2F6E916E862F8B3D6F47C205DBE7192B343E3017F3B4BAE1D3ABBCA80381F211`（14,632 B / 355 行） |
| 292 | `tests/pg/M1-01.sql` | M1 正向/负向验收（默认 Document/active/seq/content policy/视图） | `tests/pg/` | 同 | **已落地（2026-12-02；`M1_ACCEPTANCE_OK`）** | M1 验收；SHA256 `20D34F7E1177F291104AD2A93A86823BBB1FF84C97AFBC7EF1F5098163AFFE46`（6,018 B / 133 行） |
| 293 | `tests/pg/M1-02_legacy_setup.sql` | 旧库 013 前夹具（重复 active/无 quote） | `tests/pg/` | 同 | **已落地（2026-12-02）** | M1 回填；SHA256 `9F647026452490CE475E4EA1A28A84F203B22D8D837443BBE3596F240DF33B51`（1,243 B / 27 行） |
| 294 | `tests/pg/M1-02_verify.sql` | 旧库回填/预清理验收 | `tests/pg/` | 同 | **已落地（2026-12-02；`M1_LEGACY_OK`）** | M1 回填；SHA256 `1EBD27C23078877F75AB7B717DAAE67C08E711FC6C6FC88061DD303EA348D462`（1,670 B / 40 行） |
| 295 | `artifacts/evidence/DB_FIRST/M1_013_ACCEPTANCE_20261202.md` | M1/013 隔离验收证据（命令/输出/限制） | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-02；VERIFIED 限定范围）** | DB-first M1；SHA256 `9704EA7E8313FFF1E5621AD6EA7D3B15D239A83915B1412D07BA6BB5B5BAEEDF`（5,596 B / 125 行） |
| 296 | `migrations/014_version_alignment.sql` | M2：版本对齐表/校验/视图/通用 contract_id 触发器 | `migrations/` | 同 | **IMPLEMENTED（2026-12-02；已应用于本机隔离库）** | DB-first M2；SHA256 `E0EAA910D0BF70CCA0C777ED50B9233981F573CDDD444AE7A0E53761149E6F62`（5,563 B / 132 行） |
| 297 | `migrations/015_correction_workflow.sql` | M3：ChangeRequest/review/apply/rollback | `migrations/` | 同 | **IMPLEMENTED（2026-12-02；已应用）** | DB-first M3；SHA256 `E681CF7274CCE98F4F958FE8F6FFC55C93F4615C497F3E220D9B637D3C17D496`（8,272 B / 234 行） |
| 298 | `migrations/016_contract_views.sql` | M4：ChangeSet/源版本共享 seq、read_changes 游标、视图 | `migrations/` | 同 | **IMPLEMENTED（2026-12-02；已应用）** | DB-first M4；SHA256 `0AF0CB9A6E090F60E2A1C2A72FC33923A275C75779F8CB052AA7E01E78E30C29`（3,471 B / 101 行） |
| 299 | `migrations/017_evidence_quote.sql` | M5：证据逐字校验/quote_hash/触发器 | `migrations/` | 同 | **IMPLEMENTED（2026-12-02；已应用）** | DB-first M5；SHA256 `078E51461408AA34B07D9A8CD2C0DFAC6E4F59B72A4A4E59E2BF9E25EDE2E11E`（2,504 B / 81 行） |
| 300 | `migrations/018_extraction_run_versions.sql` | M6：抽取运行版本账/视图/状态函数 | `migrations/` | 同 | **IMPLEMENTED（2026-12-02；已应用）** | DB-first M6；SHA256 `FFEC27D22861B2DD0480600DB1544A1FC9C4C903E92A38963F94BFAF061C2699`（2,484 B / 67 行） |
| 301 | `tests/pg/M2-01.sql` | M2 版本对齐验收（自动 ID/非法映射/active 唯一） | `tests/pg/` | 同 | **已落地（2026-12-02；`M2_ACCEPTANCE_OK`）** | M2 验收；SHA256 `AE74BA047B080FA223B072C216625D627046F73D7D4F55807452A55993E71FF3`（3,315 B / 86 行） |
| 302 | `tests/pg/M3-01.sql` | M3 CR→审核→应用→回滚验收 | `tests/pg/` | 同 | **已落地（2026-12-02；`M3_ACCEPTANCE_OK`）** | M3 验收；SHA256 `915C000418AC3D32513F9C73C173E00D5A58CBA576DFEB8EEE4372385E123E22`（3,658 B / 100 行） |
| 303 | `tests/pg/M4-01.sql` | M4 变更游标/增量/重放验收 | `tests/pg/` | 同 | **已落地（2026-12-02；`M4_ACCEPTANCE_OK`）** | M4 验收；SHA256 `2103F04CC2E75E92A6EAC0D6627D7EE5AC7D2A51BF175DE3F3E37E70744E0200`（3,895 B / 103 行） |
| 304 | `tests/pg/M5-01.sql` | M5 引文逐字校验正反例验收 | `tests/pg/` | 同 | **已落地（2026-12-02；`M5_ACCEPTANCE_OK`）** | M5 验收；SHA256 `502C944150BE12AD458D5024C8422740FAF048E6A0D8ABE8F675DC8C00DC5DC7`（3,517 B / 103 行） |
| 305 | `tests/pg/M6-01.sql` | M6 抽取运行状态/视图验收 | `tests/pg/` | 同 | **已落地（2026-12-02；`M6_ACCEPTANCE_OK`）** | M6 验收；SHA256 `49370FDCF2C9A94BD7024C6F24F567910284E750F68DE44660E54A23DA7416D6`（2,436 B / 68 行） |
| 306 | `artifacts/evidence/DB_FIRST/M2_M6_ACCEPTANCE_20261202.md` | M2–M6 隔离验收证据（命令/输出/限制） | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-02；VERIFIED 限定范围）** | DB-first M2–M6；SHA256 `96FF85A141F2A63D6CDEFA87997A086C59E7717AC980183C2A4778BF51686B69`（4,625 B / 89 行） |

| 307 | `src/loregraph/p1_import.py` | P1 导入 CLI（版本/证据/幂等） | `src/loregraph/` | 同 | **已落地（2026-12-03；隔离验证；QA F2 已修）** | P1 导入；SHA256 `F354AB6855B092F79DB5CDFB9A37353124637AB124A16BFFC8149DCE67CC57FA`（29,074 B / 614 行） |
| 308 | `tests/unit/test_p1_import.py` | P1 导入纯逻辑单测（无 DB；含父 Document 检查） | `tests/unit/` | 同 | **已落地（2026-12-03；11 tests）** | P1 导入；SHA256 `FEDDBAB5D20AA86AB370B81C4BAF3439C73FFE4D8DE1390AF55779364F35C5E4`（7,780 B / 158 行） |
| 309 | `tests/pg/P1-01_correction_alignment.sql` | P1 版本/自动对齐/纠错 SQL 验收 | `tests/pg/` | 同 | **已落地（2026-12-03；两库 `P1_ACCEPTANCE_OK`）** | P1 验收；SHA256 `543867492609AAB0C4E6F7290BF1E24FF9E93B7D1CC1501EB1F5F188A5C3DBBA`（5,703 B / 133 行） |
| 310 | `tests/fixtures/p1_mini/book.json` | P1 两章四断言最小样书 | `tests/fixtures/p1_mini/` | 同 | **已落地（2026-12-03）** | P1 fixture；SHA256 `D03D06CAEC503DA61CF5E7AB6A91A61C8C12D137F2D14F48A487B3BBB41BA25C`（1,837 B / 67 行） |
| 311 | `tests/fixtures/p1_mini/text/1.txt` | P1 v1 第 1 章文本 | 同 | 同 | **已落地（2026-12-03）** | P1 fixture；SHA256 `63BCC9042FB629E37120D38AF725338A4C1C4910A2AFC6BCA531ED5F1050C79D`（112 B / 1 行） |
| 312 | `tests/fixtures/p1_mini/text/2.txt` | P1 v1 第 2 章文本 | 同 | 同 | **已落地（2026-12-03）** | P1 fixture；SHA256 `478BE7EC2127EC617A3B5D365579EC6FEDFD8970532E6E178E89748AA009253E`（103 B / 1 行） |
| 313 | `tests/fixtures/p1_mini/text_v2/1.txt` | P1 v2 第 1 章文本 | 同 | 同 | **已落地（2026-12-03）** | P1 fixture；SHA256 `63BCC9042FB629E37120D38AF725338A4C1C4910A2AFC6BCA531ED5F1050C79D`（112 B / 1 行） |
| 314 | `tests/fixtures/p1_mini/text_v2/2.txt` | P1 v2 第 2 章文本（追加一句） | 同 | 同 | **已落地（2026-12-03）** | P1 fixture；SHA256 `CF953C4C9D182E582850C397DF1566917888DE27E760F7A7158061DEA3C2C93A`（127 B / 1 行） |
| 315 | `docs/operations/P1_IMPORT.md` | P1 导入/版本化/自动章级对齐说明 | `docs/operations/` | 同 | **已落地（2026-12-03；含自动对齐与已知缺口）** | P1；SHA256 `BA1A843D3CC8083B675DE28062F976C9D238AA57459D763F2FDB7DC2B3E4A2AC`（4,735 B / 83 行） |
| 316 | `artifacts/evidence/DB_FIRST/P1_IMPORT_20261203.md` | P1 导入/自动对齐/并发隔离验收证据 | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-03；VERIFIED 限定范围）** | P1；SHA256 `5E9EE0B9D03FBC934D120DB3611ACA3A3496F0A807E3AD997AE976B2DD879671`（10,862 B / 238 行） |
| 317 | `tests/pg/BL-027_concurrency.ps1` | 变更序号并发分配探针（两事务行锁） | `tests/pg/` | 同 | **已落地（2026-12-03；`BL027_CONCURRENCY_OK`）** | BL-027；SHA256 `D3B6CABD6373A05372407F936FB68E21B8B1178E5911810C1AE7215439A41875`（3,202 B / 80 行） |
| 318 | `artifacts/evidence/DB_FIRST/QA_REVIEW_20261203.md` | P1 独立 QA 复核报告（PASS WITH ISSUES；附录 A 恢复演练 PASS） | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-03；只读复核，F1/F2 已修）** | T-145/G-09 局部；SHA256 `981A96D85081A4C9C6F3A8742C96385589D7E5A121FE0C14352B5F47F4873E07`（22,288 B / 291 行） |
| 319 | `artifacts/evidence/DB_FIRST/BL_027C_RESTORE_DRILL_20261203.md` | BL-027c 逻辑备份/恢复演练证据（计数+13 表内容哈希+约束/触发器） | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-03；逻辑恢复 VERIFIED；QA 附录 A 复核 PASS；不含 down/PITR）** | BL-027/T-146；SHA256 `2B617035390F6DB500720A685950CF4045CAF36F587644D6365D737EB9CADC69`（5,823 B / 104 行） |

| 320 | `migrations/019_parent_document_guard.sql` | 父 Document 一致性触发器 | `migrations/` | 同 | **已应用（2026-12-03；隔离库 001–019；跨 Document/自父/父缺失拒绝）** | T-147；SHA256 `731CE24DB4B57169740B813C28C858B76052FDB73A04A11278F1C04295FCD828`（1,455 B / 52 行） |
| 321 | `tests/pg/P1-02_parent_guard.sql` | P1 父链 DB 约束验收（跨 Document/同 Document/自父/父缺失） | `tests/pg/` | 同 | **已落地（2026-12-03；三库 `P1_PARENT_GUARD_OK`）** | T-147；SHA256 `9BF95FCB293F0AAD0E431C62B6EDA217E770A53636BB208DCECCDABACEEFAB22`（2,912 B / 90 行） |
| 322 | `artifacts/evidence/DB_FIRST/BL_027D_PARENT_GUARD_20261203.md` | 019 父链约束实现与三库验收证据 | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-03；仅隔离库，无 down/PITR）** | T-147；SHA256 `418475A05DC4F776E84FF7121F6B2F5CB838CDEE82C1C1AB6D5AB367E8ED967E`（3,186 B / 66 行） |

| 323 | `artifacts/evidence/DB_FIRST/BL_027E_PITR_20261203.md` | 物理 PITR 演练证据 | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-03；PITR VERIFIED；仅隔离/单次）** | T-148；SHA256 `8CF5BD2626E6F6499005037053D951A947FF7522E0886E353A5377BAF33222FE`（4,127 B / 60 行） |
| 324 | `migrations/rollback/019_parent_document_guard_down.sql` | 019 down 脚本（仅删除 guard） | `migrations/rollback/` | 同 | **已落地（2026-12-03；不倒退 013–018）** | T-149；SHA256 `A1F13E30987BACF6E2ACD6F04F045021ECD2B64152AE5BDCB56416C468B88577`（395 B / 11 行） |
| 325 | `tests/pg/P1-02_down.sql` | 019 down 后跨 Document 夹具 | `tests/pg/` | 同 | **已落地（2026-12-03；`P1_PARENT_GUARD_DOWN_OK`）** | T-149；SHA256 `6261475F53149DF96F46754CDFC06781FB3526DDA993D9EA6555C64AD67372A9`（1,423 B / 45 行） |
| 326 | `tests/pg/BL-027_down.ps1` | 019 down/重装临时库脚本 | `tests/pg/` | 同 | **已落地（2026-12-03；`P1_PARENT_GUARD_DOWN_PATH_OK`）** | T-149；SHA256 `04F72DAF43A770C5CC6AF532D8575D04548F0DB8339F2BE649F48D243431F4C4`（2,430 B / 48 行） |
| 327 | `artifacts/evidence/DB_FIRST/BL_027F_DOWN_20261203.md` | 019 down-path 证据 | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-03；仅 019）** | T-149；SHA256 `08C7680CE80F8A3B12B9B6A4A489DF4228BEA9178FCB71492543AE622C827743`（2,392 B / 56 行） |
| 328 | `src/loregraph/contract_export.py` | P2 只读契约 JSONL 导出器（13 类；Entity 020、Assertion 021 可导出） | `src\loregraph/` | 同 | **已落地（2026-12-06；30 对象校验通过）** | P2/T-150/T-154/T-161/T-247；SHA256 `FCD68DF1099FA0D48AE5A6DDB877DBD6C392D8242301B4CA0FDB365226595958`（26,865 B / 652 行） |
| 329 | `tests/unit/test_contract_export.py` | 契约导出单测（含 Span/ExtractionRun/ChangeRequest/Entity/Assertion；13 tests） | `tests\unit/` | 同 | **已落地（2026-12-06；12 tests）** | P2/T-150/T-154/T-161/T-247；SHA256 `821B62BE8CB3A0F4FBD0F37C1AD3DF12506EB59F04F573937D3BD22DEDACD9C2`（9,365 B / 191 行） |
| 330 | `tests/pg/P2-01_export.ps1` | P2 导出隔离库验收脚本（26 对象） | `tests\pg/` | 同 | **已落地（2026-12-03；P2_EXPORT_OK objects=26）** | P2/T-150/T-161/T-162；SHA256 `09B8FF555FF6A6B7F95E4CB39C1746EFEDDC4CAFFB7243F2BD491507D188FC4C`（2,991 B / 57 行） |
| 331 | `docs/operations/CONTRACT_EXPORT.md` | P2 只读契约导出说明（13 类/3 类未导出；Entity 020/Assertion 021） | `docs\operations/` | 同 | **已落地（2026-12-06；含覆盖清单/限制）** | P2/T-150/T-154/T-162/T-247；SHA256 `BD2C3522D2FAB22227EDC79913525FD402F9F13F6618C70CDB83B48DA7613453`（5,798 B / 75 行） |
| 332 | `artifacts/evidence/DB_FIRST/P2_CONTRACT_EXPORT_20261203.md` | P2 导出证据 | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-03；仅隔离库只读；含覆盖清单）** | P2/T-150/T-154/T-162；SHA256 `46C48691B928DF81B7A7469886B400C889B4E70C549D86E3AC0E17B46920D2AF`（12,651 B / 209 行） |
| 333 | `src/loregraph/contract_api.py` | P2 本机只读契约 HTTP API | `src\loregraph/` | 同 | **已落地（2026-12-03；loopback，无鉴权；含 /coverage）** | P2/T-151/T-155；SHA256 `EDD56EA8672B569F684F98525625C0631FBBC7B3B20B4FD9220D766F3EC19212`（21,259 B / 511 行） |
| 334 | `tests/unit/test_contract_api.py` | 契约 API 单测 | `tests\unit/` | 同 | **已落地（2026-12-03；6 tests）** | P2/T-151；SHA256 `969C10597C3718090F4CD1A4CB03D172D6A3EBC206E4175DE9116CC45C6A6A99`（4,681 B / 125 行） |
| 335 | `tests/pg/P2-02_api.ps1` | P2 API 隔离库验收脚本（含 Entity 020 覆盖） | `tests\pg/` | 同 | **已更新（2026-12-06；候选端点分页/work 过滤/QA 清理）** | P2/T-151/T-155/T-226/T-247；SHA256 `28E5DA254860121B5C5220711E28571E9407769869C76876D2995DBC3C566C98`（12,178 B / 169 行） |
| 336 | `docs/operations/CONTRACT_API.md` | P2 loopback API 说明（13 类/3 类未导出） | `docs\operations/` | 同 | **已落地（2026-12-06；含覆盖/限制）** | P2/T-151/T-155/T-247；SHA256 `D3432944CFCD3316F63E8CFBBC5AE7ADCEB11303F1E8B48DB78767C0530E2805`（5,097 B / 76 行） |
| 337 | `artifacts/evidence/DB_FIRST/P2_API_20261203.md` | P2 API 证据 | `artifacts/evidence/DB_FIRST/` | 同 | **已更新（2026-12-06；含 Assertion 导出回归 §17）** | P2/T-151/T-155；SHA256 `42084CAA8070053D3DF2FB911FB372304183D4024B8D91AAF06F3AECD315ADB1`（20,164 B / 330 行） |
| 338 | `src/loregraph/quality_scan.py` | P3 只读结构质量扫描 + 本地阈值门禁 | `src\loregraph/` | 同 | **已落地（2026-12-04；`gate_status`/`--max-warnings`；非精度评测）** | P3/T-152、T-181；SHA256 `DBA82E638DFF7D618E05C6E28E3C9BF50668EB88B88EC077425B47348A74D437`（12,739 B / 220 行） |
| 339 | `tests/unit/test_quality_scan.py` | 质量扫描单测 | `tests\unit/` | 同 | **已落地（2026-12-04；3 tests，实体告警+阈值边界）** | P3/T-152、T-181；SHA256 `C75287F27C760888AE0A2E8E08C5A600EE2FA0F98A42949CD070B479B2DB0923`（2,931 B / 71 行） |
| 340 | `tests/pg/P3-01_quality.ps1` | 质量扫描隔离库验收脚本 | `tests\pg/` | 同 | **已落地（2026-12-03；P3_QUALITY_OK warning=4）** | P3/T-152；SHA256 `45B30F99F2ED1784DF5930106809DA13A6DF5DED510D24A8B135096928A8A861`（1,683 B / 24 行） |
| 341 | `docs/operations/QUALITY_SCAN.md` | 结构质量扫描说明 | `docs\operations/` | 同 | **已落地（2026-12-03；含实体缺口边界）** | P3/T-152；SHA256 `B300DB4DD15AA417968B6CEC9ECEE88B93EFAFEB1B5097812A5DC9352C01EB96`（3,665 B / 51 行） |
| 342 | `artifacts/evidence/DB_FIRST/P3_QUALITY_SCAN_20261203.md` | 结构质量扫描证据 | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-04；含阈值门禁 §8）** | P3/T-152、T-181；SHA256 `2534A962F1F5201FCD643C7E9F8CCCA2BC5ACA221BCA6232B146CD05D3635664`（7,666 B / 110 行） |
| 343 | `migrations/rollback/013_018_down.sql` | 013–018 破坏性回滚 | `migrations\rollback/` | 同 | **已落地（2026-12-03；破坏性，不保全数据；支持重跑）** | BL-027g/T-153；SHA256 `401AE19B3A198BA0FE2AD912C99C4F61096C235F5B780C56B6FEB3CBDF3F0000`（5,943 B / 138 行） |
| 344 | `tests/pg/BL-027_down_full.ps1` | 013–018 down/重装临时库脚本 | `tests\pg/` | 同 | **已落地（2026-12-03；BL027_DOWN_FULL_OK；支持二次 down）** | BL-027g/T-153；SHA256 `A12957CC8E01B90EA15414D940D6616C23EA4511717F414B02D5909A70AD5CCE`（2,751 B / 50 行） |
| 345 | `tests/pg/BL-027_down_full_verify_down.sql` | down 后结构校验 | `tests\pg/` | 同 | **已落地（2026-12-03；DOWN_VERIFY_OK；含函数残留断言）** | BL-027g/T-153；SHA256 `B46E2CEBC4901E589F2327D13B90D6D9FF27E98F2414E60CFBEEF7BCA0E0A815`（3,433 B / 79 行） |
| 346 | `tests/pg/BL-027_down_full_verify_up.sql` | 重装后结构校验 | `tests\pg/` | 同 | **已落地（2026-12-03；UP_VERIFY_OK）** | BL-027g/T-153；SHA256 `0D9D805EC5228902A4EE3E34B788DD5A66C1479977A1D13D9B045BCEBECC2F68`（2,024 B / 49 行） |
| 347 | `artifacts/evidence/DB_FIRST/BL_027G_DOWN_013_018_20261203.md` | 013–018 down/重装证据 | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-03；仅空白隔离库；含 QA 补强）** | BL-027g/T-153；SHA256 `08A74F2C33F18BBAE2C47983F66A775A971A3E378867865AF868E7A3B9692902`（4,935 B / 76 行） |
| 348 | `artifacts/evidence/DB_FIRST/QA_FINAL_20261203.md` | 独立 QA 对 60b28a9 的复核报告 | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-03；PASS WITH ISSUES）** | BL-027/T-153；SHA256 `A7072BDB74931291DFE667F7AC14FEEBDB4139195DA3DC4851DE4799D4B4E1A9`（21,160 B / 316 行） |
| 349 | `artifacts/evidence/DB_FIRST/P1_03_REVIEW_RACE_20261203.md` | P1-03 并发评审/应用冲突测试证据（修复版） | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-03；修复后三次 `P1_REVIEW_RACE_OK`）** | T-156/T-159/BL-027；SHA256 `46424F88390C0FF0A102A9FD1E1B420B872F502466102AF5C5D0F4C0EB69B779`（4,679 B / 83 行） |
| 350 | `tests/pg/P1-03_review_race.ps1` | 并发评审/应用冲突测试脚本（修复版） | `tests\pg/` | 同 | **已落地（2026-12-03；三次 exit 0 + 阻塞断言）** | T-156/T-159/BL-027；SHA256 `6E1F0CA3AF1956A031F081D56A29CD9EB0F79BB70FA98551792274F696AA9C16`（7,663 B / 123 行） |
| 351 | `scripts/harness/check_file_hashes.py` | FILE_MAP 哈希审计/校准脚本 | `scripts\harness/` | 同 | **已落地（2026-12-03；`--check/--update`）** | T-157/BL-031；SHA256 `C05DF06841465AF55A5126F676BC527AF1571EE3DF630D61551564A3D9105E98`（7,483 B / 186 行） |
| 352 | `tests/unit/test_check_file_hashes.py` | 哈希审计脚本单测（3 tests） | `tests\unit/` | 同 | **已落地（2026-12-03；3 tests OK）** | T-157/BL-031；SHA256 `039BD552C3C218F9790C3F574AEAF196ADA3CCC44DE3FD32D46324B0416A080F`（4,219 B / 89 行） |
| 353 | `artifacts/evidence/DB_FIRST/FILE_MAP_HASH_AUDIT_20261203.md` | FILE_MAP 哈希校准证据（50 行修复） | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-03；校准后 0 不一致）** | T-157/BL-031；SHA256 `23F900D62AFACA605227BA40A77C7F4EB79930485814D2CAE7F3685F2AB27F93`（6,210 B / 98 行） |
| 354 | `docs/operations/RECOVERY_RUNBOOK.md` | 本机隔离恢复 runbook（逻辑/PITR/down） | `docs/operations/` | 同 | **已落地（2026-12-03；仅隔离已验证范围）** | T-158/BL-032；SHA256 `F6943C7BB304ECED0ED1A88CE5E87B5E933826DBD1D391E0B6604684EF86CD33`（6,818 B / 129 行） |
| 355 | `artifacts/evidence/DB_FIRST/QA_RELEASE_20261203.md` | 独立 QA 对 1fcd1c5 的发布复核（FAIL） | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-03；FAIL，F1–F7）** | T-159；SHA256 `146C8BE859261E5DD757CBA3705957B9F930F39B28E71963B3DF460A7492F7E5`（17,408 B / 177 行） |
| 356 | `artifacts/evidence/DB_FIRST/QA_RELEASE_REMEDIATION_20261203.md` | QA FAIL 修复记录（F1–F5） | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-03；第二轮 QA 复核 PASS WITH ISSUES）** | T-159；SHA256 `FAFF7C271CDC0F00CB2F96C212466E17E1630135062AEC469A74036E24697E5D`（4,638 B / 97 行） |
| 357 | `artifacts/evidence/DB_FIRST/QA_RELEASE_2_20261203.md` | 第二轮独立 QA 复核（10d20ef） | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-03；PASS WITH ISSUES）** | T-159；SHA256 `F138F4E628A343128951F4203F84721B0641991976F9C4F5DE1A68D46E52B793`（17,235 B / 253 行） |
| 358 | `tests/pg/P2-03_api_concurrency.py` | API 8 线程并发只读 smoke | `tests/pg/` | `tests/pg/P2-02_api.ps1` | **已落地（2026-12-03；P2_API_CONCURRENCY_OK）** | T-160/BL-029；SHA256 `D2E771FBCC60B3F4F18CE001BFC74E4C70577DCB47EC83FE0B9C00015F4FBC7D`（3,178 B / 95 行） |
| 359 | `artifacts/evidence/DB_FIRST/FINAL_REGRESSION_20261203.md` | P1/P2/P3 最终整体回归 + fresh 001–019/mini 导入/P2-03 复验 | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-03；仅隔离库/Lead 自测）** | T-163；SHA256 `D74DB754A51078B464DD3479DA278E4C9D9B07319429FF1B78634B0CEDBB0994`（4,128 B / 60 行） |
| 360 | `tests/pg/P2-04_changeset_export.py` | P2 ChangeSet 导出探针（真实 CR→review→apply→导出→回滚/清理；断言 seq/ID/0 残留） | `tests/pg/` | 同 | **已落地（2026-12-03；`P2_04_CHANGESET_EXPORT_OK` + `P2_04_CLEANUP_OK`）** | T-164/T-165/BL-029；SHA256 `17AF1302BF8C9AA13C8BA1A016E69220C3E5F74F527472D1612C7F5BED7EBD85`（5,362 B / 134 行） |
| 361 | `artifacts/evidence/DB_FIRST/QA_RELEASE_3_20261203.md` | 第三轮独立 QA（45a7cf7/b570a31）：PASS WITH ISSUES | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-03；Critical 0/High 0/Medium 1）** | T-165；SHA256 `3C55A56D23694910EC13EA8778F540F2B86212063E1B8FA5006ACE74EB8C0449`（23,123 B / 352 行） |
| 362 | `artifacts/evidence/DB_FIRST/QA_CR_20261203.md` | 第四轮独立 QA（ChangeRequest 导出，HEAD 640ca69）：PASS WITH ISSUES | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-03；F1–F5 文档/口径已修）** | T-166/BL-029；SHA256 `A205F0C63D0068B89302A154FAE3C5650712E0039A72C7AA173177541C386F27`（21,856 B / 305 行） |
| 363 | `artifacts/evidence/DB_FIRST/FRESH_6H_FINAL_20261203.md` | 6h 最终全新库回归：001–019/P1 v1-v2/8 SQL/导出/质量 | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-04；VERIFIED，仅隔离空白库）** | T-167；SHA256 `0A1F323FE04AB816672509ED03CAB36E43DD2EEECC74769EF964ADA76A125CA5`（3,200 B / 70 行） |
| 364 | `artifacts/evidence/DB_FIRST/QA_FRESH_6H_20261203.md` | fresh 6h 独立 QA（HEAD 96d9d2c）：PASS WITH ISSUES，0C/0H/0M/3L | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-04；L1–L3 已修）** | T-168/BL-029；SHA256 `5867B101C86D91E5CC19E6FABAAB4A67C5648EDA98025506C8D387890930BB5D`（17,133 B / 303 行） |
| 365 | `artifacts/evidence/DB_FIRST/QA_UUID_20261203.md` | UUID 父版本独立 QA（HEAD 77af573）：PASS WITH ISSUES 0C/0H/2M/4L | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-04；M/L 已修）** | T-170/BL-028；SHA256 `34DB3C26F8FBFB8299905ADAD83200A86A0DCF7BD5481F93024EE47A40621235`（21,636 B / 319 行） |
| 366 | `docs/operations/SESSION_6H_20261203.md` | 6h 会话报告：P1/P2/P3/恢复/QA/限制/恢复入口 | `docs\operations/` | 同 | **已落地（2026-12-04；如实标注未满 6h）** | T-171；SHA256 `D2C07A1808182EF06DF72FBBE60B4C3579F87F63FC7A777B42416EC91244FC09`（5,773 B / 86 行） |
| 367 | `artifacts/evidence/DB_FIRST/QA_SESSION_6H_20261203.md` | 6h 末轮独立 QA：0C/1H/2M/5L | `artifacts\evidence\DB_FIRST\` | 同 | **已落地（2026-12-04）** | T-172；SHA256 `E62FA65981A55A170187F98174BB83E52DD8E40E01D5736FB7F280A3063BE68F`（23,846 B / 420 行） |
| 368 | `artifacts/evidence/DB_FIRST/RESTORE_6H_20261203.log` | 恢复库验收命令/退出码/计数日志 | `artifacts\evidence\DB_FIRST\` | 同 | **已落地（2026-12-04）** | T-173；SHA256 `24A2C123EBFCA1D636BC2E9ACC0C8E7196D632017D1194F90DE52D0421C97DBF`（765 B / 22 行） |
| 369 | `artifacts/evidence/DB_FIRST/QA_SESSION_6H_VERIFY_20261203.md` | 6h 修复轮独立复核：0C/0H/0M/2L/4I | `artifacts\evidence\DB_FIRST\` | 同 | **已落地（2026-12-04）** | T-174；SHA256 `08396D27371728ED9737607EEBB93D6D06A20BAD07AEC3653CA0E31EC92936ED`（17,586 B / 305 行） |
| 370 | `artifacts/evidence/DB_FIRST/COLD_CLONE_DB_20261203.log` | 冷克隆 + 全新库交付验证日志 | `artifacts\evidence\DB_FIRST\` | 同 | **已落地（2026-12-04）** | T-175；SHA256 `5C12972CAC31FDAB0AC93CE789393FF16718DD03005092540376514B22FBEA21`（774 B / 17 行） |
| 371 | `artifacts/evidence/DB_FIRST/COLD_FULL_DB_20261203.log` | 冷克隆 + 全 SQL + 导出验证日志 | `artifacts\evidence\DB_FIRST\` | 同 | **已落地（2026-12-04）** | T-176；SHA256 `91EE3B5CE0919343E27344FD3EC6C230C1E45C6B8FF04DE86D2943147CB44708`（976 B / 25 行） |
| 372 | `scripts/harness/restore_verify.ps1` | 逻辑备份→恢复→哈希/计数/seq/约束比对脚本 | `scripts\harness\` | 同 | **已落地（2026-12-04）** | T-177；SHA256 `4885CA4F178921C3CA2D7F403D23F6DAD7A1E3A67A7B5412D27B8688FFD87D19`（4,481 B / 73 行） |
| 373 | `tests/pg/P0-02_validator_db_parity.sql` | Python/DB Unicode 码点与引文哈希一致性测试 | `tests\pg/` | 同 | **已落地（2026-12-04；PASS）** | T-178；SHA256 `07181F38F15D25787FEA0C634264BD9A61F32BB9630CAD41C7C74C44E566ABB4`（2,218 B / 62 行） |
| 374 | `artifacts/evidence/DB_FIRST/BL_025_VALIDATOR_20261204.md` | BL-025 校验器加固证据 | `artifacts\evidence\DB_FIRST\` | 同 | **已落地（2026-12-04）** | T-178；SHA256 `BF54647C6EBBB923B0080812847526E24569D914377DF379E84AD8DC25686D36`（3,488 B / 81 行） |
| 375 | `tests/pg/P2-05_export_determinism.py` | 导出确定性验收（连续两次字节一致） | `tests\pg/` | 同 | **已落地（2026-12-04；`P2_DETERMINISM_OK objects=25`）** | T-179/BL-029；SHA256 `5D0EB8F752DED9E3956341A6DA53F045244D31DB8FAE45EE10CD32467B7FCF72`（1,726 B / 53 行） |
| 376 | `docs/contracts/CONTRACT_TEST_MATRIX.md` | 契约对象/验收场景测试矩阵 | `docs/contracts/` | 同 | **已落地（2026-12-04）** | T-180/BL-024；SHA256 `25FE012D34A2154926CC62E620EC6211845AE33D16F7AD9848507DE9AB7D448E`（5,185 B / 67 行） |
| 377 | `tests/unit/test_contract_matrix.py` | 矩阵与 Schema/导出面一致性单测 | `tests\unit/` | 同 | **已落地（2026-12-04；2 tests）** | T-180；SHA256 `F4D15AD5BAEC8C509C8BFE13895B79D526E41C0C1486771C2833AAB53528FE3A`（1,211 B / 35 行） |

| 378 | `tests/pg/P2-06_readiness_alias.py` | readiness 别名解析探针 | `tests\pg/` | 同 | **已落地（2026-12-04；P2_READINESS_ALIAS_OK）** | T-187；SHA256 `C4FC0EA2A1DF4C4359F8210A6EE6D637A998B84052D417F4BABE94AC66C2F8D0`（3,775 B / 80 行） |

| 379 | `src/loregraph/entity_review.py` | Assertion 实体复核队列（只读 CLI） | `src\loregraph\` | 同 | **已更新（2026-12-06；work_ids/候选列表/稳定排序）** | T-194/T-226/BL-030；SHA256 `9785B0773BB57303B620CAF5988181AA6CD0F577DA145CFA549410446220C29F`（12,423 B / 269 行） |
| 380 | `tests/unit/test_entity_review.py` | 实体复核纯逻辑单测（2 tests） | `tests\unit\` | 同 | **已落地（2026-12-04）** | T-194/BL-030；SHA256 `EDA8A72B62E9A0CE29967C1E3C236729EF1C0EA909289846FA5EFC8863BF4953`（5,591 B / 99 行） |
| 381 | `docs/operations/ENTITY_REVIEW.md` | 实体复核队列用法/边界 | `docs\operations\` | 同 | **已落地（2026-12-04）** | T-194/BL-030；SHA256 `05146C3B0584E10DA866E473669461421CA783A09E5A059938B14B29A30F4188`（3,501 B / 46 行） |
| 382 | `artifacts/evidence/DB_FIRST/ENTITY_REVIEW_20261204.md` | 实体复核队列证据（4 入队/4 主语/2 宾语） | `artifacts\evidence\DB_FIRST\` | 同 | **已落地（2026-12-04）** | T-194/BL-030；SHA256 `5DA2256B6801B1A9ADC021CD3647D809035FCF9DE9D15EBE3094B82DCB6A5E81`（1,297 B / 30 行） |
| 383 | `artifacts/evidence/DB_FIRST/QA_API_20261204.md` | 独立 QA：API/导出增量复核（PASS WITH ISSUES；Entity 未导出、死单测、计数/文档问题） | `artifacts\evidence\DB_FIRST/` | 同 | **已落地（2026-12-04）** | T-196；SHA256 `DE21CAEB8C7C073AC17905707F4CEB8F9586B9838A5CEB9AE6C5B78E2490C912`（16,316 B / 153 行） |
| 384 | `tests/pg/P2-07_api_auth.ps1` | API 可选 Bearer 鉴权验收（/health 公开、无/错 token 401、正确 200） | `tests\pg/` | 同 | **已落地（2026-12-04；P2_API_AUTH_OK）** | T-198/BL-029；SHA256 `E1B4DFB9B15DA887EA34858600DF0BCE31AC373BD356B49C02FFDFD8F0DDCA7B`（2,036 B / 33 行） |
| 385 | `artifacts/evidence/DB_FIRST/FULL_REGRESSION_20261204.md` | P2/P3 只读面整体回归证据（8 脚本） | `artifacts\evidence\DB_FIRST/` | 同 | **已落地（2026-12-04）** | T-200；SHA256 `57542510C25CF3AB66BF48A88CA85B641F51186C11905EBD01BE4A3394F8B88D`（3,074 B / 52 行） |
| 386 | `src/loregraph/assertion_binding.py` | Assertion 绑定就绪只读分析（work/主语/宾语；不写库） | `src/loregraph/` | 同 | **已落地（2026-12-04；107 tests）** | T-206/BL-033；SHA256 `D759F66D0B866A31EBBE64BF8FB8279EDEF5479C499AF114E4F58484D059A114`（10,250 B / 270 行） |
| 387 | `tests/unit/test_assertion_binding.py` | 绑定分析 12 项单测（含 accepted-only） | `tests/unit/` | 同 | **已落地（2026-12-04）** | T-206；SHA256 `678E87D1DB93207537D49EF19DAAAD374396DCB9B71E9A6FAF92CFB451D0F407`（4,347 B / 101 行） |
| 388 | `docs/operations/ASSERTION_BINDING.md` | 绑定就绪分析说明/判定/限制 | `docs/operations/` | 同 | **已落地（2026-12-04）** | T-206；SHA256 `2DFAD697B00E91F8C05CC5B206C81532F6860DBF742F313D6F62A859365CCAC6`（3,099 B / 58 行） |
| 389 | `artifacts/evidence/DB_FIRST/ASSERTION_BINDING_20261204.md` | 只读分析实测证据 | `artifacts\evidence\DB_FIRST/` | 同 | **已落地（2026-12-04）** | T-206；SHA256 `A938C87AD9D3C8A6CEB75EA6D4ECABDE97EFA0FB2B9C8A94CD2BB6A3A0037DF5`（3,912 B / 82 行） |
| 390 | `docs/plans/ASSERTION_ENTITY_BINDING_PLAN.md` | Assertion/Entity 迁移方案（Entity 020/Assertion 021 已执行；Event 未执行） | `docs/plans/` | 同 | **已更新（2026-12-06；Entity 020 已执行）** | T-208/BL-033；SHA256 `E2F81933A726EECC781ECEF8FB245787E98D29BABDFC84CB96C58B4843BEDBF1`（6,138 B / 134 行） |
| 391 | `artifacts/evidence/DB_FIRST/COLD_CLONE_110_20261205.md` | 冷克隆 110 tests + 25 对象导出/校验证据 | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-05）** | T-210；SHA256 `31AC3E10DBC9088B9DBD477DE7F256B852068A3D4BA2F1C9946CE696588C5C64`（1,559 B / 35 行） |
| 392 | `artifacts/evidence/DB_FIRST/QA_API_BINDING_20261204.md` | 独立 QA：API/binding 复核 PASS WITH ISSUES（0C/0H/1M/9L/4I） | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-05）** | T-212；SHA256 `05F6FD0799EC8A200B071ADCD1ADF0E186CFD2506DF86F9613DEEFB85FF8794B`（28,902 B / 249 行） |
| 393 | `tests/pg/P2-08_binding_entities.py` | Assertion 绑定实体/别名解析路径探针（临时实体/自动清理） | `tests/pg/` | 同 | **已落地（2026-12-06；含 Assertion 导出断言）** | T-213/T-220；SHA256 `31ACEB8C11E9684C4BD17A2B168D12C07FDD899E3AA9DCDB1A0EDE73BA38845C`（4,905 B / 126 行） |
| 394 | `tests/pg/P2-09_binding_ambiguity.py` | 绑定歧义探针 + 跨 type 重名质量告警 | `tests/pg/` | 同 | **已落地（2026-12-05）** | T-215/T-216；SHA256 `5067F4590B5725AFB205024257E5E4319989F145140460AC68C543AD896A5635`（5,082 B / 118 行） |
| 395 | `src/loregraph/acceptance_runner.py` | P2/P3 与 SQL 双套件验收运行器（显式清单、前置检查、JSON 输出） | `src/loregraph/` | 同 | **已更新（2026-12-05；p2p3 11/11、sql 9/9）** | T-223/T-224/T-225；SHA256 `76099C9832763E38F2F744F753E3A7904BA817450C1B0E3551B98524219D6A09`（5,848 B / 187 行） |
| 396 | `tests/unit/test_acceptance_runner.py` | 验收运行器单测（脚本存在、命令构造、SQL 命令、前置检查） | `tests/unit/` | 同 | **已更新（2026-12-05；5 tests）** | T-223/T-224；SHA256 `FC1958A3706EDEE411AC4A6BCE8D6777998C636A1DA86500A60624DEE9B165C1`（1,636 B / 49 行） |
| 397 | `artifacts/evidence/DB_FIRST/ACCEPTANCE_RUN_20261205.json` | 11 项 P2/P3 验收的机器可读结果（全部 exit 0） | `artifacts/evidence/DB_FIRST/` | 同 | **已更新（2026-12-05；11/11）** | T-223/T-225；SHA256 `26B2BE3B2A40A93D0F68BCDA77AD9D7177C24C92735197777D58F57A5937F2AA`（3,178 B / 116 行） |
| 398 | `docs/operations/ACCEPTANCE_RUNNER.md` | 验收运行器用法/边界（p2p3/sql 两套件） | `docs/operations/` | 同 | **已更新（2026-12-05）** | T-223/T-224；SHA256 `F34D2EF5D809E0283300BFA75D6C30B50E2A0901EE7805ACC5830972E4BE4B4A`（1,364 B / 25 行） |
| 399 | `artifacts/evidence/DB_FIRST/ACCEPTANCE_RUNNER_20261205.md` | 验收运行器证据（p2p3 11/11、sql 9/9、单测、限制） | `artifacts/evidence/DB_FIRST/` | 同 | **已更新（2026-12-05）** | T-223/T-224/T-225；SHA256 `10E4C92F68C53DF175FCC978CEFCE251A35EEAA1730F4AF952870FA3987B0908`（2,605 B / 59 行） |
| 401 | `tests/pg/P2-10_readiness_valid_evidence.py` | readiness 仅统计 valid 证据的临时 pending 探针（恢复原状态） | `tests/pg/` | 同 | **已落地（2026-12-05）** | T-225；SHA256 `14A6BFCE1884C28BC57C1514DC62B64B54703353CBA27D83024EC5A10CD5DEF0`（4,560 B / 118 行） |
| 402 | `artifacts/evidence/DB_FIRST/ACCEPTANCE_RUN_20261206.json` | P2/P3 全量验收运行结果（11/11，P2-02 含 entity work_ids） | `artifacts\evidence\DB_FIRST/` | 同 | **已落地（2026-12-06）** | T-227；SHA256 `963486A63C43EC7FACEC34F99FDC6AE5CA0ABA732D0EE72B2B5749BF92C3150B`（3,164 B / 116 行） |
| 403 | `artifacts/evidence/DB_FIRST/ACCEPTANCE_RUN_SQL_20261206.json` | SQL 全量验收运行结果（9/9，M1–M6/P0-02/P1-01/P1-02） | `artifacts\evidence\DB_FIRST/` | 同 | **已落地（2026-12-06）** | T-227；SHA256 `FFD140A4E4C78CEDBC67427613F42EA770FCA741BD07B13DCE13814379EBD391`（3,203 B / 124 行） |
| 404 | `artifacts/evidence/DB_FIRST/ACCEPTANCE_RUN_20261206B.json` | P2/P3 全量验收运行结果（多类型/reason/work_id 过滤后 11/11） | `artifacts\evidence\DB_FIRST/` | 同 | **已落地（2026-12-06）** | T-231；SHA256 `B3D26AA479DDC9C5584C3F27439DAE519CB341B506994CF18056905EC26CB85A`（3,164 B / 116 行） |
| 405 | `artifacts/evidence/DB_FIRST/ACCEPTANCE_RUN_20261206C.json` | P2/P3 全量验收结果（readiness 精确匹配/valid 证据修复后 11/11） | `artifacts\evidence\DB_FIRST/` | 同 | **已落地（2026-12-06）** | T-235；SHA256 `BC090E820AB14FBD608BE2DFBFC36D2C3EFA6516E0778624B5BE450E96C1F99B`（3,178 B / 116 行） |
| 407 | `artifacts/evidence/DB_FIRST/COLD_START_20261206.md` | 冷启动验证：clone 后 127 tests、001–019 迁移、M1–M6 六项 SQL 全绿 | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-06）** | T-243；SHA256 `F35EC168860D104971EF7D4337F44B4220302FB9C2C1E481663AD644FA869CE3`（2,695 B / 57 行） |
| 406 | `tests/pg/P2-11_binding_unapproved.py` | candidate 实体不得满足 binding/readiness 的负例探针（临时实体/自动清理） | `tests\pg/` | 同 | **已落地（2026-12-06）** | T-238；SHA256 `54CE3E8DAF448A1C1AB9554BD8D36AA3A9660D281DA6B19D4CDE0187859EADD4`（4,150 B / 101 行） |
| 400 | `artifacts/evidence/DB_FIRST/ACCEPTANCE_RUN_SQL_20261205.json` | 9 项 SQL 验收的机器可读结果（M1–M6/P0-02/P1-01/P1-02 全 exit 0） | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-05）** | T-224；SHA256 `46B4DE25957633D7D4173D6494D13912ACAB9C24E0963A1CD0AB41E4A52B0FF0`（3,203 B / 124 行） |

| 408 | `migrations/020_entity_contract_work.sql` | Entity contract_id/work_id + P1 绑定 Work（迁移 020） | `migrations/` | 同 | **已落地（2026-12-06；隔离验证）** | T-247/BL-033；SHA256 `D5AB7A57824E4FF07422B23185DE438AB223611C1CCC56F47D55D93528B72FA7`（1,384 B / 35 行） |
| 409 | `artifacts/evidence/DB_FIRST/ENTITY_CONTRACT_020_20261206.md` | Entity 020 契约导出证据（30 对象/5 Entity；133 tests） | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-06）** | T-247/BL-033；SHA256 `5F32FE51FEE2938AD720C03445D3F2198858E6B9EEE71B854528784750841A59`（3,751 B / 76 行） |
| 410 | `migrations/021_assertion_contract_work.sql` | Assertion contract_id/work_id + P1 绑定 Work（迁移 021） | `migrations/` | 同 | **已落地（2026-12-06；隔离验证）** | T-248/BL-033；SHA256 `0963F6E9F4A3E362D89C51BC5E94E4BF7A2FD591C8A131D5FD07D90FEE5773D5`（1,914 B / 59 行） |
| 411 | `artifacts/evidence/DB_FIRST/ASSERTION_CONTRACT_021_20261206.md` | Assertion 021 契约导出证据（22 对象/4 Assertion；P2/P3 12/12） | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-06）** | T-248/BL-033；SHA256 `EDD513C099AB79CAA2D885D06C14803341A51CC6AD6194AD699B19112062099F`（2,795 B / 49 行） |
| 412 | `tests/pg/P2-12_empty_literal.py` | 空白 literal 宾语复核探针（临时实体/自动清理） | `tests/pg/` | 同 | **已落地（2026-12-06）** | T-250；SHA256 `2C2BD6D32BDE636C90D36FC3F492C2BF2CBAFDA640D1706A2515AFD54AEDB1C4`（3,160 B / 83 行） |
| 413 | `tests/pg/P2-13_event_object.py` | event 宾语复核探针（临时实体/自动清理） | `tests/pg/` | 同 | **已落地（2026-12-06）** | T-251；SHA256 `775B6AC4C26C9B652A542FA5074077BDBB2BD22382D6A43102F272DFB24F25DF`（2,802 B / 75 行） |
| 414 | `artifacts/evidence/DB_FIRST/QA_CANDIDATE_20261206.md` | 独立 QA：候选实体端点复核（PASS WITH ISSUES；0C/0H/2M/4L） | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-06；M1/M2/L1/L2/L4 已修）** | T-254；SHA256 `2703EB12A17A2E67F50036E20C8D5114B7E93949A8A042D5F869ACE71A7BB8D9`（8,678 B / 68 行） |
| 415 | `tests/pg/P2-15_candidate_semantics.py` | 候选实体语义行为级验收（同 Work/跨 Work/状态/alias/literal；自动清理） | `tests/pg/` | 同 | **已落地（2026-12-06；`P2_15_CANDIDATE_SEMANTICS_OK`）** | T-254；SHA256 `0ADFAC7C328BEC385FD2B57E653EE4CE85D4FC5149E82027C9B9C750BEFBA5A5`（5,467 B / 120 行） |
| 416 | `artifacts/evidence/DB_FIRST/ACCEPTANCE_RUN_QA_CANDIDATE_20261206.json` | p2p3 全量验收运行结果（QA 修复后 15/15） | `artifacts/evidence/DB_FIRST/` | 同 | **已落地（2026-12-06）** | T-254；SHA256 `606E85D1BC9C9691EFB05E8F4F60CA8E6E0E9201DCA22680669395BAF278E50E`（4,143 B / 152 行） |
> 统计时点：2026-12-06。登记 **416**；磁盘 **423** = 登记 416 + 7 份未登记 TECH-AUDIT 材料；另 `PROJECT_STATE.md.bak` 与本地交接 `HANDOFF-新Agent完整说明.md` 不计入。

> 说明：`目标路径（规划）` = 已批准结构中该文件的最终归属；按 DS-D-07 路线 A **当前不作迁移**，登记于此以保证可追溯。

---

| 2026-12-03 | **ChangeRequest 导出 + QA CR 复核**：`contract_export` 支持 CR（10 类/6 类未导出）；`P2-04` 断言真实 CR 导出；新增 #362 QA CR 报告（PASS WITH ISSUES，F1–F5 文档口径已修）；登记 **362**、磁盘 **369**；导出经 Schema 校验 target_refs，legacy 业务 ID 会被拒绝 | 用户 m03771 + m06322；T-166/BL-029 |

| 2026-12-04 | **fresh 6h 独立 QA**：新增 #364 QA 报告（PASS WITH ISSUES，0C/0H/0M/3L；L1–L3 已修）；`lg_6h_final` 001–019 + 25 对象复验；登记 **364**、磁盘 **371** | T-167/T-168/BL-029 |

| 2026-12-04 | **UUID 父版本独立 QA**：新增 #365 QA 报告（PASS WITH ISSUES，2M/4L；M-1/M-2/L 已修）；84 tests；登记 **365**、磁盘 **372** | T-169/T-170/BL-028 |

## 3. 计划创建（当前不存在，勿误判为已完成）

| 文件 | 目标位置 | 阶段 | 前置批准 |
|---|---|---|---|
| `docs/product/PRODUCT_VISION.md`、`REQUIREMENTS.md` | `docs/product/` | N1 | AD-07 + D-01…D-05 |
| `docs/architecture/DOMAIN_MODEL.md`、`DATA_ARCHITECTURE.md` | `docs/architecture/` | N2 | N2 批准 |
| `docs/decisions/ADR/ADR-001…` | `docs/decisions/ADR/` | N2 | 用户批准后 |
| `docs/plans/MASTER_PLAN.md`（迁移） | `docs/plans/` | S3a | DS-D-06 + AP-12 |
| `docs/operations/QUALITY_GATES.md` | `docs/operations/` | Phase F | AP-08/AP-09 |
| `docs/operations/PERMISSION_MATRIX.md` | `docs/operations/` | Phase D | AP-05 |
| `docs/operations/TECHNICAL_RISK_REGISTER.md`（迁移） | `docs/operations/` | S3b | AP-12 |
| `config/skills/SKILLS_CATALOG.md` | `config/skills/` | Phase C | AP-03 / HD-01 |
| `config/mcp/MCP_DESIGN.md` | `config/mcp/` | Phase E | HD-03（默认 0 安装） |
| `.dsh/skills/<name>/SKILL.md`（15 个） | `.dsh/skills/` | Phase C | AP-03 |
| `scripts/harness/*.ps1` | `scripts/harness/` | Phase F | AP-08/AP-09 |
| `archive/startup_package/`、`archive/superseded/` | `archive/` | S3a/后 | AP-12 |
| `src/`、`tests/`、`migrations/`、`data/samples/` | 根 | N3 | N2 批准 + D-09/D-10 + T-BLK-01/02 |

---

## 4. 迁移批次与前置

| 批次 | 文件 | 前置（全部满足才执行） |
|---|---|---|
| **S3a** | #5–#9（5 个） | ① DS-D-06 首次 Git 提交（**未批准 → 冻结**）；② AP-12；③ 迁移前备份；④ 同批更新本表 + `README.md` + `PROJECT_STATE.md`（AP-01） |
| **S3b** | #10–#19（10 个） | **按路线 A 不执行**；仅当用户另行授权"仅超链接更新"时重新评估 |

---

## 5. 变更日志

| 日期 | 变更 | 依据 |
|---|---|---|
| 2026-10-31 | 建立本表；登记 19 个现有文件；S1 三个新文件已落地；证据组路线 A 原位保留；迁移冻结 | DS-D-01/03/05/07/08/09 |
| 2026-10-31 | 登记 `PROJECT_STRUCTURE_ALIGNMENT.md`（20）、`AGENTS_MD_PROPOSAL.md`（21）、`AGENTS.md`（22，AP-17） | AG-01…AG-06 |
| 2026-10-31 | 登记 `EVIDENCE_AGENTS_MD_INHERITANCE.md`（23）、`PROJECT_STATE_UPDATE_DRAFT.md`（24） | 状态同步要求 |
| 2026-10-31 | **AP-01 批准并应用**：`PROJECT_STATE.md` 更新（旧哈希 `E0015AC3…`）；本表第 1 行与 README §7 同步登记 | 用户批准 AP-01 |
| 2026-10-31 | **AP-04 收尾**：新增 `artifacts/evidence/AP-04/EVIDENCE_V2_TEAM_INHERITANCE.md`（第 25 个受管文件）；`PROJECT_STATE.md` 更新（V2 `VERIFIED`、V8 `NOT_RUN`） | 用户批准 AP-04 |
| 2026-10-31 | **S2 治理结构**：登记 #26–#49（根级治理文档 5、`docs/` 10、`agents/` 4、`artifacts/` 4、`config/` 1）；`AGENTS.md` 升 v1.0.1（仅 Part C 事实维护）；A/B/C 文档一致性修正；独立校验后修正 `PROJECT_STATE.md` §9 的 25→49 计数并定稿为 19,562 B / SHA256 `4B63E1AA0E297630EE738DA5E788A5FE8E580B2D23EB8C7538EFFDED8DC2ED6D` | 用户授权 S2（2026-10-31） |
| 2026-10-31 | **N1/N2 准备**：登记 #50–#53（2 角色契约、N1 需求草案、N2 任务计划，均未实例化/未批准）；`PROJECT_STATE.md` 更新为 21,201 B / SHA256 `4B63E1AA0E297630EE738DA5E788A5FE8E580B2D23EB8C7538EFFDED8DC2ED6D`；未创建 `src/`、未移动文件、未执行 Git | 用户指令（2026-10-31） |
| 2026-10-31 | **AD-07 批准 + N1 评审材料**：登记 #54–#57（决策单、N1.5 准备、评审包、独立评审）；`PROJECT_STATE.md` 更新为 23,189 B / SHA256 `27534A2F3713AB68BDED12B8824C85DC4C77E5A184E81549380F5C0721765EB5`；`TASKS.md` 新增 T-032…T-038；N1 已启动、N2 未启动 | 用户批准 AD-07（2026-10-31） |
| 2026-10-31 | **N1 修订草案 + 三轮复审**：登记 #58–#61（REV-DRAFT-3、REVISION_REVIEW、ROUND2、ROUND3）；`PROJECT_STATE.md` 更新为 24,978 B / SHA256 `4B63E1AA0E297630EE738DA5E788A5FE8E580B2D23EB8C7538EFFDED8DC2ED6D`；基线 `N1_PRODUCT_REQUIREMENTS.md` 哈希未变（未改）；P0/P1 全关闭，P2 残留待 v0.2 同批消解 | 用户授权修订草案 + 独立复审（2026-10-31） |
| 2026-10-31 | **工程规范 C10（Read Once, Reference Many）**：`AGENTS.md` v1.0.2（20,438 B / `4374F7CE…`）；`PROJECT_STATE.md` 更新为 25,474 B / `BADA9346…`；`ENGINEERING_RULES.md` §5、`CONTEXT_HANDOFF.md` §2、`TASKS.md` 模板同步；**未新建文件（仍 61 受管）、未改 N1 基线/D 状态** | 用户指令（2026-10-31） |
| 2026-10-31 | **N1 需求基线 v0.2 应用**：`N1_PRODUCT_REQUIREMENTS.md` 更新为 v0.2（26,620 B / `81557E8B…`）；v0.1 原样保留为 #62（`499FAA64…`）；新增 #63 应用后验证报告；`PROJECT_STATE.md` 更新为 26,020 B / `5F350292…`；**未裁决 D/Q、未启动 N2/N1.5/T-030、无代码/Git** | 用户批准 REV-DRAFT-3 应用（2026-10-31） |
| 2026-10-31 | **工程规范：无进展停止与升级**：`ENGINEERING_RULES.md` 新增 §6（3 次规则/第一次升级/六要素停止报告/禁止绕过）；`AGENTS.md` 升 v1.0.3（21,660 B / `5909353D…`，仅 Part C 新增 C11）；`PROJECT_STATE.md` 更新为 26,526 B / `21BA018A…`；插件调查（loop-guard/think-like-codex/dsh-budget）**只读、未安装**，登记 BL-015/T-045/T-046；**未新建文件（仍 63 受管）、未改 N1 基线/D 项/N2 状态** | 用户指令（2026-10-31） |
| 2026-10-31 | **长期规划与恢复评估**：新增 #64 `docs/plans/LONG_HORIZON_PLANNING_AND_RECOVERY.md`（`PROPOSED`）；专项 Research Agent 只读扫描（未安装）；登记 T-047/T-048/T-049、BL-016；**仅评估，未改 Harness 配置/N1/N2 状态、无代码/Git** | 用户指令（2026-10-31） |
| 2026-10-31 | **方案 A 四批落地 + T-050**：新增 #65 `ready_set_check.ps1`、#66 `budget_warn.ps1`、#67 `GOAL_RALPH_EVIDENCE.md`；TASKS §4.3/§4.4；`PROJECT_STATE.md` 更新为 29,352 B / `6AD74970…`；T-046 裁定不引入插件（BL-015 REJECTED）；脚本实测 ready 2/blocked 7，预算 N1 84.8% WARN | 外部工程裁定 CONSULT-01（2026-10-31） |
| 2026-10-31 | **T-037 N1 出口验收（BLOCKED）**：新增 #68 验收报告（v1.1）、#69 独立复核（`PASS WITH ISSUES`）；`DECISIONS.md` §3.1 补齐待决登记；`TASKS.md` T-037 → `BLOCKED`；`PROJECT_STATE.md` 更新为 29,966 B / `C799BD29…`；**未裁决任何事项、未执行 N1.5、未启动 N2** | 用户指令（2026-10-31） |
| 2026-10-31 | **D-01…D-05 正式工程裁定记录**：`DECISIONS.md` §1.1（原文要点+编号核对）、§2、§3.1；`PROJECT_STATE.md` §4/§8/§10；`TASKS.md` T-022 完成、T-037 依赖更新、新增 T-051；新增 #70 验收补充记录（不覆盖原报告）；`PROJECT_STATE.md` 更新为 31,590 B / `E35CDBCE…`；**Q-01/S1–S11/D-09/Q-10/阈值仍待用户决定；T-037 保持 BLOCKED；未启动 N2** | 用户转达的正式工程裁定（2026-10-31） |
| 2026-10-31 | **Token 使用控制落地（T-052）**：`ENGINEERING_RULES.md` §7、`AGENTS.md` v1.0.4（`33A937BC…`，仅 Part C 新增 C12）、`TASKS.md` §4.5/§4.6、新增 #72 `token_ledger.ps1`；`PROJECT_STATE.md` 更新为 32,658 B / `40A911B9…`；观测起点 `BASELINE-T-052` 已记；**未改 Harness 配置/未装插件/未启动 N1.5/N2/P2** | 用户 + 总控 ChatGPT 裁定（2026-10-31） |
| 2026-10-31 | **阶段预算口径修正（T-054）**：新增 #73 `SESSION_PHASES.md`；`budget_warn.ps1` v2 阶段级聚合（去重/跨阶段 UNKNOWN）；`TASKS.md` §4.4/§4.7（删除遗留重复预算表行）；复算 N0 582,562 / N1 1,031,035（51.6%）/ UNKNOWN 3,001,056；旧 123.1%/124.3% 告警作废；2M 基准未调整；`PROJECT_STATE.md` 更新为 33,525 B / `BA414046…` | CONSULT-02 裁定（2026-10-31） |
| 2026-11-16 | **N1 v0.3 批准与登记（T-056/S3）**：`N1_PRODUCT_REQUIREMENTS.md` 由 v0.2 升为 v0.3（31,121 B / `229CB4F7…`）；v0.2 原样保留为 #74；v0.3 候选稿（应用来源）登记 #75；fresh 复核报告登记 #76；README/PROJECT_STATE 同批更新；`TASKS.md` T-056 `DONE`；`DECISIONS.md` §2 登记 N1-v0.3 批准 | 用户批准 v0.3（2026-11-16）+ T-056 授权 + `N1_V03_REVIEW`（PASS WITH ISSUES，P0=0/P1=0） |
| 2026-11-16 | **N1 出口验收 PASS + N2 启动（M2–M5）**：登记 #77 `N1_EXIT_ACCEPTANCE_v2.md`（v2.1-r2）、#78 M3 复核、#79 M3b delta；登记数 76→79；`TASKS.md` T-037/T-038 `DONE`；`DECISIONS.md` §1.4/§2 N1-EXIT/N2-START；`PROJECT_STATE.md` §1/§2/§4/§9.1/§10 同步；磁盘 86 | T-037 v2 + M3/M3b 复核 + 用户"继续 N2 主体"授权 |
| 2026-11-16 | **M6：N2 计划状态更新 + N2-00 约束清单**：#53 更新为 v0.2 `ACTIVE`（`0B803180…`）；新增 #80 `agents/reports/N2-00/CONSTRAINTS_CHECKLIST.md`（`3C9C644D…`）；登记数 79→80；README 80 / agents 22；磁盘 87 | N2-00 任务（N2 计划 §2.1）+ N2 启动授权 |
| 2026-11-16 | **M7/M8：N2-01a 草案 + 预评审**：新增 #81 `docs/architecture/DOMAIN_MODEL.md`（N2-01a DRAFT v0.1.1，`3E36E190…`）、#82 `agents/reports/N2-11/N2-00_01a_PRECHECK.md`（PASS WITH ISSUES，`27AAB7C7…`）；登记数 80→82；README 82 / docs 20 / agents 23；磁盘 89 | N2-01a + M8 预评审（P1 已修订） |
| 2026-11-16 | **M9/M10：N2-01 定稿 + N2-02/03**：#81 更新为 N2-01/02 定稿 v1.1（`589A0887…`，256 行）；新增 #83 `docs/architecture/EVIDENCE_AND_PROVENANCE.md`（N2-03 v1.0，`1439768E…`）；登记数 82→83；README 83 / docs 21；磁盘 90 | N2-01/02/03 定稿（待 G1） |
| 2026-11-16 | **M11：N2-04/05 定稿**：新增 #84 `NARRATIVE_MODEL.md`（N2-04 v1.0，`81579920…`）、#85 `MODULE_BOUNDARIES.md`（N2-05 v1.0，`C276F4B1…`）；登记数 83→85；README 85 / docs 23；磁盘 92 | N2-04/05 定稿（待 G1/G2） |
| 2026-11-16 | **M12：N2-06/07 定稿**：新增 #86 `DATA_FLOW.md`（N2-06 v1.0，`0EF8DCE5…`）、#87 `INCREMENTAL_UPDATE.md`（N2-07 v1.0，`DCDA3B40…`）；登记数 85→87；README 87 / docs 25；磁盘 94 | N2-06/07 定稿（待 G2） |
| 2026-11-16 | **M13：N2-08/09 定稿**：新增 #88 `DATA_ARCHITECTURE.md`（N2-08 v1.0，`7A2ECFD9…`）、#89 `SYSTEM_ARCHITECTURE.md`（N2-09 v1.0，`914C6B83…`）；登记数 87→89；README 89 / docs 27；磁盘 96 | N2-08/09 定稿（待 G2；N2-10 合并基线） |
| 2026-11-16 | **M14：N2-10 基线合并 + 8 份 ADR**：#89 更新为 N2-10 v1.1 `Proposed`（`D13E55F5…`，208 行）；新增 #90–#97 ADR-001…008（`Proposed`）；登记数 89→97；README 97 / docs 35；磁盘 104 | N2-10 合并与 ADR 提案（待 N2-11/N2-12） |
| 2026-11-17 | **M15/M15b：N2-11 评审与 P1 修订**：#81/#84/#86/#88/#89 更新为修订版（DOMAIN v1.2 `C9E6BD6A…`、NARRATIVE v1.1 `FC9DE8EE…`、DATA_FLOW v1.1 `560CB6F7…`、DATA_ARCH v1.1 `5F206132…`、SYSTEM v1.2 `1B73D70C…`）；新增 #98 ADR-009（D-01）；登记数 97→98；磁盘 106（含未登记 N2-11 评审材料） | N2-11 评审 P1 关闭 + ADR 补充 |
| 2026-11-17 | **M15c/M16：P1 全部关闭 + N2-12 评审包**：#81/#84/#86/#88/#89/#90 更新为 M15c 修订哈希（`D54F0CC5…`/`544B0F1D…`/`1281860C…`/`AAD4ED5B…`/`5BC7F4E7…`/`D078EF81…`）；#35 ADR 索引更新为 9 份；新增 #99–#101 N2-11 评审/delta/delta2、#102 N2-12 评审包；登记 98→102、磁盘 109 | delta2 复核（P0=0/P1=0）+ M16 提交 |
| 2026-11-17 | **无 Docker PG 可行性（P1）**：新增 #103 `PG_NO_DOCKER_ADDENDUM.md`（原生 PG 18.6 隔离集群冒烟，`CD06ADC1…`）；#102 评审包更新（`4B3A6F80…`）；登记 102→103、磁盘 110 | 用户批准的无 Docker PG 方案（P1） |
| 2026-11-17 | **P2/P3：N3 原生 PG 环境采纳 + 方案设计**：新增 #104 `docs/plans/N3_PG_ACCEPTANCE_PLAN.md`（P3 设计稿，`A139D703…`）；DECISIONS §1.5 / N3-PG-ENV-01；登记 103→104、磁盘 111 | 用户目标指令 "P2-P3" |
| 2026-11-17 | **N2 架构批准收口**：SYSTEM v1.3 与 ADR-001…009 转 `Accepted`；DECISIONS §1.6 / N2-ARCH-BASELINE / N3-START；TASKS T-057 `DONE`；登记仍 104（无新增文件） | 用户目标指令 "N2和N3" |
| 2026-11-17 | **N3 骨架 + harness 冒烟**：新增 #105–#110（src/README、migrations 001/002、tests/README、scripts/harness/pg_local_acceptance.ps1、evidence/HARNESS_SMOKE）；登记 104→110、磁盘 117；真实 PG 18.6 隔离集群冒烟 **exit 0**（10 表/12 函数）；`PG-01…12` 仍 `NOT_RUN` | N3 启动（用户指令"N2和N3"） |
| 2026-11-17 | **N3 PG-01…PG-12 验收**：新增 #111–#130（migrations 003/004、tests/pg 17 个场景、验收汇总）；harness `-Action scenarios` **12/12 PASS，exit 0**；登记 110→130、磁盘 137；`DB_ACCEPTED`（runtime 范围） | N3 执行 |
| 2026-11-17 | **N4 核心数据域迁移**：新增 #131 migrations/005_domain.sql、#132 tests/pg/N4-01_schema.sql、#133 N4 证据；真实 PG `-Action n4` PASS（24 表/6 schema + 功能冒烟）；登记 130→133、磁盘 140 | N4 启动 |
| 2026-11-17 | **N4 流水线端到端验收**：新增 #134 src/loregraph/pipeline.py、#135 tests/data/sample_story.txt、#136 tests/pg/N4-02_e2e.sql、#137 N4 E2E 证据；harness `-Action n4-e2e` PASS（10 断言/3 实体/派生快照 3 条；确定性 stub，无模型）；登记 133→137、磁盘 144 | N4 流水线 |
| 2026-11-17 | **预生产测试方案与输入清单**：新增 #138 `PREPROD_TEST_PLAN.md`、#139 `PREPROD_INPUT_CHECKLIST.md`（PROPOSED/待输入；`NOT_RUN`）；DECISIONS §1.8；登记 137→139、磁盘 146 | 用户问询/批准 |
| 2026-11-17 | **小说融合+重命名样本 & model.env**：新增 #140 prepare_fusion_sample.py、#141 check_model_env.py、#142 FUSED_SAMPLE 证据；融合样本 4 章/63 段/15 断言 E2E PASS；登记 139→142、磁盘 149 | 用户指令（融合+重命名、自己确定） |
| 2026-11-17 | **真实模型抽取首跑**：新增 #143 llm.py、#144 model_extract.py、#145 N4-03_model.sql、#146 PREPROD 证据；`-Action model-e2e` PASS（tokens=2595/实体 11/断言 19/快照 11；融合样本；本地 PG；无生产连接）；登记 142→146、磁盘 153 | 用户填 key 后执行 |
| 2026-11-17 | **N5 收口**：新增 #147 migrations/006_narrative.sql、#148–#149 N5-01/N5-02、#150 N5 证据、#151 执行验收标准；`-Action n5` PASS（RKS 位置/增量/冲突）；登记 146→151、磁盘 156；Git 提交 + 标签 `n5-done` | N5/验收标准 |
| 2026-11-17 | **N6 收口**：新增 #152–#161（007_wiki.sql、N6-01/02、wiki.py、N6 证据、artifacts/wiki 5 生成物）；`-Action n6` PASS（防剧透：位置3=0/位置4=1）；Git 提交 + 标签 `n6-done` | N6→git |
| 2026-11-17 | **N7 收口**：新增 #162–#165（eval.py、gold、metrics、N7 证据）；`-Action n7` PASS（entity P=0.2727/R=1.0；assertion P=0.05/R=1.0；证据覆盖 1.0；RKS 泄漏率 NOT_RUN）；Git 提交 + 标签 `n7-done` | N7→git |
| 2026-11-17 | **批次1复核**：R-01 状态对账（TASKS 恢复/重建 77 行、PROJECT_STATE §9.1 重建）、R-02 证据审计、R-03 仓库审计（release_check 远程策略修正）、R-04 测试复现（n5/n6/n7/n8 exit0）；新增 #171 任务群、#172 复核报告；提交+push | T-078 批次1 |
| 2026-11-17 | **批次2工程化**：新增 #173 CI 设计、#174 CI 工作流、#175 发布包脚本、#176 预提交检查、#177 发布 zip、#178 发布说明、#179 证据；build/预提交运行；提交+push | T-078 批次2 |
| 2026-11-17 | **批次3应用层**：新增 #180 config.py、#181 db.py、#182 cli.py、#183 CLI E2E、#184 CLI 契约、#185 证据；`-Action cli` PASS；提交+push | T-078 批次3 |
| 2026-11-17 | **批次4质量**：新增 #186 4章金标准、#187 别名表、#188 RKS夹具、#189 报告v2；N7 重跑（entity P=0.2963/R=1.0；assertion P=0.0789/R=0.6；RKS泄漏率0.0；pass=false 如实）；提交+push | T-078 批次4 |
| 2026-11-17 | **批次5数据运维**：新增 #190 迁移台账、#191 runner、#192 基准、#193 dq、#194 PITR 方案、#195 dq 结果、#196 证据；migrate/bench/dq 全 PASS；提交+push | T-078 批次5 |
| 2026-11-17 | **批次6发布/安全/文档**：SECURITY/issue+PR 模板/RUNBOOK/README v2/发布包 v0.2.0；登记 203；提交+push | T-078 批次6 |
| 2026-11-17 | **批次7决策提案**：D-04/D-10/N1 v0.3.1/staging/评测接入 5 提案 + 证据；登记 209；提交+push；20+任务群全部完成（T-104/105 待用户凭据/数据） | T-078 批次7 |
| 2026-11-17 | **N10 批次A**：新增 #210 backlog、#211 单测、#212 run_all、#213 约束迁移、#214 约束测试、#215 证据；修 3 个 run_all 失败；提交+push | N10 自主加固 |
| 2026-11-17 | **N10 批次B**：审计触发器(010/N9-02) + 抽取去重/JSON 重试；unit/constraints/audit 通过；提交（push 待网络） | N10 自主加固 |
| 2026-11-17 | **N10 批次C**：数据质量扩展(dq) + CLI entity/assertion + 测试库台账一致；dq/migrate/audit/cli 通过；提交 | N10 自主加固 |
| 2026-11-17 | **N10 批次D**：Wiki 实体/断言详情视图（011+N10-01）；wiki2 PASS；提交 | N10 自主加固 |
| 2026-11-17 | **N10 批次E/F/H**：50k 基准(1897ms/7ms/0ms)+性能索引(012)+CHANGELOG+实现映射+性能基线+prepush；发布 v0.3.0；提交（push 待网络） | N10 自主加固 |

---

| 2026-11-21 | **N10 收口**：B3 两轮方差（RKS 0；entity P/R 稳定；assertion P Δ=-0.0068）；新增 #231 variance、#232 最终证据；登记 232；提交+push | 用户授权自主 3 小时 |
| 2026-11-21 | **P-01 全书技术积累实验**：400 章 / 397 成功（3 空章）/ 535,800 tokens / 46.4 分钟 / 4 并发；实体 868、断言 2998、证据 397；PROBE-01 PASS；新增 #233–#238；提交 | 用户指令 "/goal" |
| 2026-11-21 | **P-01 展示页**：新增 #239 stats.json、#240 index.html、#241 probe_dashboard.py、#242 单测；离线单文件/无外部请求/标注非 demo；规划/TASKS/状态登记；提交 | 用户指令（2026-11-21） |
| 2026-11-21 | **多书库 Web 浏览器**：stdlib 服务 + 静态前端（书架/实体/断言/图谱/章节/搜索/短引文）；基于 novel-graph-lab（MIT）图布局改造；新增 books/ 书库与 build_book 转换器；登记 262；提交 | 用户指令（2026-11-21） |
| 2026-11-22 | **旧 Wiki 编译项目参考评估**：`docs/research/OLD_WIKI_COMPILER_VALUE.md`（只读审查；A/D 低风险建议、B 中低、C 别名关联需决策、E 可选；不复制/不采用） | 用户指令（2026-11-22） |
| 2026-11-22 | **研究/技术积累索引建立**：`docs/research/README.md`（R-001…R-014、关键词→文档、外部参考/许可、维护规则）；`docs/README.md` 增目录/规则；登记 264；提交 | 用户指正：缺索引会遗忘 |
| 2026-11-30 | **产品方向记录**：DB-first 长文本知识库 + AI 接口；四层版本/增量重跑/纠错申请/契约优先；读者优先冻结可选；路线 P0–P4 落文档；登记 266 | 用户确认（2026-11-30） |
| 2026-11-30 | **前期工作包登记**：新增 #267 契约、#268 版本/变更模型、#269 迁移计划、#270 UI 规格、#271 验收、#272 门禁、#273 prior art；登记 273 | 用户指令（2026-11-30） |
| 2026-12-02 | **G-01…G-04 提案/评审包**：新增 #274 基线修订提案、#275 契约评审、#276 验证证据；#267 升 v0.1.1 DRAFT；登记 276，磁盘 283；`.gitignore` 忽略 HANDOFF；未提交 | 用户 B（继续 LoreGraph） |
| 2026-12-02 | **长期研究 + P0.1 契约工具**：新增 #277 长期研究、#278 Schema、#279 校验器、#280 契约测试、#281–#283 夹具、#284 P0.1 证据；登记 284、磁盘 291；13 项测试 PASS；未提交 | 用户 m01773“做好长期计划的深度研究，并启动计划” |
| 2026-12-02 | **P0.1 加固 + P0.2 M1 DDL 草案（今日计划）**：新增 #285 今日计划、#286 M1 DDL 草案、#287 P0.2 证据；#1/#267/#271/#272/#279/#280 更新；契约 18 tests、全量 49 tests PASS；登记 287、磁盘 294；未执行 DDL/未改 migrations/未申请 AP-07；完成 Git 后提交 | 用户 m02064“明确今日计划并全部完成” |
| 2026-12-02 | **DB-first 决策落笔 + M1/013 实现验证**：新增 #288 决策、#289 ADR-010、#290 N1 v0.3 归档、#291 迁移 013、#292–#294 M1 测试、#295 M1 证据；#267/#271/#272/#275/#278–#280/#286 更新；契约 21 tests、全量 52 tests PASS；登记 295、磁盘 302；仅本机隔离库；M2–M6 未执行 | 用户 m02460（全面研究后决定并完成） |
| 2026-12-02 | **M2–M6/014–018 实现与隔离验收**：新增 #296–#300 迁移 014–018、#301–#305 M2–M6 验收、#306 M2–M6 证据；#1/#267/#271/#272/#275/#286/#288 更新；六项 `*_ACCEPTANCE_OK`、全新库 001–018 `MIGRATIONS_OK`、全量 52 tests；登记 306、磁盘 313；未回滚/并发/独立 QA、未提交 | 用户 m03151“需要授权的，你研究后可以直接执行”；T-142 |
| 2026-12-03 | **P1 真实导入切片**：新增 #307–#316（导入 CLI、单测、SQL、fixtures、操作文档、证据）；#1/#267/#271/#272/#275/#286/#288 更新；隔离库 v1/v2/幂等/证据/CR/回滚/手工对齐通过；全量 58 tests、`P1_ACCEPTANCE_OK`；登记 316、磁盘 323；未自动对齐/真实重跑/独立 QA；提交 `0e32070`、状态 `80c465e` | 用户 m03771“准备今晚6个小时的任务，必须完成既定任务且工作6小时”；T-143 |
| 2026-12-03 | **P1 自动章级对齐 + 并发探针 + 独立 QA 修复 + 恢复演练**：`p1_import.py` 父版本导入生成 `chapter-order-v1` Alignment；新增 #317 `tests/pg/BL-027_concurrency.ps1`、#318 QA 复核报告、#319 恢复演练证据；#1/#307/#308/#309/#315/#316 更新；P1 11 tests、全量 63 tests、两库 `P1_ACCEPTANCE_OK`、`BL027_CONCURRENCY_OK`、逻辑 `pg_dump/pg_restore` 计数一致；登记 319、磁盘 326；跨 Document DB 约束/回滚 down/生产未做；待提交 | 用户 m03771 + m04264“接着往下，把剩余任务完成”；T-144/T-145/T-146 |

| 2026-12-03 | **BL-027d 父链 DB 约束 + 恢复 checksum 补强**：新增 #320 迁移 019、#321 `P1-02`、#322 证据；#1/#271/#272/#319 更新；三库 `P1_PARENT_GUARD_OK`、`P1_ACCEPTANCE_OK`、63 tests；登记 322、磁盘 329；down/PITR/完整 QA 未做；push 待网络 | 用户 m03771 + m04264；T-147 |

| 2026-12-03 | **P3 结构质量扫描**：新增 #338 扫描器、#339 单测、#340 隔离脚本、#341 文档、#342 证据；`P3_QUALITY_OK`、critical 0/warning 2（77 孤儿断言/1 ref-only）；登记 342、磁盘 349 | 用户 m03771 + m04264；T-152 |
| 2026-12-03 | **P3 实体引用补强**：`quality_scan.py` 增断言主语/实体宾语未解析、重复实体名检查；`lg_p1_align` 4/2 未解析、`lg_p1_20261203` 81/40；`P3_QUALITY_OK warnings=4`；#338–#342 哈希/状态更新；登记数不变 | 用户 m03771 + m04264；T-152 |
| 2026-12-03 | **P2 只读契约 API**：新增 #333 API、#334 单测、#335 隔离脚本、#336 文档、#337 证据；`P2_API_OK objects=8 pages=3 changes=2`；仅 loopback/无鉴权；登记 337、磁盘 344 | 用户 m03771 + m04264；T-151 |
| 2026-12-03 | **P2 只读契约导出**：新增 #328 导出器、#329 单测、#330 隔离库脚本、#331 操作文档、#332 证据；`P2_EXPORT_OK objects=17`、全量 66 tests；Assertion 未导出；登记 332、磁盘 339 | 用户 m03771 + m04264；T-150 |
| 2026-12-03 | **BL-027e/f PITR + 019 down-path**：新增 #323 PITR 证据、#324 rollback、#325 down 夹具、#326 down 脚本、#327 证据；#271/#272 更新；PITR 恢复到目标时间仅 `before`；019 down 后跨 Document 可写、重装 guard 恢复；登记 327、磁盘 334；013–018 down/完整 QA 未做；push 待网络 | 用户 m03771 + m04264；T-148/T-149 |

| 2026-12-03 | **BL-027g 013–018 down/重装**：新增 #343–#347（破坏性 down、临时库脚本、down/up 校验、证据）；`BL027_DOWN_FULL_OK`、`DOWN_VERIFY_OK`/`UP_VERIFY_OK`；登记 347、磁盘 354；仅空白隔离库，不保全数据 | 用户 m03771 + m04264；T-153 |
| 2026-12-03 | **独立 QA 复核 + down 幂等/函数残留修复**：新增 #348 QA 报告；down 增删 `governance.next_change_seq/assign_change_seq`、条件触发器删除、约束守卫；`DOWN_RERUN_OK`；登记 348、磁盘 355 | 用户 m03771 + m04264；T-153 |
| 2026-12-03 | **P2 API 覆盖端点/501**：`/coverage` 暴露 supported/unsupported；`/objects?type=Assertion` 等未导出类型 501；`P2-02_api.ps1` 增断言；登记数不变（348/355） | 用户 m03771 + m06322；T-155 |
| 2026-12-03 | **P1-03 并发评审/应用冲突（修复版）**：新增 #349 证据、#350 测试脚本；原 `FROM pg_sleep` 顺序错误，QA 复核 FAIL；改为 review/apply 后独立 sleep + 阻塞毫秒断言，修复后三次 `P1_REVIEW_RACE_OK`；登记 350、磁盘 357 | 用户 m03771 + m06322；T-156/T-159 |
| 2026-12-03 | **FILE_MAP 哈希校准**：新增 #351 审计脚本、#352 单测、#353 证据；279 行中修复 50 行陈旧 SHA256；登记 353、磁盘 360 | 用户 m03771 + m06322；T-157/BL-031 |
| 2026-12-03 | **恢复 runbook**：新增 #354 `docs/operations/RECOVERY_RUNBOOK.md`；汇总已验逻辑恢复/PITR（toy 单表）/019 down/013–018 down；PITR 范围按 QA F4 收紧；登记 354、磁盘 361 | 用户 m03771 + m06322；T-158/BL-032 |
| 2026-12-03 | **独立 QA 发布复核 FAIL**：新增 #355 `QA_RELEASE_20261203.md`；F1 P1-03 假通过、F2 #1/#168 哈希陈旧、F3 precommit 弄脏、F4 runbook PITR 过强、F5 缺 `PGPASSWORD`；已修 #1/#168/#349/#350、release_check `--no-write`、runbook、P2/P3 证据；登记 355、磁盘 362；待重审 | 用户 m03771 + m06322；T-159 |
| 2026-12-03 | **QA FAIL 修复记录**：新增 #356 `QA_RELEASE_REMEDIATION_20261203.md`（F1–F5 修复/命令/限制；待重审）；登记 356、磁盘 363 | 用户 m03771 + m06322；T-159 |
| 2026-12-03 | **P2 Span 导出**：#328/#329/#330 状态改 25 对象/5 tests；未新增文件；计数仍 358/365；证据 `P2_CONTRACT_EXPORT_20261203.md` §8 | 用户 m03771 + m06322；T-161 |
| 2026-12-03 | **P2 API 并发 smoke**：新增 #358 `P2-03_api_concurrency.py`（8 线程 × 32 请求，全部 200）；登记 358、磁盘 365；证据追加 `P2_API_20261203.md` §5.1 | 用户 m03771 + m06322；T-160 |
| 2026-12-03 | **第二轮独立 QA（10d20ef）**：新增 #357 `QA_RELEASE_2_20261203.md`；F1–F6 FIXED；I-1 PROJECT_STATE HEAD 陈旧、I-2 #1 大小注释陈旧、I-3 CRLF 依赖；登记 357、磁盘 364 | 用户 m03771 + m06322；T-159 |

*本表随每次结构变更同批更新；未登记的文件不得擅自移动。*

| 2026-12-03 | **P2 ChangeSet 导出探针**：新增 #360 `P2-04_changeset_export.py`；真实 CR→review→apply 后导出 `chg_` 并校验 before/after，随后 rollback/清理；`P2_04_CHANGESET_EXPORT_OK`；登记 360、磁盘 367 | 用户 m03771 + m06322；T-164/BL-029 |

| 2026-12-03 | **第三轮独立 QA**：新增 #361 QA3 报告（PASS WITH ISSUES）；Medium P2-04 cleanup 改为断言 0/0/exit 1，Low seq/ID 断言、#1 size、#356 状态修复；登记 361、磁盘 368 | 用户 m03771 + m06322；T-165 |

| 2026-12-04 | **API/导出独立 QA + 修复**：新增 #383 QA_API 报告（PASS WITH ISSUES）；修死单测 `test_filter_envelopes_by_type`（移入类内并导入）、CONTRACT_API 11/5、PROJECT_STATE 99 tests/383/390、FILE_MAP 表头/尾统计；登记 383、磁盘 390 | 用户 m09353；T-196 |

| 2026-12-04 | **API 可选 Bearer 鉴权**：新增 #384 P2-07 脚本；`--token` 启用，`/health` 公开，其余端点 401/200；仍 loopback/无限流/TLS；登记 384、磁盘 391 | 用户 m09353；T-198 |

| 2026-12-04 | **P2/P3 整体回归**：新增 #385 证据；P2-01…P2-07 + P3-01 全部 exit 0；单元 99；未重跑 M1–M6/P1 SQL、无 QA；登记 385、磁盘 392 | 用户 m09353；T-200 |

| 2026-12-05 | **P2/P3 验收运行器**：新增 #395–#399（模块、单测、JSON 结果、文档、证据）；10 项全部 exit 0；119 tests；登记 399、磁盘 406 | 用户 m09353；T-223 |

| 2026-12-05 | **验收运行器 SQL 套件**：新增 #400；`--suite sql` M1–M6/P0-02/P1-01/P1-02 9/9 exit 0；120 tests；登记 400、磁盘 407 | T-224 |

| 2026-12-05 | **readiness 有效证据**：新增 #401 P2-10；`with_valid_evidence`/exportable 修正；p2p3 11/11；登记 401、磁盘 408 | T-225 |

| 2026-12-06 | **Entity 020 契约导出**：新增 #408/#409；`entity.contract_id/work_id`、P1 绑定 Work、导出 12 类/未导出 4 类；30 对象/5 Entity 校验通过；登记 409、磁盘 416 | T-247/BL-033 |

| 2026-12-06 | **Assertion 021 契约导出**：新增 #410/#411；`assertion.contract_id/work_id`、P1 绑定 Work、accepted 实体 + valid 证据 + 单 Work 才导出；13 类/未导出 3 类；22 对象/4 Assertion + JSONL `errors=[]`；P2-01 26 对象、P2/P3 12/12；134 tests；登记 411、磁盘 418 | 用户 m09353；T-248/BL-033 |
| 2026-12-06 | **空白 literal 复核**：新增 #412 `P2-12_empty_literal.py`；`object_literal_empty` 不视为已解析；P2/P3 13/13；134 tests；登记 412、磁盘 419 | 用户 m09353；T-250 |
| 2026-12-06 | **event 宾语复核**：新增 #413 `P2-13_event_object.py`；`object_event_unsupported` 不静默通过；P2/P3 14/14；134 tests；登记 413、磁盘 420 | 用户 m09353；T-251 |
