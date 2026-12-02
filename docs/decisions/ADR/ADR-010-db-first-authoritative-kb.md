# ADR-010 — DB-first 唯一权威知识库与可选读者视图

| 项 | 值 |
|---|---|
| 状态 | **`Accepted`**（用户 2026-12-02 授权 Lead 决策并落笔；`docs/decisions/DB_KB_DECISIONS_20261202.md`） |
| 日期 | 2026-12-02 |
| 决策者 | 首席工程代理（Lead），依据用户 2026-12-02 指令；最终批准权=用户 |
| 关联 | N1 v0.4.0；ADR-007（被修订）；ADR-008（被替代）；ADR-001/003/004/005/006/009；`DB_KB_DIRECTION_20261130.md` |
| 审批 | G-02/G-03 已按 2026-12-02 用户授权关闭；本 ADR 不授权生产连接或 M2–M6 |

## 1. 背景与问题

2026-11-30 用户确认产品目标为：**可维护更新（长期：可记录版本）的长文本知识库，以及基于该知识库、可供 AI 理解和使用的接口**。读者优先/RKS 从产品目标降为可选能力（实现与数据保留）。

现有基线存在两处冲突：

1. **ADR-007** 把 PostgreSQL 表述为“候选权威存储方向”，与“PG 唯一权威”不一致；
2. **ADR-008** 把“读者优先 + RKS/防剧透”作为架构语义与验收基线，与当前目标不一致。

若只靠草案文档覆盖，会造成“文档方向已变、ADR 仍为 Accepted”的权威冲突。需要正式修订/替代，而不是改写历史正文。

## 2. 决策

### 2.1 PostgreSQL 唯一权威（修订 ADR-007 §2.3）

知识、证据、版本、变更、审核以 PostgreSQL 为**唯一权威事实源**。JSON/JSONL/文件只作导入、导出、缓存或展示，不得成为第二事实源。ADR-007 的其余决策（领域自研、基础设施复用、模块边界）继续有效；仅“候选权威”表述由本 ADR 修订。

### 2.2 读者优先/RKS 可选化（替代 ADR-008）

- 读者优先不再是产品目标或验收标准；
- RKS/防剧透的实现、测试、数据与历史文档**保留**，标注为可选能力（P4，按需解冻）；
- 不因方向调整删除 RKS/防剧透代码、测试、数据；
- 新验收由 `docs/plans/KB_ACCEPTANCE_PLAN.md` 的 P0–P2 承接。

### 2.3 四层版本与变更闭环

必须可追溯：

| 层 | 对象 | 规则 |
|---|---|---|
| L1 原文 | SourceVersion | 不可变；修改=新版本；parent 链 |
| L2 抽取 | ExtractionRun | 不可变；记录 prompt/schema/参数 |
| L3 知识 | Entity/Assertion/Event/Interpretation/Alignment | 稳定 ID + revision；逻辑变更留 ChangeSet |
| L4 库结构 | Migration | 追加式；schema 版本可追溯 |

权威写入只能经 `ChangeRequest → ReviewDecision → ChangeSet`；所有变更保留 `before/after`、可审计、可回滚；旧版保留，不静默覆盖。

### 2.4 契约优先

AI 消费以数据契约（对象/稳定 ID/证据引用/版本/游标）为先；传输形态后定；契约评审通过前不进入迁移实现。契约 v1.0.0 已按 `DB_KB_DECISIONS_20261202.md` 冻结。

### 2.5 实施边界

- 本 ADR 不授权任何 DDL/迁移/依赖/生产连接；
- schema 变更须 G-05/AP-07；2026-12-02 仅批准 M1/013 在本机隔离集群执行；
- 工作区外原文与密钥保持在仓库外；
- M2–M6、P1–P5 仍需阶段批准。

## 3. 后果

**正面：**

- 产品目标、数据权威、验收口径一致；
- 版本/纠错/契约有明确基线；
- 避免“文档方向已变但 ADR 未变”的决策冲突；
- 保留历史与 RKS 投资，不破坏既有证据。

**成本/风险：**

- 需同步 N1/ADR 索引、文档引用与验收计划；
- P0 契约与迁移工作量增加；
- 若只有“DB 优先”而无契约/版本，可能退化为只做 schema——由 G-04 与 P0/P1 验收约束；
- 读者视图长期维护成本需控制，默认不投入。

**回滚：**

- ADR-010 转 `Superseded`，恢复 ADR-008 与 ADR-007 原文的效力；需用户重新裁定方向；
- 已执行的 M1 迁移按 `013_work_document_version_rollback.sql` 回滚；不得删除既有表/历史数据。

## 4. 备选方案

| 方案 | 结论 |
|---|---|
| A 直接改写 ADR-007/008 正文 | 拒绝：破坏历史决策记录，不可审计 |
| B 新建 ADR-010 替代/修订（本 ADR） | **采纳**：保留历史，状态关系清晰 |
| C 保持旧 ADR 不动，仅靠草案文档 | 拒绝：权威冲突，违反协议 §2/§10 |

## 5. 实施与证据

- N1 v0.4.0：`docs/product/N1_PRODUCT_REQUIREMENTS.md`（v0.3 应用版保留为 `N1_PRODUCT_REQUIREMENTS_v0.3_applied.md`）；
- 决策记录：`docs/decisions/DB_KB_DECISIONS_20261202.md`；
- 契约：`docs/contracts/KNOWLEDGE_CONTRACT.md` v1.0.0 + `KB_CONTRACT_SCHEMA.json`；
- 迁移：`migrations/013_work_document_version.sql`（本机隔离验证）；
- 验收：`docs/plans/KB_ACCEPTANCE_PLAN.md` P0/P1；M1 证据 `artifacts/evidence/DB_FIRST/M1_20261202.md`。

## 6. 状态变更

| 对象 | 变更 |
|---|---|
| ADR-007 | 状态保持 `Accepted`，增加 `Amended by ADR-010`；§2.3 以本 ADR 为准 |
| ADR-008 | 状态改为 `Superseded by ADR-010`；正文保留 |
| `docs/decisions/ADR/README.md` | 增加 ADR-010；更新 007/008 状态 |
| `DECISIONS.md` | 新增本 ADR 批准记录；关闭 G-01/G-02/G-03 |
| `PROJECT_STATE.md` | §9.1/§10 同步；不再把“待提案”列为阻塞 |
