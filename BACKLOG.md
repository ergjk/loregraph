# BACKLOG — 持久工程 Backlog（协议 §9）

> **AI 生成声明 / AI-Generated Notice：** 本文件由 AI 代理（DeepSeek Harness）在用户授权、评审与登记流程下生成或维护；可能存在未经人工逐字复核的内容。状态事实以 `PROJECT_STATE.md` 为准，决策效力以用户批准与 `DECISIONS.md` 为准；未经用户验收，不构成生产承诺。Content is AI-generated/assisted under user authorization; verify before production use.

| 项 | 值 |
|---|---|
| 性质 | 持久 backlog；**不替代** `TASKS.md`（已排期任务）与 `PROJECT_STATE.md`（状态权威） |
| 字段 | ID · 描述 · 优先级 · 状态 · 来源 · 依赖 · 下一步 · 验收标准 |
| 状态词 | `OPEN` ｜ `PENDING`（待决策/待批准）｜ `BLOCKED` ｜ `DONE` ｜ `DROPPED`（须写理由） |
| 来源 | `HARNESS_INVENTORY_REPORT.md` §3.4（`GAP-R-*`）、`HARNESS_PROTOCOL_ALIGNMENT.md`（`PA-G-*`）、`PROJECT_STRUCTURE_ALIGNMENT.md`（`DS-*`）、独立校验发现 |
| 维护 | 首席工程代理；子代理只提案 |

## 1. Backlog 条目

| ID | 描述 | 优先级 | 状态 | 来源 | 依赖 | 下一步 | 验收标准 |
|---|---|---|---|---|---|---|---|
| BL-001 | V8 变更传播测试（临时 `AGENTS.local.md`） | P2 | `PENDING` | `PROJECT_STATE` §8 | 用户单独批准 | 提交测试方案并执行 | 更新/删除节被观测到，证据落盘 |
| BL-002 | AP-17 证据（`EVIDENCE_AGENTS_MD_INHERITANCE.md`）归档到 `artifacts/evidence/AP-17/` | P2 | `BLOCKED` | 结构方案 §6/§8 | AP-12；迁移冻结 | 迁移批准后移动并登记 | 文件落位、FILE_MAP 更新、哈希记录 |
| BL-003 | 首次 Git 提交后启用 S3a 迁移（项目书 4 + zip） | P1 | `BLOCKED` | DS-D-06 / AD-08 | 用户批准首次提交 | 提交决策 → 迁移批次 | `git status` 仅预期变更，引用更新完成 |
| BL-004 | QA 角色缺失（协议 §5 要求独立验证） | P1 | `OPEN` | `PA-G-05` / 方案 Phase D | AP-05 / AP-07？ | Phase D 建立角色契约与 fresh QA 流程 | QA 独立复测一次并留证 |
| BL-005 | 质量门禁 A–E 与负向测试 | P1 | `OPEN` | `GAP-R-10` / 方案 Phase F | Phase B/C/D 完成 | 编写 `QUALITY_GATES.md` + `scripts/harness/` | 3 项负向测试通过并留证 |
| BL-006 | 证据落盘/索引/保留规范（`artifacts/evidence/` 规则细化） | P1 | `OPEN` | `GAP-R-08` / HD-09 | Phase F | 定义命名、脱敏、保留期、提交策略 | 规范成文并通过 2 个任务试用 |
| BL-007 | 遥测/隐私/日志保留策略（产品遥测默认开启） | P2 | `PENDING` | `GAP-R-12` / HD-08 | 用户决定 | 提供选项与影响 | 决定记录入 `DECISIONS.md` |
| BL-008 | Python 依赖与版本基线（pytest 未安装） | P2 | `PENDING` | `GAP-R-13` / D-10 / T-BLK-02 | N3 前 | 定基线并锁版本（需批准安装） | 可复现安装与测试证据 |
| BL-009 | 应急响应规则（越界/泄密/覆盖事件） | P2 | `OPEN` | `GAP-R-15` | Phase B | 补入 `SECURITY_RULES.md` §8 | 处置流程成文 |
| BL-010 | `AGENTS.local.md` overlay 使用与提交约定 | P3 | `PENDING` | `GAP-R-17` / HD-10 | 用户决定 | 给出建议 | 决定记录 |
| BL-011 | 旧任务书落盘为项目文件（或并入 AGENTS.md 附录） | P3 | `OPEN` | `GAP-R-01` | Phase B | 提出最小方案 | 任务来源可追溯 |
| BL-012 | `HARNESS_PROTOCOL_ALIGNMENT.md` 中"文件数 15"等历史表述更新 | P3 | `OPEN` | 独立校验（2026-10-31） | 文档修订授权 | 授权后小修 | 与现状一致且不改历史结论 |
| BL-013 | `PROJECT_STRUCTURE_ALIGNMENT.md` §9.1 基线哈希随文件演进更新 | P3 | `OPEN` | 本批结构变更 | 文档修订授权 | 追加新文件哈希表 | 哈希与现状一致 |
| BL-014 | N1.5 概念压力测试（是否引入） | P2 | `PENDING` | D-09 | 用户裁决 | 裁决后建任务 | 决定记录 + 任务登记 |
| BL-015 | Agent 防死循环/预算插件评估：`@mrweicodes/dsh-loop-guard`、`think-like-codex`、`dsh-budget`（**已调查、未安装、未启用**；结论见 T-045） | P2 | `REJECTED`（CONSULT-01：不引入，profile 不变） | 用户指令 2026-10-31 / 协议 §6 | 无 | 不引入；如需重新评估须用户新批准 | 决定记录 `DECISIONS.md` CONSULT-01 |
| BL-016 | 长期规划/恢复自动化：TASKS `depends_on`/预算字段、恢复声明模板、Phase F 只读校验脚本（ready-set/依赖环/预算汇总）；**触发条件**：人工成本不可接受且用户批准后才评估单点插件 | P2 | `IN_PROGRESS`（方案 A 四批已落地；Phase F 扩展待 N3） | T-047 评估 | T-049；N3 | 继续 Phase F 扩展（依赖环检查/时间预算） | 恢复声明可用；ready-set/预算汇总可自动校验；无第二总控 |
| BL-EXP-01 | 证据字面验证最小原型（学习 NovelCanon 硬锚/stance 思想，自行实现、无依赖）：在现有 evidence/assertion 上计算硬锚命中率，未全命中不判 supports | P2 | `OPEN` | TECH-AUDIT v1.2 §17.2 N-1；用户指令（2026-11-21） | N10 数据质量基线；无外部依赖 | 新增最小 verifier + 单测 + 用 N7 数据评估误报 | 单测通过；评估报告落 `artifacts/evidence/`；不改现有 schema |
| BL-EXP-02 | checkpoint/幂等键扩展（学习 NovelCanon 复合键思想）：把 pipeline/prompt/schema 版本加入幂等判定，避免"仅 content_hash"导致跨版本误复用 | P2 | `OPEN` | TECH-AUDIT v1.2 §17.2 N-4 | 用户批准；涉 runtime 迁移需 AP-07 | 设计键字段与失效规则；补幂等测试 | 重跑不重复、版本变更正确失效 |
| BL-EXP-03 | RKS 泄漏评测格式升级（学习 StoryWeave fence CSV）：N7-01 输出逐条泄漏记录 + 负向注入金丝雀，验证检测器可抓到注入泄漏 | P2 | `OPEN` | TECH-AUDIT v1.2 §17.3 S-2 | N7-01 现存夹具 | 扩展 SQL/脚本输出 CSV 列与 canary | 0 泄漏且注入 canary 被检出；报告落证据 |
| BL-EXP-04 | 抽取质量对照实验（强模型 vs GLiNER/GLiREL floor）：仅在用户批准依赖安装/模型下载与预算后执行，比较 P/R/成本/中文长篇表现 | P3 | `PENDING` | TECH-AUDIT v1.2 §17.3/§17.4 | 用户批准（AP-10 依赖/模型下载）+ 正式金标准 | 小样本对照实验与报告 | 有可复核的 P/R/成本报告；不升级为基线 |
| BL-017 | **N1 产品基线修订**：目标改为可维护/可版本长文本知识库 + AI 接口；读者优先降为可选 | P1 | `DONE`（2026-12-02） | G-01 / 用户方向（2026-11-30） | 用户批准 | N1 v0.4.0 已应用；v0.3 已归档 | 提案评审通过并登记 DECISIONS |
| BL-018 | **ADR-008 修订/替代**（读者优先/RKS 降级可选） | P1 | `DONE`（2026-12-02） | G-02 | 用户批准；N1 修订 | ADR-010 Accepted；ADR-008 标 Superseded | 批准并更新 ADR 索引 |
| BL-019 | **ADR-007 修订**（PG 从候选权威→唯一权威） | P1 | `DONE`（2026-12-02） | G-03 | 用户批准 | ADR-010 Amended by ADR-010 | 与数据契约一致 |
| BL-020 | **契约 v0 评审与冻结**（对象/ID/证据/版本/变更集/游标） | P1 | `DONE`（2026-12-02；G-09 独立复核仍缺） | G-04 / R-018 | 用户/Lead 评审 | 契约 v1.0.0 FROZEN；D-C01…D-C05 已裁定 | 契约冻结后进入迁移设计 |
| BL-021 | **AP-07 迁移批次批准**（M1–M6） | P1 | `DONE`（M1–M6 已按用户 2026-12-02 授权执行，仅本机隔离） | G-05 / R-018 | 契约冻结 + 用户授权 | M1–M6 已实现并隔离验证；生产/新批次另批 | 批准后才可写 DDL |
| BL-022 | **复用组件评估**（Dolt/Wikibase/CollateX/Recogito 等；默认不引入） | P2 | `PENDING` | G-07 / R-017 | 用户决定是否评估 | 只读对比/许可证/离线约束 | 评估报告 + 决定记录 |
| BL-023 | **多人协同维护**（角色/权限/冲突/通知/审计） | P3 | `OPEN`（留 issue） | G-11 / R-019 | 单用户版本稳定后 | 拆分为 issue | 设计文档 + issue 跟踪 |
| BL-024 | **契约测试与验收脚本清单**（T1–T8 场景） | P2 | `DONE`（2026-12-04；契约测试矩阵+2 一致性测试） | R-019 | 契约冻结 | 矩阵已写；一致性测试已加 | 场景/命令/证据要求成文 |
| BL-025 | **契约校验器加固**：Schema 轻量元检查（pattern/required/enum/minItems/minimum）、Unicode 码点口径、Python/DB 哈希一致性已做；完整 JSON Schema meta-schema、grapheme 语义、全表约束映射未做 | P1 | `PARTIAL`（2026-12-04；契约 26 tests、全量 109 tests、`P0_02_DB_PARITY_OK`；`maxLength` 已强制） | P0.1 证据 §4 | 后续需完整 meta-schema/DB 约束矩阵 | 补元 schema 校验、Unicode 用例、DB 约束映射 | 无第三方依赖；与 DB 行为一致；证据落库 |
| BL-026 | **M1/013 已实现并隔离验证** | P1 | `DONE`（2026-12-02；仅本机隔离） | T-141 / `DB_FIRST_M1_DDL_DRAFT.md` | AP-07-M1；契约 v1.0.0 | 已执行 `MIGRATIONS_OK`/`M1_ACCEPTANCE_OK`/`M1_LEGACY_OK`；M2–M6 另批 | 迁移在隔离库通过；无生产连接 |
| BL-027 | **M1–M6 残留验证**：回滚演练、并发 ChangeSet 提交序实测、跨 Document 父链拒绝、独立 QA（G-09） | P1 | `PARTIAL`（2026-12-03：并发探针 PASS；fresh QA 完成 `PASS WITH ISSUES`，F1/F2 已修；逻辑备份/恢复演练 PASS；019 跨 Document/自父/父缺失 DB 约束 PASS；物理 PITR 时间点恢复 PASS；019 down-path PASS；013–018 破坏性 down/重装 PASS；并发 review/apply 冲突 PASS；最终整体回归 PASS；完整 G-09 仍缺） | T-141/T-142/T-143/T-144/T-145/T-146/T-147/T-148/T-149/T-153/T-156/T-163 | 无（可只读/隔离） | 完整 G-09 独立 QA；不扩大 DDL 除非批准 | 剩余项均有命令/退出码或明确 BLOCKED；013–018 down 不保全数据 |
| BL-028 | **P1 端到端闭环**：真实 v1→v2 导入、章级自动对齐、候选实体导入已做；剩余同版本真实重跑/计费、真实历史错误 UI/API、原文不可变负例、完整审计链 | P1 | `PARTIAL`（2026-12-03：导入/幂等/CR/自动章级对齐/QA 修复 DONE） | 路线图 P1 / 验收 T1/T2/T4/T5 | M2–M4 原语与 P1 导入已具备；真实重跑/UI/API 未做 | 先补真实重跑；不新增 schema 除非批准 | 验收计划 T2/T4/T5 至少各一项端到端证据；T8 并发冲突 |
| BL-029 | **P2 只读契约导出/API**：JSONL 导出与 loopback HTTP API（分页/cursor/changes）已做；覆盖清单、`--require-full`、`/coverage`、`/schema`、`/quality`、Span/ExtractionRun/ChangeRequest 独立导出、并发只读 smoke、真实 CR→apply 的 ChangeSet 导出探针、fresh `lg_6h_final` 25 对象回归已做；导出确定性（类型顺序+ID 排序，两次字节一致）已做；Assertion/Event/Interpretation 映射、TLS/限流/HTTP 生产化未做；可选 Bearer 鉴权已做；Assertion readiness 已诊断并暴露 `/readiness`；别名解析已补（当前 exportable=0）；`/review/assertions` 已暴露 blocked rows/reasons | P2 | `PARTIAL`（2026-12-03：导出 11 类/26 对象（含临时）；覆盖清单 5 类未导出；最终整体回归 PASS；第三轮 QA PASS WITH ISSUES，CR 导出为 QA 后补充；2026-12-04 导出确定性 PASS） | 路线图 P2 / T-150/T-151/T-154/T-155/T-160/T-161/T-162/T-163/T-164/T-165/T-166 | 26 对象校验 + `P2_EXPORT_OK`/`P2_API_OK`/`P2_API_CONCURRENCY_OK`/`--require-full` exit 3 | 先补实体归并/`work_id`/证据绑定；不新增 schema 除非批准 | 外部脚本可稳定读取全部契约对象并过负例；不暴露公网 |
| BL-030 | **P3 结构质量门禁**：只读扫描已做；精度/实体归并/正式评测集/阈值/发布门禁未做；`knowledge.entity` 未被 P1 导入填充；质量扫描已按 canonical/alias 解析，81 条断言主语/40 条实体宾语均未解析；ref-only 77 断言不可归因需 BL-029 绑定 | P3 | `PARTIAL`（2026-12-04：结构扫描+`--max-warnings` 阈值 DONE；正式阈值/精度/发布门禁未做） | 路线图 P3 / T-152 | `quality_scan.py`、critical 0/warning 5（`lg_p1_20261203`） | 先补 Assertion 归因、实体抽取/归并与金标准；正式阈值需用户裁定；本地门禁已可用 | 结构门禁可重复；精度报告需外部数据；新增 `entity_review.py` 只读实体复核队列（T-194，4 断言/4 主语/2 宾语）；API `/review/entities` 暴露队列（T-195）；`assertion_binding.py` + `/review/assertions` 暴露 blocked reasons（T-206/T-207） |
| BL-031 | **FILE_MAP 哈希基线漂移**：279 行登记中 50 行与当前文件不一致；已新增只读审计/校准脚本并修复哈希 | P2 | `DONE`（2026-12-04；hash+size/line 双校验；279 行校准后 0/0；4 tests） | T-157 | 同时校验大小/行数；未加入 precommit 强制门禁（需 DB/耗时） | 定期运行 `python scripts/harness/check_file_hashes.py --check`；如需门禁另批 |
| BL-032 | **隔离恢复 runbook**：逻辑恢复/PITR/019 down/013–018 down 步骤与边界已汇总；自动化备份/调度/异地/RTO/生产权限未建立 | P2 | `DONE`（2026-12-03；文档；仅本机隔离已验证范围） | T-158 | 不改变生产；不承诺 RPO/RTO | 若进入生产，先补备份调度、加密、异地副本与恢复演练 |

## 2. 使用规则

- 每个重大阶段开始前复查未完成项（协议 §9）；不得静默丢弃。
- `PENDING` 项若超过一个阶段未决，须在阶段汇报中重申。
- 状态变化需在 `PROJECT_STATE.md` §10 或对应任务证据中留痕；本表不复制项目阶段状态。
| BL-033 | Assertion/Entity 契约绑定与导出 | P1 | `PARTIAL`（2026-12-06：020 Entity + 021 Assertion contract_id/work_id + 只读导出 + 候选实体列表/QA 修复已 DONE；Event 仍 BLOCKED；实体接受工作流/金标准未做） | T-206/T-190 | Event contract_id、实体接受工作流、回填、金标准 |
