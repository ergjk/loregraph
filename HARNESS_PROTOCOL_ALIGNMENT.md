# HARNESS_PROTOCOL_ALIGNMENT — 协议 × Harness 能力/配置 差异分析与最小实施方案

| 项 | 值 |
|---|---|
| 文件性质 | **增量分析报告**：将用户提供的《LoreGraph Next — Global Agent Operating Protocol v1.1》与既有 Harness 能力审计、配置方案、三项清点、N0 成果逐条对照 |
| 版本 | v0.1（2026-10-31） |
| 方法 | 只读复核：读既有报告 + 包源码只读审计 + 运行态实测（DSH_HOME / profile / 会话投影 / 包源码）。**未安装、未改配置、未建项目 Skills、未改 `PROJECT_STATE.md`、未执行 Git 写操作** |
| 唯一新增文件 | 本文件（`HARNESS_PROTOCOL_ALIGNMENT.md`） |
| 不覆盖声明 | `HARNESS_CAPABILITY_AUDIT.md`、`HARNESS_CONFIGURATION_PLAN.md`、`HARNESS_INVENTORY_REPORT.md`、`PROJECT_STATE.md` 及 N0 六份文档**均未修改**；本报告只登记增量结论并引用其编号 |
| 状态词 | 协议 §8 五类（`VERIFIED`/`UNVERIFIED`/`NOT RUN`/`FAILED`/`BLOCKED`）+ 既有 `CONFIRMED`/`DOCUMENTED`/`UNKNOWN`/`UNSUPPORTED`（为兼容既有证据，本报告对"证据等级"沿用既有词并在 §5.1 给出映射；对"本轮实测"标 `CONFIRMED`） |
| 报告边界 | 本次**只提交差异分析与实施方案**。所有配置/文件创建动作列于 §8，**等待用户批准后才执行** |

---

## 0. 结论摘要（决策者先读）

1. **继承机制已经就绪，但当前处于"零载体"状态。** `@deepseek-ai/dsh-agent-instructions` 已在 `dsh-base` bundle 挂载（`maxBytes=65536`），在**每个 Agent 的第一个 step** 通过 `agent/pre-step` 注入"项目根 → cwd"的 `AGENTS.md` 链；子代理与队友继承父 cwd → **项目根 `AGENTS.md` 可自动覆盖"现有 Agent + 新建 Agent"**（源码级证据，见 §3 PE-03/PE-04）。但项目根**没有 `AGENTS.md`**，当前协议只存在于会话消息中，任何 fresh 子代理/队友都拿不到协议（PE-02）。
2. **协议 15 章与现状对照：3 章直接支持，9 章需在继承载体中补充/调整，3 章为真实缺失。**
   - 直接支持：§6 Skills/MCP/Plugins、§12 Legacy 边界、§15 价值序。
   - 需补充/调整：§1、§2、§3、§4、§5、§7、§8、§10、§11。
   - 缺失：§9 持久 Backlog、§13 语言策略、§14 协议继承（本方案核心）。
3. **最小实施方案 = 只新增 1 个文件 `AGENTS.md`**（≤20 KB，内含"协议英文原文 + 中文落地层"）。零 profile 变更、零 MCP/Hook/插件、不影响 Legacy 工作区、回滚 = 删除该文件。
4. **明确不采用全局注入路线**：`$DSH_HOME/AGENTS.md`、profile `personaPrefix`/`personaSuffix`、agent preset 都会跨工作区生效，违反 `RUL-HAR-03`（profile 级全工作区影响）与最小权限，且可能污染 Legacy 工作区会话。
5. **协议本身需要在"落地解释"层面补两块**：①§8 状态词汇与项目现有四套词汇冲突且缺 `UNKNOWN`；②§7 审批清单是"最低集"，项目 `AP-01…AP-16` 更严 → 必须声明"并集，协议为下限"。这两项**不改协议原文**，在 `AGENTS.md` 落地层显式声明（PA-D-04）。
6. **待用户批准 4 项**（PA-D-01…04）+ 1 项状态刷新（AP-01，消除 `PROJECT_STATE.md` 状态漂移，见 PA-C-07）。

---

## 1. 输入与复核范围

### 1.1 本次读取的既有成果（不重复其内容）

| 文件 | 用途 | 本报告引用方式 |
|---|---|---|
| `HARNESS_CAPABILITY_AUDIT.md` | 能力证据层（§1–§8 不变） | 引用 `§4.x`、`E1–E14` |
| `HARNESS_CONFIGURATION_PLAN.md` | 执行方案层（Phase B–H、AP/HD/HR 编号） | 引用 `§1`、`§2`、`§4`、`§6`、`§8`、`§11`、`§12` |
| `HARNESS_INVENTORY_REPORT.md` | 资产/任务/规则索引层 | 引用 `§1`（AST-*）、`§2`（T-*）、`§3`（RUL-*/C-*/GAP-R-*） |
| `PROJECT_STATE.md` | 状态权威层 | 引用 `§2`、`§4`、`§6`、`§8` |
| `LOREGRAPH_NEXT_MASTER_PLAN.md`、`LOREGRAPH_NEXT_HARNESS_TASKBOOK.md` | 产品/治理基线与旧任务书 | 只读比对（不修改） |

### 1.2 本轮新增运行态证据（PE 系列）

| ID | 探针 | 实际观察 | 证据等级 |
|---|---|---|---|
| PE-01 | 全盘查 `AGENTS.md`/`CLAUDE.md` | `$DSH_HOME\AGENTS.md`、`D:\loregraph-next\AGENTS.md`、`D:\AGENTS.md`、`C:\Users\test123\AGENTS.md`、项目 `CLAUDE.md` **全部不存在**；项目下 `.dsh/`、`.agents/` **不存在** | CONFIRMED |
| PE-02 | 会话投影复核协议来源 | `session_projcache\sessions\session-6fe2c2d3-….json`：`titleInput.first.text` = 协议全文，`count: 2`、`lastSeq: 21`；`turnOutline.turns[0].prompt` 与 `turns[1].prompt` **均以协议开头**。→ 协议当前是**会话用户消息内容**，无文件载体 | CONFIRMED |
| PE-03 | 指令注入机制（源码只读） | `dsh-base\cordis.patch.yml:289-292` 挂载 `agent-instructions`，`maxBytes: 65536`；`dsh-agent-instructions\lib\index.js:1099` `apply`、`:1271` 监听 `agent/pre-step`（**每个 Agent 每个首步**都会注入）、`:1123` 以 `agent.session.header.cwd` 定位项目根、`:16-18` 项目根标记 `.git`、候选文件 `AGENTS.md`/`CLAUDE.md`、`:249-256` 超预算时写 `Workspace instruction budget …` 标记 | DOCUMENTED（源码只读，未做端到端实测） |
| PE-04 | 子代理/队友 cwd 继承 | `dsh-subagent-spawn-in-process\README.zh.md:8`：子 Agent 以空对话开始，**默认继承父 cwd**；`dsh-experimental-agent-team\README.zh.md:206`：「单进程、共享 checkout——成员**共享 cwd**」 | DOCUMENTED |
| PE-05 | 全局注入通道 | `dsh-system-prompt` 支持 `personaPrefix`/`personaSuffix`（`dsh-base\cordis.patch.yml:504-507` 当前为空）；`dsh-agent-preset`/`dsh-agent-preset-registry` 为 profile 级 plugin 行。→ 二者均**跨工作区生效** | DOCUMENTED |
| PE-06 | 工作区状态 | `git status --porcelain` = **15 个未跟踪文件**（三份 Harness 报告 + 12 份 N0/项目书），无暂存、无提交 | CONFIRMED |
| PE-07 | 项目真实文件清单 | 根目录只有：四份项目书、N0 六份、`PROJECT_STATE.md`、三份 Harness 报告、启动包 zip。**不存在** `AGENTS.md`/`ARCHITECTURE.md`/`DECISIONS.md`/`TASKS.md`/`MASTER_PLAN.md`（实际名为 `LOREGRAPH_NEXT_MASTER_PLAN.md`） | CONFIRMED |
| PE-08 | 三份报告未进入状态权威 | `PROJECT_STATE.md` §3/§5 **未登记**三份 Harness 报告；§2 仍写"12 个未跟踪"（现为 15）→ 与 `HARNESS_INVENTORY_REPORT.md` §0.4 V-02/C-10 一致，漂移仍存在 | CONFIRMED |

> 未重做的既有证据：MCP 0 安装、Hooks 未挂载、插件仅 4 bundle、Agent Teams 工具面、沙箱写围栏、Skills 热加载——本会话未发生配置变更，按 `HARNESS_INVENTORY_REPORT.md` §0.4「无需重验」处理。

---

## 2. 协议 × 现有能力/配置 支持矩阵（逐章）

> 强制力图例：`M` 机器强制（Harness 会拦截）｜`P` 流程强制（规则/模板/评审/SA 脚本）｜`H` 仅提示级（写入上下文，无任何校验）。
> 判定：✅ 直接支持 ｜ 🟡 支持但需补充/调整 ｜ ❌ 缺失。

| 协议章节 | 判定 | 现有落点 / 证据 | 强制力 | 结论与调整要点 |
|---|---|---|---|---|
| **§1 Role and Authority**（Chief 统筹；Sub-Agent 不越权） | 🟡 | Agent Teams 工具面（审计 §4.3）；角色仅 `lead`/`teammate` 两种，无角色清单文件；`AGENT_ROLES.md` 未建（方案 Phase D） | P | 职责语义只能靠文本契约；"不越权"无路径级强制（审计 §4.8）。→ 在 `AGENTS.md` 落地层写明"角色=名字+契约文本，Harness 不校验" |
| **§2 Source of Truth**（先读 6 份记录；不假设文件存在；冲突要报告） | 🟡 | 机制支持（`AGENTS.md` 链 + `PROJECT_STATE.md` 单权威，RUL-STA-01/03）；但 **5/6 文件缺失或改名**（PE-07） | P | 协议列的是"目标态文件体系"。→ `AGENTS.md` 内置**真实文件映射表**（协议名 → 现有实际文件 + 缺失标注），禁止引用不存在路径 |
| **§3 Continuity and Incremental Work** | 🟡 | 已有实践（N0 复用、`HARNESS_INVENTORY_REPORT` §0 继承说明）；无强制入口 | P | → `AGENTS.md` 列入"开工前三步：查 T-*/C-*/证据 → 读 `PROJECT_STATE` → 判缺口" |
| **§4 Task Execution Protocol**（12 步，含"确认授权文件/工具"） | 🟡 | 方案 §6 任务模板（输入/输出/依赖/write_scopes/验收/证据/状态/负责人/审批）+ `todo_write`/`goal` 工具 | P | 模板**缺** Allowed tools / Forbidden operations / Expected outputs 三元组；"确认授权范围"无校验 → 模板扩字段 |
| **§5 Delegation and Ownership**（8 要素 + QA 独立验证） | 🟡 | `spawn_teammate`/`team_task_*`（CAS、依赖、`write_scopes` 仅告警）；QA 角色**尚不存在**；子代理审批固定 `never`（审计 §4.3、RUL-RT-05） | P | ①交接模板扩到协议 §11 十二字段；②子代理无法申请升权 → 明文规定"遇审批项必须 `NEED_APPROVAL` 上报 Lead"；③QA 未建前**不得**声称"QA 独立验证"，只能记"Lead 复核"（PA-G-05） |
| **§6 Skills, MCP and Plugins**（先查存在/可用/重叠；不为凑数安装） | ✅ | 审计 §4.1–4.4；方案 §1.5、RUL-HAR-01/02；`skill` 工具与 `.dsh/skills` 已验证可用 | P | 无冲突。唯一缺口是"缺失能力写入持久 backlog"→ 见 §9（PA-G-09） |
| **§7 Security and Authorization**（11 类必须批准；不得泛化授权；范围不清即停） | 🟡 | 方案 §11 `AP-01…AP-16` + RUL-APR-03/DB/GIT；审计 §4.7：审批**仅在沙箱升权**时触发，普通危险命令不弹窗 | M（仅沙箱写）+ P | **协议清单是下限，项目清单更严**（多出：规则文档创建、测试库连接、`.git/hooks`、放宽沙箱、遥测环境变量、外部账号）。→ 落地层给"并集表"，并如实标注"审批非逐动作弹窗" |
| **§8 Evidence and Verification**（5 类状态 + 测试记录 6 字段） | 🟡 | RUL-EVI-01/02；但项目现行有 **4 套状态词汇**：`PROJECT_STATE`（DESIGNED…/NOT_RUN/NOT_VERIFIED/UNKNOWN）、审计（CONFIRMED/DOCUMENTED/UNKNOWN/UNSUPPORTED）、清点（COMPLETED/PARTIAL/MISSING/CONFLICT）、方案门槛（PASS/FAIL） | P | **无 UNKNOWN** 是硬冲突（项目大量使用）。→ §5.1 双轴映射表；`NOT RUN` 统一写 `NOT_RUN`（标识符风格） |
| **§9 Persistent Backlog**（8 类 + 8 字段） | ❌ | 无 `BACKLOG.md`；`HARNESS_INVENTORY_REPORT.md` §2/§3 是种子（T-*/GAP-R-*），字段缺 Priority/Origin/Next action/Acceptance criteria | — | 最小：**暂以清点报告 §2/§3 为 backlog 临时载体**，Phase B 建 `BACKLOG.md` 并迁入（PA-G-09） |
| **§10 Documentation and Project State**（Chief 独占状态；其他文档按授权） | 🟡 | RUL-STA-01/02（Chief 唯一写者）；方案 §1.7；但**文档级 owner 表未成文**（方案只有角色写范围） | P | → 落地层给"文档所有权表"（`PROJECT_STATE`=Lead 唯一，`DECISIONS`=Lead 落笔/Architect 提案，其余按角色） |
| **§11 Completion Report**（12 字段） | 🟡 | 方案 §6 交接模板 = 8 字段（task_id/role/status/inputs/outputs/commands/decisions/risks/next） | P | **缺 6 字段**：assigned objective、actual work completed、historical work reused、verification evidence（部分可并入 commands）、unfinished work、backlog updates。→ 模板升级表见 §5.2 |
| **§12 Legacy and Next Boundary**（Legacy 非前置；五类分类；Next 架构优先） | ✅ | RUL-LEG-01…04；`N0_ASSET_CLASSIFICATION.md`；`RUL-DOM-05`（已批准架构不得静默改） | P | 无冲突。注意 `MIGRATE`（M-01）仍待 D-06 裁决，与协议不矛盾 |
| **§13 Language Policy**（协议/标识符英文；沟通/报告/文档中文） | ❌ | 现有 48 条规则（`RUL-*`）**无语言规则**；但实践已一致（本文件、方案、清点均为中文正文 + 英文标识符） | — | 补为规则条目（`RUL-DOC-LANG`），落地层写明"协议原文保留英文；项目文档中文；标识符/代码/命令英文" |
| **§14 Protocol Inheritance**（确保所有现有+新建 Sub-Agent 继承；优先原生；不得假设继承有效） | ❌（机制就绪、能力未启用） | PE-03/PE-04：`agent-instructions` 已挂载、按 Agent 注入、子代理/队友继承 cwd；但**无承载文件** | H（注入即提示级，无行为校验） | **本方案核心**：项目根 `AGENTS.md` 作为唯一载体 + 端到端探针验证（§6/§7）；`fork` 继承上下文**不作为**可靠手段 |
| **§15 Operating Principles**（7 条优先级） | ✅ | `LOREGRAPH_NEXT_MASTER_PLAN.md` §0 与方案 §1 高度一致 | H | 作为 `AGENTS.md` 开头价值序，不重复展开 |

**汇总：** ✅ 3 章 ｜ 🟡 9 章 ｜ ❌ 3 章（§9/§13/§14）。其中"仅提示级可支持"的有 §1、§5、§14 的越权/继承/角色约束——因为它们没有机器校验能力，**必须在文档中如实标注，不得写成"已强制"**。

---

## 3. 继承机制方案比较（协议 §14 的技术落点）

### 3.1 可用通道（均为本次只读确认）

| 选项 | 机制 | 覆盖范围 | 优点 | 问题 | 结论 |
|---|---|---|---|---|---|
| **A1 项目根 `AGENTS.md`** | `agent-instructions`：项目根→cwd 链，每 Agent 首步注入 | 仅 `D:\loregraph-next` 下所有 Agent（Lead/子代理/队友/后台） | 零配置、原生、自动、单文件、可回滚；不动 profile | 提示级，无行为校验；预算 64 KB | **推荐（唯一改动）** |
| A2 `$DSH_HOME/AGENTS.md` | 用户全局注入（链首） | **所有工作区**（含 Legacy） | 一次写好全局生效 | 跨项目污染；违反最小权限/RUL-HAR-03；Legacy 会话也会读到 Next 协议 | 不采用 |
| A3 profile `personaPrefix`/`personaSuffix` | `dsh-system-prompt` 配置 | 整个 profile（所有工作区） | 位置最靠前（order 0） | 需改 profile（AP-13 高风险）；全局生效；无项目级区分 | 不采用 |
| A4 agent preset 自定义 | `dsh-agent-preset` plugin 行 | profile 级 | 可按 preset 组合 | 需 profile 安装；跨工作区；改动成本高 | 不采用（后续若需可评估） |
| A5 项目 Skill `.dsh/skills/<name>/SKILL.md` | 技能目录 + `skill` 工具惰性加载 | 本项目所有 Agent 可见目录 | 已验证可用；正文按需 | **只注入名称+描述，正文不自动进入上下文** → 不能保证"每个 Agent 都遵循" | 仅作补充（深度流程放这里），不作唯一载体 |
| A6 `fork` 上下文继承 | 子代理继承父已完成轮次 | 仅 `fork` 子代理 | 能带上会话中的协议 | fresh 不带；丢历史；token 成本；不可预测 | 不采用（不作为继承手段） |
| F2 派发包装（fallback） | Lead 在每个 spawn prompt 前置协议摘要块 | 所有被派发 Agent | 不依赖文件 | 依赖 Lead 纪律；漏发即失效；重复 token | A1 验证失败时的兜底 |

### 3.2 关键判断

1. **A1 是唯一同时满足"原生、最小、隔离、自动"的通道。** 源码层面 `agent-instructions` 以 `agent.session.header.cwd` 找项目根（`:1123`），子代理/队友继承父 cwd（PE-04），因此**新建 Agent 无需任何额外动作即可获得协议**。
2. **注入的是 `user/message` 且渲染文本自带"不得覆盖 system/developer/direct user instructions"**（`lib/index.js:196`）。因此权威顺序应表述为：**用户最新明确指令 > 注入的项目协议（`AGENTS.md`）> 项目文档**。这与协议 §1/§15 一致，但需在落地层写清，避免误以为 `AGENTS.md` 高于用户。
3. **注入时机 = 每个 Agent 的第一个 step**；运行中修改 `AGENTS.md`，已在跑的 Agent 只有在其 `read/write/edit` 触及该路径后才会被刷新（`:1264-1309`）。→ 变更后要重新 `spawn` 才保证新 Agent 拿到新版。
4. **未验证项**：队友（Agent Teams 成员）与子代理的注入尚未做端到端实测（源码证据为 DOCUMENTED）。协议 §14 明确要求"不得假设继承有效"→ 方案含强制探针（§7 的 V1/V2）。

---

## 4. 缺失清单（PA-G）

| ID | 缺失项 | 对应协议 | 影响 | 最小落点 | 与既有缺口的关系 |
|---|---|---|---|---|---|
| PA-G-01 | 无项目根 `AGENTS.md`（继承载体） | §14、§2 | 协议无法到达子代理/队友；新会话零约束 | M1 新建（§6） | AST-M-02、GAP-R-02 |
| PA-G-02 | 协议 §2 要求的 6 份记录缺失/改名（`MASTER_PLAN.md`/`ARCHITECTURE.md`/`DECISIONS.md`/`TASKS.md`） | §2 | 按协议"先读记录"无法执行 | `AGENTS.md` 真实文件名映射表（**不新建空文件**） | AST-M-03/04/05、C-11 |
| PA-G-03 | 无持久 Backlog 与 8 字段 | §9 | 未完成项只存在于会话/报告 | Phase B `BACKLOG.md`；暂用清点 §2/§3 | GAP-R-06 |
| PA-G-04 | 交接/完成报告缺 6 字段 | §11 | 交付不可审计、历史复用无法追溯 | 模板升级（§5.2） | GAP-R-09 |
| PA-G-05 | 无 QA 角色（协议强制独立验证） | §5 | 现阶段无法满足"QA 独立" | Phase D 建 QA（AP-04）；此前只写"Lead 复核"，禁称 QA | RUL-AGE-04（已提出未成文） |
| PA-G-06 | 无语言策略规则 | §13 | 文档语言不一致风险 | `AGENTS.md` 落地层 + 规则条目 | 清点 48 条规则无此项 |
| PA-G-07 | 无文档级 owner 表 | §10 | "仅按授权修改"缺依据 | `AGENTS.md` 落地层表 | 方案 §8 只有角色×操作矩阵 |
| PA-G-08 | 无"协议版本与变更控制"规则 | §14 延伸 | 协议演化后继承内容漂移 | `AGENTS.md` 头部版本号 + 变更需用户批准 | 新增（本报告识别） |
| PA-G-09 | "缺失能力写入 backlog"无落点 | §6、§9 | 新能力需求丢失 | 同 PA-G-03 | GAP-R-11、AST-M-18 |
| PA-G-10 | 任务模板缺 Allowed tools / Forbidden operations / Expected outputs | §4、§5 | "确认授权范围"无表单依据 | 模板扩 3 字段（§5.3） | 方案 §6 |

---

## 5. 冲突与需调整项（PA-C）

| ID | 冲突/调整 | 两侧内容 | 严重度 | 处理建议（不改协议原文，除非用户批准） |
|---|---|---|---|---|
| **PA-C-01** | **§8 状态词汇冲突** | 协议：`VERIFIED/UNVERIFIED/NOT RUN/FAILED/BLOCKED`；项目：`DESIGNED…/NOT_RUN/NOT_VERIFIED/UNKNOWN`、`CONFIRMED/DOCUMENTED/UNSUPPORTED`、`COMPLETED/PARTIAL/MISSING/CONFLICT`、`PASS/FAIL` | HIGH | 采用**双轴**：**生命周期**（产物状态）+ **结论可信度**（协议五类）；保留既有词汇但定义映射（§5.1）；协议缺 `UNKNOWN` → 落地层把 `UNKNOWN` 定为"证据来源未知"，且**禁止**其被写成 `VERIFIED` |
| PA-C-02 | **§7 审批清单是下限而非全集** | 协议 11 类 vs 方案 `AP-01…AP-16`（多出规则文档、测试库连接、`.git/hooks`、放宽沙箱、遥测、外部账号） | MEDIUM | 落地层给"并集表"，明示"协议为最低要求；项目可更严" |
| PA-C-03 | **§14 "prefer native global instructions" 与工作区隔离冲突** | 字面"global"= `$DSH_HOME/AGENTS.md`/profile → 跨工作区（含 Legacy）；而 RUL-HAR-03/最小权限要求项目隔离 | HIGH | 把"global"解释为"**项目全局**"：项目根 `AGENTS.md`（A1）。需用户确认（PA-D-01） |
| PA-C-04 | **§2 文件名与仓库实际不一致** | 协议 `MASTER_PLAN.md`/`ARCHITECTURE.md`/`DECISIONS.md`/`TASKS.md` vs 实际 `LOREGRAPH_NEXT_MASTER_PLAN.md` + 缺失三份 | MEDIUM | 落地层映射表（PA-G-02）；**不**为对齐协议名而创建空壳文件（违反"不重复建设"） |
| PA-C-05 | **§5 QA 独立性当前无人承担** | 协议"QA MUST 独立验证" vs 仅有 Lead + 尚无 QA 成员 | MEDIUM | 过渡期：Lead 复核但仍不得称 QA；PA-G-05 建档，Phase D 补齐 |
| PA-C-06 | **§14 与"子代理审批 never"的交互** | 子代理需批准的操作无法自行升权 | MEDIUM | 交接模板固定 `NEED_APPROVAL` 状态字段；子代理**停止并上报**，Lead 转呈用户（方案 Phase D 已有方向，需成文） |
| **PA-C-07** | **状态权威漂移**（既有 C-04/C-10/V-02 未消除） | `PROJECT_STATE.md` 未登记三份 Harness 报告、文件数 12 vs 15 → 任何按协议 §2/§10 读状态的新 Agent 都会得到过期事实 | HIGH | 需 AP-01 状态刷新（PA-D-06）；**本次未改**（无批准） |
| PA-C-08 | **协议原文英文 vs §13 要求文档中文** | 协议自身是英文；§13 要求项目文档中文 | LOW | §13 已为"稳定内部工程协议/标识符"留英文例外 → 协议原文保留英文，落地层中文（PA-D-03） |
| PA-C-09 | `NOT RUN`（协议，含空格）vs `NOT_RUN`（项目） | 词形 | LOW | 统一标识符写 `NOT_RUN`；引用协议原文时保留原样 |
| PA-C-10 | **§9 backlog 与清点索引双轨** | 协议要 backlog；清点 §2/§3 是种子但字段不足 | MEDIUM | 声明"清点 §2/§3 为过渡 backlog"，Phase B 迁 `BACKLOG.md` 并保留索引（同清点 §5 Q7 的两步走策略） |

### 5.1 状态词汇映射（建议写入 `AGENTS.md` 落地层）

**轴一 · 生命周期（产物到哪一步）**

| 状态 | 含义 | 既有来源 |
|---|---|---|
| `DESIGNED` | 设计完成，无实现 | `PROJECT_STATE.md` §1 图例 |
| `IMPLEMENTED` | 代码/文件完成 | 同上 |
| `UNIT_TESTED` / `INTEGRATION_TESTED` / `DB_ACCEPTED` / `ACCEPTED` | 逐级验收 | 同上 |
| `NOT_RUN` | 未开始/未执行 | 同上（协议 `NOT RUN` 归一） |
| `BLOCKED` | 有明确阻塞条件未解除 | 协议 §8 + `PROJECT_STATE` §6.1 |

**轴二 · 结论可信度（本次结论能不能信）**

| 状态 | 判定 | 与既有词汇映射 |
|---|---|---|
| `VERIFIED` | 本次实测通过（命令+退出码+输出） | 审计 `CONFIRMED`；方案门槛 `PASS` |
| `FAILED` | 实测失败 | 无对应（新增） |
| `UNVERIFIED` | 已有证据但未实测/证据不足 | 审计 `DOCUMENTED`、清点 `UNVERIFIED`、`PROJECT_STATE` `NOT_VERIFIED` |
| `BLOCKED` | 因外部条件无法验证 | `PROJECT_STATE` §6.1 |
| （来源未知） | 既无实测也无文档 | `UNKNOWN` —— **协议五类未覆盖**，落地层单列为"来源标签"，禁止升格 |

> 配套来源标签：`CONFIRMED`（本次实测）/`DOCUMENTED`（源码/文档）/`UNSUPPORTED`（明确不支持）/`NOT_MEASURED`。清点的 `COMPLETED/PARTIAL/MISSING/CONFLICT` 只用于**资产覆盖度**，不表示验收结论。

### 5.2 完成报告模板升级（协议 §11 十二字段）

| 协议字段 | 现有方案 §6 交接模板 | 动作 |
|---|---|---|
| 1 Assigned objective | —（任务 ID 隐含） | **新增** |
| 2 Actual work completed | — | **新增** |
| 3 Historical work reused | — | **新增** |
| 4 Files created | `OUTPUTS` | 拆分 |
| 5 Files modified | `OUTPUTS` | 拆分 |
| 6 Decisions made/proposed | `DECISIONS` | 保留 |
| 7 Commands executed | `COMMANDS` | 保留 |
| 8 Verification evidence | —（并入 COMMANDS） | **拆为独立字段**（证据路径 + 状态） |
| 9 Unfinished work | — | **新增** |
| 10 Risks and blockers | `RISKS` | 保留 |
| 11 Backlog updates | — | **新增** |
| 12 Recommended next action | `NEXT` | 保留 |

> 另保留既有 `STATUS: DONE|BLOCKED|NEED_APPROVAL` 与 `write_scopes`。

### 5.3 任务模板补 3 字段（协议 §4/§5）

在方案 §6 任务模板基础上增加：`Allowed tools`、`Forbidden operations`、`Expected outputs`（可观察形态），并把 `write_scopes` 标为**advisory（Harness 不强制）**。

---

## 6. 最小实施方案

### 6.1 总体策略

> **只做一件事：把协议放进"自动注入、仅本项目生效、单文件、可回滚"的载体。** 其余（Backlog、QA、门禁、角色文档）沿用既有 Phase B–H 计划增量推进，不在本轮扩大范围。

### 6.2 阶段划分

| 阶段 | 内容 | 需批准 | 状态 |
|---|---|---|---|
| **M0** | 产出本报告（只读分析+方案） | 否（本次提交） | **本次完成** |
| **M1** | 新建根 `AGENTS.md`（唯一文件变更） | 是（PA-D-01/02/03/04） | 待批准 |
| **M2** | 4 项继承与隔离验证探针（§7） | 部分需 AP-04（队友探针） | 待 M1 |
| **M3** | 规则文档细化（`BACKLOG.md`、词汇映射入 `ENGINEERING_RULES.md`、`AGENT_ROLES.md`、`TASKS.md` 模板） | 随 Phase B 的 AP-02 | 待批准 |
| **M4** | 状态刷新（`PROJECT_STATE.md` 登记 Harness Track + 协议继承 + 文件数） | AP-01 | 待批准 |

### 6.3 M1 交付物规格：`AGENTS.md`

- **位置：** `D:\loregraph-next\AGENTS.md`（项目根，`.git` 所在层）
- **大小预算：** ≤ 20 KB（硬上限 65,536 B 的 ~30%，留出后续分层文件空间；方案 HR-10 建议 ≤20 KB）
- **结构：**

```text
0  元信息：版本、生效范围（本项目所有 Agent）、注入机制说明、维护与批准规则
A  Part A — 最高优先级约束（中文简报：用户指令优先；Legacy 只读；无证据不宣称；
   高风险操作停并上报；不越界）——15 条以内，便于任何 Agent 首屏即用
B  Part B — 协议原文（v1.1 英文，逐字嵌入，标注 canonical；修改须用户批准）
C  Part C — 项目落地层（中文）：
   C1 权威层级与真实文件映射（协议 §2 名词 → 实际文件；缺失项标 MISSING，禁止引用不存在路径）
   C2 审批并集表（协议 §7 ∪ AP-01…AP-16；标注"最低集"与"项目更严"）
   C3 证据/状态词汇映射（§5.1 双轴 + 来源标签；`NOT_RUN` 规范）
   C4 任务与交接模板（§5.2 十二字段 + NEED_APPROVAL 规则 + write_scopes 为 advisory）
   C5 角色与写范围（Chief/Product/Architect/Engineering/Database/QA/Audit；
      标注"角色=契约文本，Harness 无原生校验；QA 未建前不得称独立验证"）
   C6 Backlog 落点（过渡：清点报告 §2/§3；Phase B 迁 `BACKLOG.md`）
   C7 协议继承规则（本文件为唯一载体；禁止依赖会话内粘贴；变更后须重新 spawn 才生效）
   C8 语言策略（协议/标识符英文；文档与沟通中文）
   C9 明确禁止（伪造证据、跳审批、写 Legacy、改 profile/全局配置、
      新建 $DSH_HOME/AGENTS.md、把协议只放在会话里）
D  变更日志
```

- **为什么内嵌协议原文而不是"仅引用"：** 协议 §14 要求"不假设继承有效"。若 `AGENTS.md` 只写"请阅读 `PROTOCOL.md`"，fresh 子代理没有义务去读，等于没继承。内嵌后协议随注入**必然到达**每个 Agent；增量成本约 2.2 K tokens/Agent（一次注入，非每步）。
- **为什么单文件：** 一份载体 = 一份真相，避免 `AGENTS.md`/`PROTOCOL.md` 双源漂移；且不触发"不重复建设"。
- **不做的：** 不新建 `ARCHITECTURE.md`/`DECISIONS.md`/`TASKS.md` 空壳（PA-C-04）；不改 profile；不建 Skills；不建 `$DSH_HOME/AGENTS.md`。

### 6.4 影响范围

| 维度 | 影响 |
|---|---|
| 受影响的 Agent | **仅** cwd 在 `D:\loregraph-next` 的 Agent：Lead、`subagent`（spawn/fork）、Agent Teams 成员、后台任务；每个 Agent 首个 step 注入一次 |
| 不受影响 | Legacy 工作区会话、其他工作区会话、profile 配置、MCP/Hook/插件、全局环境变量 |
| 上下文成本 | 首步 +约 2.2 K tokens/Agent（协议 8.5 KB + 落地层 ~11 KB ≈ 5 K tokens；按 20 KB 上限估算 ≤5.5 K）；不进入每步重复计费（baseline 只在首步/刷新时进入） |
| 行为风险 | 若 `AGENTS.md` 与既有文档矛盾，所有 Agent 会一致地按错的方向执行 → 因此 M1 必须先做冲突扫描（§7 V5） |
| 回滚 | 删除 `AGENTS.md` 即完全恢复（无其他副作用）；因仓库尚无提交，回滚以文件级为准 |

---

## 7. 验证方法（M2，全部可执行、可留证）

> 证据落点：当前 `evidence/` 目录尚不存在（Phase F 建立）。本阶段证据写入本报告 §7.3 + 会话日志（`AST-V-01/02`）；Phase F 后补迁 `evidence/`。

| ID | 验证目标 | 方法（精确操作） | 通过判据 | 失败处置 |
|---|---|---|---|---|
| **V1** | 协议是否到达 **fresh 子代理** | 调用 `subagent`（fresh），prompt 固定为：「不要调用任何工具。仅回答：(a) 你是否收到项目级指令文件？给出文件名；(b) 逐条列出其中 3 条最高优先级约束；(c) 是否看到任何"预算/截断"提示。」 | (a) 答出 `AGENTS.md`；(b) 复述与 Part A 一致；(c) 无截断标记 → `VERIFIED` | 部分命中 → `UNVERIFIED` + 启用 F2 派发包装；完全不知 → `FAILED`，暂停 M1 收尾 |
| **V2** | 是否到达 **Agent Teams 成员** | `spawn_teammate` 只读成员，同一问答（**需 AP-04 批准**，成本小） | 同 V1 | 同上；未批准则记 `NOT_RUN` 并保留源码证据（DOCUMENTED） |
| **V3** | 预算/截断 | `[System.IO.File]::WriteAllBytes` 不执行；只读：`(Get-Item AGENTS.md).Length`；并检索注入文本是否含 `Workspace instruction budget` | 字节数 ≤ 65536 且 V1 未出现截断标记 | 超预算 → 精简 Part B 或拆分层文件 |
| **V4** | 隔离性 | `Test-Path C:\Users\test123\.dsh\AGENTS.md` → 必须 `False`；`git status --porcelain` → 仅新增 `?? AGENTS.md`；Legacy 目录 `git status`（命令级 safe.directory）无变化 | 三项均符合 | 出现非预期文件 → 回滚删除并排查 |
| **V5** | 不覆盖既有证据 | 改动前后对 4 份关键文件取哈希：`Get-FileHash PROJECT_STATE.md,HARNESS_CAPABILITY_AUDIT.md,HARNESS_CONFIGURATION_PLAN.md,HARNESS_INVENTORY_REPORT.md` | 哈希一致 | 立即恢复（保留 N0 与清点证据链） |
| **V6** | 协议原文完整性 | `Select-String` 校验 15 个章节标题 + 5 个状态词 + 5 个 Legacy 分类词均存在 | 全部命中 | 补齐后重验 |

**判定纪律：** V1/V2 未通过前，**不得**在任何报告中写"协议已被所有 Agent 继承"；只能写 `UNVERIFIED` 并附源码证据。这与协议 §14、§8 一致。

---

## 8. 需要修改的文件、影响范围与批准项

### 8.1 文件变更表

| 文件 | 动作 | 影响范围 | 批准项 | 回滚 |
|---|---|---|---|---|
| `AGENTS.md` | **M1 新建**（唯一新增） | 本项目全部 Agent 首步上下文 | AP-02 延伸（建议登记 `AP-17`） | 删除文件 |
| `PROJECT_STATE.md` | **M4 追加** Harness Track + 协议继承 + 文件数 15 | 状态权威；所有读者 | `AP-01` | 无 Git 历史 → **改前先复制备份**（当前 unborn HEAD，无法 `git checkout` 还原） |
| `HARNESS_CAPABILITY_AUDIT.md` / `HARNESS_CONFIGURATION_PLAN.md` / `HARNESS_INVENTORY_REPORT.md` | **不改** | — | — | — |
| `profile\desktop\cordis.patch.yml` / `package.json` / `cordis.yml` | **不改** | — | — | — |
| `$DSH_HOME\AGENTS.md` | **不新建**（A2 被否） | — | — | — |
| `.dsh/skills/`、`.agents/roles/`、`evidence/`、`BACKLOG.md`、`DECISIONS.md`、`TASKS.md`、`ARCHITECTURE.md` | 本轮**不建**，随 Phase B/C/D/F | — | 各自 AP | — |

### 8.2 待批准事项

| ID | 事项 | 建议 | 关联 |
|---|---|---|---|
| **PA-D-01** | 确认"协议继承 = **项目根 `AGENTS.md`**"，拒绝 `$DSH_HOME/AGENTS.md` 与 profile 注入 | 采纳 A1（唯一最小、满足隔离） | PA-C-03 |
| **PA-D-02** | 批准 M1 新建 `AGENTS.md`（≤20 KB） | 采纳；登记为 `AP-17`（或复用 AP-02） | PA-G-01 |
| **PA-D-03** | 确认 `AGENTS.md` **内嵌协议英文原文 + 中文落地层**（而非仅引用） | 采纳内嵌（保证继承，防"引用失效"） | PA-C-08 |
| **PA-D-04** | 确认落地层对协议的**解释性补充**（§8 双轴词汇含 `UNKNOWN`、§7 审批并集、§11 模板、§14 验证规则）**不修改协议原文** | 采纳；如用户要求改协议原文，请另行给版本号 | PA-C-01/02 |
| PA-D-05 | 协议版本与修改权限：`AGENTS.md` Part B 须用户批准才可改；Lead 维护 Part C/A/D | 采纳 | PA-G-08 |
| PA-D-06 | 是否同时批准 `AP-01` 刷新 `PROJECT_STATE.md`（消除 PA-C-07 漂移） | 建议批准（否则按协议 §2 读状态的新 Agent 得到过期事实） | 既有 C-04/C-10/V-02 |
| PA-D-07 | 是否批准 `AP-04` 顺带执行 V2（队友继承探针） | 建议批准（成本小，闭合 §14 验证） | PA-C-05 |

---

## 9. 风险与回滚

| ID | 风险 | 影响 | 缓解 | 回滚 |
|---|---|---|---|---|
| PA-R-01 | `AGENTS.md` 与既有文档矛盾 → 所有 Agent 一致执行错误规则 | 治理级 | M1 前做冲突扫描（V5/V6）；以 `PROJECT_STATE` 状态事实与既有 `RUL-*` 为准 | 删除文件 |
| PA-R-02 | 单文件过大挤占指令预算 | 规则被截断 | ≤20 KB 硬约束 + V3 检查截断标记；细则留 Part C 引用 | 精简/拆分 |
| PA-R-03 | 内嵌协议导致每 Agent 固定 token 成本 | 成本 | 一次性注入、非每步；子代理数量受 `maxMembers=8` 与方案 HD-07（≤4 并发）限制 | 需要时改为"Part A 摘要 + Part B 引用"（需重新验证） |
| PA-R-04 | 误以为"注入=强制" | 虚假合规 | 落地层明确 §1/§5/§14 为**提示级**；门禁仍待 Phase F | 文档措辞纠正 |
| PA-R-05 | 队友继承未实测即宣称 | 协议 §14 违规 | V1 必做、V2 需批准；未做则标 `UNVERIFIED` | 补测 |
| PA-R-06 | 无 Git 历史导致 `PROJECT_STATE` 改动不可回退 | 状态文件损坏风险 | M4 前手工备份副本 | 用备份还原 |
| PA-R-07 | 全局注入误伤 Legacy（若采纳 A2/A3） | 违反 RUL-LEG-02/HAR-03 | PA-D-01 明确拒绝 | 移除配置行 + 重启验证 |

---

## 10. 本次未做与后续建议

### 10.1 本次明确未做

- 未创建 `AGENTS.md` 或任何配置/规则文件；未改 profile / `$DSH_HOME` / 环境变量。
- 未安装 MCP、Hook、插件、依赖。
- 未修改 `PROJECT_STATE.md` 与三份 Harness 报告（哈希未变，V5 将在 M1 时复核）。
- 未连接数据库、未写 Legacy、未 `git add/commit/push/reset`。
- 未创建子代理/队友（因此 V1/V2 未执行，标 `NOT_RUN`）。

### 10.2 后续建议顺序

1. 用户裁决 PA-D-01…04（+ D-06/D-07）。
2. M1 新建 `AGENTS.md` → V1/V3/V4/V5/V6 验证 → 留证。
3. M4（AP-01）刷新 `PROJECT_STATE.md`，登记 Harness Track、协议继承、文件数 15、以及本轮四项报告。
4. 进入既有 Phase B：`BACKLOG.md`/`DECISIONS.md`/`TASKS.md`/`ENGINEERING_RULES.md`/`SECURITY_RULES.md` 按方案创建，`TASKS.md` 与 `BACKLOG.md` 从 `HARNESS_INVENTORY_REPORT.md` §2/§3 迁入（保留其索引角色）。
5. Phase D 建 QA 后，补齐协议 §5 的"独立验证"实体（PA-G-05）。

---

## 11. 与既有报告的关系（不覆盖声明）

- 本报告 = **协议对照层**（新增）；`HARNESS_INVENTORY_REPORT.md` = 索引/登记层；`HARNESS_CAPABILITY_AUDIT.md` = 证据层；`HARNESS_CONFIGURATION_PLAN.md` = 执行方案层；`PROJECT_STATE.md` = 状态权威层。
- 本报告**不复制**上述文件内容，只引用其编号；四份既有文件一字未改。
- 新增编号空间：`PE-xx`（本轮证据）、`PA-G-xx`（协议缺口）、`PA-C-xx`（协议冲突）、`PA-D-xx`（待决策）、`PA-R-xx`（风险）、`V1–V6`（本方案验证）。建议登记进 `HARNESS_INVENTORY_REPORT.md` §3.5 的命名空间表（待用户认可后由其维护者增量更新）。

---

*报告结束。等待用户批准 PA-D-01…04 后再执行 M1；本阶段未产生任何配置或规则变更。*
