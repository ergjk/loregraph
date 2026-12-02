# docs/decisions/ADR/ — ADR 正文索引

| 项 | 值 |
|---|---|
| 状态 | 目录与模板已建（S2）；**N2-10 产出 9 份 ADR（001…009）**；**2026-12-02 新增 ADR-010**；仅 `Accepted` 才是基线（007 Amended、008 Superseded） |
| 命名 | `ADR-NNN-<kebab-title>.md`（NNN 三位递增，不复用） |
| 模板 | [ADR-000-template.md](ADR-000-template.md) |

## 1. ADR 列表

| 编号 | 标题 | 状态 | 日期 | 关联 |
|---|---|---|---|---|
| [ADR-001](ADR-001-domain-concepts-candidate-canonical.md) | 领域模型三概念分离与候选/权威写入契约 | `Accepted` | 2026-11-17 | N2-01/02；D-01/02/04 |
| [ADR-002](ADR-002-unified-assertion-controlled-predicates.md) | 统一 Assertion 模型与受控谓词 | `Accepted` | 2026-11-17 | N2-02；D-02 |
| [ADR-003](ADR-003-evidence-provenance-immutable-versions.md) | 双层证据追溯与不可变原文版本 | `Accepted` | 2026-11-17 | N2-03；D-03 |
| [ADR-004](ADR-004-layered-candidate-canonical-governance.md) | 分层候选/权威治理 | `Accepted` | 2026-11-17 | N2-01/06；D-04 |
| [ADR-005](ADR-005-reimplement-runtime-pg-acceptance.md) | 重实现运行状态机与真实 PG 验收 | `Accepted` | 2026-11-17 | N2-09；D-05；D1–D14 |
| [ADR-006](ADR-006-modular-monolith-boundaries.md) | 模块化单体与模块边界 | `Accepted` | 2026-11-17 | N2-05；R-07 |
| [ADR-007](ADR-007-hybrid-route-pg-candidate.md) | 技术路线 B 与 PG 候选权威存储 | `Accepted`；**Amended by ADR-010** | 2026-11-17 | D-A；N2-08 |
| [ADR-008](ADR-008-reader-first-rks-spoiler-semantics.md) | 读者优先与 RKS/防剧透领域语义 | `Superseded by ADR-010` | 2026-11-17 | D-B；N2-04 |
| [ADR-009](ADR-009-blueprint-layering-version-governance.md) | Blueprint 分层与版本治理 | `Accepted` | 2026-11-17 | D-01；N2-02/08 |
| [ADR-010](ADR-010-db-first-authoritative-kb.md) | DB-first 唯一权威知识库与可选读者视图 | `Accepted` | 2026-12-02 | 用户 2026-12-02；N1 v0.4.0 |

## 2. 状态词

`Proposed` ｜ `Accepted`（用户已批准）｜ `Rejected` ｜ `Superseded by ADR-NNN` ｜ `Deprecated`

## 3. 规则

- 只有 **Accepted** 的 ADR 才是架构基线；`Proposed` 不得当作已批准事实。
- 与 `PROJECT_STATE.md` 冲突时：状态事实以状态文件为准，决策效力以用户批准记录 + 本目录 Accepted ADR 为准；冲突须上报。
- 新增后同批更新：本 README、根 `DECISIONS.md`、根 `FILE_MAP.md`。
