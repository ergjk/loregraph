# TASKS — 任务台账索引（根索引 + `agents/tasks/` 明细双层）

> **AI 生成声明 / AI-Generated Notice：** 本文件由 AI 代理（DeepSeek Harness）在用户授权、评审与登记流程下生成或维护；可能存在未经人工逐字复核的内容。状态事实以 `PROJECT_STATE.md` 为准，决策效力以用户批准与 `DECISIONS.md` 为准；未经用户验收，不构成生产承诺。Content is AI-generated/assisted under user authorization; verify before production use.

| 项 | 值 |
|---|---|
| 性质 | 任务台账**索引**（根索引 + `agents/tasks/<T-xxx>.md` 明细，DS-D-03） |
| 状态权威 | 项目阶段、阻塞、批准状态以 `PROJECT_STATE.md` 为准；本表只记录**任务级**状态 |
| 历史全量 | `HARNESS_INVENTORY_REPORT.md` §2（`T-DONE-01…12` / `T-WAIT-*` / `T-PLAN-*` / `T-BLK-*`）——不在此重复 |
| 维护 | 首席工程代理；子代理只提交任务状态提案（不直接改本文件） |
| 任务证据 | 机器证据落 `artifacts/evidence/<task-id>/`；子代理报告落 `agents/reports/` |

## 1. 状态词

| 状态 | 含义 |
|---|---|
| `TODO` | 已登记未开始 |
| `IN_PROGRESS` | 进行中（须有 owner） |
| `WAITING` | 等待用户批准/外部条件（非阻塞失败） |
| `BLOCKED` | 有明确未解除阻塞（须写阻塞项与解除条件） |
| `DONE` | 交付物与证据齐备，待复核 |
| `ACCEPTED` | 用户/Lead 验收通过 |

## 2. 当前任务

| ID | 任务 | 状态 | 依赖/前置 | 证据/备注 |
|---|---|---|---|---|
| T-001 | S1 结构基础文件（README/FILE_MAP/.gitignore） | `DONE` | DS-D-05 | `FILE_MAP.md` |
| T-002 | 协议载体 `AGENTS.md` 创建（AP-17） | `DONE` | AG-01…AG-06 | `EVIDENCE_AGENTS_MD_INHERITANCE.md` |
| T-003 | 状态同步（AP-01，P-01…P-14） | `DONE` | AP-01 | `PROJECT_STATE.md` §10 |
| T-004 | V2 Team 协议继承验证（AP-04） | `DONE` | AP-04 | `artifacts/evidence/AP-04/…` |
| T-005 | 文档一致性修正 A/B/C | `DONE` | 用户批准 | 本批；`PROJECT_STATE.md` §10 |
| T-006 | S2 治理结构骨架（docs/agents/artifacts/config + 根索引） | `DONE` | 用户授权（2026-10-31） | `FILE_MAP.md` #26–#49 |
| T-007 | V8 变更传播测试 | `WAITING` | 用户单独批准 | 见 `PROJECT_STATE.md` §8 |
| T-008 | S3a 迁移（项目书 4 + zip） | `BLOCKED` | DS-D-06 首次提交 + AP-12 | 迁移冻结中 |
| T-009 | 首次 Git 提交范围与时机 | `WAITING` | AD-08 / DS-D-06 | HEAD 仍 unborn |
| T-010 | AP-17 证据归档至 `artifacts/evidence/AP-17/` | `TODO` | AP-12 | 当前根目录原位保留 |
| T-011 | Phase C：15 个 Skills + `SKILLS_CATALOG.md` | `TODO` | AP-03 / HD-01 | 规划见配置方案 §4 |
| T-012 | Phase D：7 角色契约 + 权限矩阵 | `TODO` | AP-05 / HD-07 | `agents/roles/` 已建索引 |
| T-013 | Phase E：`MCP_DESIGN.md`（默认 0 安装） | `TODO` | HD-03 | `config/mcp/` 待建 |
| T-014 | Phase F：门禁脚本 + 证据规范 | `TODO` | AP-08/AP-09 | `scripts/harness/` 待建 |
| T-015 | N1 产品定义与领域模型 | `WAITING` | AD-07 + D-01…D-05 | 详见 `N0_DECISIONS_REQUIRED.md` |
| T-016 | N3 工程骨架（src/tests/migrations/data） | `TODO` | N2 批准 + D-09/D-10 + T-BLK-01/02 | 用户明确延后 |
| T-017 | N1 产品需求与核心场景草案 | `DONE`（草案，待评审） | 复用 N0/Master/架构草案 | `docs/product/N1_PRODUCT_REQUIREMENTS.md` |
| T-018 | N2 架构设计任务计划 | `DONE`（草案，待评审） | T-017 | `docs/plans/N2_ARCHITECTURE_TASK_PLAN.md` |
| T-019 | 角色契约：Architecture Agent（`architect`） | `DONE`（契约；实例化待批） | — | `agents/roles/architecture-agent.md` |
| T-020 | 角色契约：Architecture Reviewer / QA（`arch-reviewer`） | `DONE`（契约；实例化待批） | — | `agents/roles/architecture-reviewer-qa.md` |
| T-021 | N1 需求独立评审（ephemeral 只读评审，非 T-030） | `DONE`（`PASS WITH ISSUES`） | T-017 | `agents/reports/N1-01/INDEPENDENT_REVIEW.md` |
| T-022 | 用户裁决 P0 决策 D-01…D-05 | `DONE`（2026-10-31 正式工程裁定：项目总控 ChatGPT） | 用户 | `DECISIONS.md` §1.1；`PROJECT_STATE.md` §4 |
| T-023 | AD-07：正式启动 N1 的批准 | `DONE`（2026-10-31） | 用户 | `PROJECT_STATE.md` §4/§10 |
| T-024 | N1.5 概念压力测试（3 段真实文本手写建模，建议） | `ACCEPTED`（2026-11-16：**不执行**；用户书面接受验证力风险；Q-10 不适用） | D-09 裁决（不执行） | `DECISIONS.md` §1.3 |
| T-025 | N2-00 输入与约束盘点 | `TODO`（可立即） | 无 | N2 计划 §5 |
| T-026 | N2-01a 领域模型草案框架（标注待决） | `TODO`（可立即） | T-025 | `docs/architecture/DOMAIN_MODEL.md`（草案） |
| T-027 | N2 核心设计（N2-01…N2-09） | `TODO` | N1 批准 + D-01…D-05 | `docs/architecture/*` |
| T-028 | N2-10 架构基线与 ADR 提案 | `TODO` | T-027 + G1 评审 | `SYSTEM_ARCHITECTURE.md` + ADR |
| T-029 | G1/G2 独立架构评审 | `TODO` | T-027/T-028 + Reviewer | `agents/reports/N2-11/` |
| T-030 | Architecture Agent / Reviewer 会话实例化（持久成员） | `WAITING`（需批准） | 用户批准（永久占名额） | 建议先批准契约与评审流程 |
| T-031 | **N2 Token 成本约束纳入**：把 2026-10-31 Token 成本检查结论写入 N2-06/N2-08 设计与验收（稳定前缀+按需检索；span 定位不重发全文；输入预算+超限策略；区分缓存/未缓存/输出成本；N4 前落实） | `TODO`（待 N1 获批后） | N1 批准 + N2 启动；登记见 `docs/plans/N2_ARCHITECTURE_TASK_PLAN.md` §5.1 | 不新建文档；更新 `DATA_FLOW.md`/`DATA_ARCHITECTURE.md` 及验收项 |
| T-032 | N1 需求评审包（范围/清单/自检/待裁决） | `DONE`（2026-10-31） | T-017 | `agents/reports/N1-01/REVIEW_PACK.md` |
| T-033 | N1 独立评审（ephemeral 只读，非持久 Agent） | `DONE`（`PASS WITH ISSUES`） | T-032 | `agents/reports/N1-01/INDEPENDENT_REVIEW.md` |
| T-034 | D-01…D-05 决策单（推荐/影响/取舍/待裁决问题） | `DONE`（D-01…D-05 已裁定；Q-01 待决） | 复用 N0 决策 | `docs/decisions/D01-D05_DECISION_SHEET.md`；`DECISIONS.md` §1.1 |
| T-035 | N1.5 概念压力测试：评估与准备（材料来源/授权 Q-10） | `DONE`（未执行） | 复用 N0 差距 §7 | `docs/plans/N1_5_CONCEPT_STRESS_TEST.md` |
| T-036 | N1 基线修订草案（IR-P0-02 + I-02/03/04/05/07/08/09） | `DONE`（已应用为 v0.2） | 用户确认修订项 | `docs/product/N1_PRODUCT_REQUIREMENTS_REVISION_DRAFT.md` |
| T-037 | N1 出口验收报告 | `DONE`（2026-11-16 重跑 v2.1-r2：**PASS 7/8 + #1 用户已接受残余**；M3 `PASS WITH ISSUES`（P1 已关闭）+ M3b delta `P0=0/P1=0`；报告 `N1_EXIT_ACCEPTANCE_v2.md`） | T-036 + T-022 + T-024 + T-051 | `agents/reports/N1-01/N1_EXIT_ACCEPTANCE_v2.md`；复核 `..._v2_REVIEW.md`、`..._v2_REVIEW_DELTA.md`；原 v1.1/ADDENDUM 保留 |
| T-038 | 申请进入 N2（需用户批准） | `DONE`（2026-11-16：用户明确"继续 N2 主体"授权；N2 启动，主体设计按 M6–M16 推进） | T-037 + 用户批准 | `DECISIONS.md` §1.4；`docs/plans/N2_ARCHITECTURE_TASK_PLAN.md` |
| T-039 | 修订草案独立复审（三轮，非设计者） | `DONE` | T-036 | `agents/reports/N1-01/REVISION_REVIEW*.md`（3 份） |
| T-040 | 应用 Patch 生成 N1 基线 v0.2（同批消解 R3-01/R3-02 等 P2 残留） | `DONE`（2026-10-31） | 用户确认修订草案 | `N1_PRODUCT_REQUIREMENTS.md` v0.2（`81557E8B…`）；v0.1 保留 |
| T-041 | N1 定稿后回填正式基线并更新索引 | `DONE`（2026-10-31） | T-040 | `N1_PRODUCT_REQUIREMENTS.md` v0.2、FILE_MAP/README |
| T-042 | 工程规范：纳入 Read Once, Reference Many（资料复用与读取纪律） | `DONE`（2026-10-31） | 用户指令 | `ENGINEERING_RULES.md` §5、`AGENTS.md` C10、`docs/operations/CONTEXT_HANDOFF.md` §2 |
| T-043 | v0.2 应用后独立只读验证（修订完整性/链接/版本/问题关闭） | `DONE`（2026-10-31） | T-040 | `agents/reports/N1-01/APPLICATION_VERIFICATION.md` |
| T-044 | 工程规范：无进展停止与升级规则（3 次规则/第一次升级/六要素报告/禁止绕过） | `DONE`（2026-10-31） | 用户指令 | `ENGINEERING_RULES.md` §6、`AGENTS.md` C11 |
| T-045 | 插件兼容性/权限调查：`dsh-loop-guard`、`think-like-codex`、`dsh-budget`（**不安装/不启用**） | `DONE`（2026-10-31） | 用户指令 | 调查结论见下方 §4.1；`BACKLOG.md` BL-015 |
| T-046 | 是否引入循环守护/预算插件 | `DONE`（2026-10-31 裁定：**不引入**，profile 不变） | T-045 | `DECISIONS.md` CONSULT-01；`BACKLOG.md` BL-015 |
| T-047 | 长期任务规划与恢复机制能力评估（原生 vs 插件、最低复杂度方案） | `DONE`（2026-10-31，提案待批） | 用户指令 | `docs/plans/LONG_HORIZON_PLANNING_AND_RECOVERY.md` |
| T-048 | 落地方案 A（分批）：1 恢复声明 / 2 depends_on+ready-set / 3 预算+预警 / 4 评审门；goal 绑定暂缓（待 T-050） | `DONE`（2026-10-31，四批已实施） | T-047 | `PROJECT_STATE.md` §9.1；`TASKS.md` §4.3/§4.4；`scripts/harness/*.ps1`；`ENGINEERING_RULES.md` §3 |
| T-049 | Phase F：只读校验脚本（ready-set/依赖环/预算汇总） | `DONE`（轻量脚本已建；Phase F 扩展待 N3） | 用户批准 + N3 | `scripts/harness/ready_set_check.ps1`、`budget_warn.ps1` |
| T-050 | 实测原生 `goal-round-driver` 与 `dsh-tool-ralph` 行为（只读） | `DONE`（2026-10-31；运行态 `NOT_RUN`，静态/配置证据 `DOCUMENTED`） | T-047 | `agents/reports/HARNESS-T050/GOAL_RALPH_EVIDENCE.md` |
| T-051 | N1 剩余出口决策：Q-01 目标用户 / S1–S11 用户审阅 / N1 §3 阈值确认 | `DONE`（2026-11-16：Q-01 方向确认、S1–S11 审阅通过、阈值确认；扩展顺序待细化） | 用户 | `DECISIONS.md` §1.3；§3.1 |
| T-052 | `6fe2c2d3` | lead | Token 控制规则落地（C12/§7/§4.5/§4.6） | UNKNOWN | UNKNOWN | UNKNOWN | `UNKNOWN`（任务级不可拆分；会话累计见下一行） |
| T-053 | — | — | 下一阶段首个新任务起逐任务登记 | UNKNOWN | UNKNOWN | UNKNOWN | `TODO` |
| T-055 | **D-A/D-B 正式登记**（DECISIONS §1.2 + §2 + §3.1 注记；PROJECT_STATE §4/§9.1/§10；独立 errata 发布） | `DONE`（2026-11-16） | 用户正式登记授权 + V2 复核（P0=0/P1=0） | `DECISIONS.md` §1.2；`agents/reports/TECH-AUDIT/ERRATA-20261116.md` |
| T-056 | **N1 §2/§3/Q-01 最小修订**（读者首要+扩展用户；读者路径优先一句；Q-01 改写；含 N1 陈旧事实标记更正提示），产出 N1 v0.3 并完成基线切换 | `DONE`（2026-11-16；v0.3 已获用户批准应用；fresh 复核 `N1_V03_REVIEW` `PASS WITH ISSUES` P0=0/P1=0；基线 `229CB4F7…`，v0.2 保留 `81557E8B…`） | T-055；用户批准 | `docs/product/N1_PRODUCT_REQUIREMENTS.md`（v0.3）；`..._v0.3.md`（应用来源）；`agents/reports/N1-01/N1_V03_REVIEW.md` |
| T-057 | **N2 主体设计**（N2-00…N2-12；仅设计与文档）：N2-00 约束清单、N2-01a…N2-09 定稿、**N2-10 架构基线 + ADR-001…009**、N2-11 独立评审、N2-12 用户评审包 | `DONE`（2026-11-17：用户指令"N2和N3"批准架构基线与 ADR；SYSTEM v1.3/ADR 均 `Accepted`） | T-037 + T-038 + 用户 N2 启动授权 | `docs/plans/N2_ARCHITECTURE_TASK_PLAN.md`；`agents/reports/N2-00/`；`docs/architecture/SYSTEM_ARCHITECTURE.md`；`docs/decisions/ADR/` |
| T-058 | **无 Docker 的 PostgreSQL 验收可行性（P1）**：原生 PG 18.6 隔离集群冒烟（工作区外数据目录/端口/localhost；系统服务未动） | `DONE`（2026-11-17；全部步骤 exit 0；PG-01…12 仍 `NOT_RUN`） | 用户批准的无 Docker PG 方案 | `agents/reports/N2-12/PG_NO_DOCKER_ADDENDUM.md` |
| T-059 | **N3 PostgreSQL 验收执行方案（P3 设计稿）**：原生 PG 隔离实例环境、脚本接口、PG-01…12 场景/证据/验收/风险 | `DONE`（2026-11-17；设计稿，未执行） | T-058 | `docs/plans/N3_PG_ACCEPTANCE_PLAN.md` |
| T-060 | **PG-01…PG-12 真实 PostgreSQL 验收执行**（N3） | `DONE`（2026-11-17；12/12 PASS，exit 0；DB 级 runtime；原生 PG 18.6） | T-061 + N3 批准 | `artifacts/evidence/N3-PG/PG_ACCEPTANCE_20261117.md`；`tests/pg/` |
| T-061 | **N3 工程骨架**：目录/说明/迁移与验收脚本（优先仅用本机已装工具；不装依赖） | `DONE`（2026-11-17：骨架+harness+PG 验收 12/12 PASS；应用层待 D-10/依赖批准，见 §1.7） | T-059 | `src/`、`migrations/`、`tests/pg/`、`scripts/harness/` |
| T-062 | **首次本地 Git 提交**（AD-08/DS-D-06 解除冻结；不 push/不连远程） | `DONE`（2026-11-17 本地首次提交 `7e9aa5b`；不 push/不连远程） | 用户指令"N3，Git，N4" | `.git/`（本地仓库） |
| T-063 | **N4 核心数据域迁移**：source/evidence/knowledge/narrative/governance/derived 表落地（原生 PG、无依赖；不含 Legacy 迁移） | `DONE`（2026-11-17 首版：migrations/005_domain.sql 24 表/6 schema，真实 PG PASS） | T-061 + N4-START | `migrations/005_domain.sql`；`tests/pg/N4-01_schema.sql` |
| T-064 | **N4 流水线端到端（合成样本，确定性 stub）**：导入→切分→证据→实体/事件→Assertion→规则审核→权威→派生 | `DONE`（2026-11-17；E2E PASS，10 断言/3 实体/派生 3 条；无外部模型） | T-063 | `src/loregraph/pipeline.py`；`tests/pg/N4-02_e2e.sql`；`artifacts/evidence/N4/PIPELINE_E2E_20261117.md` |
| T-065 | **预生产测试方案与输入清单**（staging 隔离；生产不连不写；`NOT_RUN`） | `DONE`（2026-11-17；方案/清单已产出；等待用户输入） | 用户问询/批准 | `docs/plans/PREPROD_TEST_PLAN.md`；`docs/plans/PREPROD_INPUT_CHECKLIST.md` |
| T-066 | **预生产（staging）测试执行**：P1 就绪→P2 真实抽取→P3 RKS→P4 增量/性能成本→P5 报告 | `WAITING`（依赖 checklist 必需项与 D-10/模型/样本/staging/预算批准；生产库禁止连接） | T-065 + 输入完成 | `artifacts/evidence/PREPROD/` |
| T-067 | **小说融合+重命名测试样本**（工作区外；不提交原文） | `DONE`（2026-11-17；4 章/63 段/15 断言 stub E2E PASS） | — | `D:\loregraph-data\samples\fused_renamed\`；`scripts/harness/prepare_fusion_sample.py` |
| T-068 | **模型凭据配置与检查**（`model.env` 三行；不打印 key） | `DONE`（位置已建；检查器可用；真实调用 `NOT_RUN` 待 key） | — | `D:\loregraph-secrets\model.env`；`scripts/harness/check_model_env.py` |
| T-069 | **真实模型抽取首跑**（融合样本；本地 PG；只发融合文本） | `DONE`（2026-11-17；tokens=2595 / 实体 11 / 断言 19 / `N4-03 PASS`；非质量验收） | T-067 + T-068 | `artifacts/evidence/PREPROD/MODEL_RUN_20261117.md` |
| T-070 | **质量/防剧透评测**（金标准+问题集+阈值；staging/本地） | `WAITING`（待用户提供 C-03/C-04/C-05） | T-069 | `artifacts/evidence/PREPROD/` |
| T-072 | **N5 增量知识与叙事理解**：时间/叙事/RKS/增量、跨章节与阅读位置验收 | `DONE`（2026-11-17；N5-01/02 PASS；Git `n5-done`） | T-071 | `migrations/006_narrative.sql`；`tests/pg/N5-01_rks.sql`、`N5-02_conflict.sql`；`artifacts/evidence/N5/` |
| T-071 | **N4 收口**：代表性样本端到端验收（真实模型 4 章） | `DONE`（2026-11-17；N4-03 PASS；质量归 N7） | T-069 | `artifacts/evidence/PREPROD/MODEL_RUN_20261117.md` |
| T-072 | **N5 增量知识与叙事理解**：时间/叙事/RKS/增量、跨章节与阅读位置验收 | `DONE`（2026-11-17；N5-01/02 PASS；Git `n5-done`） | T-071 | `migrations/006_narrative.sql`；`tests/pg/N5-*`；`artifacts/evidence/N5/` |
| T-073 | **N6 Wiki 与产品化**：Wiki/图谱/时间线/搜索/审阅（只读 current 快照、按位置防剧透） | `DONE`（2026-11-17；N6 PASS；Git `n6-done`） | T-072 | `migrations/007_wiki.sql`；`src/loregraph/wiki.py`；`tests/pg/N6-*`；`artifacts/evidence/N6/`；`artifacts/wiki/` |
| T-074 | **N7 质量评测**：自建/用户金标准、实体/断言 P/R、证据覆盖、RKS 泄漏率 | `DONE`（2026-11-17；N7 PASS；Git `n7-done`） | T-073 | `src/loregraph/eval.py`；`tests/data/gold_fused_mini.json`；`artifacts/evidence/N7/` |
| T-075 | **N8 发布准备与安全加固**：离线复现/密钥扫描/备份恢复演练 | `DONE`（2026-11-17；N8 PASS；Git `n8-done`） | T-074 | `artifacts/evidence/N8/`；`docs/plans/N8_RELEASE_PLAN.md` |
| T-077 | **GitHub 登录/私有仓库发布/About/issues/AI 声明** | `DONE`（2026-11-17；`ergjk/loregraph` 私有；main+tags；9 issues；18 文档声明） | 用户指令 | `https://github.com/ergjk/loregraph` |
| T-078 | **下一任务群（26 项）**：复核/CI/应用层/质量/数据运维/发布/决策提案 | `DONE`（2026-11-17；批次 1–7 全部执行；T-081 CI 阻塞于 workflow scope、T-104/105 待用户凭据/数据） | T-077 | `docs/plans/NEXT_TASK_GROUP_26.md`；`artifacts/evidence/` |
| T-080 | **CI 设计**（GitHub Actions/无 Docker） | `DONE`（2026-11-17；CI_DESIGN.md） | T-078 | `docs/plans/CI_DESIGN.md` |
| T-081 | **CI 实现**（workflow：迁移幂等+SQL验收+语法/secret） | `BLOCKED`（token 缺 `workflow` scope；模板 `docs/plans/ci.yml.template`；需用户 `gh auth refresh -s workflow`） | T-080 | `docs/plans/ci.yml.template`；GitHub issue |
| T-082 | **离线发布包脚本** | `DONE`（zip 309062B；SHA256 EE3FE137…） | T-078 | `scripts/harness/build_release.ps1`；`artifacts/releases/` |
| T-083 | **预提交检查脚本** | `DONE`（登记后应 PASS） | T-078 | `scripts/harness/precommit_check.ps1` |
| T-084 | **CLI 入口**（version/status/search/wiki/eval） | `DONE`（2026-11-17；CLI_TEST_PASS） | T-078 | `src/loregraph/cli.py` |
| T-085 | **DB API 封装**（psql/DBError/脱敏） | `DONE`（2026-11-17） | T-078 | `src/loregraph/db.py` |
| T-086 | **CLI E2E 测试**（防剧透/计数/退出码） | `DONE`（CLI_TEST_PASS） | T-084+085 | `tests/cli/test_cli.py` |
| T-087 | **配置加载/脱敏**（env-file/env/CLI；密码 ***） | `DONE`（2026-11-17） | T-078 | `src/loregraph/config.py` |
| T-088 | **CLI 契约文档** | `DONE`（v0.1） | T-084 | `docs/plans/CLI_CONTRACT.md` |
| T-089 | **扩大自建金标准**（4 章/8 实体/5 关系） | `DONE`（T-089；`tests/data/gold_fused_4ch.json`） | T-078 | 金标准文件 |
| T-090 | **别名/同义归一**（小样本） | `DONE`（T-090；aliases_fused.json + eval 别名归一） | T-089 | `tests/data/aliases_fused.json` |
| T-091 | **RKS 泄漏率夹具**（10×10=100 checks） | `DONE`（T-091；leakage=0/misses=0） | T-089 | `tests/pg/N7-01_rks_leakage.sql` |
| T-092 | **评测报告 v2 + issues 更新** | `DONE`（QUALITY_V2；pass=false 如实） | T-089..091 | `artifacts/evidence/N7/QUALITY_V2_20261117.md` |
| T-093 | **迁移台账**（admin.schema_migration + runner） | `DONE`（MIGRATE_OK；ledger=8 幂等） | T-078 | `migrations/008_ledger.sql`；`scripts/harness/apply_migrations.ps1` |
| T-094 | **备份/PITR 方案**（plain dump 演练已有；PITR 未执行） | `DONE`（方案；PITR `NOT_RUN`） | T-078 | `docs/plans/BACKUP_PITR.md` |
| T-095 | **性能/规模基准**（合成 5000 断言） | `DONE`（BENCH_OK：seed 125ms；查询 6/1ms） | T-078 | `tests/pg/N8-02_bench.sql` |
| T-096 | **数据质量检查** | `DONE`（DQ_OK；critical=0） | T-078 | `src/loregraph/data_quality.py` |
| T-097 | **SECURITY.md + issue/PR 模板 + AI 声明检查** | `DONE`（T-097；PRECOMMIT_OK） | T-078 | `SECURITY.md`；`.github/` |
| T-098 | **README v2**（Quickstart/仓库地图/限制） | `DONE`（T-098） | T-078 | `README.md` |
| T-099 | **RUNBOOK**（验收/迁移/发布/回滚/排查） | `DONE`（T-099） | T-078 | `docs/operations/RUNBOOK.md` |
| T-100 | **发布候选包 v0.2.0**（zip+SHA256+notes） | `DONE`（T-100） | T-078 | `artifacts/releases/` |
| T-101 | **D-04 自动通过策略提案** | `DONE`（提案；待用户裁决 issue #6） | T-078 | `docs/decisions/D04_AUTO_APPROVAL_PROPOSAL.md` |
| T-102 | **D-10 技术栈/依赖提案** | `DONE`（提案；待用户批准 issue #7） | T-078 | `docs/decisions/D10_TECH_STACK_PROPOSAL.md` |
| T-103 | **N1 v0.3.1 增量修订草案** | `DONE`（草案；待用户批准 issue #5） | T-078 | `docs/decisions/N1_V031_PATCH_PROPOSAL.md` |
| T-104 | **staging 接入准备清单** | `WAITING`（凭据缺失；清单已就绪） | T-078 | `docs/plans/STAGING_READINESS.md` |
| T-105 | **正式评测数据接入清单** | `WAITING`（数据缺失；清单已就绪） | T-078 | `docs/plans/EVAL_DATASET_INTAKE.md` |
| T-079 | **N10 自主加固（约3小时）**：验证基础设施/单测/约束/抽取质量/Wiki/性能/文档/发布 | `DONE`（2026-11-21；A–H 完成；B3 方差已测；发布 v0.3.0） | T-078 | `docs/plans/N10_AUTONOMOUS_HARDENING.md` |
| T-106 | **A1/A2 验证基础设施**：run_all_checks + 9 单测 | `DONE`（RUN_ALL 脚本；单测 OK） | T-079 | `scripts/harness/run_all_checks.ps1`；`tests/unit/` |
| T-107 | **A3/C1 数据完整性约束**（009 + N9-01） | `DONE`（constraints exit 0） | T-079 | `migrations/009_constraints.sql`；`tests/pg/N9-01_constraints.sql` |
| T-108 | **C2 审计触发器**（010 + N9-02） | `DONE`（audit exit 0） | T-079 | `migrations/010_audit_triggers.sql` |
| T-109 | **B1/B2 抽取去重与 JSON 重试** | `DONE`（代码+单测；真实模型复验待网络） | T-079 | `src/loregraph/model_extract.py` |
| T-110 | **C3 数据质量扩展**（状态/证据/快照/台账一致性） | `DONE`（DQ_OK；critical=0） | T-079 | `src/loregraph/data_quality.py` |
| T-111 | **D3 CLI 查询**（entity/assertion 子命令） | `DONE`（CLI_TEST_PASS） | T-079 | `src/loregraph/cli.py`；`tests/cli/test_cli.py` |
| T-112 | **D1/D2 Wiki 详情视图**（实体/断言按位置过滤） | `DONE`（N10-01 PASS；wiki2 exit 0） | T-079 | `migrations/011_wiki_detail.sql`；`tests/pg/N10-01_wiki_detail.sql` |
| T-113 | **E1/E2 性能与索引**：50k 基准 + 012 索引 | `DONE`（1897ms seed；7ms/0ms 查询） | T-079 | `migrations/012_perf_indexes.sql`；`tests/pg/N8-03_bench50k.sql` |
| T-114 | **F1/F2/F3 文档**：CHANGELOG/实现映射/性能基线 | `DONE` | T-079 | `CHANGELOG.md`；`docs/operations/` |
| T-115 | **G1 发布 v0.3.0**（zip+SHA） | `DONE`（本地产物） | T-079 | `artifacts/releases/` |
| T-116 | **H2 预推送检查** | `DONE`（脚本+运行） | T-079 | `scripts/harness/prepush_check.ps1` |
| T-118 | **外部可学习代码补充审计**（TECH-AUDIT v1.2 §17：NovelCanon/StoryWeave/lore-weave 只读代码审计、许可矩阵、勘误、4 项实验 backlog；无代码/依赖变更） | `DONE`（2026-11-21；gh api 只读审计） | T-079 | `agents/reports/TECH-AUDIT/TECHNOLOGY_LANDSCAPE_AND_BUILD_VS_BUY.md` §17 |
| T-119 | **P-01 全书分析技术积累节点**（非 demo/版本）：`fullbook_probe.py` 分章/断点/预算/4 并发；400 章 → 397 成功、535,800 tokens、46.4 分钟；新增节点文档/抽查/报告 | `DONE`（2026-11-21；`PROBE-01 PASS`；覆盖率 99.25%） | T-079 | `docs/plans/PROBE_FULLBOOK_ACCUMULATION.md`；`artifacts/evidence/PROBE/` |
| T-120 | **P-01 技术积累展示页**（离线单文件 Dashboard；KPI/分布/失败/限制/复现；借鉴 Tabler 布局但手写、无依赖/CDN；明细未持久化已在页面标注） | `DONE`（2026-11-21；13 单测 OK；无外部请求） | T-119 | `artifacts/evidence/PROBE/index.html`；`src/loregraph/probe_dashboard.py` |
| T-121 | **多书库 Web 浏览器**（stdlib 服务 + 静态前端；书架/实体/断言/图谱/章节/搜索/短引文；基于 novel-graph-lab MIT 图布局改造） | `DONE`（2026-11-21；31 单测通过；本地 200；无外部请求） | T-119 | `src/loregraph/book_web.py`；`webui/`；`books/` |
| T-122 | **抽取→书库转换器**（断言短引文定位，≤200 字；多书目录） | `DONE`（`build_book.py`；样本书 82/82 条引文） | T-119 | `src/loregraph/build_book.py`；`books/mojiaoxueyuan/` |
| T-123 | **旧 Wiki 编译项目参考评估**（只读审查；输出价值/风险/决策分级文档；不复制代码、不改基线） | `DONE`（2026-11-22） | T-119 | `docs/research/OLD_WIKI_COMPILER_VALUE.md` |
| T-124 | **研究/技术积累索引**（`docs/research/README.md`：R-001…R-014、关键词检索、外部参考/许可、维护规则；docs README 同步） | `DONE`（2026-11-22；登记 264） | T-123 | `docs/research/README.md` |
| T-125 | **产品方向决策记录**（DB-first 知识库 + AI 接口；四层版本/增量重跑/纠错申请/契约优先；读者优先冻结可选） | `DONE`（2026-11-30；用户确认） | T-124 | `docs/decisions/DB_KB_DIRECTION_20261130.md` |
| T-126 | **DB-first 路线图**（P0 契约与版本 → P1 更新/纠错 → P2 AI 接口 → P3 质量 → P4 可选读者视图） | `DONE`（草案；待用户确认后进入 P0） | T-125 | `docs/plans/DB_FIRST_KB_ROADMAP.md` |
| T-127 | **知识契约 v0**（对象/ID/证据/版本/变更集/游标；DRAFT） | `DONE`（2026-11-30；待评审） | T-125 | `docs/contracts/KNOWLEDGE_CONTRACT.md` |
| T-128 | **版本与变更模型**（四层/对齐/ChangeRequest/ChangeSet） | `DONE`（DRAFT） | T-127 | `docs/architecture/VERSIONING_AND_CHANGESET_MODEL.md` |
| T-129 | **迁移计划（M1–M6，未执行）** | `DONE`（草案；AP-07 未申请） | T-128 | `docs/plans/DB_FIRST_MIGRATION_PLAN.md` |
| T-130 | **知识库 UI 规格**（工作台/审核/变更/版本） | `DONE`（草案） | T-128 | `docs/plans/KB_UI_SPEC.md` |
| T-131 | **验收计划（P0–P2/T1–T8）** | `DONE`（草案） | T-130 | `docs/plans/KB_ACCEPTANCE_PLAN.md` |
| T-132 | **前期门禁清单 G-01…G-12** | `DONE`（草案） | T-131 | `docs/plans/DB_FIRST_GATES.md` |
| T-133 | **Prior art 调研**（Wiki/证据/古籍/类 Git/自托管 KB） | `DONE`（REFERENCE；不复制/不引入） | T-132 | `docs/research/PRIOR_ART_KB_WORKFLOWS.md` |
| T-134 | **DB-first 基线修订提案包（G-01/G-02/G-03）**：N1 v0.4.0 编辑清单、ADR-010（替代 ADR-008、修订 ADR-007 为 PG 唯一权威） | `DONE`（2026-12-02；草案；**待用户批准**，未改基线/ADR 正文） | T-132 | `docs/decisions/DB_KB_BASELINE_REVISION_PROPOSAL.md` |
| T-135 | **知识契约 v0 评审（G-04）**：自审 P1=7/P2=8、修订契约 v0.1.1、开放决策 D-C01…D-C05 | `DONE`（2026-12-02；评审包；**待用户确认**；非独立评审） | T-134 | `docs/contracts/CONTRACT_V0_REVIEW.md`；`docs/contracts/KNOWLEDGE_CONTRACT.md` |
| T-136 | **DB-first 长期计划深度研究**：现有材料+外部 prior art 核验、A-01…A-14 设计裁决、P0–P5 路线图/容量/质量/治理 | `DONE`（2026-12-02；DRAFT；**待用户批准**） | T-135 | `docs/plans/LONG_TERM_PLAN_DEEP_RESEARCH.md` |
| T-137 | **P0.1 契约 Schema 与校验器**：JSON Schema 2020-12 + 标准库 validator + 21 项契约测试 + JSONL/Schema 自检 | `DONE`（2026-12-02；21 tests PASS；无依赖） | T-136 | `docs/contracts/KB_CONTRACT_SCHEMA.json`；`src/loregraph/contract.py`；`tests/unit/test_contract.py`；`artifacts/evidence/DB_FIRST/P0_CONTRACT_SCHEMA_20261202.md` |
| T-138 | **P0.1 契约工程化加固**：JSONL 批校验、Schema `$ref`/对象类型覆盖自检、CLI `check-schema`、负例扩充 | `DONE`（2026-12-02；契约 21 tests PASS；无 DDL） | T-137 | `src/loregraph/contract.py`；`tests/unit/test_contract.py`；`docs/contracts/KNOWLEDGE_CONTRACT.md` §5.2 |
| T-139 | **P0.2 M1 DDL 设计草案**：对象映射、表/约束/索引、回填顺序、active 唯一性、回滚、验收矩阵、AP-07 前置 | `DONE`（设计；后被 T-141 实现） | T-138 | `docs/plans/DB_FIRST_M1_DDL_DRAFT.md`；`docs/plans/KB_ACCEPTANCE_PLAN.md` |
| T-140 | **DB-first 决策落笔与基线修订**：D-C01…D-C05 裁定、N1 v0.4.0、ADR-010（替代 ADR-008/修订 ADR-007）、契约冻结 v1.0.0、G-01…G-04 | `DONE`（2026-12-02；用户授权 Lead 决策；契约 FROZEN；无 DDL） | T-136 | `docs/decisions/DB_KB_DECISIONS_20261202.md`；`docs/product/N1_PRODUCT_REQUIREMENTS.md`；`docs/decisions/ADR/ADR-010-db-first-authoritative-kb.md`；`docs/contracts/KNOWLEDGE_CONTRACT.md` |
| T-141 | **M1/013 实现与隔离验证**：document/chapter_version/CR/ChangeSet/Interpretation、content policy、提交可见 seq、回填/幂等/负例测试 | `DONE`（2026-12-02；仅本机隔离库；`MIGRATIONS_OK`/`M1_ACCEPTANCE_OK`/`M1_LEGACY_OK`；M2–M6 由 T-142 完成） | T-140 | `migrations/013_work_document_version.sql`；`tests/pg/M1-01.sql`；`tests/pg/M1-02_*.sql`；`docs/plans/DB_FIRST_M1_DDL_DRAFT.md` |
| T-142 | **M2–M6/014–018 实现与隔离验收**：版本对齐、CR/review/apply/rollback、变更游标、引文校验、抽取运行版本；全新库安装与六项 SQL 验收 | `DONE`（2026-12-02；仅本机隔离；六项 `*_ACCEPTANCE_OK`；全新库 001–018 `MIGRATIONS_OK`；无回滚/并发/独立 QA） | T-141 | `migrations/014`–`018`；`tests/pg/M2-01`–`M6-01`；`artifacts/evidence/DB_FIRST/M2_M6_ACCEPTANCE_20261202.md` |
| T-143 | **P1 真实导入切片**：v1→v2、父链/active、逐字证据、重复导入幂等、CR/审核/回滚、手工章级对齐 | `DONE`（2026-12-03；隔离库；`P1_ACCEPTANCE_OK`（旧库与自动对齐库）；63 单测 PASS；QA F1/F2 已修） | T-142 | `src/loregraph/p1_import.py`；`tests/unit/test_p1_import.py`；`tests/pg/P1-01_correction_alignment.sql`；`tests/fixtures/p1_mini/`；`docs/operations/P1_IMPORT.md`；`artifacts/evidence/DB_FIRST/P1_IMPORT_20261203.md` |
| T-144 | **P1 自动章级对齐与序号并发探针**：父版本导入时生成 `chapter-order-v1` Alignment；两事务验证 `governance.change_sequence` 行锁串行；63 单测 | `DONE`（2026-12-03；隔离库 `lg_p1_align`；`BL027_CONCURRENCY_OK`；独立 QA `PASS WITH ISSUES`，F1/F2 已修；跨 Document DB 约束/回滚仍缺） | T-143 | `src/loregraph/p1_import.py`；`tests/unit/test_p1_import.py`；`tests/pg/BL-027_concurrency.ps1`；`artifacts/evidence/DB_FIRST/P1_IMPORT_20261203.md` §11 |
| T-145 | **P1 独立 QA 复核**：fresh QA 复核 commit `193db61`，报告 `PASS WITH ISSUES`；验证 63 tests、并发行锁、自动对齐 mapping；发现 P1-01 自动/手工对齐冲突与 `_preflight` 跨 Document 漏检 | `DONE`（2026-12-03；F1/F2 已修复并复测；报告入证据） | T-144 | `artifacts/evidence/DB_FIRST/QA_REVIEW_20261203.md`；`tests/pg/P1-01_correction_alignment.sql`；`src/loregraph/p1_import.py` |
| T-146 | **BL-027c 逻辑备份/恢复演练**：对 `lg_p1_align` 执行 `pg_dump -Fc` → 新库 `pg_restore`，比对 7 类计数，并补充 13 表逐行内容哈希/序列/约束触发器比对；清理恢复库与 dump | `DONE`（2026-12-03；`DUMP/RESTORE_EXIT=0`；计数一致；内容 `5b87232e…`、change_seq=12、constraints=263、triggers=16 两库一致；仅逻辑恢复，不含 down 迁移/PITR/RTO） | T-145 | `artifacts/evidence/DB_FIRST/BL_027C_RESTORE_DRILL_20261203.md` |
| T-147 | **BL-027d 父 Document 数据库约束**：新增 019 触发器，拒绝跨 Document 父链/自父/父缺失；在 `lg_p1_align`、`lg_p1_20261203`、全新 `lg_p1_guard_fresh` 验证；回归 P1-01 与 63 项单测 | `DONE`（2026-12-03；`MIGRATIONS_OK`；`P1_PARENT_GUARD_OK`；`P1_ACCEPTANCE_OK`；`63 tests OK`；仅隔离库，无 down/并发/生产） | T-146 | `artifacts/evidence/DB_FIRST/BL_027D_PARENT_GUARD_20261203.md` |
| T-148 | **BL-027e 物理 PITR 演练**：独立临时集群开启 WAL 归档，`pg_basebackup` 后记录目标时间、插入标记、切 WAL，恢复到目标时间并验证后置标记被排除；清理临时集群 | `DONE`（2026-12-03；`PITR_VERIFIED`；恢复库仅 `before`，`count=1/max_id=1`；仅本机隔离，不含跨机/RTO/生产） | T-147 | `artifacts/evidence/DB_FIRST/BL_027E_PITR_20261203.md` |
| T-149 | **BL-027f 019 down-path**：新增 `migrations/rollback/019_parent_document_guard_down.sql` 与临时库测试脚本；安装 001–019 → down → 跨 Document 允许 → 重装 019 → guard 恢复 | `DONE`（2026-12-03；`P1_PARENT_GUARD_DOWN_PATH_OK`；仅 019，不含 013–018 down/数据逆向；临时库已清理） | T-148 | `artifacts/evidence/DB_FIRST/BL_027F_DOWN_20261203.md` |
| T-150 | **P2 只读契约导出切片**：`src/loregraph/contract_export.py` 导出 Work/Document/SourceVersion/Chapter/Evidence/Alignment/ChangeSet 为契约 v1.0.0 JSONL，并由 `loregraph.contract` 逐行校验；新增单测与 `P2-01_export.ps1` | `DONE`（2026-12-03；`P2_EXPORT_OK objects=17`；`lg_p1_align`；Assertion 未导出；无分页/鉴权/HTTP/生产） | T-149 | `artifacts/evidence/DB_FIRST/P2_CONTRACT_EXPORT_20261203.md` |
| T-151 | **P2 本机只读契约 HTTP API**：`src/loregraph/contract_api.py` 提供 `/health`、`/objects` 分页、`/objects/<id>`、`/changes`；复用导出器与契约校验；新增 6 单测与 `P2-02_api.ps1` | `DONE`（2026-12-03；`P2_API_OK objects=8 pages=3 changes=2`；仅 loopback、无鉴权、无生产） | T-150 | `artifacts/evidence/DB_FIRST/P2_API_20261203.md` |
| T-152 | **P3 结构质量扫描**：`src/loregraph/quality_scan.py` 只读检查活动版本/契约 ID/证据状态/对齐/孤儿断言与证据/实体引用/重复实体；新增 2 单测与 `P3-01_quality.ps1` | `DONE`（2026-12-03；`P3_QUALITY_OK assertions=81 orphans=77 warnings=4`；`lg_p1_align` 4 主语/2 实体宾语未解析，实体表为空；非精度评测；无生产） | T-151 | `artifacts/evidence/DB_FIRST/P3_QUALITY_SCAN_20261203.md` |
| T-153 | **BL-027g 013–018 down/重装**：新增整体破坏性 down 脚本与临时库测试；验证删除契约层/恢复旧唯一约束/重装 013–019 | `DONE`（2026-12-03；`BL027_DOWN_FULL_OK`；`DOWN_VERIFY_OK`/`UP_VERIFY_OK`；仅空白隔离库；数据不保全） | T-149 | `artifacts/evidence/DB_FIRST/BL_027G_DOWN_013_018_20261203.md` |
| T-154 | **P2 导出覆盖清单**：`contract_export.py` 显式声明 9 类未导出对象及原因，新增 `--coverage-out`、`--require-full`；JSON 输出 `unsupported`；补 1 单测 | `DONE`（2026-12-03；`--require-full` exit 3；17 对象导出不受影响；75 tests OK；仅隔离库） | T-150 | `artifacts/evidence/DB_FIRST/P2_CONTRACT_EXPORT_20261203.md` §5 |
| T-155 | **P2 API 覆盖端点和 501**：`/coverage` 暴露 supported/unsupported；`/objects?type=<未导出>` 返回 501 及原因；`P2-02_api.ps1` 增断言 | `DONE`（2026-12-03；`P2_API_OK`；`/coverage` 9 类；Assertion 501；仅 loopback） | T-151/T-154 | `artifacts/evidence/DB_FIRST/P2_API_20261203.md` §2/§4 |
| T-156 | **P1-03 并发评审/应用冲突测试**：`tests/pg/P1-03_review_race.ps1` 两并发 review 仅一个生效、两并发 apply 仅一个 ChangeSet；测试前建 CR/清理历史 `qa-seed` 残留、测试后清理 | `DONE`（2026-12-03；修复 QA F1 后三次 `P1_REVIEW_RACE_OK`，review_block_ms 3121–3170、apply_block_ms 1772–1938，exit 0；仅数据库函数/测试夹具，不覆盖多 CR/崩溃/连接池/完整 T8） | T-144 | `artifacts/evidence/DB_FIRST/P1_03_REVIEW_RACE_20261203.md`；QA F1 见 `QA_RELEASE_20261203.md` |
| T-157 | **FILE_MAP 哈希基线校准**：新增 `scripts/harness/check_file_hashes.py`（`--check/--update`，校验并重写 SHA256/大小/行数）与 4 项单测；审计 279 行，修复 50 行陈旧哈希；precommit 改为 `release_check.py --no-write`，不再改写受控证据 | `DONE`（2026-12-04 补强；hash+size/line 双校验；4 tests；279 行批量校准后 0/0；仅哈希一致性，不校大小/行数/语义） | — | `artifacts/evidence/DB_FIRST/FILE_MAP_HASH_AUDIT_20261203.md`；QA F2/F3 |
| T-158 | **本机隔离恢复 runbook**：汇总已验逻辑恢复、物理 PITR（仅独立 toy 集群单表 marker）、019/013–018 down 与重装；明确不适用生产、RPO/RTO/跨机未建立 | `DONE`（2026-12-03；文档；引用既有证据，不新增执行；PITR 范围已在 QA F4 后收紧） | T-145/T-146/T-148/T-149/T-153 | `docs/operations/RECOVERY_RUNBOOK.md` |
| T-159 | **独立 QA FAIL 修复**：修复 P1-03 `FROM pg_sleep` 顺序、补阻塞断言与 `qa-seed` 清理；precommit 改 `--no-write`，重算 FILE_MAP；收紧 runbook PITR 范围；P2/P3 证据补 `PGPASSWORD` 前置 | `DONE`（2026-12-03；修复后 P1-03 三次通过；第二轮独立 QA `PASS WITH ISSUES`，F1–F6 FIXED；I-1/I-2 已修、I-3 CRLF 依赖记录） | T-156/T-157/T-158 | `artifacts/evidence/DB_FIRST/QA_RELEASE_20261203.md`、`QA_RELEASE_REMEDIATION_20261203.md`、`QA_RELEASE_2_20261203.md`、`P1_03_REVIEW_RACE_20261203.md` |
| T-160 | **P2 API 并发只读 smoke**：8 线程 × 4 请求覆盖 health/coverage/objects/changes，全部 200/JSON 合法；明确不测一致性/延迟/吞吐 | `DONE`（2026-12-03；`P2_API_CONCURRENCY_OK requests=32 status=200`；仅隔离库 smoke） | T-155；BL-029 | `tests/pg/P2-03_api_concurrency.py`、`artifacts/evidence/DB_FIRST/P2_API_20261203.md` §5.1 |
| T-161 | **P2 Span 独立导出**：`source.span` → 契约 SpanRecord；旧 fingerprint 二次 sha256；未导出 9→8 类，导出 17→25 对象 | `DONE`（2026-12-03；`P2_EXPORT_OK objects=25`；`P2-01`/`P2-03` 通过；仅隔离库） | T-150/T-154；BL-029 | `src/loregraph/contract_export.py`、`tests/pg/P2-01_export.ps1`、`P2_CONTRACT_EXPORT_20261203.md` §8 |
| T-162 | **P2 ExtractionRun 导出**：`contract.v_extraction_run` → 契约 ExtractionRun；P2-01 临时建/清运行记录；未导出 8→7 类，导出 25→26 对象 | `DONE`（2026-12-03；`P2_EXPORT_OK objects=26`；`P2-01` exit 0；单测 6 tests；仅隔离库） | T-161；BL-029 | `src/loregraph/contract_export.py`、`tests/unit/test_contract_export.py`、`tests/pg/P2-01_export.ps1`、`P2_CONTRACT_EXPORT_20261203.md` §9 |
| T-163 | **P1/P2/P3 最终整体回归**：M1–M6、P1-01/02、P1-03 并发、P2 导出 26 对象/API/32 请求、P3 扫描在同库连续执行 | `DONE`（2026-12-03；8 SQL + 5 脚本全 exit 0；另在 fresh `lg_final_e2e` 安装 001–019 并导入 mini v1/v2，M1–M6/P1/P2 全通过（含 P2-03 32 请求）；`FINAL_REGRESSION_20261203.md`；仅隔离库/Lead 自测） | T-142/T-156/T-161/T-162；BL-027/BL-029 | `artifacts/evidence/DB_FIRST/FINAL_REGRESSION_20261203.md` |
| T-164 | **P2 ChangeSet 导出探针**：在隔离库创建真实 CR→review→apply，导出 `chg_` 并校验 before/after/seq，随后 rollback 并清理探针行 | `DONE`（2026-12-03；`P2_04_CHANGESET_EXPORT_OK`；清理后 request/change_set=0；仅隔离库/Lead 自测） | T-163；BL-029 | `tests/pg/P2-04_changeset_export.py`；`P2_CONTRACT_EXPORT_20261203.md` §10 |
| T-165 | **第三轮独立 QA（45a7cf7）**：QA3 `PASS WITH ISSUES`；Medium P2-04 cleanup 仅告警已修为断言 0/0/exit 1；Low seq/ID 断言、FILE_MAP #1 size、#356 状态已修 | `DONE`（2026-12-03；80 tests；P2-04 两次 `P2_04_CHANGESET_EXPORT_OK` + `P2_04_CLEANUP_OK`；QA3 报告 #361；仅隔离库） | T-164；BL-029 | `artifacts/evidence/DB_FIRST/QA_RELEASE_3_20261203.md`；`tests/pg/P2-04_changeset_export.py` |

| T-166 | **ChangeRequest 契约导出**：`contract_export` 新增只读 CR 查询；`P2-04` 断言真实 CR 导出与 target；支持 10 类/未导出 6 类 | `DONE`（2026-12-03；81 tests；`P2_04_CHANGESET_EXPORT_OK ... request=crq_...`；独立 QA `PASS WITH ISSUES`，F1–F5 已修；仅隔离库） | T-165；BL-029 | `artifacts/evidence/DB_FIRST/P2_CONTRACT_EXPORT_20261203.md` §11；`tests/unit/test_contract_export.py` |
| T-167 | **全新库 6h 最终回归**：`lg_6h_final` 从零安装 001–019、导入 mini v1/v2、M1–M6/P1-01/02 全部 SQL 验收、导出 25 对象、质量扫描 | `DONE`（2026-12-04；`MIGRATIONS_OK`、2 versions/8 spans/8 valid evidence/4 assertions/1 alignment、8 SQL exit 0、`EXPORT=0`/`QUALITY=0`；仅本机隔离空白库） | T-163；BL-029/BL-030 | `artifacts/evidence/DB_FIRST/FRESH_6H_FINAL_20261203.md` |
| T-168 | **fresh 6h 独立 QA**：qa-6h 在 `qa_fresh_6h` 独立重建复验 | `DONE`（2026-12-04；`PASS WITH ISSUES` 0C/0H/0M/3L；L1–L3 已修；81 tests/precommit/hash PASS） | T-167；BL-029 | `artifacts/evidence/DB_FIRST/QA_FRESH_6H_20261203.md` |
| T-169 | **`--parent-version` UUID 别名**：接受 contract_id 或 source_version UUID，解析后再走父链/幂等校验 | `DONE`（2026-12-04；`lg_6h_final` UUID 解析 → `already_imported`，14 项 P1 单测；全量 84） | T-143；BL-028 | `src/loregraph/p1_import.py` / `tests/unit/test_p1_import.py` |
| T-170 | **UUID 父版本独立 QA**：qa-uuid 复核 77af573 | `DONE`（2026-12-04；`PASS WITH ISSUES` 0C/0H/2M/4L；M-1/M-2/L 已修；84 tests） | T-169；BL-028 | `artifacts/evidence/DB_FIRST/QA_UUID_20261203.md` |
| T-171 | **6h 会话报告**：记录 P1/P2/P3/恢复/QA/限制/恢复入口 | `DONE`（2026-12-04；`docs/operations/SESSION_6H_20261203.md`；明确未满 6h） | T-140…T-170 | `docs/operations/SESSION_6H_20261203.md` |
| T-172 | **6h 末轮独立 QA**：qa-session 复核 `af2b2fd`（最终树 `91a4dea`） | `DONE`（2026-12-04；`PASS WITH ISSUES` 0C/1H/2M/5L；M-1 恢复日志、M-2 首轮 FAIL、H-1 工时已修） | T-171；BL-028 | `artifacts/evidence/DB_FIRST/QA_SESSION_6H_20261203.md` |
| T-173 | **恢复库验收留存日志**：`RESTORE_6H_20261203.log` | `DONE`（2026-12-04；源库 1/2/8/8/4/1；8 SQL exit 0） | T-146；T-172 | `artifacts/evidence/DB_FIRST/RESTORE_6H_20261203.log` |
| T-174 | **6h 修复轮独立复核**：qa-session-verify 复核 4edf0cf | `DONE`（2026-12-04；`PASS WITH ISSUES` 0C/0H/0M/2L/4I；H-1/M-2 CLOSED，M-1 按口径 CLOSED） | T-172；BL-028 | `artifacts/evidence/DB_FIRST/QA_SESSION_6H_VERIFY_20261203.md` |
| T-175 | **冷克隆 + 全新库交付验证** | `DONE`（2026-12-04；001–019、v1/v2、`P1_ACCEPTANCE_OK` exit 0；临时库已删） | T-174 | `artifacts/evidence/DB_FIRST/COLD_CLONE_DB_20261203.log` |
| T-176 | **冷克隆 + 全 SQL + 导出验证** | `DONE`（2026-12-04；001–019、v1/v2、M1–M6/P1-01/P1-02、导出全 0；临时库已删） | T-175 | `artifacts/evidence/DB_FIRST/COLD_FULL_DB_20261203.log` |
| T-177 | **恢复自动回放脚本** | `DONE`（2026-12-04；`RESTORE_VERIFY_OK`，源/目标哈希、计数、seq、约束/触发器一致；临时库已删） | T-176 | `scripts/harness/restore_verify.ps1` |
| T-178 | **BL-025 校验器加固（无 schema 变更）**：Schema 轻量元检查、Unicode 码点测试、Python/DB 哈希一致性；修复 T-175–T-177 自依赖 | `DONE`（2026-12-04；契约 26 tests、全量 89 tests；`P0_02_DB_PARITY_OK`；新增 `maxLength` 强制；仅隔离库） | T-137；BL-025 | `src/loregraph/contract.py`；`tests/unit/test_contract.py`；`tests/pg/P0-02_validator_db_parity.sql`；`artifacts/evidence/DB_FIRST/BL_025_VALIDATOR_20261204.md` |
| T-179 | **P2 导出确定性**：导出结果按类型顺序+对象 ID 稳定排序；同一库连续两次导出字节一致；新增 `P2-05_export_determinism.py`（`obj=25 hash=...`） | `DONE`（2026-12-04；`P2_DETERMINISM_OK objects=25`；仅隔离库） | T-150；BL-029 | `src/loregraph/contract_export.py`；`tests/unit/test_contract_export.py`；`tests/pg/P2-05_export_determinism.py` | 两次导出 SHA256 相同 |
| T-180 | **契约测试与验收矩阵**：新增 `CONTRACT_TEST_MATRIX.md`（16 类对象/导出/DB 来源/T1–T8/缺口）与一致性单测，防止文档与 Schema/导出面漂移 | `DONE`（2026-12-04；2 tests；91 tests） | T-179；BL-024 | `docs/contracts/CONTRACT_TEST_MATRIX.md`；`tests/unit/test_contract_matrix.py` | 文档行与 `PREFIX_BY_TYPE`/导出面一致 |
| T-181 | **质量阈值门禁**：`quality_scan.py` 增加 `gate_status` 与 `--max-warnings`；单测覆盖 strict/上限边界 | `DONE`（2026-12-04；3 tests；92 tests；`lg_p1_align` max1=exit1/max2=exit0） | T-152；BL-030 | `src/loregraph/quality_scan.py`；`tests/unit/test_quality_scan.py`；`artifacts/evidence/DB_FIRST/P3_QUALITY_SCAN_20261203.md` §8 | 阈值行为可重复；正式阈值/精度仍待用户裁定 |
| T-182 | **Assertion 导出 readiness 诊断**：`contract_export readiness` 统计可安全映射条数，不合成 ID、不写库 | `DONE`（2026-12-04；`lg_p1_align` 4/0、样书 81/0 exportable；8 tests；全量 94） | T-166；BL-029 | `src/loregraph/contract_export.py`；`tests/unit/test_contract_export.py`；`P2_CONTRACT_EXPORT_20261203.md` §12 | `readiness` 可重复；Assertion 仍不导出 |
| T-183 | **质量扫描实体缺口显式化**：metrics 增加 entities_total/entity_aliases_total；实体表为空时新增 warning | `DONE`（2026-12-04；4 tests；全量 95；`P3_QUALITY_OK warnings=5`） | T-181；BL-030 | `src/loregraph/quality_scan.py`；`tests/unit/test_quality_scan.py`；`P3_QUALITY_SCAN_20261203.md` §9 | 告警可重复；不创建实体 |
| T-184 | **API Assertion readiness 端点**：`GET /readiness` 暴露 exportable/blocked/reasons | `DONE`（2026-12-04；`P2_API_OK`；total=4/exportable=0） | T-182；BL-029 | `src/loregraph/contract_api.py`；`tests/pg/P2-02_api.ps1`；`P2_API_20261203.md` §8 | 端点只读；不导出 Assertion |
| T-185 | **down 幂等补测**：019 down 二次执行 + 013–018 整体 down 二次执行 | `DONE`（2026-12-04；`DOWN_RERUN_OK`；`P1_PARENT_GUARD_DOWN_PATH_OK`） | T-149；BL-026 | `tests/pg/BL-027_down.ps1`；`BL_027F_DOWN_20261203.md` §4 | 不声称每个迁移单独 down |
| T-186 | **Interpretation 契约导出**：11 类支持/5 类未导出，work/evidence ID 映射 | `DONE`（2026-12-04；临时 `int_p2_probe` 导出校验通过） | T-161；BL-029 | `contract_export.py`；`test_contract_export.py`；`P2_CONTRACT_EXPORT_20261203.md` §12 | `provenance=import` 不导出 |
| T-187 | **readiness 别名解析**：subject/entity object 同时匹配 canonical_name 与 entity_alias.alias | `DONE`（2026-12-04；`P2_READINESS_ALIAS_OK before=0 after=1`） | T-182；BL-029 | `contract_export.py`；`tests/pg/P2-06_readiness_alias.py` | 只读诊断；不导出 Assertion |
| T-188 | **accepted 断言证据 critical 检查**：accepted 无 valid evidence 即 critical | `DONE`（2026-12-04；探针 critical/exit 1；清理后恢复） | T-183；BL-030 | `quality_scan.py`；`test_quality_scan.py`；`P3_QUALITY_SCAN_20261203.md` §10 | 只读扫描；未改 schema |
| T-189 | **质量扫描别名一致性**：未解析统计同时匹配 canonical_name/entity_alias | `DONE`（2026-12-04；P2-06 增加 scan 断言） | T-187；BL-030 | `quality_scan.py`；`P2-06_readiness_alias.py` | 只读；不改 schema |
| T-190 | **API `/schema` 端点**：只读返回冻结 JSON Schema | `DONE`（2026-12-04；`$defs.Envelope/Assertion` 断言通过） | T-184；BL-029 | `contract_api.py`；`P2-02_api.ps1`；`P2_API_20261203.md` §9 | 不替代契约变更流程 |
| T-191 | **契约导出 `--type` 过滤**：按对象类型导出，供 AI 消费者按需拉取 | `DONE`（2026-12-04；单类型 Evidence=8，9 tests） | T-162；BL-029 | `contract_export.py`；`test_contract_export.py`；`P2_CONTRACT_EXPORT_20261203.md` §14 | 过滤不改 coverage 语义 |
| T-192 | **API `/quality` 端点**：只读结构质量扫描 | `DONE`（2026-12-04；P2-02 通过） | T-184/T-190；BL-030 | `contract_api.py`；`P2-02_api.ps1`；`P2_API_20261203.md` §9 | 只诊断不修数据 |
| T-193 | **API `/quality` 阈值参数**：`max_warnings`/`strict` 返回 `gate_ok`/`gate_exit` | `DONE`（2026-12-04；P2-02 通过） | T-192；BL-030 | `contract_api.py`；`P2-02_api.ps1`；`P2_API_20261203.md` §9.1 | 参数非法 400；只读 |
| T-194 | **Assertion 实体复核队列**：只读列出未解析主语/实体宾语，不创建实体/不导出 | `DONE`（2026-12-04；lg_p1_align 4 入队/4 主语/2 宾语；2 tests） | T-192；BL-030 | `entity_review.py`；`test_entity_review.py`；`ENTITY_REVIEW.md`；证据 | 精确匹配仅；不修数据 |
| T-195 | **API `/review/entities` 端点 + coverage 清单断言**：只读实体复核队列；P2-02 断言 11 支持/5 未导出 | `DONE`（2026-12-04；total/queued/limit + 清单通过） | T-194；BL-030 | `contract_api.py`；`P2-02_api.ps1`；`P2_API_20261203.md` §10 | 不创建实体/不导出 Assertion |

## 3. 新任务登记格式

```markdown
## T-xxx <标题>
- 目标：
- 输入定位（先经 `FILE_MAP.md`/`PROJECT_STATE.md`；引用路径/哈希，不整篇复制）：
- 预期输出：
- 依赖：
- write_scopes（advisory）：
- 验收标准（含负向用例）：
- 证据要求：
- 审批需求：
- 状态：TODO | IN_PROGRESS | WAITING | BLOCKED | DONE | ACCEPTED
- 评审门（独立 Reviewer + 证据路径 + 结论三档 PASS/PASS WITH ISSUES/FAIL；Lead 不自评）：
- 负责人（role）：
```

> 派发与回传使用 `AGENTS.md` Part C4（协议 §11 十二字段）。本表不复制 `PROJECT_STATE.md` 的阶段/阻塞状态。

## 4.1 插件调查结论（T-045，2026-10-31；**未安装、未启用**）

| 插件 | 版本/许可 | 兼容性 | 权限/能力 | 结论 |
|---|---|---|---|---|
| `@mrweicodes/dsh-loop-guard` | 1.0.10 / MIT | peer 依赖覆盖 dsh `0.2.0-* <0.3.0`（与本机 `0.2.0-rc.1` 相容）；bundle patch 安装（profile 级） | 观测/打断 LLM 流并重发请求；npm 元数据未声明权限清单（权限面需实测复核） | **暂不引入**：profile 级影响所有工作区；重发增加 token 成本；需权限审查与回滚方案 |
| `think-like-codex` | 0.1.2 / MIT | 仅声明 `node>=20`；**未声明 dsh engines**（兼容性未验证，`UNKNOWN`） | 注入 planning/evidence/anti-loop 策略（prompt/策略层） | **不引入**：与本项目 `AGENTS.md` Part A/B 治理重叠且可能冲突（禁止通过 preset 注入协议） |
| `dsh-budget` | 0.4.20 / Apache-2.0 | dsh engines 含 `0.2.0-0 <0.3.0`；依赖 `dsh-token-meter`（本机已有）；bundle patch + client | 声明权限 `network:outbound` / `session:append` / `native-code:none`；webhook 告警（外发） | **暂缓**：需隐私/外发评审与批准；当前用现有 `tokenUsage` 投影即可（Reuse Before Rewrite） |

**统一结论：** 三者均为第三方 **profile 级**插件（会改变全局 profile，影响所有工作区含 Legacy 会话）；本轮不安装、不启用、不改 Harness 全局配置。已登记 `BACKLOG.md` BL-015 与 T-046 待用户决定。

## 4.2 长期规划/恢复生态扫描（T-047，2026-10-31；只读、未安装）

| 类别 | 候选（版本/许可） | 判断 | 依据 |
|---|---|---|---|
| 检查点/恢复 | `dsh-checkpoint-rewind` 0.6.34 / Apache-2.0（声明 git:r/w 等权限） | 候选（需批准+隔离试装） | 与原生 checkpoint 重叠；权限偏高 |
| 预算 | `dsh-budget` 0.4.20 / Apache-2.0（network:outbound 等） | 候选（需隐私评审） | webhook 外联 |
| 循环防护 | `@mrweicodes/dsh-loop-guard` 1.0.10 / MIT | 候选（已知先例） | 打断+重发；同名分叉 |
| 规划/目标 | `@goodandready/dsh-goal` 0.2.33 / MIT | 观察 | 与原生 goal 重叠、范围过宽 |
| 任务板（3） | `dsh-todo-board` / `dsh-taskboard-kit` / `dsh-task-ledger` | 忽略/观察 | 与 `PROJECT_STATE`/`TASKS` 单一权威冲突；部分自行开会话 |
| 总控 | `@menghuan1918/dsh-apollo` / `@nanmicoder/dsh-agent-teams` | **拒绝** | 实质为第二套总控（双 Planner） |
| 规划占位 | `dsh-plugin-planner` 0.0.1 | 忽略 | 自述 name reserved，不可用 |

**结论：** 不引入任何插件；原生已覆盖规划/恢复核心面；缺口在跨会话任务级续跑与无进展自动检测，先由 T-050 实测原生行为再决定。**未安装/未启用/未写文件。**

> 详细评估：`docs/plans/LONG_HORIZON_PLANNING_AND_RECOVERY.md` §5.1；证据为 registry.npmjs.org 的 `/latest` 元数据（Research Agent 只读抓取）。

## 4.3 depends_on 登记表（机器可读；`ready_set_check.ps1` 解析）

> 规则：`—`=无依赖；依赖全部处于 `DONE/ACCEPTED` 时进入 ready-set；不在主表的依赖报 `UNKNOWN-DEP`。**本表为自动化来源；主表"依赖/前置"列保留人工说明。**

| 任务 | depends_on |
|---|---|
| T-025 | — |
| T-026 | T-025 |
| T-027 | T-026, T-022 |
| T-028 | T-027 |
| T-029 | T-027, T-028 |
| T-030 | — |
| T-031 | T-022, T-023 |
| T-037 | T-036, T-022, T-024, T-051 |
| T-038 | T-037 |
| T-048 | T-047 |
| T-049 | T-048 |
| T-050 | T-047 |
| T-051 | — |
| T-052 | — |
| T-053 | T-052 |
| T-055 | — |
| T-056 | T-055 |
| T-057 | T-037, T-038 |
| T-058 | — |
| T-059 | T-058 |
| T-060 | T-061 |
| T-061 | T-059 |
| T-062 | — |
| T-063 | T-061 + N4-START |
| T-064 | T-063 |
| T-065 | — |
| T-066 | T-065 + 用户输入批准 |
| T-067 | — |
| T-068 | — |
| T-069 | T-067 + T-068 |
| T-070 | T-069 |

## 4.5 Token 归属记账（2026-10-31 起；`token_ledger.ps1` 解析）

> 规则：新任务完成时由 Lead 登记一行；字段取 `session_projcache` 投影的**该任务所属会话累计值差分**。无法按任务拆分时 `output` 等同列填 `UNKNOWN`。**估算值必须标"估算"，不得写 `VERIFIED`。**
> 历史基线（2026-10-31 审计，事实值）：26 会话 output 1,243,401 / uncached 3,304,997 / cacheRead 148,183,552。

| 任务 | Session | Agent | 任务标识 | cacheRead | uncached | output | 证据类别 |
|---|---|---|---|---|---|---|---|
| BASELINE-20261031 | 多会话（26） | lead+subagent | 2026-10-31 全量审计基线 | 148,183,552 | 3,304,997 | 1,243,401 | `VERIFIED`（投影实测，见 `HARNESS-USAGE/TOKEN_USAGE_AUDIT_20261031.md`） |
| T-052 | `6fe2c2d3` | lead | Token 控制规则落地（C12/§7/§4.5/§4.6） | UNKNOWN | UNKNOWN | UNKNOWN | `UNKNOWN`（任务级不可拆分；会话累计见下一行） |
| BASELINE-T-052 | `6fe2c2d3` | lead | 观测起点（本任务结束时） | 122,966,656 | 1,864,073 | 602,081 | `VERIFIED`（投影实测，`token_ledger.ps1` 可复算） |
| T-053 | — | — | 下一阶段首个新任务起逐任务登记 | UNKNOWN | UNKNOWN | UNKNOWN | `TODO` |
| T-071 | T-069 |
| T-072 | T-071 |
| T-073 | T-072 |
| T-074 | T-073 |
| T-075 | T-074 |
| T-077 | — |
| T-078 | T-077 |
| T-080 | T-078 |
| T-081 | **CI 实现**（workflow：迁移幂等+SQL验收+语法/secret） | `BLOCKED`（token 缺 `workflow` scope；模板 `docs/plans/ci.yml.template`；需用户 `gh auth refresh -s workflow`） | T-080 | `docs/plans/ci.yml.template`；GitHub issue |
| T-082 | T-078 |
| T-083 | T-078 |
| T-084 | T-078 |
| T-085 | T-078 |
| T-086 | T-084 + T-085 |
| T-087 | T-078 |
| T-088 | T-084 |

## 4.6 观测指标定义（对照用；只记录，不设硬上限）

| 指标 | 定义 | 基线值（2026-10-31） |
|---|---|---|
| M1 主会话 Output 占比 | 主会话 output / 全部 output | **60.8%**（755,591 / 1,243,401） |
| M2 校验类子代理 Output | "一致性校验/验证"类子代理 output 合计 | **196,236**（8 会话） |
| M3 评审类任务 Output | 独立评审/复核类 output 合计 | **200,492**（5 会话） |
| M4 重复读取次数 | 同参数 `read/grep/glob` 重复调用数 | **5**（dupReadCalls） |
| M5 单任务平均 Output | output / 任务数 | **47,823**（1,243,401 / 26 会话，按会话近似为任务） |

## 4.4 预算台账（轻量；`budget_warn.ps1` v2 解析）

> **口径（CONSULT-02 裁定，2026-10-31）：**
> 1. **阶段预算 = 该阶段全部归属会话的 billed 之和**（不是单会话）。
> 2. `billed = uncachedInputTokens + outputTokens`。
> 3. `cacheRead` **单独记录、不计入 billed**。
> 4. 阶段归属以 `docs/operations/SESSION_PHASES.md` 为准；**不得**用文件最近修改时间代替。
> 5. 跨阶段会话**整体标 `UNKNOWN`**，不计入任何阶段，单独报告（不静默计入或丢弃）；同一会话只计一次。
> 6. 时间预算为人工记录；预警处置见 `ENGINEERING_RULES.md` §6（C11）与 §7（C12）。**暂不启用每任务硬性预算门禁。**
>
> **历史实测（非新预算）：** 2026-10-31 全量会话 billed 合计约 **4,599,873**（审计时点值，见 `HARNESS-USAGE/TOKEN_USAGE_AUDIT_20261031.md`）。该数包含跨阶段会话，与下方 2M 基准不是同一口径，**不得直接相减或据此调高预算**。

| 范围 | 预算（tokens） | 预警阈值 | 时间预算 | 说明 |
|---|---|---|---|---|
| 会话累计 | 4,000,000 | 80% | 人工记录 | 单会话视角（legacy 视图，**不作阶段预算依据**） |
| N1 阶段 | 2,000,000 | 80% | 2026-10-31 起 2 天 | **阶段级**：N1 归属会话 billed 之和（历史基准暂时保留，未调整） |

## 4.7 预算口径纠正记录（2026-10-31，CONSULT-02）

| 项 | 旧口径（v1 脚本） | 新口径（v2 脚本） |
|---|---|---|
| 被测量 | 最近修改的**单个 Session** 的累计 billed | 该阶段**全部归属会话**的 billed 之和 |
| 归属依据 | 文件 `LastWriteTime`（隐式） | `docs/operations/SESSION_PHASES.md`（人工登记 + 会话元信息） |
| 跨阶段会话 | 全额计入该会话所属"阶段" | 标 `UNKNOWN`，不计入任何阶段，单独报告 |
| 重复计入 | 无保护 | 按目录名去重 |
| **旧告警 123.1% / 124.3%** | 实为"单会话 6fe2c2d3 累计 / 2,000,000" | **作废**，不代表 N1 阶段消耗 |
| **新口径 N1 阶段** | — | **51.6%**（1,031,035 / 2,000,000；15 个归属会话） |

> 注：本节为纠正记录；预算数值表见上方 §4.4（唯一来源），此处不重复。原 2M 基准按裁定保留未调整。

## 4.8 编号缺号记录（T-054）

> **T-054 = 历史引用缺号（不补造、不重编号；原始任务内容待追溯）。**
> - 既有引用：`PROJECT_STATE.md:86,315`、`FILE_MAP.md:126,182` 以 T-054 引用"阶段预算口径修正（CONSULT-02）"；
> - 台账现状：本表**无 T-054 条目**（历史最高 T-053；本次新增 T-055/T-056）；
> - 可证产物：`docs/operations/SESSION_PHASES.md`、`scripts/harness/budget_warn.ps1`、`ENGINEERING_RULES.md:131`、本文件 §4.4/§4.7 记录 CONSULT-02 口径；
| T-196 | **API/导出 QA 修复**：死单测移入类内、Entity 口径澄清、计数/文档统一 | `DONE`（2026-12-04；99 tests；QA_API 报告 #383） | T-195；BL-029 | QA_API_20261204.md；test_contract_export.py；CONTRACT_API.md | 不实现 Entity 导出 |
| T-197 | **API 未知 type 400**：未知对象类型从 200 空页改为 400；已知未导出保持 501 | `DONE`（2026-12-04；P2_API_OK） | T-195；BL-029 | `contract_api.py`；`P2-02_api.ps1`；`P2_API_20261203.md` §10.3 | 不改变 supported/unsupported 清单 |
| T-198 | **API 可选 Bearer 鉴权**：`--token`；`/health` 公开，其余 401/200 | `DONE`（2026-12-04；P2_API_AUTH_OK） | T-197；BL-029 | `contract_api.py`；`P2-07_api_auth.ps1`；`P2_API_20261203.md` §11 | 仍 loopback/无限流/TLS |
| T-199 | **/health 暴露迁移版本**：返回 `schema_version`，P2-02 断言 ≥19 | `DONE`（2026-12-04；P2_API_OK） | T-198；BL-029 | `contract_api.py`；`P2-02_api.ps1`；`P2_API_20261203.md` §11.1 | 只读；不改变迁移 |
| T-200 | **P2/P3 整体回归**：P2-01…P2-07 + P3-01 + 99 tests 全通过 | `DONE`（2026-12-04；8 脚本 exit 0） | T-199；BL-029/030 | `FULL_REGRESSION_20261204.md` | 不重跑 schema SQL；无 QA |
| T-201 | **API `/metrics`**：进程内请求计数（状态/路径/uptime），重启清零 | `DONE`（2026-12-04；P2_API_OK） | T-199；BL-029 | `contract_api.py`；`P2-02_api.ps1`；`P2_API_20261203.md` §12 | 无持久化/无 Prometheus |
| T-202 | **psql 查询超时**：30s，`TimeoutExpired`→`ExportError`/API 503 | `DONE`（2026-12-04；单测） | T-201；BL-029 | `contract_export.py`；`test_contract_export.py`；P2 证据 §13 | 仅超时保护，非重试/熔断 |
| T-203 | **API 鉴权加固**：`--token-file` 首行读取（与 `--token` 互斥）、`hmac.compare_digest` | `DONE`（2026-12-04；P2_API_AUTH_OK） | T-198；BL-029 | `contract_api.py`；`P2-07_api_auth.ps1`；P2 证据 §14 | 无 TLS/无 token 轮换 |
| T-204 | **token-file 纯函数与测试**：首行读取/空/缺失；3 项单测 | `DONE`（2026-12-04；103 tests） | T-203；BL-029 | `contract_api.py`；`test_contract_api.py`；P2 证据 §15 | 无 token 轮换 |
| T-205 | **JSON 安全响应头**：nosniff / no-referrer；P2-02 断言 | `DONE`（2026-12-04；P2_API_OK） | T-198；BL-029 | `contract_api.py`；`P2-02_api.ps1`；P2 证据 §16 | 无 CSP/HSTS |
| T-206 | **Assertion 绑定就绪分析**：只读 SQL + `analyze()`；lg_p1_align 4 条全 blocked、样书 81 条全 blocked | `DONE`（2026-12-04；107 tests） | T-190；BL-033 | `assertion_binding.py`；单测；`ASSERTION_BINDING.md`；证据 | 不迁移/不回填/不导出 |
| T-207 | **Assertion 复核队列 API**：`/review/assertions?limit=N` 返回 blocked rows/reasons | `DONE`（2026-12-04；109 tests） | T-206；BL-033 | `assertion_binding.py`；`contract_api.py`；`P2-02` | 只读；不修复 |
| T-208 | **Assertion/Entity 绑定方案**：迁移 020 草案（实体/断言列、唯一回填、导出/验收/风险） | `DONE`（2026-12-04；DESIGN ONLY，未执行） | T-206；BL-033 | `ASSERTION_ENTITY_BINDING_PLAN.md` | 需用户批准 AP-07 新批次后才可实施 |
| T-209 | **FILE_MAP 未哈希行可见性**：`check_file_hashes` 报告 `unhashed`，`--require-all` 严格失败；测试 5 项 | `DONE`（2026-12-04） | T-157；BL-031 | `scripts/harness/check_file_hashes.py` | 默认行为兼容；当前 71 行未哈希 |
| T-210 | **冷克隆 110 tests/导出复验**：干净 clone 跑 110 tests、25 对象导出、JSONL 校验 0 错误 | `DONE`（2026-12-05） | T-209；BL-029 | `COLD_CLONE_110_20261205.md` | 只读；临时 clone 已删除 |
| T-211 | **API `/health` 暴露 `token_required`**：不泄露 token，仅标识是否启用鉴权；P2-02/P2-07 断言 | `DONE`（2026-12-05） | T-198；BL-029 | `contract_api.py` | 110 tests；P2_API_OK/P2_API_AUTH_OK |
| T-212 | **QA_API_BINDING 修复**：`/changes` 超大 since→400；非 ASCII token→401；空 literal/event 宾语 reasons；`work_ids` 映射契约 `wrk_`；`read_token_file` 测试名更正 | `DONE`（2026-12-05） | T-211；BL-029/BL-030 | `QA_API_BINDING_20261204.md` | 112 tests；P2-02/P2-07 通过 |
| T-213 | **Assertion 绑定实体路径验证**：临时插入 5 个 accepted 实体（林舟/信/白发老人/北塔/旧书店），分析 4 条断言全部 fully_bound（subject 4/object 2），finally 按 entity_id 清理 | `DONE`（2026-12-05） | T-212 | `tests/pg/P2-08_binding_entities.py`；`P2_08_BINDING_OK total=4 fully_bound=4` | 仅 `lg_p1_align`；未改 schema |
| T-214 | **空 token 拒绝**：`--token`/`--token-file` 解析后若为空白，`parser.error` exit 2；避免空串绕过鉴权 | `DONE`（2026-12-05） | T-203 | `tests/unit/test_contract_api.py::TokenFileTests::test_empty_token_is_rejected` | 113 tests；不做生产鉴权 |
| T-215 | **绑定歧义路径验证**：插入同名不同 type 的两个实体（person/place `林舟`），分析结果 subject_ambiguous=2、subject_missing=2、fully_bound=0；finally 清理 | `DONE`（2026-12-05） | T-213 | `tests/pg/P2-09_binding_ambiguity.py`；`P2_09_AMBIGUITY_OK` | 仅 `lg_p1_align`；不持久化 |
| T-216 | **跨 type 重名质量告警**：新增 `cross_type_duplicate_entity_names`，绑定按名称匹配时同名不同 type 可产生歧义；P2-09 断言 metric=1 + warning | `DONE`（2026-12-05） | T-215 | `QUALITY_SCAN.md`；`P3_QUALITY_SCAN_20261203.md` | 仅静态/隔离；不改变绑定决策 |
| T-217 | **全套 P2/P3 回归**：P2-01…P2-09 + P3-01 共 10 个脚本全部 exit 0；P2-08/09 临时实体清理 | `DONE`（2026-12-05） | T-213/T-215 | `FULL_REGRESSION_20261204.md` §2026-12-05 | 113 tests；仅隔离库 |
| T-218 | **非 ASCII token 拒绝**：启动时校验 token 为 ASCII，避免 compare_digest TypeError 造成“配置成功但永远 401” | `DONE`（2026-12-05） | T-214 | `tests/unit/test_contract_api.py` | 114 tests |
| T-219 | **metrics 路径基数收敛**：`/objects/<id>`→`/objects/:id`，未知路径→`/other`；P2-02 断言 | `DONE`（2026-12-05） | T-201 | `tests/unit/test_contract_api.py`、`P2-02_api.ps1` | 115 tests |
| T-220 | **绑定别名路径**：P2-08 用 canonical `旧书店（分店）` + alias `旧书店`，4 条仍 fully_bound；清理 alias/entity | `DONE`（2026-12-05） | T-213 | `tests/pg/P2-08_binding_entities.py` | 仅隔离库 |
| T-221 | **`/review/assertions` 契约 work_id 断言**：P2-02 校验 `rows[0].work_ids[0]` 以 `wrk_` 开头 | `DONE`（2026-12-05） | T-207/T-212 | `P2-02_api.ps1` | 115 tests；仅隔离 |
| T-222 | **P2/P3 复跑**：7 个 PowerShell + 6 个 Python 验收脚本全部 exit 0；记录对象数差异原因 | `DONE`（2026-12-05） | T-221 | `FULL_REGRESSION_20261204.md` | 仅隔离 |
| T-223 | **P2/P3 验收运行器**：显式 10 项脚本、前置检查、JSON 输出；单测 4 项；实跑 10/10 exit 0 | `DONE`（2026-12-05） | T-222 | `acceptance_runner.py` / `ACCEPTANCE_RUNNER_20261205.md` | 仅隔离；119 tests |
| T-224 | **验收运行器 SQL 套件**：M1-01…M6-01、P0-02、P1-01、P1-02 共 9 项全 exit 0；`sql_command` 单测 | `DONE`（2026-12-05） | T-223 | `acceptance_runner.py` / `ACCEPTANCE_RUN_SQL_20261205.json` | 120 tests；仅隔离 |
| T-225 | **readiness 只统计有效证据**：新增 `with_valid_evidence`，exportable/reasons 改用 valid；P2-10 临时置 pending 验证并恢复 | `DONE`（2026-12-05） | T-183/T-224 | `P2-10_readiness_valid_evidence.py` | 120 tests；仅隔离 |
| T-226 | **`/review/entities` 契约 work_id**：行级 `work_ids`/`work_ids_internal`，P2-02 断言 `wrk_` 前缀 | `DONE`（2026-12-05） | T-207/T-221 | `entity_review.py` / `P2-02_api.ps1` | 120 tests；仅隔离 |
| T-227 | **2026-12-06 全量验收复跑**：p2p3 11/11、SQL 9/9 | `DONE`（2026-12-06） | T-225/T-226 | 两份 `ACCEPTANCE_RUN_*_20261206.json` | 隔离库；120 tests |
| T-228 | **`/review/assertions?reason=` 过滤** | `DONE`（2026-12-06） | T-207/T-226 | `contract_api.py` / `P2-02_api.ps1` | 120 tests；隔离 |
| T-229 | **`/review/assertions?work_id=` 过滤** | `DONE`（2026-12-06） | T-207/T-228 | `contract_api.py` / `P2-02_api.ps1` | 120 tests；隔离 |
| T-230 | **`/objects?type=A,B` 多类型过滤** | `DONE`（2026-12-06） | T-228/T-229 | `contract_api.py` / `P2-02_api.ps1` | 120 tests；隔离 |
| T-231 | **多类型/reason/work_id 过滤后全量验收** | `DONE`（2026-12-06） | T-228–T-230 | `ACCEPTANCE_RUN_20261206B.json` | p2p3 11/11；120 tests |
| T-232 | **binding 与 readiness 的 valid 证据口径统一** | `DONE`（2026-12-06） | T-225/T-206 | `assertion_binding.py` / `P2-10` | 121 tests；隔离 |
| T-233 | **readiness 精确匹配/歧义统计** | `DONE`（2026-12-06） | T-225/T-232 | `contract_export.py` / `P2-09` | 121 tests；隔离 |
| T-234 | **readiness 与 binding 正例一致性** | `DONE`（2026-12-06） | T-232/T-233 | `P2-08_binding_entities.py` | 121 tests；隔离 |
| T-235 | **readiness 修复后全量验收** | `DONE`（2026-12-06） | T-233/T-234 | `ACCEPTANCE_RUN_20261206C.json` | p2p3 11/11；121 tests |
| T-236 | **实体复核队列歧义标记** | `DONE`（2026-12-06） | T-229/T-233 | `entity_review.py`/P2-09 | 121 tests；P2-09 `entity_review_ambiguous=2` |
| T-237 | **歧义实体不得暴露任意 ID** | `DONE`（2026-12-06） | T-236 | `entity_review.py`/单测/P2-09 | 122 tests；P2-09 断言 ambiguous 行 ID 为空 |
| T-243 | **当前 HEAD 冷启动验证** | `DONE`（2026-12-06） | T-242 | `COLD_START_20261206.md` | clone 127 tests；001–019；M1–M6 exit 0 |
| T-242 | **实体复核 CLI reason/work_id 过滤** | `DONE`（2026-12-06） | T-240 | `entity_review.py`/单测 | 与 API 共用 `filter_rows`/`reason_counts`；127 tests |
| T-241 | **修正 P2-02 未定义的 Status 调用** | `DONE`（2026-12-06） | T-240 | `tests/pg/P2-02_api.ps1` | `Status`→`Get-Status`；P2-02 OK |
| T-240 | **实体复核 reason/work_id 过滤** | `DONE`（2026-12-06） | T-238/T-239 | `contract_api.py`/P2-02 | `?reason`/`?work_id` 与断言队列一致；125 tests；P2-02 OK |
| T-239 | **accepted-only 绑定单测补强** | `DONE`（2026-12-06） | T-238 | `tests/unit/test_assertion_binding.py` | 新增 3 项（unapproved subject/object、1 accepted 绑定）；125 tests |
| T-238 | **实体状态纳入绑定/readiness** | `DONE`（2026-12-06） | T-237 | `assertion_binding`/`contract_export`/`entity_review`/P2-11 | 122 tests；P2-11 `subject_unapproved=2`、exportable=0；p2p3 12/12（运行器已纳入 P2-11） |
| T-244 | **`/review/entities` 稳定排序与分页**：SQL `ORDER BY assertion_id`；CLI/API `offset`、`returned`、`has_more`；P2-02 三页/非法 offset 断言 | `DONE`（2026-12-06；129 tests） | T-242/T-243 | `entity_review.py`；`contract_api.py`；`P2-02_api.ps1`；`ENTITY_REVIEW.md` | 仅隔离库；只读 |
| T-245 | **`/review/assertions` 稳定分页**：复用 `page_rows`；`offset`/`returned`/`has_more`；P2-02 两页与非法 offset 断言 | `DONE`（2026-12-06；129 tests） | T-244 | `contract_api.py`；`P2-02_api.ps1`；`CONTRACT_API.md` | 仅隔离库；只读 |
| T-246 | **P1 候选实体导入**：`book.json` entities 去重写入 `knowledge.entity`（candidate，幂等）；`--skip-entities`；2 项单测；`lg_p1_entity` v1/v2 + P1-01 通过 | `DONE`（2026-12-06；132 tests） | T-143/T-144 | `p1_import.py`；`P1_IMPORT.md`；`P1_IMPORT_20261203.md` | 仅隔离库；实体不自动 accepted |
| T-247 | **Entity 契约导出（020）**：`entity.contract_id/work_id`、P1 实体绑定 Work、导出 12 类/未导出 4 类；`lg_p1_entity2` v1/v2 + P1-01 + 30 对象校验；P2-02/P2-04/P2P3 12/12 回归通过 | `DONE`（2026-12-06；133 tests） | T-246/T-208 | `020_entity_contract_work.sql`；`contract_export.py`；`ENTITY_CONTRACT_020_20261206.md` | 仅隔离；Assertion 仍不导出 |
| T-248 | **Assertion 契约导出（021）**：`assertion.contract_id/work_id`、P1 绑定 Work、只导出 accepted 实体 + valid 证据 + 单 Work 的断言；13 类/3 类未导出；22 对象/4 Assertion + JSONL 校验通过；P2-01 26 对象、P2-08 导出 4 Assertion、P2/P3 12/12、134 tests | `DONE`（2026-12-06；隔离验证） | T-247/T-208 | `021_assertion_contract_work.sql`；`contract_export.py`；`ASSERTION_CONTRACT_021_20261206.md` | 仅隔离；Entity 须 accepted；Event 仍 blocked |
| T-250 | **实体复核空白 literal 宾语**：literal 为空白时进入 `object_literal_empty`，不视为已解析；新增 P2-12 并纳入 p2p3 13/13 | `DONE`（2026-12-06；隔离验证） | T-239/T-248 | `entity_review.py`；`tests/pg/P2-12_empty_literal.py`；`acceptance_runner.py` | `DONE` |
| T-251 | **实体复核 event 宾语**：`object_kind=event` 标记 `object_event_unsupported`，不静默通过；新增 P2-13，p2p3 14/14 | `DONE`（2026-12-06；隔离验证） | T-239/T-250 | `entity_review.py`；`tests/pg/P2-13_event_object.py`；`acceptance_runner.py` | `DONE` |
| T-252 | **复核端点 reason_names**：`/review/entities`、`/review/assertions` 公布完整原因清单；P2-02 断言新原因可发现 | `DONE`（2026-12-06；隔离验证） | T-250/T-251 | `contract_api.py`；`assertion_binding.py`；`P2-02_api.ps1` | `DONE` |
| T-254 | **候选端点 QA 修复**：稳定排序 tiebreak、P2-15 行为级同 Work/跨 Work/状态/alias 测试、P2-02 try/finally 清理、文档限制；p2p3 15/15、135 tests | `DONE`（2026-12-06；隔离验证） | T-253 | `entity_review.py`；`tests/pg/P2-15_candidate_semantics.py`；`P2-02_api.ps1`；`acceptance_runner.py`；`QA_CANDIDATE_20261206.md` | `DONE` |
| T-253 | **候选实体列表端点**：`/review/entity-candidates` 只读列出绑定 Work 的 candidate 实体与 mentions 排序；P2-02 临时数据覆盖分页/`limit=0`；135 tests | `DONE`（2026-12-06；隔离验证） | T-252/T-246 | `entity_review.py`；`contract_api.py`；`P2-02_api.ps1`；`ENTITY_REVIEW.md` | 仅隔离；mentions 精确匹配；不改状态 |
