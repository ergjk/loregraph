# 实现状态映射（设计 → 代码/迁移/测试）

> AI 生成声明 / AI-Generated Notice：AI 代理在用户授权下维护；以 PROJECT_STATE 与代码为准。

| 设计/需求 | 实现位置 | 验证 |
|---|---|---|
| N2 领域模型/O-01…O-20 | `migrations/005_domain.sql`、`006_narrative.sql` | N4-01、N5-01/02 |
| 证据/版本/失效 | `005_domain.sql`（evidence/version_span_map/invalidation） | N4-01、N6_views |
| RKS/揭示边界 | `006_narrative.sql`（lg_project_rks/invalidate） | N5-01 |
| 候选/权威治理 | `005_domain.sql`+`009_constraints`+`010_audit_triggers` | N5-02、N9-01/02 |
| 运行状态机/预算/恢复 | `001_runtime.sql`、`002_runtime_functions.sql`、`003_runtime_guards.sql` | PG-01…12 |
| 数据流/证据锚定抽取 | `src/loregraph/pipeline.py`、`model_extract.py` | N4-02、N4-03、N7 |
| Wiki/搜索/派生 | `004_derived.sql`、`007_wiki.sql`、`011_wiki_detail.sql`、`wiki.py` | N6-02、N10-01 |
| 增量/冲突 | `006_narrative.sql` + 治理 | N5-01/02 |
| 迁移台账 | `008_ledger.sql`、`apply_migrations.ps1` | migrate action |
| 数据质量 | `data_quality.py` | dq action |
| CLI/API | `cli.py`、`db.py`、`config.py` | CLI_TEST_PASS |
| 评测 | `eval.py`、gold/aliases/RKS 夹具 | N7 v2、N7-01 |
| 发布/安全 | `SECURITY.md`、`release_check.py`、`build_release.ps1`、`precommit_check.ps1` | N8、precommit |

**状态：** 文档/设计为 `DESIGNED`；代码/迁移为 `IMPLEMENTED`；本地/合成样本验收为 `UNIT_TESTED/INTEGRATION_TESTED`；**生产未验收**（无生产/staging 环境）。
