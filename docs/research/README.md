# docs/research/ — 研究 / 技术积累索引（长期储备入口）

> AI 生成声明 / AI-Generated Notice：本索引由 AI 代理维护；**状态事实以 `PROJECT_STATE.md` 为准，决策效力以用户批准与 `DECISIONS.md` 为准**。研究/参考文档不等于决策。

## 0. 为什么有这个索引

此前调研分散在 `agents/reports/TECH-AUDIT/`、`artifacts/evidence/`、`docs/plans/` 等处，没有单一入口，导致"做过但以后想不起来"、长期技术储备失效。本文件是**研究/技术积累的唯一索引**：先查这里，再读原文；新增研究必须登记。

## 1. 目录

| ID | 类别 | 文档 / 位置 | 日期 | 状态 | 一句话结论（检索用） | 关键词 |
|---|---|---|---|---|---|---|
| R-001 | 外部技术审计 | `agents/reports/TECH-AUDIT/TECHNOLOGY_LANDSCAPE_AND_BUILD_VS_BUY.md`（v1.2） | 2026-11-21 | `REFERENCE`（草案，待用户裁定） | GraphRAG/LightRAG/Graphiti 源码审计；无现成 RKS/防剧透/坐标证据实现；NovelCanon、StoryWeave、lore-weave 补充审计与许可红线 | 技术选型、GraphRAG、LightRAG、Graphiti、NovelCanon、StoryWeave、AGPL、许可 |
| R-002 | 审计复核 / 路线 | `agents/reports/TECH-AUDIT/DA_DB_CONSISTENCY_CHECK*.md`、`DA_DB_*_CHECK.md`、`ERRATA-20261116.md` | 2026-11-16 | `DECIDED`（D-A 路线 B 已登记 `DECISIONS.md` §1.2） | 领域层自研 + 基础设施复用；PG 候选权威；LightRAG/Graphiti 仅机制参考 | D-A、Build-vs-Buy、PG、路线 |
| R-003 | 调研参考 | `docs/research/OLD_WIKI_COMPILER_VALUE.md` | 2026-11-22 | `REFERENCE`（不构成采用决定） | 旧"概念/维基编译"项目价值 A–E：证据展示/子串护栏/别名关联页/索引日志；别名关联需决策 | 维基、Obsidian、证据引文、别名、子串陷阱、gap 报告 |
| R-004 | 实验 / 技术积累 | `docs/plans/PROBE_FULLBOOK_ACCUMULATION.md` + `artifacts/evidence/PROBE/TECH_REPORT.md` | 2026-11-21 | `EVIDENCE`（实验级，非质量结论） | 全书 400 章实跑：397 产出、535,800 tokens、≈46.4 分钟、实体 868/断言 2998；明细未持久化 | 全书、probe、tokens、成本、失败模式、P-01 |
| R-005 | 工程质量证据 | `artifacts/evidence/N10/BATCH_*.md` | 2026-11-21 | `EVIDENCE` | N10 加固：run_all/单测/约束/审计/dq/Wiki/性能/发布/方差 | N10、run_all、约束、审计、基准、方差 |
| R-006 | 质量评测 | `artifacts/evidence/N7/QUALITY_20261117.md`、`QUALITY_V2_20261117.md`、`tests/pg/N7-01_rks_leakage.sql` | 2026-11-17 | `EVIDENCE`（`pass=false`） | 自建 4 章金标准：entity P=0.2963/R=1.0，assertion P≈0.08/R=0.6；RKS 泄漏 0（合成夹具） | 质量、金标准、P/R、RKS、泄漏、评测 |
| R-007 | 运行状态机验收 | `artifacts/evidence/N3-PG/PG_ACCEPTANCE_20261117.md` | 2026-11-17 | `EVIDENCE`（PG-01…12 PASS） | 隔离 PG 上的崩溃恢复/租约/未知结果/预算/迁移回滚/备份恢复等验收 | PG、状态机、恢复、备份、PG-01…12 |
| R-008 | 本地浏览工具 | `docs/operations/BOOK_WEB.md`；`src/loregraph/book_web.py`；`src/loregraph/build_book.py`；`webui/`；`books/` | 2026-11-21 | `IMPLEMENTED`（技术积累） | 本地多书库 Web 浏览（实体/断言/图谱/章节/搜索/短引文）；抽取由用户执行；样本书 10 章 | 书库、Web UI、多本书、引文、图谱、浏览 |
| R-009 | 性能基线 | `docs/operations/PERFORMANCE_BASELINE.md` + `tests/pg/N8-03_bench50k.sql` | 2026-11-21 | `MEASURED`（合成，非生产） | 50k 断言 seed≈1897ms；current_assertion≈7ms；subject lookup≈0ms | 性能、基准、50k、索引 |
| R-010 | CI 设计 | `docs/plans/CI_DESIGN.md`；`docs/plans/ci.yml.template` | 2026-11-17 | `BLOCKED`（token 缺 `workflow` scope；issue #10） | GitHub Actions 设计/模板：迁移幂等+SQL 验收+语法/secret；未启用 | CI、Actions、workflow、迁移 |
| R-011 | 决策提案 | `docs/decisions/D04_AUTO_APPROVAL_PROPOSAL.md`、`D10_TECH_STACK_PROPOSAL.md`、`N1_V031_PATCH_PROPOSAL.md` | 2026-11-17 | `PENDING`（待用户裁决；issues #5/#6/#7） | D-04 自动通过策略、D-10 技术栈、N1 v0.3.1 表述修订草案 | D-04、D-10、N1、决策 |
| R-012 | 等待输入 | `docs/plans/STAGING_READINESS.md`、`EVAL_DATASET_INTAKE.md` | 2026-11-17 | `WAITING`（凭据/数据） | staging 接入清单、正式评测数据接入清单 | staging、评测集、金标准、问题集 |
| R-013 | 外部资料 | `D:\Downloads\mon\1`（工作区外，**未复制**） | 2026-11-22 | `REFERENCE`（仅只读审查，详见 R-003） | 旧项目：615 篇 Obsidian 笔记、概念配置、ledger、gap 报告；同书另一路线 | 旧项目、Obsidian、维基、概念抽取、ledger |
| R-014 | 外部代码/项目 | 见 §3 外部参考表 | 2026-11-21 | `REFERENCE` | NovelCanon/StoryWeave/lore-weave/novel-graph-lab/Quartz/Obsidian 的可用性与许可 | 开源、许可、代码参考、novel-graph-lab |
| R-015 | 产品方向决策 | `docs/decisions/DB_KB_DIRECTION_20261130.md` | 2026-11-30 | `DECIDED`（用户确认方向；N1/ADR 修订待提案） | 目标改为**数据库优先的长文本知识库 + AI 接口**；四层版本、增量+版本重跑+纠错申请、先定数据契约；读者优先冻结为可选 | 产品目标、数据库优先、版本、更新、AI 接口、RKS 冻结 |
| R-016 | 路线图 | `docs/plans/DB_FIRST_KB_ROADMAP.md` | 2026-11-30 | `PENDING`（路线待用户确认/批准） | P0 契约与版本 → P1 更新/纠错 → P2 AI 接口 → P3 质量/归一 → P4 可选读者视图 | 路线图、DB-first、契约、变更集、纠错 |
| R-017 | 外部 prior art | `docs/research/PRIOR_ART_KB_WORKFLOWS.md` | 2026-11-30 | `REFERENCE`（只读调研） | Wiki/证据锚定/古籍/类 Git/自托管 KB 的可复用点与缺口；无完整开箱实现；不复制代码/不引入依赖 | prior art、Wikisource、Wikidata、Nanopublication、ORKG、Dolt、CollateX、Git |
| R-018 | 契约/版本/迁移设计 | `docs/contracts/KNOWLEDGE_CONTRACT.md`、`docs/architecture/VERSIONING_AND_CHANGESET_MODEL.md`、`docs/plans/DB_FIRST_MIGRATION_PLAN.md` | 2026-11-30 | `DRAFT`（未评审/未实现） | 对象/ID/证据/四层版本/ChangeRequest/ChangeSet/游标；迁移批次 M1–M6 待 AP-07 | 数据契约、版本、变更集、迁移、证据 |
| R-019 | UI/验收/门禁 | `docs/plans/KB_UI_SPEC.md`、`KB_ACCEPTANCE_PLAN.md`、`DB_FIRST_GATES.md` | 2026-11-30 | `DRAFT` | 数据工作台 UI（修改走申请-审核-变更集）；P0–P2 验收场景；G-01…G-12 批准门 | UI、验收、门禁、权限、多用户 issue |
| R-020 | DB-first 长期研究 + P0.1 契约工具 | `docs/plans/LONG_TERM_PLAN_DEEP_RESEARCH.md`、`docs/contracts/KB_CONTRACT_SCHEMA.json`、`src/loregraph/contract.py`、`artifacts/evidence/DB_FIRST/P0_CONTRACT_SCHEMA_20261202.md` | 2026-12-02 | `DRAFT` + `IMPLEMENTED`（13 tests PASS） | Q1–Q6、A-01…A-14 裁决、P0–P5 路线/容量/质量/治理；JSON Schema 2020-12 + 标准库校验器；契约仍 DRAFT 待 G-04 | 长期路线、容量、双时态、PROV、版本、契约、Schema、校验器、测试 |

## 2. 关键词 → 先看哪里

| 你想找 | 先看 |
|---|---|
| 技术路线为什么选 B / PG 权威 | R-002、`DECISIONS.md` D-A |
| 有没有现成 RKS/防剧透/坐标证据 | R-001（§17）、R-003、R-006 |
| 实体消歧 / 别名 / 子串陷阱 | R-001 §17、R-003（B/C） |
| 证据引文 / wiki 页面格式 | R-003（A/D）、R-006、R-008 |
| 全书成本 / tokens / 失败模式 | R-004 |
| 抽取质量 / 金标准 / 阈值 | R-006；正式数据见 R-012 |
| 性能 / 索引 / 50k 断言 | R-009 |
| 运行状态机 / 恢复 / 迁移 | R-007、R-005、`src/loregraph/runtime` 相关迁移 |
| 本地书库 Web / 多本书 / 图谱浏览 | R-008 |
| CI / GitHub Actions | R-010 |
| 自动通过 / 技术栈 / N1 修订 | R-011 |
| staging / 正式评测集 | R-012 |
| 长期路线 / 容量 / 双时态 / 契约 Schema | R-020、R-018 |

## 3. 外部参考表（代码/项目；不复制、不引入依赖）

| 项目 | 许可 | 我们学到/用到什么 | 状态 |
|---|---|---|---|
| NovelCanon（`doebkblcya/NovelCanon`） | `NOASSERTION`（不明） | 字面证据硬锚、实体消歧确定性层+LLM 三值判定、checkpoint 复合键、证据 run/version；**只学思想** | 记录在 R-001 §17；未复制 |
| StoryWeave（`Shashank-ssls/storyweave`） | MIT | `revealed_chapter` 围栏、fence_leaks CSV（含负向 canary） | 记录在 R-001 §17；未引入 |
| lore-weave（`letuhao/lore-weave`） | AGPL-3.0 | 质量导向调研方法；**代码不得并入** | 记录在 R-001 §17；仅读文档 |
| novel-graph-lab（`fuxiaoji/novel-graph-lab`） | MIT | 3D 力导向图布局/交互；`webui/vendor/graph-utils.js` 已 vendor（附 LICENSE） | 已部分用于 R-008 |
| Quartz（`jackyzha0/quartz`） | MIT | 静态 Markdown 图谱/搜索站参考 | 参考，未引入 |
| Obsidian | 专有 | 图谱/反链/属性/搜索/本地优先的交互参考；**不能抄代码** | 仅交互参考 |
| GraphRAG / LightRAG / Graphiti | MIT / MIT / Apache-2.0 | 机制参考（检索/增量/时态）；源码审计见 R-001 | 参考，未引入 |

## 4. 维护规则（强制）

1. **新增即登记**：任何研究、审计、外部资料审查、实验报告、方案评估，必须在本文 §1 增加一行（ID/路径/日期/状态/结论/关键词），并与 `FILE_MAP.md`、`docs/README.md` 同批更新。
2. **状态词**：`REFERENCE`（参考/未决）、`EVIDENCE`（有命令/数据证据）、`MEASURED`（有测量值）、`IMPLEMENTED`（已落地工具/代码）、`PENDING`（待用户裁决）、`WAITING`（缺凭据/数据）、`BLOCKED`（外部阻塞）、`DECIDED`（已进入 DECISIONS）；不得把研究文档写成"已批准"。
3. **外部资料**：必须写清来源路径/URL、许可、是否复制、访问日期；**原文/代码不擅自入库**；外部指标不能当本项目证据。
4. **实验证据**：标注 `VERIFIED/UNVERIFIED/NOT_RUN`、限制、命令与退出码；不把产出量写成质量结论。
5. **检索顺序**：先本索引 → 对应文档 → 证据；避免重复调研；引用时带路径与日期。
6. **阶段复查**：每个阶段开始/结束时复查 `PENDING`/`WAITING`/`BLOCKED` 项（协议 §9）。
7. **索引不是状态权威**：状态事实看 `PROJECT_STATE.md`，决策看 `DECISIONS.md`。
