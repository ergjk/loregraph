# docs/ — 项目文档区索引

| 项 | 值 |
|---|---|
| 性质 | 文档区索引（人类可读文档的存放约定）；**状态权威仍为根 `PROJECT_STATE.md`** |
| 建立 | S2（2026-10-31，用户授权） |
| 维护 | 首席工程代理；新增/移动文档须同批更新根 `FILE_MAP.md` 与本索引 |

## 1. 目录

| 目录 | 用途 | 当前状态 |
|---|---|---|
| `docs/product/` | 产品章程、需求、术语、场景 | **N1 交付**（当前仅索引） |
| `docs/architecture/` | 系统架构、领域模型、数据架构、架构索引 | 索引已建；正文：既有草案在根，基线待 N2 |
| `docs/decisions/` | ADR 正文（`ADR/`） | 模板与索引已建；正文待 N2 起 |
| `docs/plans/` | 主计划、路线图、Harness 方案索引 | 索引已建；正文暂在根（迁移冻结） |
| `docs/operations/` | 代理操作规范、交接、协议变更、门禁 | 索引 + 交接模板 + 协议变更已建 |
| `docs/contracts/` | 知识库数据契约（对象/ID/证据/版本/变更集/游标） | **已建**：`KNOWLEDGE_CONTRACT.md`（v0 草案） |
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
5. 已批准 ADR/架构基线（当前尚无，待 N2）
6. 草案/提案/执行安排
7. Legacy 只读资料

> 冲突处理：记录冲突并上报，不静默合并（协议 §2）。
