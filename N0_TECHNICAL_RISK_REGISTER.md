# N0 技术风险登记册

**文档标识：** N0_TECHNICAL_RISK_REGISTER
**状态：** 已提交，等待用户审阅
**证据标记：** `CONFIRMED` 源码/DDL/文档直接证明 · `PLAUSIBLE` 合理怀疑未复现 · `UNKNOWN` 证据不足 · `REPRODUCED` 已在隔离环境复现（本阶段无此项，N0 禁止运行）

> 重要前提：本登记册中的缺陷均为**静态阅读发现**。N0 未运行任何测试、未连接任何数据库，因此**没有任何一项被实际复现**。即使标 `CONFIRMED`，也仅表示代码路径存在，不表示在真实环境中已触发。
>
> 另：`LOREGRAPH_SYSTEM_ARCHITECTURE.md:567-577` 的旧风险表（锁释放时机、失败覆盖、未知模型结果）**在 HEAD `8f6f316` 上已被修复**，不应直接沿用。本登记册反映的是修复之后的真实风险面。

---

## 0. 风险总览

| 优先级 | 数量 | 主题 |
|---|---|---|
| P0（阻断产品可达性） | 3 | 状态机缺口导致 run 永久卡死、阈值漏审 |
| P1（侵蚀正确性） | 5 | 证据不可追溯、跨 run 版本漂移、导出不一致 |
| P2（工程质量） | 4 | 无测试锚定、文档不可信 |
| 已修复/已缓解（存档） | 4 | 锁生命周期、失败覆盖、未知结果、并发抢锁 |

---

## P0 — 必须在 Next 设计中消除

### D1 · 阈值阶段终结后不重算下一档，导致漏审

| 项 | 内容 |
|---|---|
| 状态 | **CONFIRMED**（代码路径存在，未复现） |
| 证据 | `review_lifecycle.py:559-570` 仅推进 `next_threshold`，不清也不置 pending；`run_coordinator.py:168-172` 只用 pending 判定是否恢复；`:215-217` 队列空即返回 `idle`；`threshold_policy.py:119-121` 注释承诺「阶段终结后再考虑后续阈值」但无实现；`final_review.py:160-169` 终局只查阶段状态，不查 `entity_count` 是否已越过 `next_threshold` |
| 触发条件 | 单分片入库使 `entity_count` 一次跨越多个档位（如从 800 跃至 2500，跨过 1000 与 2000）；1000 档审查 `done` 后队列已空 |
| 影响 | 2000 档审查永不创建；终局在「欠审」状态下完成；知识冲突未被发现 |
| 复现所需 | 真实 PG + 构造跨档数据 + 观察 `review_stages` 是否只有 1 条 |
| Next 缓解 | 阈值不再是「计数跨档事件」，而是「待审队列非空」的显式状态；终局前置校验必须覆盖「所有应审项已审」而非「已审阶段已终结」 |

### D2 · `processing` 分片无租约/超时/重领，崩溃即永久卡死

| 项 | 内容 |
|---|---|
| 状态 | **CONFIRMED**（无该代码路径），触发概率 **PLAUSIBLE** |
| 证据 | 领取只扫 `queued`：`postgres_extraction_repository.py:347-352`；`updated_at` 在 `:364` 只写不读；`runs`/`slice_attempts` 无 lease/heartbeat/deadline 列（数据模型审计 §7）；终局把 `processing` 计为未消费：`finalization.py:78-86`、`final_review.py:150-158` |
| 触发条件 | LLM 调用期间进程崩溃、被 kill、容器重启 |
| 影响 | 分片永久停留 `processing`；run 永远无法进入终局；无任何自动恢复路径；需人工改库 |
| 复现所需 | 真实 PG + 提交后杀进程 + 重启协调器 |
| Next 缓解 | 引入租约（`lease_owner` + `lease_expires_at`）或 attempt 心跳；过期 `processing` 可被安全重领且保持幂等 |

### D3 · 提交结果未知且对账失败时，不留任何可恢复状态

| 项 | 内容 |
|---|---|
| 状态 | **CONFIRMED** |
| 证据 | `run_coordinator.py:244-250` 返回 `reconciliation_required` 且注释明示「Keep durable slice/attempt state untouched」；`get_commit_state` 只读（`postgres_extraction_repository.py:392-412`） |
| 触发条件 | 提交确认丢失，且（实际未提交 或 对账读取本身失败） |
| 影响 | 分片停在 `processing`/`running`，与 D2 同一结局：需人工介入，run 卡死 |
| Next 缓解 | 该分支必须**写出一个显式的人工处理标记**（如 `needs_manual_reconciliation`），使 run 可被运维发现与解锁，而不是静默停住 |

### D4 · `blocked` 承载 4 种语义，导致终局与阈值恢复互相污染

| 项 | 内容 |
|---|---|
| 状态 | **CONFIRMED** |
| 证据 | 四处写法：阈值审查 `threshold_repository.py:336-339`、终局审查 `final_review.py:248`、预算耗尽 `postgres_extraction_repository.py:682-686`、人工挂起恢复 `review_lifecycle.py:328`。无 `blocked_reason` 列。区分手段只有两个存在性查询，且都只认 `stage_kind='threshold'`（`postgres_extraction_repository.py:167-174`） |
| 触发条件 | 崩溃留下 `threshold_check_pending=TRUE` 后，操作员先执行终局准备而非协调器 |
| 影响 | 终局阻塞不处理该标记（`final_review.py:145-148`）；协调器认为有待恢复阈值而反复重试；`threshold_repository.py:198-229` 在阻塞态下找不到匹配阶段即抛错 → **run 永久 `blocked` 且每次调用都失败，标记无人清除** |
| Next 缓解 | 状态与原因必须正交建模：`run_status` × `blocked_reason`（`threshold_review` / `budget` / `operator_action` / `recovery_required` / `final_review`）；每个原因有明确解除契约 |

---

## P1 — 侵蚀正确性

### D5 · 预算耗尽的 `blocked` 无任何解除路径

| 项 | 内容 |
|---|---|
| 状态 | **CONFIRMED** |
| 证据 | 唯一置位点 `postgres_extraction_repository.py:682-686`；解除路径 `review_lifecycle.py:328/391/568` 全部只服务审查流程；协调器直接返回 `blocked`（`run_coordinator.py:173-177`） |
| 影响 | run 永久 `blocked`；用户无法「追加预算后继续」；且与审查冻结的 `blocked` 无法区分 |
| Next 缓解 | 预算阻塞需独立的解除契约（追加预算 → 重新计算 → 恢复）；与 D4 一并解决 |

### D6 · 导出无事务边界，三份清单可互相矛盾

| 项 | 内容 |
|---|---|
| 状态 | **CONFIRMED** |
| 证据 | `finalization.py:225-317` 的 `build_run_exports` 无 `conn.transaction()`，三条独立查询在 READ COMMITTED 下各取快照 |
| 触发条件 | 导出期间有新分片提交或人工操作 |
| 影响 | 交付物内部不一致（异常清单里没有的 slice，却在冲突清单里）；无快照 ID 绑定，事后无法判断导出自哪个知识版本 |
| Next 缓解 | 所有派生视图生成必须绑定一个知识快照/版本 ID，并在单事务或单快照内读取 |

### D7 · 导出非原子落盘

| 项 | 内容 |
|---|---|
| 状态 | **CONFIRMED** |
| 证据 | `finalization.py:332-341`：`mkdir` + 逐个 `path.write_text`，无 temp+rename、无 `fsync`、无回滚、无版本号 |
| 触发条件 | 磁盘满、进程被杀、写第 2 个文件时失败 |
| 影响 | 目标目录留下部分清单，无法与旧版本区分 |
| Next 缓解 | 写临时目录 → 校验 → 原子 rename；输出带 `generated_at` + 知识版本 ID + 清单摘要 |

### D8 · 未知模型调用的预留永不释放，同幂等键不可重试

| 项 | 内容 |
|---|---|
| 状态 | **CONFIRMED**（内存实现）；生产实现 `UNKNOWN` |
| 证据 | `gateway.py:325-327` 明示保留预留；同 key 直接 `DuplicateCallKey`（`:262-263`）；review 类调用把 run 置 `blocked`（`:328-333`）；`InMemoryInvocation` 无时间戳/租约字段（`:230-239`） |
| 影响 | 预算被永久占用；run 冻结；只能人工对账；长期运行会因预留累积而误判超预算 |
| Next 缓解 | 预留必须有 TTL 与对账任务；`unknown` 最终必须被判定为「确认未发生」或「确认已发生」之一，不能永久悬挂 |

### D9 · 跨 run 的 `registry_revision` 漂移

| 项 | 内容 |
|---|---|
| 状态 | **CONFIRMED** |
| 证据 | `curated_operation_applier.py:302-308` 改写**全项目**贡献行，但只推进**本 run** 的 `registry_revision`（`:186-190`）；快照按 run 的 revision 记录（`threshold_repository.py:183, 318`） |
| 触发条件 | 同一项目存在多个 run（并行、历史、重跑） |
| 影响 | 其他 run 的 revision/快照溯源失真；「快照对应哪个知识状态」不可信 |
| Next 缓解 | 版本号应是**项目级**（或知识库级）单调计数，而非 run 级 |

### D10 · 证据无法追溯：无坐标、无原文版本

| 项 | 内容 |
|---|---|
| 状态 | **CONFIRMED** |
| 证据 | 无 `offset`/`span_start`/`span_end`/`chunk_id` 列（全迁移 grep 零命中）；只有 `entity_evidence` 文本 + `evidence_hash`（`001:123-125`）；`slice_attempts` 无 source revision（`001:61-77`）；`run_slices` 原文可 UPDATE 而不使旧证据失效 |
| 触发条件 | ① 同一摘录在原文多次出现；② 原文被修订 |
| 影响 | 证据「可在原文中找到」这一不变式静默失效且不可检测；产品核心能力「原文定位与可追溯性」不成立 |
| Next 缓解 | 证据必须携带稳定坐标 + 原文版本 + 指纹；原文修订需触发证据失效检测与重定位流程（见 ADR-004 草案） |

---

## P2 — 工程质量与证据可信度

### D11 · 关键不变量完全无测试锚定

| 项 | 内容 |
|---|---|
| 状态 | **CONFIRMED** |
| 证据 | `record_failure` 的成功态守卫（`postgres_extraction_repository.py:657-660`）无任何测试调用真实实现；测试 Fake（`tests/phase6/test_run_coordinator.py:117-129`）**未实现该守卫**；`commit_extraction` 的状态前置校验（`:462-465`）同样无测试 |
| 影响 | 该守卫一旦被破坏，127 个测试全绿也无法发现 |
| Next 缓解 | 每个硬不变量必须有对应的真实数据库集成测试；Fake 必须与生产实现共享不变量断言 |

### D12 · 真实数据库验收从未执行

| 项 | 内容 |
|---|---|
| 状态 | **CONFIRMED**（这是 Legacy 最重要的单一事实） |
| 证据 | `PHASE6_POSTGRES_ACCEPTANCE_CHECKLIST.md:111` PG-01…PG-12 全部 `Not run`；`:113` 验收签署 `Pending`；`:27` 明确「PostgreSQL 锁行为仍未验证」 |
| 影响 | 所有涉及事务、锁、并发、迁移的结论都只是源码推断 |
| Next 缓解 | N3 必须建立可非交互执行的数据库集成测试基线（容器化 PG + 环境变量注入 + CI） |

### D13 · 历史文档数字互相矛盾，状态不可信

| 项 | 内容 |
|---|---|
| 状态 | **CONFIRMED** |
| 证据 | Phase 6：`CHECKLIST.md:110` 说 38 passed，`HANDOFF.md:56` 说 41 passed，当前可收集 41；Phase 3：`PHASE3_SIGNOFF.md:9` 说 17 项，当前 19 项；「127 passed」在 `HANDOFF.md:57` 与 `OWNER_GUIDE:23-24` 流转，但无产物可证明其对应当前 HEAD |
| 影响 | 接手者会误判完成度 |
| Next 缓解 | 状态记录必须绑定 commit + 命令 + 原始输出；`PROJECT_STATE.md` 是唯一权威 |

### D14 · 文档与代码脱节（README 停留在 Phase 3）

| 项 | 内容 |
|---|---|
| 状态 | **CONFIRMED** |
| 证据 | `README.md:7` 状态为 Phase 1–3；`README.md:209` 称「序列抽取 worker、schema validator、审查协调器、UI 和导出器尚未实现」，而仓库内已有 phase4–6 对应模块与测试 |
| 影响 | 新人/代理会基于错误前提制定计划 |
| Next 缓解 | 文档与代码同 commit 更新；README 只写「如何运行」，状态一律指向 `PROJECT_STATE.md` |

---

## 已修复 / 已缓解（存档，避免重复投入）

以下四项曾出现在旧风险表（`LOREGRAPH_SYSTEM_ARCHITECTURE.md:567-577`）中，**在 HEAD `8f6f316` 上已不再成立**：

| 编号 | 旧风险 | 当前状态 | 证据 |
|---|---|---|---|
| M-01 | 「`commit_extraction()` 成功后释放锁，阈值处理在另一事务」 | **已修复**：协调器全程持锁，阈值在另一连接但锁仍持有 | `run_coordinator.py:88-89, 131-149, 200-203` |
| M-02 | 「chunk commit 与 threshold 非原子，存在崩溃窗口」 | **已缓解**：崩溃窗口仍在，但被同事务写入的 `threshold_check_pending` 覆盖，入口可恢复 | `postgres_extraction_repository.py:596-602`；`run_coordinator.py:168-183` |
| M-03 | 「`record_failure()` 可能把成功 slice 覆盖为 exception」 | **已修复**：双重防线 | `postgres_extraction_repository.py:657-660, 674-681`（但无测试，见 D11） |
| M-04 | 「未知模型结果的处理」 | **已修复**（提交侧）：精确 attempt 对账，不盲重试 | `run_coordinator.py:222-250`（模型调用侧仍见 D8） |

**⚠ 提醒：** 若把旧风险表直接当 Next 的待修清单，会把已修复的 4 项当作未解决，同时漏掉上面 14 项真实风险。这是本阶段最重要的纠偏之一。

---

## 附：Schema 层设计缺陷（来自数据模型审计，按严重性排序）

| # | 缺陷 | 状态 | 证据 | Next 决策价值 |
|---|---|---|---|---|
| S1 | 关系无谓词列，关系语义只在 ≤150 字自由文本 | CONFIRMED | `001:253-274` | 关系模型必须重建 |
| S2 | 抽取属性是自由文本数组，人工侧是 key/value，两侧不可对齐 | CONFIRMED | `001:124` vs `003:9-10` | 属性必须统一为强类型 assertion |
| S3 | 证据无坐标 | CONFIRMED | §D10 | 见 D10 |
| S4 | 尝试未绑定原文版本 | CONFIRMED | `001:61-77` | 见 D10 |
| S5 | 预算与审查模式在 DB 层可被静默放宽，无不可变触发器 | CONFIRMED | `001:508-520` 仅冻结命名空间 | 治理配置需不可变 + 审计 |
| S6 | 预算计数不变式无 DB 支撑（仅 runs 行 CHECK，invocations 不被汇总） | CONFIRMED | `001:27, 39, 276-313` | 账本需要 DB 层一致性 |
| S7 | `ambiguous` 链接无候选集表，歧义无处持久化 | CONFIRMED | `001:270-273` | 消歧需要候选态模型 |
| S8 | `missing_links` 与 `link_contributions.resolution_status` 双写无同步 | CONFIRMED | `001:264` vs `001:333` | 避免双状态源 |
| S9 | 迁移 004 无 `BEGIN`/无 `IF NOT EXISTS`，重跑即失败 | CONFIRMED | `004:5-6` | 迁移必须幂等 + 有 ledger |
| S10 | `entity_attribute_overrides` 缺 jsonb 类型 CHECK 与幂等键 | CONFIRMED | `003:10` | 幂等 + 类型约束 |
| S11 | 重定向链无终止性约束；`tombstone` 与 redirect 无联动 | CONFIRMED | `001:247-251`、`002` | 合并语义需明确 |
| S12 | 无迁移版本表/ledger | UNKNOWN | 全迁移无相关表 | N3 必须建立迁移台账 |
| S13 | 跨表完整性靠触发器，可被 `DISABLE TRIGGER`/`session_replication_role` 绕过 | PLAUSIBLE | `001:415-417` 等 | 关键完整性优先用约束而非触发器 |
| S14 | 一阶段一快照 + 同阈值唯一 → 同一 run 无法重新审查 | PLAUSIBLE | `001:155, 162, 553` | 重审语义需产品决策 |
| S15 | 空白归一规则未固化，证据可验证性依赖未版本化实现 | UNKNOWN | `TECHNICAL_SPEC_v1.1.md:201` | 归一化必须版本化 |

---

## 风险与决策的映射

| 风险 | 关联待决策项（见 `N0_DECISIONS_REQUIRED.md`） |
|---|---|
| D1, D4, D5 | D-05 运行状态与恢复协议 |
| D2, D3 | D-05 运行状态与恢复协议 |
| D6, D7, D9 | D-07 派生视图与版本语义 |
| D8, S5, S6 | D-08 预算与治理配置 |
| D10, S1, S2, S3, S4 | D-02 知识模型与证据模型 |
| D11, D12 | D-09 测试与验收基线 |
| D13, D14 | 无需决策，N0 已按证据纠正 |
