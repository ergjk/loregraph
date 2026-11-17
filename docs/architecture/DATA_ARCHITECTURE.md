# LoreGraph Next — 数据架构（逻辑模型）（N2-08 定稿 v1.1，待 G2）

| 项 | 值 |
|---|---|
| 状态 | **N2-08 定稿 v1.1 — Accepted（2026-11-17 并入 N2-10 架构基线；不含 DDL）** |
| 任务 | N2-08（N2 计划 §2.2）：数据架构（逻辑）：核心表/关联/索引/版本与迁移策略；含 token 预算/超限策略与缓存/未缓存/输出成本区分 |
| 依据 | `DOMAIN_MODEL.md` v1.1、`EVIDENCE_AND_PROVENANCE.md` v1.0、`NARRATIVE_MODEL.md` v1.0、`MODULE_BOUNDARIES.md` v1.0、`DATA_FLOW.md` v1.0、`INCREMENTAL_UPDATE.md` v1.0；`N2-00` C-A01/C-A05/C-A06/C-T03/C-T04/C-R*；D-02/D-03/D-05；D-A（PG 为候选权威存储方向） |
| 验收目标 | 逻辑模型可映射到领域对象；迁移与回滚策略明确；**不写代码/不建表**；token/成本可存储可观测 |
| 边界 | 仅逻辑设计；无 DDL/索引语句/代码；不连接数据库；无安装/Docker/外部模型/Git 写 |

---

## 1. 目标与原则

**目标：** 把 N2-01…07 的对象/关系/流程落为**逻辑数据模型**（实体、键、关系、索引意图、版本/迁移/恢复策略、成本字段），作为 N3 建库与实现的输入。

**原则：**
1. **PostgreSQL 为候选权威存储方向**（D-A/D-05）；首轮数据库验收必须真实 PG（D-05）。具体版本/扩展（如 pgvector）待 D-10/G3 验证，**本文不选型**。
2. **单一权威库 + 派生隔离**：权威数据只存一份；派生视图/索引/缓存可重建（C-A04/C-A06/R-09）。
3. **模块 schema 归属**：按 N2-05 模块划 schema 边界；跨模块只读/接口访问，不跨模块直写（U-M03 延续）。
4. **不可变/可追溯**：原文版本、证据、权威 revision、审计不可静默覆盖（D-03）。
5. **逻辑模型 ≠ 物理设计**：不写 DDL、不建表；索引仅给"意图"（查询模式），具体类型/参数待 N3。
6. **成本可观测**：run 级 token（cacheRead/uncached/output）与预算字段必须可存（C-T04）。

## 2. 逻辑域与 schema 归属

| 逻辑域 | 建议 schema | 属主模块 | 内容 |
|---|---|---|---|
| source | `source` | M-01 | 作品/章节/原文版本/span/指纹 |
| evidence | `evidence` | M-04 | 证据、证据-陈述链接、失效记录 |
| knowledge | `knowledge` | M-02 | Entity/别名/Event/Assertion/修订 |
| narrative | `narrative` | M-03 | NU、NU-Event、揭示声明、阅读位置、RKS 快照 |
| blueprint | `blueprint` | M-08 | Blueprint 版本/分类/谓词/策略 |
| governance | `governance` | M-05 | Candidate、ReviewDecision、权威 revision、回滚 |
| runtime | `runtime` | M-06 | run/job/checkpoint/lease/token_usage/对账 |
| derived | `derived` | M-07 | DerivedView/snapshot/stale 标记/检索索引 |
| audit | `audit` | 跨模块（写者=各模块，只读审计） | 审计事件、决策链、访问审计（最小） |
| shared | `shared` | M-10 | ID/时间/状态词/错误码等基元（无业务规则） |

> schema 命名与拆分是**逻辑建议**；物理 schema/DB 安排待 N3，不得视为已决定。

## 3. 逻辑实体（概念字段；非 DDL）

### 3.1 source（M-01）

| 实体 | 主键/唯一 | 关键字段（概念） | 关系 | 索引意图 |
|---|---|---|---|---|
| `novel` | novel_id | title, metadata | 1:N chapter/version | title 检索（可选） |
| `chapter` | (novel_id, chapter_no) | title, order | N:1 novel | novel+order |
| `source_version` | (novel_id, version_no) | content_hash, created_at, imported_by, status | 1:N span | novel+version；content_hash 唯一（幂等） |
| `span` | span_id | version_id, start, end, normalize_version, fingerprint | N:1 version | (version, start)；fingerprint |

### 3.2 evidence（M-04）

| 实体 | 主键/唯一 | 关键字段 | 关系 | 索引意图 |
|---|---|---|---|---|
| `evidence` | evidence_id | version_id, span_id, fingerprint, quote_hash, created_by/run_id | N:M assertion（经 link） | (span_id)；fingerprint |
| `evidence_assertion_link` | (evidence_id, assertion_id, revision?) | support_scope, is_primary | 连接表 | assertion_id；evidence_id |
| `invalidation_record` | invalidation_id | evidence_id/version_id, kind(UNCHANGED/MOVED/CHANGED/MISSING/UNKNOWN), impact_ref, detected_at, status | 关联 statement/view | kind；status |
| `version_span_map` | (from_version, to_version, from_span) | to_span, quality(exact/approx/unmapped), algorithm_version | 跨版本 | from_version |

### 3.3 knowledge（M-02）

| 实体 | 主键/唯一 | 关键字段 | 关系 | 索引意图 |
|---|---|---|---|---|
| `entity` | entity_id | type, canonical_name, status | 1:N alias | type；name（trigram/全文意图） |
| `entity_alias` | (entity_id, alias, source?) | alias_type, confidence, evidence_ref | N:1 entity | alias 唯一性（entity+alias） |
| `event` | event_id | story_time_start/end/precision, calendar, status | 1:N assertion（描述）；1:N nu_event | story_time 区间；status |
| `assertion` | assertion_id | subject_ref, predicate_id, object_kind/object_ref, modality, truth_status, valid_time, blueprint_version, revision, state | N:M evidence；引用 entity/event | (subject,predicate)；state；valid_time |

> **`assertion.state` 为只读投影（M15 delta P2）**：权威当前态以 `governance.canonical_revision.state` 为唯一来源；assertion.state 仅作查询缓存/投影，不得单独更新为权威态。
| `assertion_revision` | (assertion_id, revision) | 变更字段快照, decision_id, superseded_by | 版本链 | assertion_id+revision |

> 权威与候选的"当前视图"由 governance 维护的 revision/state 决定；knowledge 存结构，不直接决定权威。

### 3.4 narrative（M-03）

| 实体 | 主键/唯一 | 关键字段 | 关系 | 索引意图 |
|---|---|---|---|---|
| `narrative_unit` | nu_id | type, order_start/order_end, viewpoint_entity_id, reliability, temporal_relation | N:M event；1:N reveal | order 范围；type |
| `nu_event` | (nu_id, event_id) | role/order_in_nu | 连接 | event_id |
| `narrative_reveal` | reveal_id | nu_id, proposition_ref, reveal_kind(clue/reveal/misdirection), evidence_ref, position_hint | N:1 nu | proposition_ref |
| `reading_position` | position_id | version_id, order_index, span_ref | 1:N rks | (version, order_index) |
| `rks_snapshot` | (position_id, proposition_key) | epistemic_status, believed_value, derived_misled, computed_at, rule_version | 1:1 键 | position；proposition_key |

### 3.5 blueprint（M-08）

| 实体 | 主键/唯一 | 关键字段 | 关系 | 索引意图 |
|---|---|---|---|---|
| `blueprint_version` | (blueprint_id, version_no) | status(approved/retired), approved_by/at, parent_version | 1:N predicate | status |
| `predicate` | (blueprint_version, predicate_id) | name, allowed_subject_types, allowed_object_types, arity, reversible, semantics_version | 1:N assertion 引用 | predicate_id |

### 3.6 governance（M-05）

| 实体 | 主键/唯一 | 关键字段 | 关系 | 索引意图 |
|---|---|---|---|---|
| `candidate` | candidate_id | kind, payload_ref, evidence_refs, run_id, blueprint_version, state | N:1 decision | state；run_id |
| `review_decision` | decision_id | candidate_id, action(accept/reject/merge/split/rollback), actor, reason, evidence_snapshot, decided_at | 1:N canonical_revision | candidate_id；decided_at |
| `canonical_revision` | (target_kind, target_id, revision) | revision_no, decision_id, supersedes, state(active/superseded/invalidated), effective_from | 版本链 | target；state |
| `rollback_record` | rollback_id | decision_id, target_revision, restored_revision, reason | 审计 | target |

> **权威当前态单一来源（M15 P2）：** 权威当前状态以 `canonical_revision.state` 为唯一来源；knowledge/narrative 实体只存结构与 revision 引用，不双存独立权威状态。

### 3.7 runtime（M-06）

| 实体 | 主键/唯一 | 关键字段 | 关系 | 索引意图 |
|---|---|---|---|---|
| `processing_run` | run_id | kind, trigger_ref, status, started/finished, owner, lease_expires_at, budget_limit, token_totals, **revision_pin（项目级 registry_revision + blueprint_version + snapshot）** | 1:N job/checkpoint | status；lease；trigger |
| `project_meta` | project_id | **registry_revision（项目级单调 revision）**, data_snapshot_ref, updated_at | 项目级 revision 权威（D9） | project_id |
| `threshold_stage` | (run_id, stage_key) | stage_status, terminal_at, reviewed_refs, recompute_triggered | 阈值/档位状态载体（D1；N2-07 触发源） | run_id；stage_status |
| `job` | job_id | run_id, slice_key, status, attempts, idempotency_key, error_class | N:1 run | (run_id,status)；idempotency_key 唯一 |
| `checkpoint` | checkpoint_id | job_id, batch_no, committed_refs, token_used, created_at | N:1 job | (job_id,batch_no) |
| `lease` | resource_key | run_id, expires_at, **fencing_token（epoch，单调递增）** | 单写者；写时校验 token | resource_key 唯一 |
| `budget_reservation` | reservation_id | job_id, reserved_tokens, status(active/released/expired), expires_at | 预算预留（D8） | job_id；status |
| `unknown_result_queue` | item_id | run_id/job_id, call_ref, status, reconciliation_result | 对账 | status |
| `token_usage` | usage_id | run_id, job_id, cache_read, uncached_input, output, budget_hit, created_at | N:1 run | run_id |

### 3.8 derived（M-07）与 audit

| 实体 | 主键/唯一 | 关键字段 | 说明 |
|---|---|---|---|
| `derived_snapshot` | snapshot_id | authoritative_snapshot_ref, created_at, status(current/stale) | 单快照 |
| `derived_item` | (snapshot_id, item_id) | view_type, payload_ref, source_authority_refs | 只读；可重建 |
| `audit_event` | audit_id | actor, action, target_ref, before_ref/after_ref, at | 最小审计，不替代业务日志 |
| `schema_version` | version | applied_at, description | 迁移版本表（逻辑） |

## 4. 关键约束与索引意图

| 约束 | 说明 |
|---|---|
| 不可变 | `source_version`/`span`/`evidence`/`canonical_revision` 历史不可 UPDATE 覆盖；更正走新记录 |
| 唯一性 | `source_version.content_hash`（幂等导入）、`job.idempotency_key`、`rks_snapshot(position,proposition_key)`、`lease.resource_key` |
| 引用完整性 | Evidence→Version/Span；Assertion→Evidence（M:N）；RKS→Position；Canonical→Decision；派生→权威快照 |
| 不级联删除 | 禁止物理 DELETE 权威/证据/历史；失效用记录表达（C-P12/C-R01） |
| 无跨模块直写 | 除 audit/shared 只读外，跨 schema 写只经模块接口（N2-05） |
| 查询索引意图 | 位置序（reading_position）、状态（run/job/candidate）、证据定位（version/span/fingerprint）、时间区间（story_time/valid_time）、谓词/主语（assertion） |

## 5. 版本与迁移策略（逻辑，无 DDL）

1. **schema_version 表**记录迁移版本与应用时间；迁移脚本与版本一一对应（N3 落地）。
2. **扩展-收缩（expand/contract）**：先加列/表（可空/双写）→ 回填 → 切读 → 删旧；避免一次性破坏性变更。
3. **向前兼容**：旧版本读取新 schema 的容错策略；迁移前备份关键数据。
4. **数据回填**：可重入、可暂停、可审计；回填不改变业务语义（版本/证据不可变）。
5. **回滚**：每批迁移可回滚（保留逆向步骤/备份）；破坏性操作需用户批准（C2/AP-12 类）。
6. **迁移与 Legacy**：D-06 未决；本文不设计 Legacy 迁移（N3 前另行裁决）。

## 6. Token/成本与预算字段（TC-3/TC-4）

| 字段/表 | 用途 |
|---|---|
| `processing_run.budget_limit` | 本轮预算（输入/输出/成本）设计值 |
| `token_usage.cache_read / uncached_input / output` | 每 job/run 的 token 分类（来自现有 usage 字段，不新建监控系统） |
| `token_usage.budget_hit` | 是否触发 WARN/超限（并记录处置：deferred/abort/升档） |
| `job.error_class` | 失败分类（含 `budget_exceeded`/`unknown_result`） |
| （可选）`derived_snapshot.cost_ref` | 派生成本关联（非必需，按需） |

**审计：** token 汇总可按 run/job 查询；预算超限必须留记录并有出口动作（C-R07/TC-5）。

## 7. 备份、恢复与保留（逻辑需求）

| 项 | 设计需求 |
|---|---|
| 备份 | 权威库+证据+审计定期备份；备份可验证（恢复演练） |
| RPO/RTO | N3 前定义目标（本文只提出必须定义）；单机首版接受较低 RTO |
| 恢复演练 | 至少一次从备份恢复到可查询状态（N3 真实验收） |
| 保留 | 原文/证据/权威历史/审计长期保留；派生可重建；日志按最小必要 |
| 删除 | 不物理删除权威/证据（C-P12）；如用户要求删除，需独立审批与脱敏策略（N3 前） |

## 8. 规模与性能假设（待 N3 实测）

- 目标：中文长篇百万字级；估算量级：章数百、span/片段数万、evidence/assertion 十万级（**假设，非实测**）。
- 策略：按项目/版本分区意图；关键索引覆盖位置/状态查询；大字段分离（原文/证据内容冷热分层，N3 细化）。
- 图查询：PG 递归/邻接表优先（D-A），不引入图库；性能边界未测（O-10 风险，N3 基准）。
- 分片/分库/微服务：**不做**（C-A01/A02）；若未来规模超限，另行架构裁决。

## 9. R/约束自评与未决

| 项 | 说明 |
|---|---|
| C-A06 单一权威 | §2/§4 派生只读、无跨模块直写 |
| C-T03/T04 | §6 预算与 token 分类字段 |
| D-05 真实 PG | §7 恢复演练、N3 首轮验收要求（本文不含实现） |
| U-D03/D-10 | PG 版本/扩展（pgvector）、技术栈未决；本文不选型 |
| U-M03 | schema 归属/隔离为逻辑建议，物理待 N3 |
| 规模 | 假设非实测；O-10（PG 图查询边界）N3 基准 |
| G3 | 技术设计验证（N3 前置）不属本文 |

## 10. 边界声明

- 本文为 **N2-08 定稿（待 G2）**，不是架构基线；**不含 DDL/索引语句/代码**；未建表、未连库；
- 未修改 N1 v0.3、DECISIONS、PROJECT_STATE、TASKS、N2 计划；未安装依赖、未调用外部模型处理原文、无 Git 写；
- 物理设计、选型、迁移实施属 N3（需 D-10/用户批准）。
