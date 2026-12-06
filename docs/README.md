# docs/ — 项目文档区索引

| 项 | 值 |
|---|---|
| 性质 | 文档区索引（人类可读文档的存放约定）；**状态权威仍为根 `PROJECT_STATE.md`** |
| 建立 | S2（2026-10-31，用户授权） |
| 维护 | 首席工程代理；新增/移动文档须同批更新根 `FILE_MAP.md` 与本索引 |

## 1. 目录

| 目录 | 用途 | 当前状态 |
|---|---|---|
| `docs/product/` | 产品章程、需求、术语、场景 | **N1 v0.4.0 已应用（2026-12-02）**；v0.3 已归档 |
| `docs/architecture/` | 系统架构、领域模型、数据架构、架构索引 | 索引已建；N2 基线文档 `Accepted`；DB-first 版本/变更模型 `DRAFT`（M1–M6 已验证） |
| `docs/decisions/` | ADR 正文（`ADR/`） | ADR-001…009 `Accepted`（007/008 已修订/替代）；**ADR-010 `Accepted`**；DB-first 决策 `DB_KB_DECISIONS_20261202.md` |
| `docs/plans/` | 主计划、路线图、Harness 方案索引 | 索引已建；正文暂在根（迁移冻结）；DB-first 路线/迁移/门禁/验收/长期研究已更新；M1–M6 已实现；P1 导入/自动章级对齐/并发探针已验 |
| `docs/operations/` | 代理操作规范、交接、协议变更、门禁、P1 导入、契约导出、恢复 | 索引 + 交接模板 + 协议变更 + `P1_IMPORT.md`（自动对齐/已知缺口）+ `CONTRACT_EXPORT.md`、`ASSERTION_BINDING.md`（P2 只读导出）+ `CONTRACT_API.md`（P2 loopback API）、`ACCEPTANCE_RUNNER.md`（P2/P3 验收入口）+ `QUALITY_SCAN.md`（P3 结构门禁）+ `ENTITY_REVIEW.md`（Assertion 实体复核队列）+ `RECOVERY_RUNBOOK.md`（隔离恢复）+ `SESSION_6H_20261203.md`（6h 会话报告） |
| `docs/contracts/` | 知识库数据契约（对象/ID/证据/版本/变更集/游标） | **v1.0.0 FROZEN（2026-12-02）**：`KNOWLEDGE_CONTRACT.md`、`KB_CONTRACT_SCHEMA.json`、`CONTRACT_V0_REVIEW.md`、`CONTRACT_TEST_MATRIX.md`；契约 26 tests、全量 91 tests；M1–M6/013–018 已隔离验证 |
| `docs/research/` | **研究/技术积累索引**（外部审计、调研参考、实验结论、外部代码参考） | **已建**：`docs/research/README.md`（长期储备入口） |

## 2. 放置规则

1. **根目录**保留：`AGENTS.md`（协议载体，必须根级）、`PROJECT_STATE.md`（状态权威）、`TASKS.md`/`DECISIONS.md`/`BACKLOG.md`（索引）、`ENGINEERING_RULES.md`/`SECURITY_RULES.md`、`README.md`/`FILE_MAP.md`。
2. **证据**放 `artifacts/evidence/<task-id>/`，不放 `docs/`（DS-D-04）。
3. **审计/评估/发布工件**放 `artifacts/{audit,evaluation,releases}/`。
4. **不创建空壳**：占位文件必须写明状态、计划与前置条件；不得以空文件冒充完成。
5. 文档移动需用户批准（当前迁移冻结；见 `FILE_MAP.md` §4）。
6. **研究/评估/外部资料审查**必须登记 `docs/research/README.md`（索引 + 状态 + 关键词），否则视为未完成。

## 3. 权威层级（与 `AGENTS.md` / Master Plan §3 一致）

1. 用户最新明确指令/批准
2. `AGENTS.md`（Part A/B/C）
3. `PROJECT_STATE.md`（状态事实）
4. `LOREGRAPH_NEXT_MASTER_PLAN.md`（产品与治理）
5. 已批准 ADR/架构基线（ADR-001…009 `Accepted`；ADR-007/008 待 DB-first 修订提案批准）
6. 草案/提案/执行安排
7. Legacy 只读资料

> 冲突处理：记录冲突并上报，不静默合并（协议 §2）。
