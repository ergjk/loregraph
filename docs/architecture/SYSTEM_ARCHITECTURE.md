# LoreGraph Next — 系统架构（N2-10 架构基线 v1.3，Accepted）

| 项 | 值 |
|---|---|
| 状态 | **N2-10 架构基线 v1.3 — Accepted（用户 N2-12 架构批准，2026-11-17）；PG-01…PG-12 仍 NOT_RUN** |
| 版本 | **v1.3（N2-10 架构基线，2026-11-17 Accepted）**；历史：v1.0 = N2-09 设计稿；v1.1 = N2-10 首次合并；v1.2 = M15b/M15c 修订 |
| 任务 | N2-10（N2 计划 §2.2）：架构基线合并与 ADR 提案；本文件为合并载体，运行与恢复章节沿用 N2-09 |
| 依据 | N2-01 `DOMAIN_MODEL.md` v1.2、N2-03 `EVIDENCE_AND_PROVENANCE.md` v1.0、N2-04 `NARRATIVE_MODEL.md` v1.1、N2-05 `MODULE_BOUNDARIES.md` v1.0、N2-06 `DATA_FLOW.md` v1.1、N2-07 `INCREMENTAL_UPDATE.md` v1.0、N2-08 `DATA_ARCHITECTURE.md` v1.1、N2-09（本文件 v1.2）；ADR-001…009（`Proposed`）；N1 v0.3、`DECISIONS.md` §1.1–§1.4 |
| 验收目标 | 基线自洽；ADR 覆盖 P0 决策（D-01…D-05/D-A/D-B）；无未标注冲突（G2/N2-11） |
| 边界 | 仅设计文档；不写代码/DDL/API；不连库/不启动 Docker/不调用外部模型处理原文/无 Git 写 |

---

## 0. 架构基线组成（N2-10 合并清单）

| 组成 | 文档/ADR | 状态 | 本基线中的角色 |
|---|---|---|---|
| 领域模型 | `DOMAIN_MODEL.md` v1.2（N2-01/02） | Accepted | 对象/关系/不变量/知识基座 | 对象/关系/不变量/知识基座 |
| 证据与溯源 | `EVIDENCE_AND_PROVENANCE.md` v1.0（N2-03） | Accepted | 版本/坐标/指纹/失效/证据链 | 版本/坐标/指纹/失效/证据链 |
| 叙事模型 | `NARRATIVE_MODEL.md` v1.1（N2-04） | Accepted | Event/NU/RKS/揭示/防剧透 | Event/NU/RKS/揭示/防剧透 |
| 模块边界 | `MODULE_BOUNDARIES.md` v1.0（N2-05） | Accepted | M-01…M-10/依赖 DAG | M-01…M-10/依赖 DAG |
| 数据流 | `DATA_FLOW.md` v1.1（N2-06） | Accepted | P0–P7/事务/预算 | P0–P7/事务/预算 |
| 增量更新 | `INCREMENTAL_UPDATE.md` v1.0（N2-07） | Accepted | 范围/幂等/恢复/冲突 | 范围/幂等/恢复/冲突 |
| 数据架构（逻辑） | `DATA_ARCHITECTURE.md` v1.1（N2-08） | Accepted | 逻辑实体/schema/迁移/成本 | 逻辑实体/schema/迁移/成本 |
| 运行与恢复 | 本文件 §1–§12（N2-09） | Accepted | 状态机/租约/恢复/PG 验收（未执行） | 状态机/租约/恢复/PG 验收 |
| ADR（P0 决策落地） | ADR-001…ADR-009（`Accepted`） | Accepted | 架构决策记录 | 架构决策记录 |
| 基线自评 | 本文件 §13（R-01…R-12 对照） | N2-11 已复核 | G1/G2 评审输入 | G1/G2 评审输入 |

**未标注冲突检查：** 见 §13；N2-11 将独立复核。**本基线在 `Proposed` 状态下不得作为实现依据。**

---

## 1. 目标与运行原则

**目标：** 定义 LoreGraph 后台处理（导入/抽取/校验/治理/叙事/派生/增量）的**运行状态机、租约、幂等、未知结果对账、失败不降级与预算出口**，并对 N0 的 D1–D14 风险给出设计级回应；明确首轮**真实 PG 验收**场景。

**原则：**
1. **模块化单体 + DB 持久化任务**：单部署单元；任务队列用数据库表（runtime schema），**不引入消息队列**（C-A01/C-A02）。
2. **单写者/租约**：同一资源同一时刻只允许一个编辑性 run（租约+fencing）。
3. **持久状态优先**：运行状态持久化；崩溃后从持久状态恢复，不依赖内存/会话。
4. **失败不降级**：失败不得覆盖成功；未知结果不盲重试，先对账（C-R01/C-R02）。
5. **预算有出口**：预算超限必须显式动作（deferred/abort），不得静默继续或标记成功（C-R07）。

## 2. 运行对象模型

| 对象 | 说明 | 状态 |
|---|---|---|
| **ProcessingRun** | 一次有界处理（如"导入第 N 章并抽取"） | 见 §3 |
| **Job** | run 内按 slice（章/场景/对象子图）拆分的可重试单元 | 见 §3 |
| **Checkpoint** | 每批提交后的持久检查点（已提交引用、token） | 只追加 |
| **Lease** | 资源（run/对象/派生）级的单写者租约 | active/expired/released |
| **UnknownResultItem** | 调用/写入结果未知的待对账项 | pending/reconciled/abandoned |
| **TokenUsage** | run/job 级 token 分类汇总 | 只追加 |

## 3. 状态机（设计）

### 3.1 Run 状态

```text
CREATED → QUEUED → RUNNING → COMMITTING → DONE
   │        │         │           └→ FAILED（可重试/不可重试）
   │        │         ├→ WAITING_RETRY → RUNNING
   │        │         ├→ ORPHANED（租约过期）→ RUNNING（恢复）/ FAILED
   │        │         ├→ CANCEL_REQUESTED → CANCELLED（安全点）
   │        │         └→ BLOCKED（预算/依赖/人工）
   │        └→ CANCELLED（用户/上游取消）
   └→ CANCELLED
```

| 状态 | **N2-10 架构基线 v1.3 — Accepted（用户 N2-12 架构批准，2026-11-17）；PG-01…PG-12 仍 NOT_RUN** |
|---|---|---|
| CREATED | 已登记未入队 | →QUEUED / CANCELLED |
| QUEUED | 待领取（可被租约领取） | →RUNNING / CANCELLED |
| RUNNING | 执行中（持租约 + fencing token） | →COMMITTING / WAITING_RETRY / ORPHANED / CANCEL_REQUESTED / BLOCKED / FAILED |
| COMMITTING | 提交批次（事务边界） | →DONE / FAILED（回滚本批） / ORPHANED / CANCEL_REQUESTED |
| ORPHANED | 租约过期/持有者失联，待恢复接管 | →RUNNING（恢复） / FAILED（不可恢复） |
| CANCEL_REQUESTED | 已请求取消，待安全点 | →CANCELLED（安全点）/ RUNNING（若取消不可安全执行） |
| WAITING_RETRY | 有界重试等待（保留进度） | →RUNNING / FAILED（超次） |
| BLOCKED | 需人工/预算/依赖处理 | →RUNNING（解除） / CANCELLED |
| DONE/FAILED/CANCELLED | 终态 | 不可回退（需新 run） |

**不变量：** 终态不可回退；DONE 的平台态不可被后续失败改写（D1/D4/D5）；同一 run 只能有一个 active 进程（租约/fencing）。

### 3.2 Job 状态

`PENDING → CLAIMED → RUNNING → COMMITTED | FAILED | DEFERRED(budget) | NEEDS_REVIEW`；`idempotency_key` 唯一；重放按 key 判重。

## 4. 租约与单写者（D2 回应）

| 项 | 设计 |
|---|---|
| 租约粒度 | run 级（默认）+ 资源级（对象/派生重建）需要时 |
| 获取 | `(resource_key)` 唯一行 + 到期时间 + **fencing_token（单调递增 epoch）**；原子获取；失败即等待/跳过 |
| 续租 | 长任务定期续租并递增 token；超时未续 → 视为过期 |
| 过期处理 | 孤儿 run 可被恢复扫描接管（→ORPHANED）；**写时校验 fencing token/epoch**，旧持有者写入失败 |
| 崩溃 | 持有者崩溃 → 租约到期 → 恢复流程重新领取；已提交 checkpoint 不重跑 |
| 人工取消 | 标记 CANCEL_REQUESTED → 安全点退出；不物理删数据 |

## 5. 恢复协议（D2/D3/D5/D8 回应）

### 5.1 启动恢复扫描

1. **孤儿检测**：RUNNING/COMMITTING 且租约过期 → 标记 `ORPHANED`，进入恢复。
2. **恢复策略**：有 checkpoint → 从最后已提交批继续；无 → 从 run 起点（幂等判重）。
3. **未知结果对账**：扫描 `UnknownResultItem`；用持久状态（是否已写入/是否有决策）判定：已成功→标 reconciled；未成功→可重试；无法判定→BLOCKED+人工。
4. **预算检查**：继续前检查 run 预算；已超限 → BLOCKED/DEFERRED，等待预算扩大或缩减范围（D5 回应：必须给出解除路径）。

### 5.2 提交与崩溃一致性

- 每批：`checkpoint` + 业务写入 + `run.status` 更新在**同一事务**（或补偿日志）；崩溃后以 checkpoint 为准。
- 提交后立即 DONE 的 run 不因后续崩溃回退（D1/D4/D5）。
- 已 committed 的 job 不再重跑（幂等键）；未 committed 可重放。

### 5.3 未知结果（D3/D8）

- 调用超时/写入结果不明 → 记 UnknownResultItem + `UNKNOWN`，**不盲重试**。
- 对账是唯一使 `UNKNOWN` 转为确定态的路径；对账失败 → BLOCKED + 人工。
- 预留（budget reservation）：D8 要求"预留不可永不释放且同幂等键可重试"→ **`budget_reservation` 实体**（job_id, reserved_tokens, status, expires_at）与 job 绑定；租约过期/对账完成/取消后释放；同一幂等键在释放后可重试（PG-12 验收）。

## 6. 失败与重试（D1/D4/D5/D8）

| 类别 | 策略 |
|---|---|
| 可重试（瞬时） | 有界重试 + 指数退避 + 幂等键；超次 → FAILED/BLOCKED |
| 不可重试（校验/权限/输入） | FAILED（或 NEEDS_REVIEW），不盲目重试 |
| 未知结果 | 对账优先（§5.3） |
| 部分失败 | 已提交批保留；失败批标记；run 状态不把成功降级 |
| 预算超限 | DEFERRED/BLOCKED + 出口动作记录（§7） |
| 人工中止 | CANCELLED + 保留已提交数据 |

## 7. 预算与出口（D5/D8；C-R07；TC-5）

- run 级输入/输出/成本预算（设计值，N4 校准）；每批检查。
- 达到 WARN：继续但记录；达到上限：停止新批次、标 `budget_deferred`、保留进度与范围，等待用户/规则决定（扩预算/缩范围/人工）。
- **禁止**：预算超限后静默继续、把未处理标 DONE、删除未处理任务。
- 预算记录写入 `token_usage`（cacheRead/uncached/output）与审计。

## 8. D1–D14 逐项回应（映射 N0 风险登记册）

| 风险 | 描述（简述） | 本设计回应 |
|---|---|---|
| D1 阈值阶段漏审 | 阈值终结后不重算下一档 | **终局前置校验 = 所有应审项均已审**（不得以"当前档无待审"跳过下一档）；阈值/档位状态**推进（终结）后必须触发下一档重算**（N2-07 受影响范围）；`threshold_stage` 作为持久状态载体（N2-07/DATA_ARCH）；终态不回退；PG-09 验收 |
| D2 无租约/超时/重领 | 崩溃永久卡死 | §4 租约/fencing/过期接管；§5.1 孤儿恢复 |
| D3 未知结果无状态 | 对账失败无恢复态 | §5.3 UnknownResultItem + 对账 + BLOCKED |
| D4 blocked 语义混用 | 终局/恢复互相污染 | §3 状态机拆 BLOCKED/FAILED/WAITING_RETRY/终态语义；解除路径显式 |
| D5 预算 blocked 无解除 | — | §7 出口动作 + BLOCKED→RUNNING 解除路径（扩预算/缩范围） |
| D6 导出无事务 | 三清单矛盾 | §5.2 批次事务/checkpoint；N2-06 原子提交；导出走单快照（N2-08 derived_snapshot） |
| D7 导出非原子落盘 | — | 派生单快照 + 状态标记；失败保留旧快照（N2-06/07） |
| D8 预留不释放/幂等键不可重试 | — | §5.3 预留绑定+释放；同幂等键释放后重试 |
| D9 跨 run revision 漂移 | — | 每 run 持有 **`revision_pin`（Blueprint 版本 + 项目级 `registry_revision` + 决策 revision + 数据快照）**；项目级 revision 存于 `project_meta`（DATA_ARCH）；写入时校验 pin 一致；跨 run 不一致拒绝写并记录；PG-11 验收 |
| D10 证据不可追溯 | — | N2-03（坐标/版本/指纹/失效）+ N2-08 evidence/version_span_map |
| D11 不变量无测试锚点 | — | §9 真实 PG 验收场景；N1 §6 映射（N2-04/06/07 已列锚点） |
| D12 真实 DB 验收从未执行 | — | §9 首轮真实 PG 验收（D-05 硬要求） |
| D13 文档数字矛盾 | — | 本阶段使用哈希/计数登记（FILE_MAP/README）；N3 起自动校验 |
| D14 文档与代码脱节 | — | 设计→N3 实现前不宣称已实现；本文件标注"设计稿" |

## 9. 首轮真实 PostgreSQL 验收（D-05 硬要求；N3 执行，本文定义）

| # | 场景 | 注入 | 通过判据 |
|---|---|---|---|
| PG-01 | 崩溃恢复 | run 中途 kill 进程 | 重启后从 checkpoint 继续；已提交不丢、不重复权威 |
| PG-02 | 租约过期接管 | 持有者失联 | 新持有者接管；旧持有者因 fencing 写入失败 |
| PG-03 | 未知结果对账 | 调用超时/结果不明 | 进入 UNKNOWN；对账后状态确定；同幂等键可重试 |
| PG-04 | 预算超限 | 达到预算上限 | 停止新批、DEFERRED/BLOCKED、出口动作记录；不标 DONE |
| PG-05 | 失败不降级 | 提交后后续步骤失败 | 已 DONE/已提交状态不变 |
| PG-06 | 并发双写 | 两个 run 竞争同一资源 | 仅一个成功；另一等待/失败；无 last-write-wins |
| PG-07 | 备份恢复 | 从备份恢复 | 恢复到可查询状态；权威/证据历史一致 |
| PG-08 | 迁移回滚 | 应用迁移后回滚 | 数据与 schema 回到前一版本；无静默数据丢失 |
| PG-09 | D1 阈值阶段重算 | 阈值/档位推进并终结 | 下一档重算被触发；无漏审；终态不回退 |
| PG-10 | D6/D7 派生原子性 | 导出/派生中途失败 | 单快照原子可用或保留旧快照；三清单一致；无部分落盘 |
| PG-11 | D9 revision 固定 | 两 run 使用不同 registry/Blueprint revision | 跨 run 不一致写入被拒并记录；同 run 内一致 |
| PG-12 | D8 预留释放/重试 | 预留后崩溃/取消 | 预留被释放；同幂等键可重试；无永久预留泄漏 |

> 以上均在真实 PG、隔离测试库执行；需用户批准测试环境与库连接（本阶段不做）。**未执行=NOT_RUN**，不得写"已验证"。

## 10. 部署形态与可观测

- **部署**：模块化单体（单进程/单 worker 或少量 worker）+ 数据库任务队列；无消息队列/微服务（C-A01/A02）。
- **调度**：DB 队列 + 轮询/领取；租约防并发；退避重试。
- **可观测（最小）**：run/job 状态、token、预算命中、未知结果数、失败分类、审计事件；不新建监控系统（用日志/DB 查询）。
- **审计**：状态迁移、决策、回滚、预算出口均留审计事件（N2-08 audit_event）。

## 11. 未决与边界

| ID | 项 | 处置 |
|---|---|---|
| U-S01 | 重试次数/退避参数/预算数值 | N3/N4 实测校准 |
| U-S02 | worker 数量/并发模型 | N3 细化；本文只定单写者/租约 |
| U-S03 | 备份 RPO/RTO | N3 前定义 |
| U-S04 | 与 N2-10 基线合并 / M15b 修订 | 已合并；v1.2 修订覆盖评审 P1-02…05；**P1-01/P1-06 的最终关闭由 M15c 与 delta2 复核确认**（不在本文件自认关闭） |
| 边界 | 本文不写代码、不建表、不连库、不启动 Docker；PG 验收未执行（`NOT_RUN`） |

## 12. 边界声明

- 本文件为 **N2-10 架构基线草案（`Proposed`）**：由 N2-01…09 合并；**未获 G1/G2 与 N2-12 用户批准前不是已批准基线**；
- 未修改 N1 v0.3、DECISIONS、PROJECT_STATE、TASKS、N2 计划；未安装依赖、未连接数据库、未写代码、未调用外部模型处理原文、无 Git 写；
- D1–D14 回应为设计级；真实 PG 验收未执行（`NOT_RUN`），不得视为已验证。

## 13. 基线自评：R-01…R-12 对照（供 N2-11 复核）

| 评审项 | 本基线对应位置 | 备注 |
|---|---|---|
| R-01 三概念分离 | §0 组成 + `DOMAIN_MODEL` §3/§4 + `NARRATIVE_MODEL` §2–§5 | 独立复核需反例 |
| R-02 候选/权威分离 | `DOMAIN_MODEL` §5、`DATA_FLOW` §2/§3、ADR-004 | 写入契约 |
| R-03 证据与溯源 | `EVIDENCE_AND_PROVENANCE` §2–§6、ADR-003 | 失效检测 |
| R-04 版本与审核 | `EVIDENCE_AND_PROVENANCE` §6、`DOMAIN_MODEL` §13.4、`DATA_ARCHITECTURE` §5 | 可回滚 |
| R-05 增量更新 | `INCREMENTAL_UPDATE` §2–§6、ADR-005 | 幂等/恢复 |
| R-06 运行可靠性 | 本文件 §3–§9、D1–D14 映射、PG-01…12 | 未执行=NOT_RUN |
| R-07 模块边界 | `MODULE_BOUNDARIES` §2–§7、ADR-006 | DAG |
| R-08 数据流 | `DATA_FLOW` §2/§3 | 单向 |
| R-09 派生视图 | `DOMAIN_MODEL` O-17、`DATA_FLOW` P6、`MODULE_BOUNDARIES` M-07 | 只读 |
| R-10 可测性 | 各文档"自评/验收"节 + PG-01…12 | N3 实测 |
| R-11 与已批准文档一致 | §0 依据列 + `N2-00` 约束对照 | 待 N2-11 |
| R-12 未知/假设标注 | 各文档"未决/边界"节 | `UNKNOWN`/`NOT_RUN` 显式 |

> 本表为作者自评，不代替 N2-11 独立评审（M15）。
