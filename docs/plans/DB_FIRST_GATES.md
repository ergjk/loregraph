# DB-first 前期门禁与批准清单（Gates）

> AI 生成声明 / AI-Generated Notice：本文列出进入实现前必须获得的批准/前置条件；**未批准项不得执行**。状态事实以 `PROJECT_STATE.md` 为准。

## 1. 门禁清单

| ID | 事项 | 类型 | 负责/批准 | 状态 | 阻塞什么 |
|---|---|---|---|---|---|
| G-01 | **N1 产品基线修订**：目标改为"可维护/可版本长文本知识库 + AI 接口"，读者优先降为可选 | 产品决策 | 用户 | **APPROVED（2026-12-02）**；N1 v0.4.0 已应用 | 已解除 |
| G-02 | **ADR-008 修订/替代**：读者优先/RKS 降级为可选 | 架构决策 | 用户 | **APPROVED（2026-12-02）**；ADR-010 替代 ADR-008 | 已解除 |
| G-03 | **ADR-007 修订**：PG 从"候选权威"改为"唯一权威" | 架构决策 | 用户 | **APPROVED（2026-12-02）**；ADR-010 修订 ADR-007 | 已解除 |
| G-04 | **契约 v0 评审**：对象/ID/证据/版本/变更集/游标 | 设计评审 | 用户 + Lead | **FROZEN v1.0.0（2026-12-02）**；D-C01…D-C05 已裁定；G-09 独立复核仍缺 | 已解除（P0 工具与 M1） |
| G-05 | **AP-07 schema/迁移批准**：迁移批次 M1–M6 + P1 019 | 高风险操作 | 用户 | **M1–M6 与 019 已按用户 2026-12-02 授权执行（仅本机隔离）；无生产连接；019 down-path、物理 PITR 与 013–018 破坏性 down/重装已验（不保全数据）** | 已解除（隔离范围）；新批次/生产仍需批准 |
| G-06 | **D-04 自动通过边界**：纠错流程中哪些可自动接受 | 决策 | 用户 | **未决** | P1 纠错闭环 |
| G-07 | **依赖/组件复用决策**：Git（已用）、是否引入 Dolt/Wikibase/CollateX/Recogito 等 | 技术决策 | 用户 | **未决** | 复用方案；默认不引入 |
| G-08 | **数据/许可**：原文全文是否入库；引文长度/版权；外部语料许可 | 合规决策 | 用户 | **未决** | 证据存储/展示 |
| G-09 | **QA 独立复核**：当前只有 P1 局部 QA（PASS WITH ISSUES），无完整 QA 角色 | 流程 | 用户/Lead | **局部完成** | 高风险的"QA 验证"表述 |
| G-10 | **CI workflow scope**：GitHub token 缺 `workflow` | 外部阻塞 | 用户 | **BLOCKED** | CI 自动化（issue #10） |
| G-11 | **多人协同范围**：角色/权限/冲突/通知 | 产品范围 | 用户 | **留 issue** | UI/权限实现 |
| G-12 | **正式评测数据**：金标准/问题集/阈值 | 数据 | 用户 | **WAITING** | 质量阶段 P3 |

## 2. 前置顺序（建议）

```
G-01/G-02/G-03（方向合法化）
  → G-04 契约评审
  → G-05 AP-07 迁移批准 → M1…M6
  → G-06 纠错策略
  → G-07/G-08/G-09 并行
  → P2 接口 / P3 质量
```

## 3. 当前可做（无需批准）

- 文档/契约/设计/研究索引（本次已完成）；
- 只读评估（不安装、不连库、不改 schema）；
- 现有隔离验收回归（不新增依赖）；
- **2026-12-02 已批准/冻结**：G-01→N1 v0.4.0；G-02/G-03→ADR-010；G-04→契约 v1.0.0；AP-07-M1→013 迁移（仅本机隔离）。
- **2026-12-02 P0.1 已验证**：`docs/contracts/KB_CONTRACT_SCHEMA.json` + `src/loregraph/contract.py` + 21 项测试 PASS；证据 `artifacts/evidence/DB_FIRST/P0_CONTRACT_SCHEMA_20261202.md`。
- **2026-12-02 M1 已实现并隔离验证**：`migrations/013_work_document_version.sql` + `tests/pg/M1-01.sql`/`M1-02_*`；`MIGRATIONS_OK`、`M1_ACCEPTANCE_OK`、`M1_LEGACY_OK`；未连接生产/staging。
- **2026-12-02 M2–M6 已实现并隔离验证**：`migrations/014`–`018` + `tests/pg/M2-01`–`M6-01`；`MIGRATIONS_OK`、六项 `*_ACCEPTANCE_OK`、全新库 001–018 安装成功；证据 `artifacts/evidence/DB_FIRST/M2_M6_ACCEPTANCE_20261202.md`。
- **2026-12-03 P1 导入切片已隔离验证**：`src/loregraph/p1_import.py` + `tests/pg/P1-01_correction_alignment.sql`；v1/v2、幂等、证据、CR/对齐均通过；另完成父版本自动章级 Alignment 与 `BL-027_concurrency.ps1` 两事务序号探针（`BL027_CONCURRENCY_OK`）；019 父 Document 数据库约束已加；无新表；证据 `artifacts/evidence/DB_FIRST/P1_IMPORT_20261203.md` §11、`BL_027D_PARENT_GUARD_20261203.md`。**未改变 G-06**：导入只写 candidate，自动通过边界仍未决。

## 4. 不可做（未获批准）

- **新迁移批次/生产 DDL**、依赖安装、服务引入、生产连接、数据外发；
- 修改已批准基线/ADR 正文（变更需新 ADR/提案）；
- 以"研究文档"冒充已批准决策。

**状态（2026-12-03）：** G-01…G-04 已批准/冻结；G-05 的 M1–M6 与 019 已在本机隔离执行并验证；P1 导入切片、父版本自动章级对齐、序号并发探针、父 Document DB 约束、019 down-path、物理 PITR、013–018 破坏性 down/重装已验；G-06 自动通过边界仍未决，P1 只写 candidate；G-07/G-08/G-11/G-12 未决/等待；G-09 仅 P1 局部 QA（PASS WITH ISSUES）；G-10 CI scope 仍 BLOCKED；未连接生产/staging。
