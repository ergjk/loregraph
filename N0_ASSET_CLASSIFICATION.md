# N0 Legacy 资产分类

**文档标识：** N0_ASSET_CLASSIFICATION
**状态：** 已提交，等待用户审阅
**分类体系：** `REUSE` 直接复用 / `ADAPT` 改造复用 / `REIMPLEMENT` 参考重写 / `DEPRECATE` 不再采用 / `MIGRATE` 需迁移方案

> 分类原则：**不因为旧实现存在就默认复用**。每项分类给出证据、理由、适用条件与风险。分类对象是「设计意图」而非「代码文本」——一段代码可以被 REIMPLEMENT，而它的设计思想可以被 REUSE。

---

## 1. 总览

| 分类 | 数量 | 占比判断 |
|---|---|---|
| REUSE | 6 | 设计思想层面，多数需重写承载 |
| ADAPT | 9 | 主要价值区 |
| REIMPLEMENT | 5 | 领域模型与核心数据结构 |
| DEPRECATE | 4 | 文档与残留物 |
| MIGRATE | 1 | 无实际数据，仅需保留迁移可能性 |

**核心判断：**

1. **可靠性内核 ≈ ADAPT**：设计正确、有测试形态、但全部建立在错误的领域模型之上，必须换模型重接。
2. **领域数据模型 = REIMPLEMENT**：20 张表无一能承载 Event / Narrative Unit / Reader Knowledge State。
3. **工程机械 ≈ ADAPT**：幂等键、预算网关、版本化尝试可沿用设计，需适配新模型。
4. **文档权威性 = DEPRECATE**：状态描述已过期、数字互相矛盾，只能作历史材料。

---

## 2. REUSE — 直接复用（设计与协议）

### R-01 统一模型调用网关 + 预算硬封顶

| 项 | 内容 |
|---|---|
| 资产 | `src/loregraph/gateway.py`（13.8 KB） |
| 分类 | **REUSE**（协议） + ADAPT（实现） |
| 证据 | 先落账后调用：`gateway.py:154-155` 注释 `Persist the counter and cost reservation BEFORE touching the provider`；预算拒绝在 `try` 之外，不会被误标 unknown（`:185-188`）；同幂等键拒绝二次派发（`:262-263`）；`unknown` 保留预留不释放（`:325-327`） |
| 理由 | 「所有模型调用必须经过单一入口 + 先预留后调用 + 未知结果不释放预留」是正确的成本治理不变量，与产品目标无耦合 |
| 适用条件 | Next 的每个模型调用（抽取/叙事分析/审查/Wiki 生成）都必须经此协议 |
| 风险 | 当前实现是**内存版** `InMemoryBudgetStore`，生产版在 `postgres_store.py`；`unknown` 预留**永不释放**（`gateway.py:325-327`）会在长期运行中蚕食预算，Next 必须有对账出口 |

### R-02 持久 pending 标记 + 入口恢复协议

| 项 | 内容 |
|---|---|
| 资产 | `004_durable_threshold_check_pending.sql`、`postgres_extraction_repository.py:596-602`、`run_coordinator.py:168-183` |
| 分类 | **REUSE**（协议） |
| 证据 | 标记与分片提交**同事务**写入（`:596-602`）；阈值事务提交成功才清零（`threshold_repository.py` 四处）；入口先恢复后领取（`run_coordinator.py:168-183`） |
| 理由 | 这是消除「已提交但后处理丢失」的标准解法，且实现正确 |
| 适用条件 | Next 任何「提交后必须触发后续处理」的边界都适用（抽取后更新索引、知识写入后刷新派生视图） |
| 风险 | 标记是**单个布尔**，无 `checked_at`/`stage_id`，无法表达「哪个阈值未检查」（`:004:5-6`）；且与终局 `blocked` 存在语义冲突（见风险 D4） |

### R-03 未知结果不盲重试，用持久状态对账

| 项 | 内容 |
|---|---|
| 资产 | `run_coordinator.py:222-250` |
| 分类 | **REUSE** |
| 证据 | 只有「精确 attempt 且为 `current_successful_attempt_id`」才认定提交（`:232-237`），否则返回 `reconciliation_required` 且**不写任何状态**（`:244-250`） |
| 理由 | 直接对应产品原则「未知外部调用结果不得当作确定失败重试」 |
| 适用条件 | Next 的所有外部副作用（模型调用、知识写入、视图刷新） |
| 风险 | 该分支**不留可恢复状态**，若对账也失败则分片永久卡死（风险 D3） |

### R-04 失败记录不得降级已成功状态

| 项 | 内容 |
|---|---|
| 资产 | `postgres_extraction_repository.py:657-660` + `:674-681` |
| 分类 | **REUSE**（不变量） |
| 证据 | Python 守卫 `if slice_status == "succeeded" or attempt_status == "committed": return`；SQL 二次防线 `WHERE status IN ('processing','exception')` |
| 理由 | 这是产品明确要求的不变量（`LOREGRAPH_OVERALL_ARCHITECTURE_DRAFT.md:322`「已成功提交的 slice 不得被普通失败处理覆盖」） |
| 适用条件 | 所有带状态的知识写入 |
| 风险 | **该守卫完全无测试锚定**，且测试 Fake 未实现该守卫（测试证据审计）。Next 必须补真实数据库回归测试 |

### R-05 快照不可变 + 审核对象可复现

| 项 | 内容 |
|---|---|
| 资产 | `snapshots` 表（`001:160-171`）+ 不可变触发器（`001:553-561`）+ `stage_id UNIQUE`（`001:162`） |
| 分类 | **REUSE**（原则） |
| 证据 | 触发器抛 `snapshots are immutable; create a new snapshot instead`；含 `schema_version`/`normalization_version`/`registry_revision`/`content_hash` |
| 理由 | 审核必须基于可复现快照，而非实时可变索引 |
| 适用条件 | 所有人工审核、知识确认 |
| 风险 | `stage_id UNIQUE` + 不可变 + `uq_review_stage_threshold`（`001:155`）三者叠加导致**同 run 同阈值无法重新审查**，只能新开 run（风险 PLAUSIBLE-13） |

### R-06 人工修改必须绑定决策证据

| 项 | 内容 |
|---|---|
| 资产 | `entity_attribute_overrides.decision_id` 外键（`003:11`）+ `validate_curated_decision_project()` 触发器（`003:23`） |
| 分类 | **REUSE** |
| 证据 | `decision_id uuid NOT NULL REFERENCES review_decisions(decision_id)` |
| 理由 | 把「人工覆盖」与「模型证据」物理分离，且每次覆盖可追溯到具体决策，正是产品要求的「知识库是权威来源、模型输出是候选」 |
| 适用条件 | Next 的人工确认、纠错、属性修订 |
| 风险 | 覆盖表**无历史行**（只存当前值），历史依赖 `audit_events` 自由文本；无幂等键，重放决策撞 UNIQUE 而非幂等 no-op |

---

## 3. ADAPT — 改造后复用

### A-01 确定性实体身份（UUID v5 + 持久身份键）

| 项 | 内容 |
|---|---|
| 资产 | `src/loregraph/identity.py`（7.0 KB） |
| 分类 | **ADAPT** |
| 证据 | `normalize_name_v1`（NFKC 归一）、UUID v5 固定命名空间、`entity_key` 与 `name_key` 分离；`name_key` 故意非唯一以允许同名共存（`001:574` 注释） |
| 理由 | 「身份键与展示名分离」「改名不重建 ID」是正确的，产品目标要求实体消歧，这套机制是基础 |
| 改造点 | ① 需扩展到事件、叙事单元、线索等**非实体对象**的稳定标识；② 归一化规则必须**版本化并冻结**（当前靠 `normalization_version` 字段，但规则变更的影响面未设计）；③ 需支持「同一实体在不同阅读位置的不同认知」而不污染身份 |
| 风险 | 命名空间冻结只在 `entities` 有行时生效（`001:511`），空库可改，存在配置漂移窗口 |

### A-02 来源身份绑定（跨重跑复用实体身份）

| 项 | 内容 |
|---|---|
| 资产 | `source_identity_bindings` 表（`001:100-113`）+ `identity_service.py`（12 KB） |
| 分类 | **ADAPT** |
| 证据 | `(project_id, external_slice_id, contribution_key)` 唯一（`001:111`），一个来源贡献键至多绑定一个实体；`binding_source='curated'` 不可被降级或静默改绑（`001:480-502`） |
| 理由 | 「来源坐标 → 实体」的稳定映射是增量更新的前提 |
| 改造点 | ① 贡献键需从「实体 + 名称」扩展为「对象类型 + 来源 + 局部标识」；② 当前**无法表达未决/歧义状态**（唯一键强制单值），需增加候选态；③ 多候选时抛歧义错误不自动合并（正确），但缺少歧义结果的持久化载体 |
| 风险 | `ambiguous` 状态在 schema 中无候选集表（数据模型审计 · 可疑设计 7） |

### A-03 分片版本化尝试（失败重跑不覆盖有效结果）

| 项 | 内容 |
|---|---|
| 资产 | `run_slices` / `slice_attempts` 双表 + `current_successful_attempt_id` 指针（`001:43-77`）+ `v_current_slice_entity_contributions` 视图 |
| 分类 | **ADAPT** |
| 证据 | `UNIQUE (slice_row_id, attempt_no)`（`001:74`）；`committed → superseded` 转换（`postgres_extraction_repository.py:578-585`） |
| 理由 | 「每次尝试独立保存 + 当前成功指针」是正确的版本化模式，直接对应「失败重试不能覆盖旧有效结果」 |
| 改造点 | ① **必须让 attempt 绑定原文版本**（`source_hash`/revision），当前完全缺失；② `validated` 状态被判定但从不写入（只存在于 Python 判断），状态机不完整；③ `processing` 无租约/超时/重领，崩溃即永久卡死（风险 D2） |
| 风险 | 高。这是 Legacy 最严重的运行时缺口 |

### A-04 幂等键体系

| 项 | 内容 |
|---|---|
| 资产 | 三个 `idempotency_key UNIQUE`（`review_decisions:199`、`curated_operations:219`、`llm_invocations:289`）+ 多处 `ON CONFLICT` |
| 分类 | **ADAPT** |
| 证据 | `review_lifecycle.py` 先查后插（`:424-438`）；`curated_operation_applier.py:238, 333, 379` 使用 `ON CONFLICT`；`finalization.py:167` 使用 `ON CONFLICT (link_id) DO NOTHING` |
| 理由 | 幂等是增量与重试的前提，这套键设计可直接沿用思想 |
| 改造点 | ① 「先查后插」在**跨 run 复用同一 key** 时无串行化保护，可能双插（风险 S2）；② 需统一为「数据库唯一约束 + `ON CONFLICT`」而非应用层检查；③ `entity_attribute_overrides` 缺幂等键 |
| 风险 | 中 |

### A-05 预算与调用账本

| 项 | 内容 |
|---|---|
| 资产 | `llm_invocations` 表（`001:276-313`）+ `postgres_store.py`（13.4 KB） |
| 分类 | **ADAPT** |
| 证据 | `dispatch_state` 八值（`reserved/dispatching/dispatched/succeeded/failed/timed_out/unknown/not_dispatched`，`001:284`）；`reserved_cost`/`actual_cost` 双轨；`idempotency_key` 唯一 |
| 理由 | 「派发前落账 + 未知结果保留预留」是成本安全的核心 |
| 改造点 | ① 无时间戳/租约字段，**stale `dispatching` 无法回收**（`gateway.py` 内存实现可证，生产版 `UNKNOWN`）；② 预算上限只是 `runs` 行上的 CHECK，`llm_invocations` 行不被任何触发器汇总，跨表一致性全靠应用同事务（数据模型审计 · 可疑设计 6）；③ `review_mode`/`max_*` 在 DB 层可被静默放宽，无不可变触发器（可疑设计 5） |
| 风险 | 中高 |

### A-06 阈值档位策略

| 项 | 内容 |
|---|---|
| 资产 | `threshold_policy.py`（5.7 KB） |
| 分类 | **ADAPT** |
| 证据 | `plan_threshold_action` 纯函数；economy 多级自动完成；失败不推进；阈值错配拒绝（12 个单测） |
| 理由 | 「按累计实体数跨档触发审查」对知识构建有普遍价值 |
| 改造点 | Next 的审查触发条件不应只是「实体计数」，而应综合知识冲突数、证据不足项、叙事候选待确认数 |
| 风险 | 当前策略终结阶段后**不重算是否已跨下一档**（风险 D1），会漏审 |

### A-07 人工策展操作（7 类）

| 项 | 内容 |
|---|---|
| 资产 | `curated_operation_applier.py`（25 KB） |
| 分类 | **ADAPT** |
| 证据 | 7 类操作：`alias_merge`/`entity_split`/`rename`/`alias_add`/`link_repair`/`attribute_edit`/`entity_deactivate`（`001:217`）；`status='applied'` 短路幂等（`:159-166`）；`WHERE status='pending'` 保护（`:191-196`） |
| 理由 | 「审批通过的操作作为命令对象幂等应用」是正确的治理模式 |
| 改造点 | ① 载荷是无 schema 的 `payload_json`（`001:220`），Next 需强类型契约；② `alias_merge` 改写**全项目**贡献行但只推进本 run 的 `registry_revision`（`:302-308` vs `:186-190`），导致跨 run 版本漂移（风险 D9）；③ 需扩展操作类型至叙事/知识冲突 |
| 风险 | 中 |

### A-08 导出与终局

| 项 | 内容 |
|---|---|
| 资产 | `finalization.py`（15.8 KB）+ `final_review.py`（22 KB） |
| 分类 | **ADAPT** |
| 证据 | `reconcile_pending_links` 单事务且 `remaining_pending` 非零时抛错回滚（`finalization.py:212-215`）；`prepare_final_review` 嵌套事务变 SAVEPOINT，整体原子（`final_review.py:100, 182`） |
| 理由 | 「前置守卫齐全 + 单事务」的终局流程设计正确 |
| 改造点 | ① `build_run_exports` **无事务边界**，三条独立查询可产生互相矛盾的清单（`finalization.py:225-317`，风险 D6）；② `write_run_exports` 非原子落盘，无 temp+rename/fsync（`:332-341`，风险 D7）；③ 三份 JSON 清单是 worldview 语境产物，Next 需要的是 Wiki/时间线/图谱派生视图 |
| 风险 | 中 |

### A-09 协调器锁协议

| 项 | 内容 |
|---|---|
| 资产 | `run_coordinator.py`（13.6 KB） |
| 分类 | **ADAPT**（协议），而非 REUSE 整体 |
| 证据 | 入口加锁 → 恢复检查 → 循环领取 → 阈值检查 → 唯一释放点（`:88-149`）；`max_slices` 与预算分离（`:62-68`）；`idle` 不等于 `completed`（`:215-217`） |
| 理由 | 锁所有权清晰、释放点唯一、异常路径不遗留锁——这是正确的执行器骨架 |
| 改造点 | ① 实现过薄（285 行），**从不置 `completed`**，无生产入口；② `blocked` 承载 4 种不同语义（阈值审查/终局审查/预算耗尽/人工挂起），必须引入 `blocked_reason`；③ 需支持多并行 worker 而非串行 |
| 风险 | 中高。**`blocked` 语义混用是 Next 必须第一批解决的问题** |

---

## 4. REIMPLEMENT — 参考设计，重新实现

### I-01 完整数据库 Schema（20 张表）

| 项 | 内容 |
|---|---|
| 资产 | `migrations/001–004`（56 KB） |
| 分类 | **REIMPLEMENT** |
| 理由 | 领域模型根本不同。下列产品必需能力在 Legacy schema 中**完全无处安放**：<br>· Event（故事事件）无表，事件只是 `entity_type` 的一个枚举值<br>· Narrative Unit 无表无字段<br>· Reader Knowledge State 无表无字段<br>· Clue / Interpretation / Narrative Thread 均无<br>· Fact 无表，事实只是自由文本<br>· 关系无谓词列<br>· 证据无字符坐标<br>· 无 story time / narration order 维度 |
| 可保留的设计思想 | ① 身份键与展示名分离；② 尝试版本化 + 当前成功指针；③ 不可变快照；④ 决策驱动的人工覆盖；⑤ 部分唯一索引防重复阶段（`uq_review_stage_threshold`）；⑥ 只追加审计表 |
| 不应继承 | ① `entity_type` 用中文枚举硬编码（`001:92`）——应外部化为 Blueprint 分类体系；② `core_attr` 自由文本数组；③ `link_snippet` 承载关系语义 |
| 风险 | 若强行 ADAPT，会造成「叙事单元塞进 entities」「读者认知塞进 jsonb」的伪建模，后续无法查询与验证 |

### I-02 证据定位机制

| 项 | 内容 |
|---|---|
| 资产 | `entity_evidence` + `evidence_hash`（`001:115-128`） |
| 分类 | **REIMPLEMENT** |
| 理由 | 只有「精确摘录 + 全文反查」，**无字符区间、无 chunk id、无原文版本绑定**。产品要求「证据来源、原文定位和可追溯性」是核心能力，此机制无法满足 |
| 必须重建 | `span_start`/`span_end`（或等价稳定坐标）+ 原文版本号 + 摘录指纹 + 歧义标记载体 |
| 风险 | 高。证据定位是 Next 的地基，重建成本必须计入 N2 |

### I-03 知识状态机

| 项 | 内容 |
|---|---|
| 资产 | 各表 `status` 枚举 + 无转换约束的现状 |
| 分类 | **REIMPLEMENT** |
| 理由 | 迁移自述「Application services must enforce state transitions」（`001:3-4`），即**数据库不保证任何状态转换合法性**。产品要求「事实冲突和版本管理」「人工审核」必须有可验证的状态语义 |
| 必须重建 | 显式状态转换表 + 不变量 + 数据库层关键约束；`blocked` 拆分状态与原因 |
| 风险 | 高 |

### I-04 分片与切片策略

| 项 | 内容 |
|---|---|
| 资产 | `run_slices` 队列模型（`queue_position` 顺序消费） |
| 分类 | **REIMPLEMENT** |
| 理由 | `queue_position` 是**流水线消费顺序**，不是叙事顺序。产品要求 `Novel → Volume → Chapter → Scene → Chunk → Span` 层级与自适应切分（`LOREGRAPH_SYSTEM_ARCHITECTURE.md:215-229`），Legacy 只有扁平分片队列 |
| 可保留思想 | 分片作为可独立重跑的工作单元 |
| 风险 | 中 |

### I-05 审查模式的触发逻辑

| 项 | 内容 |
|---|---|
| 资产 | `review_mode` economy/balanced/strict 三档 + 阶段调用上限 |
| 分类 | **REIMPLEMENT** |
| 理由 | 该设计针对「实体规模阈值触发全局一致性审查」，是 worldview 抽取语境。Next 的审查对象扩展到叙事候选、知识冲突、证据不足、剧透边界，触发维度完全不同 |
| 可保留思想 | 「审查有明确预算上限，且重试不重置额度」 |

---

## 5. DEPRECATE — 不再采用

| 编号 | 资产 | 理由 | 处理 |
|---|---|---|---|
| D-01 | `README.md` 的状态描述 | 自述「世界观批量抽取流水线」（`:1`），且「当前限制」仍写 worker/validator/coordinator/UI/exporter 未实现（`:209`），与仓库内 phase4–6 代码严重脱节 | 仅作历史材料；**不得作为 Next 事实来源** |
| D-02 | `PHASE3_SIGNOFF.md` / `PHASE3_TEST_REPORT.md` / `PHASE2_TEST_PLAN.md` 的结论 | 数字过期（17 vs 19）、边界描述已自我过期、无执行产物 | 仅作历史材料 |
| D-03 | `loregraph-phase6-threshold-recovery.patch` | **已过期差分**：其修复已包含在当前源码（`extraction.py:68,273-274`），但补丁本身缺少后续 4 大块改动，hunk 上下文与当前文件冲突，按原文 `git apply` 会失败 | 归档保留，标注「已过期，勿据此判断修复范围」 |
| D-04 | `docs/phase6_threshold_ack_loss_verification.md` | 验证记录无法绑定代码版本：`Git commit SHA: PENDING`、`Working tree status: PENDING`（`:9-11`），故其结论不可复核 | 归档保留，不作证据 |
| D-05 | `.venv`（Python 3.14.7 + 9 个包） | 环境快照，不应跨项目继承；Next 需独立环境 | 不复制 |
| D-06 | `src/loregraph_pipeline.egg-info/` | 构建产物残留 | 不复制 |

---

## 6. MIGRATE — 需迁移方案

### M-01 业务数据

| 项 | 内容 |
|---|---|
| 分类 | **MIGRATE** |
| 现状 | **无任何实际数据证据**。四个迁移文件内无 `INSERT`/`COPY`/种子数据；仓库内无数据导出产物；目标数据库中是否存在数据 = `UNKNOWN`（N0 禁止连库） |
| 判断 | 即使存在数据，也是 worldview 抽取结果（实体/链接/审查报告），**与 Next 的领域模型不同构**，无法直接映射 |
| 建议 | N0 阶段**不制定迁移方案**。待 N1 领域模型确定后，再评估是否存在值得保留的少量资产（最有价值的是人工审核决策历史，可作为「人类知识」保留） |
| 决策点 | 见 `N0_DECISIONS_REQUIRED.md` D-06 |

---

## 7. 分类汇总表（供决策速查）

| 编号 | 资产 | 分类 | 一句话理由 |
|---|---|---|---|
| R-01 | 预算网关 | REUSE + ADAPT | 先预留后调用，正确；需补 unknown 对账出口 |
| R-02 | pending 标记 + 入口恢复 | REUSE | 消除提交与后处理的静默丢失 |
| R-03 | 未知结果对账 | REUSE | 不盲重试，用持久状态判定 |
| R-04 | 失败不降级成功 | REUSE | 产品硬不变量；但无测试锚定 |
| R-05 | 快照不可变 | REUSE | 审核可复现 |
| R-06 | 覆盖绑决策 | REUSE | 人工修改必须留决策依据 |
| A-01 | 确定性实体身份 | ADAPT | 扩展到非实体对象 + 归一化版本化 |
| A-02 | 来源身份绑定 | ADAPT | 需支持歧义候选态 |
| A-03 | 分片版本化尝试 | ADAPT | 必须绑定原文版本；`processing` 需租约 |
| A-04 | 幂等键体系 | ADAPT | 统一为 DB 唯一约束 |
| A-05 | 预算账本 | ADAPT | 需 stale 回收与 DB 层汇总约束 |
| A-06 | 阈值策略 | ADAPT | 触发维度需扩展，且要修跨档漏审 |
| A-07 | 7 类策展操作 | ADAPT | 载荷需强类型；修跨 run revision 漂移 |
| A-08 | 导出与终局 | ADAPT | 需事务化与原子落盘 |
| A-09 | 协调器锁协议 | ADAPT | 需拆 `blocked` 语义 + 产线化 |
| I-01 | 20 张表 Schema | REIMPLEMENT | 三大核心概念无处安放 |
| I-02 | 证据定位 | REIMPLEMENT | 无坐标、无原文版本 |
| I-03 | 知识状态机 | REIMPLEMENT | DB 不保证任何转换合法性 |
| I-04 | 分片与切片 | REIMPLEMENT | 消费顺序 ≠ 叙事结构 |
| I-05 | 审查触发逻辑 | REIMPLEMENT | 触发对象与维度不同 |
| D-01…D-06 | 过期文档与残留 | DEPRECATE | 状态不可信 |
| M-01 | 业务数据 | MIGRATE | 无数据证据，待 N1 后再议 |
