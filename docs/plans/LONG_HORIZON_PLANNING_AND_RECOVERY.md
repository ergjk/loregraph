# 长期任务规划与恢复机制 — 能力评估与最低复杂度方案（提案，未批准）

> **AI 生成声明 / AI-Generated Notice：** 本文件由 AI 代理（DeepSeek Harness）在用户授权、评审与登记流程下生成或维护；可能存在未经人工逐字复核的内容。状态事实以 `PROJECT_STATE.md` 为准，决策效力以用户批准与 `DECISIONS.md` 为准；未经用户验收，不构成生产承诺。Content is AI-generated/assisted under user authorization; verify before production use.

| 项 | 值 |
|---|---|
| 性质 | **评估 + 工程方案提案**；状态 `PROPOSED`，未获用户批准；**不安装插件、不改 Harness 配置、不改 N1/N2 状态** |
| 版本 | v0.1（2026-10-31） |
| 作者 | 首席工程代理（Lead）；专项 Research Agent 提供插件证据（见 §5） |
| 目的 | 评估 Harness 原生能力与项目侧机制在"长期规划与恢复"上的差距，提出**最低复杂度**方案，并明确总控/执行/评审/状态职责边界 |
| 硬约束 | **总控权不下放**：任务分解、分派、进度控制、异常升级、`PROJECT_STATE.md` 维护仍由 Lead 独占；不引入与 Lead 竞争的第二总控（Planner）角色 |
| 复用声明 | 复用既有审计/方案/状态文件（`HARNESS_CAPABILITY_AUDIT.md`、`HARNESS_CONFIGURATION_PLAN.md`、`PROJECT_STATE.md`、`TASKS.md`）与 T-045 插件调查；本文件只做"差距—方案—边界"收敛 |
| 证据标签 | 原生能力均标注来源（README/配置行）；插件结论标注 `DOCUMENTED`/`UNKNOWN`；未实测项不写 `VERIFIED` |

---

## 1. 总控职责（本方案的锚点）

**Lead 独占职责（不可委派/不可由插件替代）：**

1. 维护项目目标、阶段与优先级；2. 任务分解与派发（含 `write_scopes` 边界）；3. 进度控制与预算控制；4. 异常与无进展升级（`AGENTS.md` C11）；5. `PROJECT_STATE.md` 唯一状态维护；6. 对用户提交方案与决策请求。

**边界原则：** 专业 Agent 只对"被分派的专业产物"负责，不持有总控权；Research Agent 只提供证据；Reviewer/QA 只做独立评审；无任何 Agent 获得"跨任务调度 + 状态写权"。

---

## 2. Harness 原生能力盘点（DOCUMENTED/OBSERVED）

| 能力 | 原生机制 | 持久性 | 跨会话/恢复 | 证据 |
|---|---|---|---|---|
| 长期目标 | `dsh-goal` + `goal-round-driver` + `tool-goal`/`command-goal`（create/edit/pause/resume/complete/block/clear；默认 Round 上限 256；**只存目标不调度工作**） | 会话投影（unit v6） | **跨会话恢复、fork、进程重启**持续；每会话至多 1 个当前 goal；新会话需重新 create | `dsh-goal/README.zh.md:12,32,52,60-63`；`dsh-base/cordis.patch.yml:312-319` |
| 计划模式 | `dsh-plan-mode`（`/plan` 进入；`exit_plan_mode` 接受评审；激活状态跨会话恢复/fork 保留） | 会话状态 | 同会话恢复/fork 保留；**新会话默认未激活** | `dsh-plan-mode/README.zh.md:12`；base `:321-335` |
| 任务清单 | `tool-todo`（整表替换；状态 pending/in_progress/completed；事件溯源日志承载） | 会话日志（JSONL） | 跨轮次、**重新打开的同一会话**持续；新会话不继承 | `dsh-tool-todo/README.zh.md:12,72`；base `:429-432` |
| 会话持久化/检查点 | `session-persistence-jsonl` + `session-checkpoint-policy`（每个模型请求与顶层分派前持久化检查点） | 会话日志 + 检查点 | **崩溃/重载可恢复**（会话内）；导出仅浏览器 | checkpoint README；`HARNESS_CAPABILITY_AUDIT.md:24-25,152` |
| 压缩/上下文压力 | `compaction-basic`（阈值 0.8/保留 0.16）+ tool-result-pruner + image-offload；`token-meter` 投影 `tokenUsage`/`contextPressure`/`contextBreakdown`（**只测量不设限**） | 投影/日志 | 会话内 | `dsh-compaction-basic/lib/index.js:15,17`；base `:337-346,412-428`；token-meter README `:12,49` |
| 多 Agent 任务板 | Agent Teams（9 工具；任务板/邮箱写入 Lead 会话日志并 flush；崩溃/重载可恢复） | Lead 会话日志 | **同会话恢复**；新会话不自动继承；`write_scopes` 仅 advisory | `HARNESS_CAPABILITY_AUDIT.md:24,152` |
| 子代理 | `subagent`/`fork`（独立持久会话；后台；`send_message` 可续跑） | 子会话独立日志 | 可恢复/续跑；结果需 Lead 汇总 | `HARNESS_CAPABILITY_AUDIT.md:79,140,147` |
| 预算 | `agent-loop` 仅"逐请求输出上限 `maxTokens`"；无会话级预算强制 | — | — | `dsh-agent-loop/README.zh.md:52,57` |
| 重复提醒 | `dsh-repeat-tool-reminder`（连续重复工具链提醒；**仅提醒、不打断**） | 会话事件 | 会话内 | base `:454-456` |
| 迭代脚本 | `dsh-tool-ralph`（fresh-agent 迭代构建脚本；base 已挂载） | 会话 | 会话内 | base `:440-448` |
| 工具/技能/钩子 | skills、hooks（claude-code/codex）、webhook | 会话/配置 | hooks 未配置 | base 包清单 |

**关键结论：** 原生机制覆盖"**单会话内**的长期目标、计划审批、清单、崩溃恢复与多 Agent 协作"，但**没有跨会话自动恢复的项目级任务图/预算台账**；`goal` 是"目标载体"而非"调度器"；`todo`/任务板是"工作清单"而非"依赖图"。

---

## 3. 项目侧现有机制（已落地，可直接复用）

| 机制 | 文件 | 作用 | 恢复价值 |
|---|---|---|---|
| 状态权威 | `PROJECT_STATE.md`（§1 阶段/§2 环境/§4 批准/§6 阻塞/§7 验收/§9 下一步/§10 变更） | 唯一状态 | 新会话首要恢复输入 |
| 任务台账 | `TASKS.md`（T-xxx + 状态/依赖/证据）+ `agents/tasks/` | 任务与依赖的权威文本 | 恢复任务图与下一步 |
| 决策登记 | `DECISIONS.md`（AD/AP + 批准记录） | 决策与授权边界 | 避免重复裁决/越权 |
| 持久 backlog | `BACKLOG.md`（BL-001…） | 未完成/待决/缺失能力 | 恢复"未完成项" |
| 交接模板 | `docs/operations/CONTEXT_HANDOFF.md`（12 字段 + 恢复清单） | 会话间交接 | 新会话恢复脚本 |
| 证据根 | `artifacts/evidence/<task-id>/` | 评审/验收证据 | 恢复"已完成工作"的证明 |
| 规则层 | `AGENTS.md` C10/C11、`ENGINEERING_RULES.md` §5/§6 | 读取纪律/停止升级 | 恢复行为一致性 |

---

## 4. 差距分析

| ID | 差距 | 现状 | 影响（长期项目） | 严重度 |
|---|---|---|---|---|
| G1 | **跨会话自动恢复** | 依赖人工读 `PROJECT_STATE`/`TASKS`/`CONTEXT_HANDOFF`；无"恢复声明"产物 | 新会话可能重做/漏做；恢复成本随阶段增长 | 高 |
| G2 | **依赖图与就绪集** | `TASKS.md` 有依赖列但无自动 ready-set/关键路径 | Lead 手工推演，易漏阻塞/并行机会 | 中 |
| G3 | **预算控制** | 仅 `tokenUsage` 事后投影；无任务/阶段预算台账与超限策略 | 成本不可控（本会话 21 turns/237 steps：uncached input 1.15M、output 492k、cache read 92M） | 高 |
| G4 | **无进展/循环检测** | 人工规则（C11/§6）+ 原生 `repeat-tool-reminder` 仅"提醒"；无自动打断/重发/升级 | 长任务可能重复试错；依赖 Lead 自觉 | 中 |
| G5 | **任务板/清单跨会话** | todo/Teams 任务板绑定会话；新会话不继承 | 多 Agent 协作恢复需重建 | 中 |
| G6 | **评审强制门禁** | 独立 Reviewer 由 Lead 组织（ephemeral）；QA 未建（BL-004） | 评审可能被跳过或降级 | 中 |
| G7 | **goal 与文件状态双轨** | 原生 goal 与 `PROJECT_STATE`/`TASKS` 未绑定映射 | 可能出现"goal 说在做 A、文件说在做 B" | 中 |

---

## 5. 插件候选（证据汇总）

**T-045 已调查（`TASKS.md` §4.1）：**

| 插件 | DSH 兼容 | 权限/形态 | 判断 |
|---|---|---|---|
| `@mrweicodes/dsh-loop-guard` 1.0.10 / MIT | peer `0.2.0-* <0.3.0` → 相容 | 打断/重发 LLM 流；profile bundle patch；npm 未声明权限 | 暂不引入（profile 级、增 token 成本） |
| `think-like-codex` 0.1.2 / MIT | 未声明 DSH engines（`UNKNOWN`） | 注入 planning/evidence 策略（prompt 层） | 不引入（与 AGENTS 治理冲突） |
| `dsh-budget` 0.4.20 / Apache-2.0 | engines 含 `0.2.0-0 <0.3.0` → 相容 | 声明 `network:outbound`/`session:append`/`native-code:none`；webhook 外发 | 暂缓（需隐私评审） |

**专项 Research Agent 市场扫描（2026-10-31，只读）：** 核对 13 个候选包的真实 `/latest` 元数据（pwsh 出网受限，改用 `web_fetch` 直取 registry.npmjs.org；第三方目录站条目未逐一核验）。结果见 §5.1；**未安装、未启用任何包**。

### 5.1 生态结论（Research Agent，2026-10-31）

| 类别 | 包（版本/许可） | DSH 兼容 | 权限声明 | 判断 |
|---|---|---|---|---|
| 检查点/恢复 | `dsh-checkpoint-rewind` 0.6.34 / Apache-2.0 | `≥0.2.1-0 <0.3.0` | `workspace:r/w`、`git:r/w`、`snapshot-storage:write`、`session-log:read`、`settings:write` | **候选**（与原生 checkpoint 重叠；git 写权限偏高） |
| 预算 | `dsh-budget` 0.4.20 / Apache-2.0 | 至 `<0.3.0` | `network:outbound`、`session:append`、`native-code:none` | **候选**（webhook 外联需隐私评审） |
| 循环防护 | `@mrweicodes/dsh-loop-guard` 1.0.10 / MIT | 覆盖 0.1.2–0.2.x | 未声明 | **候选**（打断+重发；同名分叉存在） |
| 规划/目标 | `@goodandready/dsh-goal` 0.2.33 / MIT | 无 `engines.dsh`；peer 含 webserver | 未声明 | 观察（与原生 goal 重叠、范围过宽） |
| 规划/策略 | `think-like-codex` 0.1.2 / MIT | 仅 `node≥20` | 未声明 | 观察（纯提示层，无强制力） |
| 恢复/重启 | `dsh-autorestart` 0.8.5 / MIT | 自声明兼容 | 未声明 | 观察（仅宿主重启续跑，非任务级） |
| 任务板（3 个） | `dsh-todo-board` / `dsh-taskboard-kit` / `dsh-task-ledger` | 不一 | 未声明 | **忽略/观察**：与 `PROJECT_STATE`/`TASKS` 单一权威冲突；部分会自行开新会话 |
| 总控/捆绑 | `@menghuan1918/dsh-apollo` 0.7.0；`@nanmicoder/dsh-agent-teams`（captain + DAG） | — | 未声明 | **忽略**：实质是"第二套工作流总控"，与首席职责冲突 |
| 规划（占位） | `dsh-plugin-planner` 0.0.1 | — | — | 忽略（自述 name reserved，不可用） |

**生态结论：**

1. **不存在成熟且可安全替代 Lead 的"总控/Planner"插件**；最接近总控的是 Apollo/agent-teams 类捆绑方案，接入即产生"双 Planner"，本方案明确拒绝。
2. **规划与恢复核心面已被原生覆盖**（goal 三件套 + round-driver、ralph、todo、checkpoint、repeat-reminder、实验性 agent-team 任务 DAG）；社区包多为原生能力的再包装。
3. **权限声明稀缺**：13 包中仅 `dsh-budget`、`dsh-checkpoint-rewind` 带 `dshWorkshop.permissions`，其余只能读源码判断；不可按"元数据无权限"推断安全。
4. **供应链信号**：loop-guard 存在三个近乎同文的包（`@mrweicodes`/`@argszero`/`@logictan`），须核对 repository/维护者，不能按名字选包。
5. **结论：本轮不引入任何插件**；若未来只挑一个，优先 `dsh-checkpoint-rewind`（恢复兜底）或 `dsh-budget`（成本封顶），均需用户批准 + 隔离试装 + 实测（当前 `NOT_RUN`）。任务板/总控类整体拒绝。

**证据（Research Agent 抓取）：** [checkpoint-rewind](https://registry.npmjs.org/dsh-checkpoint-rewind/latest)、[dsh-budget](https://registry.npmjs.org/dsh-budget/latest)、[loop-guard](https://registry.npmjs.org/@mrweicodes%2Fdsh-loop-guard/latest)、[goodandready/dsh-goal](https://registry.npmjs.org/@goodandready%2Fdsh-goal/latest)、[dsh-todo-board](https://registry.npmjs.org/dsh-todo-board/latest)、[dsh-apollo](https://registry.npmjs.org/@menghuan1918%2Fdsh-apollo/latest)、[npm 检索](https://registry.npmjs.org/-/v1/search?text=keywords:dsh-plugin)。

---

## 6. 方案比较

| 方案 | 内容 | 成本 | 风险 | 总控影响 |
|---|---|---|---|---|
| **A 原生增强（推荐）** | 现有文件状态层 + 新增"恢复声明/依赖字段/预算台账/阶段 goal 绑定"协议；Phase F 再加轻量只读脚本 | **低** | 依赖 Lead 执行纪律 | 总控权不变 |
| B 插件叠加 | loop-guard + dsh-budget（+ 任何 planner） | 中 | profile 级全局影响、权限/隐私、版本漂移、回滚复杂 | 插件自动行为可能绕过 Lead 控制 |
| C 混合 | A 为基础，Phase F 再评估单点插件（仅预算/循环） | 中 | 需隔离试装与审批 | 需明确"插件只提供信号，决策仍归 Lead" |

**推荐 A**，并把 B/C 的触发条件写入 backlog（BL-016）：仅在 A 的证据显示人工成本不可接受且用户批准时，才评估单点插件。

---

## 7. 推荐方案 A（最低复杂度整体工程方案）

### 7.1 五项最小措施

1. **恢复声明（Recovery Statement）**：每次新会话/阶段开工，Lead 先产出 5 行恢复声明写入 `PROJECT_STATE.md` §9（或任务证据）：`当前阶段 / 最近完成 / 待办 ready-set / 阻塞与待裁决 / 下一步`；依据 = `PROJECT_STATE`+`TASKS`+`CONTEXT_HANDOFF` 清单。
2. **依赖字段与就绪集**：`TASKS.md` 每任务补 `depends_on`（T-xxx/BL-xxx）；Lead 每阶段手工计算 ready-set 并写入 §9；Phase F 再上只读校验脚本（不引入调度器）。
3. **预算台账**：`TASKS.md` 每任务登记预算（token/时间上限，人工估算）；阶段结束用 `tokenUsage` 投影记账到 evidence；超阈值按 `C11` 升级。**不引入 dsh-budget**。
4. **阶段 goal 绑定（可选，原生）**：对 N2/N3 等多轮阶段，用原生 goal 建立"阶段目标"，并在其 `objective` 中写明"以 `TASKS.md`/`PROJECT_STATE.md` 为准"；每阶段结束 `complete`；避免 goal 与文件双轨冲突（G7）。**不创建 Planner 角色**。
5. **异常与评审门**：`C11` 停止规则 + 停止报告六要素；独立评审由 fresh Reviewer（QA 建立前由 Lead 组织的 ephemeral 评审）执行并落 `artifacts/evidence/`；Lead 不自评。

### 7.2 恢复流程（新会话/中断后）

```text
R0 读 AGENTS（自动注入）+ PROJECT_STATE（§1/§6/§9/§10）+ TASKS（状态/依赖）+ DECISIONS（批准/待批）+ BACKLOG（未完成）
R1 核对最近 evidence 与文件哈希（FILE_MAP）判断"已完成工作是否仍有效"
R2 依据 TASKS 依赖列计算 ready-set → 写恢复声明（§9）
R3 向用户报告恢复声明与建议下一步（只报差异/风险/待决，不重做已完成）
R4 执行中遇 C11 条件 → 停止报告 → 用户裁决
```

### 7.3 阶段预算基线（当前证据）

- 本会话 21 turns / 237 steps：uncached input 1,145,113 tokens、output 491,579 tokens、cache read 91,955,712 tokens（cache 命中高、单价低）。
- 结论：**输出与上下文膨胀是主要成本**；预算台账应优先约束"每任务输出量/上下文长度"，而非只盯 cache。

---

## 8. 对首席总控职责的影响

| 职责 | 变化 |
|---|---|
| 目标/阶段控制 | 不变；增加"阶段 goal 绑定"可选动作 |
| 任务分解/派发 | 不变；`TASKS` 增加 `depends_on`/预算字段 |
| 进度控制 | 增强：ready-set 与恢复声明成为例行产物 |
| 预算控制 | 增强：任务/阶段预算台账（人工+投影记账） |
| 异常升级 | 不变（C11 既有），增加"插件兜底"拒绝原则 |
| 状态维护 | 不变：`PROJECT_STATE.md` 唯一写者仍为 Lead |
| 评审组织 | 不变：Lead 组织独立评审，但不得自评 |
| 总控权 | **不下放**；Research/Architect/Engineering/Reviewer 无调度权与状态写权 |

---

## 9. 职责边界矩阵

| 活动 | Lead（总控） | Architecture | Engineering | Reviewer/QA | Research |
|---|---|---|---|---|---|
| 长期目标/阶段、预算 | **决策+维护** | 提供设计输入 | 提供估算 | — | — |
| 任务分解/派发/进度 | **独占** | 提案子任务 | 执行被派任务 | — | — |
| 依赖图/ready-set | **维护** | 提供架构依赖 | 提供实现依赖 | — | — |
| 恢复声明/状态维护 | **独占**（`PROJECT_STATE`） | 只读 | 只读 | 只读 | 只读 |
| 独立评审 | 组织（不自评） | 被评审 | 被评审 | **出具结论** | — |
| 异常/无进展升级 | **决定升级** | 报告 | 报告 | 独立复核 | 报告证据 |
| 插件/市场调研 | 决策 | — | — | — | **只提供证据** |

**禁止：** 任何 Agent 以"Planner/调度器"身份直接改写 `TASKS.md` 状态、跳过 Lead 派发、或替代 `PROJECT_STATE.md`；插件只能提供信号，不能获得状态写权。

---

## 10. 后续（待批准）

| ID | 事项 | 依赖 |
|---|---|---|
| T-047 | 本评估（DONE） | — |
| T-048 | 落地 §7.1 五项最小措施（TASKS 字段/恢复声明/预算台账模板） | 用户批准 |
| T-049 | Phase F：只读校验脚本（ready-set/依赖环/预算汇总） | N3 后 + 批准 |
| T-050 | 实测原生 `goal-round-driver` 与 `dsh-tool-ralph` 行为（当前 `NOT_RUN`），验证跨会话任务级续跑缺口 | 用户批准（只读实测） |
| BL-016 | 长期规划/恢复自动化（含插件再评估触发条件） | — |

## 11. 证据来源

- `HARNESS_CAPABILITY_AUDIT.md`（§4.3 Team、§4.9 日志、:79/:140/:152）
- `HARNESS_CONFIGURATION_PLAN.md`（:179 插件安装原则、:365 AP 列表）
- `dsh-goal/README.zh.md`、`dsh-plan-mode/README.zh.md`、`dsh-tool-todo/README.zh.md`、`dsh-token-meter/README.zh.md`、`dsh-agent-loop/README.zh.md`、`dsh-base/cordis.patch.yml`
- `TASKS.md` §4.1（T-045 插件调查）、`BACKLOG.md` BL-015
- 专项 Research Agent 扫描（2026-10-31，只读）：13 个候选包 `/latest` 元数据；证据 URL 见 §5.1；未安装/未启用/未写文件
- 原生补充包：`dsh-repeat-tool-reminder`（base `:454-456`）、`dsh-tool-ralph`（base `:440-448`）
