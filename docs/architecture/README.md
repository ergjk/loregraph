# docs/architecture/ — 架构文档索引

| 项 | 值 |
|---|---|
| 状态 | 索引已建立（S2）；**当前无已批准架构基线**（N2 才产生）；现有架构文档均为草案/提案 |
| 重要 | 草案/提案不得表述为基线；N2 批准前不得据此开工实现 |

## 1. 现有架构文档（当前在根目录，迁移冻结）

| 文档 | 类型 | 说明 |
|---|---|---|
| `LOREGRAPH_SYSTEM_ARCHITECTURE.md`（根） | **草案** | 系统架构设计参考 |
| `LOREGRAPH_OVERALL_ARCHITECTURE_DRAFT.md`（根） | **草案** | 总体架构设计参考 |
| `N0_NEXT_ARCHITECTURE_PROPOSAL.md`（根） | **提案** | N2 输入（模块边界、数据策略、技术选型建议） |

> 迁移计划：待首次提交批准（DS-D-06/AP-12）后迁入本目录（见 `FILE_MAP.md`）。

## 2. 计划文件（N2）

| 文件 | 内容 | 前置 |
|---|---|---|
| `SYSTEM_ARCHITECTURE.md` | 架构基线（由草案演进，需批准）——**N2-10 架构基线草案 v1.2（`Proposed`）已合并 N2-01…09；已批准（2026-11-17，Accepted）** | N2 + 用户批准 |
| `DOMAIN_MODEL.md` | 领域对象、关系、不变量（Event / Narrative Unit / Reader Knowledge State 分离）——**N2-01/02 定稿 v1.2 已产出（M15b 修订；Accepted（2026-11-17 并入 N2-10 基线））** | N2-00/01a/01/02 |
| `EVIDENCE_AND_PROVENANCE.md` | 原文版本、坐标、指纹、失效检测、证据链——**N2-03 定稿 v1.0 已产出（Accepted（2026-11-17 并入 N2-10 基线））** | N2-01/02/03 |
| `NARRATIVE_MODEL.md` | Event/NarrativeUnit/RKS、三时间轴、揭示边界、防剧透语义——**N2-04 定稿 v1.1 已产出（M15b 修订；待 G1/G2；非基线）** | N2-01/02/03/04 |
| `MODULE_BOUNDARIES.md` | 模块职责/禁止职责/依赖 DAG——**N2-05 定稿 v1.0 已产出（Accepted（2026-11-17 并入 N2-10 基线））** | N2-01…04/05 |
| `DATA_FLOW.md` | 候选→校验→审核→权威→派生数据流、事务/幂等/预算——**N2-06 定稿 v1.1 已产出（M15b 修订；Accepted（2026-11-17 并入 N2-10 基线））** | N2-01…05/06 |
| `INCREMENTAL_UPDATE.md` | 受影响范围、幂等、恢复、冲突——**N2-07 定稿 v1.0 已产出（Accepted（2026-11-17 并入 N2-10 基线））** | N2-03/06/07 |
| `DATA_ARCHITECTURE.md` | 逻辑数据模型、schema 归属、迁移、成本字段（无 DDL）——**N2-08 定稿 v1.1 已产出（M15b 修订；Accepted（2026-11-17 并入 N2-10 基线））** | N2-01…07/08 |
| ADR-001…009 | 关键架构决策（`Proposed`）→ `docs/decisions/ADR/` | N2-10 提案；待 N2-12 |

## 3. 硬约束（来自已批准文档）

1. 三类对象不得合并：**Event** / **Narrative Unit** / **Reader Knowledge State**（Master §1.2；RUL-DOM-01）。
2. 故事时间 ≠ 叙述顺序；读者相信 ≠ 世界事实（RUL-DOM-02）。
3. 模型输出是候选知识，不得未经证据与治理升格（RUL-DOM-03）。
4. 派生视图不得成为第二套权威事实库（RUL-DOM-04）。
5. 部署形态建议为模块化单体（N0 提案 §3，待 N2 批准）。
