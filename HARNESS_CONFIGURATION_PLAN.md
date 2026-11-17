# HARNESS_CONFIGURATION_PLAN — DeepSeek Harness 工程能力配置方案（Phase A 产出，待批准）

| 项 | 值 |
|---|---|
| 版本 | v0.1（Phase A 提案） |
| 依据 | `HARNESS_CAPABILITY_AUDIT.md`（同目录，实测/源码证据） |
| 状态 | **仅方案，未执行。** 本文件所列配置动作全部等待用户逐阶段批准（§11） |
| 适用项目 | LoreGraph Next（`D:\loregraph-next`）；与 Legacy 严格分离 |
| 目标 | 建立长期可维护、可审计的 AI 工程工作环境（规则 / Skills / MCP / 多 Agent / 门禁 / 权限 / 证据与状态） |

> **一句话策略：** 用**已验证可强制的机制**（项目 `AGENTS.md` + `.dsh/skills` + 脚本门禁 + 任务板 + 审批矩阵 + `evidence/`）构建基线；对**未验证或高风险**的机制（MCP、Hook 桥接、自定义插件）一律先设计、零安装、按需批准后再落地；对 Harness **不提供**的能力（per-agent 路径隔离、自动完成回调、原生 Git/DB 策略）明确用流程替代并如实标注，不伪装为已实现。

---

## 1. 设计原则（刚性）

1. **唯一权威状态。** `PROJECT_STATE.md` 是唯一进度权威；`AGENTS.md`/`TASKS.md`/`DECISIONS.md`/`ARCHITECTURE.md` 只承载各自职责，**不复制进度状态**，需要时链接到 `PROJECT_STATE.md` 的锚点。
2. **最小权限。** 保持 `workspace-write + ask`；不切换到 `danger-full-access`；不安装写能力的 MCP；不把凭据写入项目或日志。
3. **Legacy 只读、Next 独立。** Legacy 仅用于审计/经验提取/资产分类（REUSE/ADAPT/REIMPLEMENT/DEPRECATE/MIGRATE）；不在 Legacy 实现、不迁移数据、不改其架构、不写其文件。
4. **无证据不宣称。** 测试"通过"必须附命令、退出码、关键输出、时间戳；未运行 = `NOT_RUN`；未验证 = `NOT_VERIFIED`；不清楚 = `UNKNOWN`。
5. **先设计后安装。** MCP / 插件 / Hook 均先出设计（作用、工具、权限、数据边界、风险、安装与回滚、验证方法），经用户批准后才执行。
6. **子代理不越权。** 子代理/Teammate 审批固定 `never`、不能申请升权；高风险动作只能由 Lead 发起并经用户批准。
7. **单一写者。** 同一核心文件同一时间只有一个写者；`PROJECT_STATE.md` 只由 Chief（Lead）写；`DECISIONS.md` 由 Lead 落笔（Architect 提案）。
8. **失败关闭。** 门禁/脚本在无法判断时拒绝而非放行；配置错误时禁止高风险操作。
9. **可回滚。** 每个配置动作必须写明撤销步骤；profile 级动作需可一键还原。
10. **不重复建设。** Terminal 已能完成的能力（文件、Git、Python/测试）不引入 MCP；不为数量创建空洞 Skill。

---

## 2. 目标文件与目录结构

```text
D:\loregraph-next\
├─ AGENTS.md                      # 根代理契约（短小、指向其他权威文档）
├─ PROJECT_STATE.md               # 唯一权威状态（扩展现有文件，不覆盖 N0 内容）
├─ ARCHITECTURE.md                # 系统/领域架构（含 Event / Narrative Unit / Reader Knowledge State 区分）
├─ DECISIONS.md                   # ADR / 已批准决策与拒绝记录
├─ TASKS.md                       # 任务清单（输入/输出/依赖/验收/证据/状态）
├─ ENGINEERING_RULES.md           # 工程规范（代码、测试、提交、评审）
├─ SECURITY_RULES.md              # 安全规则（Legacy/DB/Git/网络/凭据/插件/MCP）
├─ HARNESS_CAPABILITY_AUDIT.md    # ✅ 本阶段已产出
├─ HARNESS_CONFIGURATION_PLAN.md  # ✅ 本文件
├─ SKILLS_CATALOG.md              # Skills 目录与边界（Phase C）
├─ MCP_DESIGN.md                  # MCP 设计与权限（Phase E）
├─ AGENT_ROLES.md                 # Agent 角色/职责/权限/交付协议（Phase D）
├─ QUALITY_GATES.md               # 门禁清单、执行方式、负向测试（Phase F）
├─ PERMISSION_MATRIX.md           # 角色 × 操作权限矩阵（Phase D/F）
├─ HARNESS_SETUP_ACCEPTANCE.md    # 最终验收记录（Phase H）
├─ .dsh/skills/<name>/SKILL.md    # 15 个 Skills（P0 8 + 领域 7），已验证可加载
├─ .agents/roles/<role>.md        # 7 个角色契约（由 Agent 按提示读取，非自动加载）
├─ scripts/harness/*.ps1          # 门禁、证据、状态检查脚本
├─ evidence/<task-id>/            # 命令记录、退出码、关键输出、git diff、QA 报告
├─ docs/                          # 产品/领域/架构正文（N1 后按需）
└─ .git/
```

可选（需批准，默认不建）：

```text
├─ .claude/hooks.json             # Hook 桥接配置（Phase F 备选方案）
├─ packages/harness-gates/        # 自定义 Cordis 门禁插件（Phase F 备选方案）
```

**命名与放置约定：**

- 项目级 Skill 统一放 `.dsh/skills`（rank 100，优先级最高，已验证热加载）；不使用 `.agents/skills`，避免两个根语义重复。若未来需要跨 Agent 工具共享，再评估迁移。
- 角色契约放 `.agents/roles`（纯文档，不被 Harness 自动加载；由 `AGENT_ROLES.md` 与 spawn 提示要求各成员读取）。
- 脚本统一 `scripts/harness/`，只用 PowerShell 5.1 兼容语法（运行时实测为 5.1）。
- 证据只落 `evidence/`，不落 `docs/`；`evidence/` 默认提交（敏感信息先脱敏），大文件除外。

---

## 3. 配置通道决策（每个能力走哪条路）

| 能力 | 采用通道 | 理由（基于审计） | 强制力 |
|---|---|---|---|
| 项目规则 | 根 `AGENTS.md` + 分层 `AGENTS.md` + 7 份文档 | 指令链已验证会注入模型上下文 | **提示级**；靠流程与复核 |
| Skills | `.dsh/skills/<name>/SKILL.md` | 热发现/加载已验证；token 成本可控 | 提示级 + 可执行检查清单 |
| 多 Agent | Agent Teams（Lead + 8 上限，实际 ≤4 并发）+ 共享任务板 + 角色契约 | 当前组合已启用；持久邮箱/任务板/CAS | 协作级；写范围仅警告 |
| 文件所有权 | 任务板 `write_scopes` + Lead 复核 + 门禁脚本 | Harness 无 per-agent 路径限制 | 流程级；脚本可挡明显越界 |
| MCP | **默认 0 安装**；仅当 Terminal 无法完成且用户批准 | MCP 无权限/沙箱兜底（高危） | Harness 无约束 |
| Hooks | **默认不安装**；先脚本门禁；备选：hook 桥接/自定义插件（需批准） | 当前未挂载；事件不匹配；profile 级影响全工作区 | 安装后强，但有已知限制 |
| Git 门禁 | 本地 pre-commit hook + `verify-git.ps1` + 规则 | 无原生 Git 策略 | 提交前可强制；push 靠规则/脚本 |
| DB 门禁 | `psql` 包装脚本 + 环境白名单 + 规则 | 无原生 DB 策略；网络/进程不受沙箱限制 | 包装内可强制；直连只能靠规则 |
| 证据 | 会话日志（Harness）+ `evidence/` 落盘（项目） | 会话日志导出仅浏览器、有缺口 | 项目内可审计 |
| 状态 | `PROJECT_STATE.md` 单文件 + Lead 单写者 | 唯一权威 | 提示级 + 审计核对 |

---

## 4. 分阶段实施计划（B–H）

> 每个 Phase 结束：提交变更清单 + 验证证据 + 待批事项 → **等待用户批准** → 才进入下一 Phase。

### Phase B：项目规则（文档基线）

**产出（7 份）：**

1. `AGENTS.md` — 根契约：项目身份、最高优先级约束（Legacy 独立、只读）、权威文档索引、状态规则、审批清单、Skills 使用方式、提交/测试纪律。目标 ≤ 150 行，避免 64 KB 预算被单一文件占用。
2. `PROJECT_STATE.md` — **追加** "Harness Track" 章节（阶段、状态、配置变更记录、证据链接、下一步、阻塞项），保留 N0 全部内容；新建 `变更日志` 条目。
3. `ARCHITECTURE.md` — 系统边界、分层、外部接口；**显式区分 Event / Narrative Unit / Reader Knowledge State**；标注"设计态 vs 实现态"。
4. `DECISIONS.md` — ADR 模板 + 已批准决策（继承 AD-01…AD-06）+ 本阶段新增（如采用 `.dsh/skills`）；拒绝记录也保留。
5. `TASKS.md` — 任务模板：`ID / 标题 / 输入 / 输出 / 依赖 / 验收标准 / 证据 / 状态 / 负责人 / write_scopes`；只放任务，不放进度叙事。
6. `ENGINEERING_RULES.md` — 代码规范、测试要求、评审流程、提交纪律、证据要求、失败处理。
7. `SECURITY_RULES.md` — 审批清单（§11 的规则化）、禁止清单、Legacy/DB/Git/网络/凭据/插件/MCP 规则、事件响应（发现越界/泄密/覆盖时如何处理）。

**验证：**
- 7 份文件存在且互相链接无循环依赖；`grep` 确认进度状态只出现在 `PROJECT_STATE.md`。
- 用 fresh 子代理读取根 `AGENTS.md` 并复述关键约束（验证指令注入链路）。
- `AGENTS.md` 字节数 + 渲染预算检查（≤64 KB，建议 ≤20 KB）。

**批准点：** 修改权威 `PROJECT_STATE.md`；新增规则文件（workspace 写）。

### Phase C：P0 Skills（8 个）

**模板（每个 Skill 必须包含 10 节）：**

```
frontmatter: name / description / whenToUse
1 适用场景   2 触发条件   3 输入   4 输出   5 执行步骤
6 工具需求   7 权限限制   8 禁止事项   9 完成标准   10 失败处理
```

**P0 清单与验收要点：**

| Skill | 触发 | 输入 → 输出 | 关键检查 |
|---|---|---|---|
| `project-context` | 会话开始、任务不清、跨文档冲突 | 任意请求 → 上下文包（状态/架构/决策/任务摘要） | 只读；引用 `PROJECT_STATE` 而非复述状态 |
| `task-planning` | 新任务/多步工作 | 目标 → `TASKS.md` 条目 + todo + 验收标准 | 未定义任务不得开工；依赖显式 |
| `git-safety` | 任何 git 命令前 | 操作意图 → 预检报告（分支/工作区/敏感文件/审批状态） | commit/push/reset 必须用户批准；Legacy 只读 |
| `legacy-audit` | 读 Legacy | 目标范围 → 只读审计记录 + 资产分类 | 禁止写入；禁止把旧 Phase 转成 Next 任务 |
| `architecture-review` | 架构/接口/领域模型变更 | 方案 → 评审结论 + ADR 提案 + 风险 | 不合并 Event/Narrative/Reader 三类对象 |
| `postgresql-safety` | 任何 DB/迁移/psql | 目标库/环境/角色/迁移范围 → 检查报告 | 生产禁止；测试库白名单；必须回滚方案 |
| `test-and-evidence` | 运行测试/验收 | 测试命令 → 证据文件（命令/退出码/输出/时间） | 无证据不得写"通过" |
| `documentation-sync` | 改动后/阶段结束 | 变更 → 文档/任务/状态同步建议 | 状态只写 `PROJECT_STATE`；冲突以状态文件为准 |

**验证：** 8 个 skill 出现在会话目录；逐个 `skill` 加载成功（可抽样 3 个完整验证 + 8 个存在性验证）；frontmatter 合法；无重名；描述长度受控。

**批准点：** 新建 `.dsh/skills` 与 `SKILLS_CATALOG.md`（workspace 写）。

### Phase D：Agent 角色与权限

**产出：** `AGENT_ROLES.md`、`.agents/roles/*.md`（7 个）、`PERMISSION_MATRIX.md` 初稿。

**角色（Lead = Chief）：**

| 角色 | 只写范围 | 只读/评审 | 关键约束 |
|---|---|---|---|
| Chief（Lead） | `PROJECT_STATE.md`、`DECISIONS.md`、`TASKS.md`、集成区 | 全部 | 拆任务/派发/管理依赖/汇总/请求审批/唯一状态写者 |
| Product | `docs/product/**` | 全项目 | 需求/范围/场景/产品验收；不写代码 |
| Architect | `docs/architecture/**`、ADR 提案文本 | 代码 | 领域模型/架构/接口/ADR；不直接改 `DECISIONS.md` |
| Engineering | 所属模块代码 + 单测 | 其余 | 实现/单测/模块集成；不改状态/架构 |
| Database | schema/迁移目录 + 测试 | 数据模型 | 迁移/事务/恢复；**不连生产**；测试库需批准 |
| QA | `evidence/<task>/qa-*.md` | 实现代码（只读） | 独立复测/故障注入/回归；fresh 启动，不复用作者上下文 |
| Audit & Docs | `docs/**`、审计报告 | 全部 | 证据审计/文档同步/状态一致性检查；**不改状态**，只向 Lead 提案 |

**协作协议：**
- 统一结构化交付（Markdown 固定字段）：`task_id / role / status(DONE|BLOCKED|NEED_APPROVAL) / inputs / outputs(路径) / commands+exit codes / decisions / risks / next`。
- 任务板：每个任务必须有 `write_scopes`；重叠即告警；同一核心文件同一时刻单写者。
- 并发上限：同时 ≤4 个 teammate（Harness 上限 8），避免上下文与文件竞争。
- QA 独立性：QA 用 `fresh`（不 fork 作者），只读目标文件，自行执行验收命令并把证据写入 `evidence/`；不接受"作者自测通过"作为验收。
- 审批边界：任何升权/生产/凭据/Git 提交/迁移 → **Chief 发起 + 用户批准**；Teammate/QA/Audit 不得自行批准。

**验证：** Lead 创建 2 个 teammates（如 Architect + QA）做一次"定义→实现→独立验收→审计"演练；检查任务板 revision/CAS、write_scope 重叠告警、结构化交付、状态未被越权修改。**此演练需要用户批准（AP-03）。**

### Phase E：MCP（设计与最小权限；默认零安装）

**产出：** `MCP_DESIGN.md`（每个候选 Server 含：名称/作用/工具清单/权限/数据边界/安全风险/安装方式/验证/回滚）。

**候选与结论（详见 `MCP_DESIGN.md`）：**

| 候选 | 结论 | 理由 |
|---|---|---|
| Filesystem MCP | **不采用** | `read/glob/grep/write/edit` + 沙箱已覆盖；MCP 无沙箱兜底 |
| Git MCP | **不采用** | git CLI + 门禁脚本足够；MCP 无审批 |
| PostgreSQL MCP | **暂不采用**（可评估只读版） | 仅当需要交互式 schema 探查且 Terminal 不便；必须只读角色 + 本地/隔离库；无 Harness 兜底 |
| Documentation Search MCP | **不采用** | `grep` 已覆盖本地文档检索 |
| Python/Test MCP | **不采用** | `pwsh` + python/pytest 已覆盖 |

**本阶段默认交付 = 0 安装**，只写设计 + 权限矩阵 + 回滚步骤。若用户要求安装：需批准 + 只读最小权限 + 验证清单 + 回滚步骤（移除 profile 行/卸载 bundle + 重启验证工具面恢复）。

### Phase F：Hooks / 替代门禁

**产出：** `QUALITY_GATES.md` + `scripts/harness/*.ps1` + 负向测试记录；可选 Hook 桥接/自定义插件（需批准）。

**门禁映射（A–E）：**

| 门禁 | 检查内容 | 落地方式（默认） | 升级选项（批准后） |
|---|---|---|---|
| A 文件门禁 | 当前是否项目目录；是否涉及 Legacy；是否覆盖已有文件；写者所有权/`write_scopes` | Skill 步骤 + `check-file-op.ps1` 预检 | Hook `PreToolUse` 匹配 `write/edit` + `tool_input.path` 拒绝 |
| B Terminal 门禁 | 工作目录；危险删除/覆盖；未授权 Git 强操作；生产 DB 命令 | `check-command.ps1` 模式拒绝 + 规则 | Hook `PreToolUse` 匹配 `pwsh` 解析 `command` |
| C 数据库门禁 | 库名/环境/角色/迁移范围/回滚 | `psql-guard.ps1` 包装（白名单 + 环境标记 + 拒绝生产特征） | 同上 + DB MCP 只读 |
| D Git 门禁 | diff/敏感文件/测试证据/分支；提交推送重置审批 | `.git/hooks/pre-commit` 调 `verify-git.ps1` | Hook `PreToolUse` 拦截 `git commit/push/reset` |
| E 任务完成门禁 | 验收标准/实际命令/退出码/关键输出/状态更新/遗留问题 | `complete-task.ps1` 生成 `evidence/<task-id>/` + 状态提案 | Hook `Stop` 做完成自检（有已知限制） |

**Hook 路线（三选一，需决策 HD-02）：**
- **F1（推荐基线）**：不安装 Hook；scripts + git hook + Skills 强制流程。优点：零 profile 风险、可立即验证；缺点：非原生强制，靠纪律 + QA/审计。
- **F2（需批准）**：装 `dsh-hooks-claude-code` 桥接（workspace bundle → `plugin_manager` 安装，或批准手改 profile 补丁）。单 `configPath`、进程级、启动读一次；脚本按 `CLAUDE_PROJECT_DIR` 分支；只支持 PreToolUse/PostToolUse/Stop 等；`updatedInput` 无效、无运行级停止。**注意：全工作区生效。**
- **F3（需批准，后续）**：自研 Cordis 插件注册 `tools/pre-execute` 守卫（最强、可解析完整参数、可 deny/ask），按 `dsh-experimental-auto-review` 模式实现；代价是宿主代码 + 安装审批 + 测试。

**负向测试（Phase H 必做）：** 构造受控违规（如对 Legacy 路径写、`git commit` 未审批、`psql` 生产特征命令、覆盖受保护文件、超 `write_scopes` 写入），确认门禁拒绝/告警并留证据；若某测试无法在不违规前提下执行，则标记 `NOT_VERIFIED` 并说明。

### Phase G：LoreGraph 专属 Skills（7 个）

| Skill | 触发 | 输入 → 输出 | 领域约束 |
|---|---|---|---|
| `knowledge-domain-review` | 领域模型/术语变更 | 模型/术语 → 评审 | 三类对象不得合并；定义可追溯 |
| `narrative-analysis` | 叙事结构/章节/视角分析 | 原文/标注 → 分析结果 | 区分"发生了什么"与"如何呈现" |
| `blueprint-design` | Blueprint 形态/版本设计 | 需求/证据 → Blueprint 方案 | 版本可追溯；引用证据坐标 |
| `entity-resolution` | 实体合并/消歧 | 候选实体 + 证据 → 决策与置信度 | 不静默合并；保留来源 |
| `provenance-review` | 证据/来源审查 | 断言 → 来源链与版本 | 每个断言可回归原文 |
| `incremental-pipeline` | 增量处理/重跑 | 输入变化 → 增量计划 | 幂等；失败可恢复；不丢结果 |
| `wiki-projection` | 派生视图/发布 | 领域数据 → 投影结果 | 投影可重建；不反向污染源数据 |

**验证：** 全部出现在目录并加载成功；每个含 10 节与可执行检查清单；用 1 个真实小样本走通至少 `knowledge-domain-review` + `provenance-review`。

### Phase H：完整验证与验收

**产出：** `HARNESS_SETUP_ACCEPTANCE.md`（逐项 PASS/FAIL + 证据链接 + 未验证项）。

**验收矩阵：**
1. Skills：15 个全部可加载；关键技能实际执行一次。
2. Agents：角色契约生效；QA 独立复测一次；状态单写者未被越权。
3. MCP：0 安装（或按批准清单）；权限/数据边界文档齐全；回滚可执行。
4. 门禁：A–E 各有执行记录 + 至少 3 个负向测试通过。
5. Git/文件/DB：审批矩阵可执行；Legacy 全程只读（`git status` 证据）；生产 DB 无连接记录。
6. 证据：至少 2 个任务具备完整 `evidence/`；无证据不得标 PASS。
7. 状态：全仓 `grep` 确认进度状态仅 `PROJECT_STATE.md`。
8. 未验证项清单：逐条 UNKNOWN/NOT_VERIFIED + 原因 + 后续计划。

---

## 5. Skills 规划总量与 token 预算

- 共 15 个（P0 8 + 领域 7），全部在 `.dsh/skills`。
- 每个 `description` ≤ 200 字符（目录每次请求都发送）；`SKILL.md` 正文建议 3–8 KB，深度内容放 `references/` 按需加载。
- 目录 token 成本 ≈ 15 × description；域名技能描述须包含触发词，避免"空洞但昂贵"。
- `SKILLS_CATALOG.md` 记录：名称、触发、输入/输出、依赖权限、禁止事项、维护者、最后验证日期。

---

## 6. 角色与任务模板（摘要）

**任务模板（`TASKS.md`）：**

```markdown
## T-XXXX <标题>
- 输入：<文件/数据/决策>
- 输出：<交付物路径与形态>
- 依赖：<任务/决策/外部条件>
- write_scopes：<workspace 相对路径前缀>
- 验收标准：<可执行、可观察、含负向用例>
- 证据要求：<命令、退出码、关键输出、git diff>
- 状态：TODO | IN_PROGRESS | BLOCKED | DONE | ACCEPTED
- 负责人：<role>
- 审批：<是否需要用户批准 + 决策编号>
```

**结构化交接模板（Teammate → Lead）：**

```markdown
### HANDOFF <task-id> by <role>
STATUS: DONE | BLOCKED | NEED_APPROVAL
INPUTS: ...
OUTPUTS: <paths>
COMMANDS: <cmd> ⇒ exit <code>（详见 evidence/...）
DECISIONS: ...（需 Lead 落 DECISIONS.md 的提案）
RISKS: ...
NEXT: ...
```

---

## 7. MCP 权限与数据边界（方案摘要）

| 边界 | 规则 |
|---|---|
| Legacy | 只读；不安装任何可写 Legacy 的 MCP |
| Next 工作区 | 仅工作区内读写；MCP（若装）不得拥有超出项目目录的写能力 |
| 测试数据库 | 仅专用测试库/角色；迁移需批准与回滚 |
| 生产数据库 | **不连接、不授权**；凭据不进项目、不进日志 |
| Git | 初期只读；commit/push 人工批准 |
| 外部账号/服务 | 未批准不连接；插件/MCP 不授予写权限 |

> **重要事实（来自审计）：** MCP 无 Harness 级权限/沙箱，安装即等于授予无约束宿主能力。因此任何 MCP 的"最小权限"只能由 Server 自身（只读凭据、只读目录、容器）实现，必须在 `MCP_DESIGN.md` 逐项写明，不得依赖 Harness。

---

## 8. 权限矩阵草案（详见 Phase D 的 `PERMISSION_MATRIX.md`）

图例：✅ 允许（在职责与写范围内）｜⚠️ 需用户批准（记录于 `DECISIONS.md` + `evidence/`）｜❌ 禁止。

| 操作 | Chief | Product | Architect | Engineering | Database | QA | Audit&Docs | 用户 |
|---|---|---|---|---|---|---|---|---|
| 读项目文件 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 读 Legacy（只读） | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 写 Next 工作区（范围内） | ✅ | ✅ | ✅ | ✅ | ✅ | ✅（仅证据） | ✅（仅文档） | ✅ |
| 写 `PROJECT_STATE.md` | ✅ 唯一 | ❌ | ❌ | ❌ | ❌ | ❌ | ❌（提案） | ✅ |
| 写 `DECISIONS.md` | ✅ | ❌ | ⚠️提案 | ❌ | ❌ | ❌ | ⚠️提案 | ✅ |
| 写 Legacy | ❌（须用户批准；当前禁止） | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ⚠️ |
| 安装依赖 | ⚠️ | ❌ | ❌ | ⚠️ | ⚠️ | ❌ | ❌ | ⚠️ |
| 新增/修改 MCP | ⚠️ | ❌ | ⚠️提案 | ❌ | ❌ | ❌ | ❌ | ⚠️ |
| 安装/卸载插件 | ⚠️ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ⚠️ |
| 改全局/profile 配置 | ⚠️ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ⚠️ |
| 连接测试数据库 | ⚠️ | ❌ | ❌ | ⚠️ | ⚠️ | ⚠️ | ❌ | ⚠️ |
| 连接生产数据库 | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| 执行迁移 | ⚠️ | ❌ | ❌ | ❌ | ⚠️ | ❌ | ❌ | ⚠️ |
| Git 读 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Git commit/push/reset | ⚠️ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ⚠️ |
| 删除/批量覆盖 | ⚠️ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ⚠️ |
| 连接外部账号/服务 | ⚠️ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ⚠️ |
| 批准高风险操作 | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ✅ |

> 强制力说明：矩阵是**流程契约**；Harness 仅能强制"工作区文件沙箱 + 升权审批"。脚本门禁（Phase F）可对明显越界做技术阻断；其余靠规则、任务板、QA/审计复核。不得宣称矩阵被 Harness 原生强制执行。

---

## 9. 证据与状态管理设计

`evidence/<task-id>/` 固定结构：

```text
README.md          # 任务、角色、时间、结论
commands.md        # 实际命令（含 cwd、时间戳）+ 退出码
output/            # 关键输出（日志/测试报告/查询结果），必要时脱敏
git-status.txt     # 开始/结束 git status --porcelain
git-diff.patch     # 变更 diff（或 diff --stat）
qa-report.md       # QA 独立复测（非作者）
acceptance.md      # 对照验收标准逐条 PASS/FAIL + 证据链接
open-issues.md     # 未解决/风险/后续
```

**状态规则：**
- 只有 Chief 能写 `PROJECT_STATE.md`；其他角色通过交接块提案。
- 每次状态变更必须挂：任务 ID、变更依据、证据路径、时间。
- 权威顺序：`PROJECT_STATE.md` > `DECISIONS.md` > `TASKS.md` > `AGENTS.md` > 其他；冲突时以状态文件为准并立即修正其他文档（由 Audit 检查）。
- 阶段推进条件：交付物 + 验证证据 + 审批记录，三者缺一不可。

---

## 10. 风险与回滚（预登记）

| ID | 风险 | 影响 | 缓解 | 回滚 |
|---|---|---|---|---|
| HR-01 | Hook/MCP profile 级配置影响所有工作区（含 Legacy 会话） | 误伤 | 脚本按 `CLAUDE_PROJECT_DIR`/cwd 分支；安装前隔离工作区测试 | 移除行/卸载 bundle + 重启验证 |
| HR-02 | MCP 无沙箱兜底 | 任意宿主写/网络 | 默认 0 安装；只读凭据；隔离用户/容器 | 移除 MCP 行 + 重启 |
| HR-03 | 无 per-agent 路径隔离 | 越界写 | 任务板 write_scopes + 门禁脚本 + Lead 复核 + QA diff | git 回退（经批准） |
| HR-04 | 审批仅在升权时出现 | 普通危险命令无人拦截 | 规则 + 命令包装脚本 + 后续 Hook/插件 | 收紧规则/加脚本 |
| HR-05 | 证据缺口（子代理改动、shell 改动） | 审计不完整 | QA 独立 `git status/diff` + 证据模板 | 补取证 |
| HR-06 | 桌面产品遥测默认开启、上报远端 | 数据外流 | 用户决定是否设 `DSH_TELEMETRY_DISABLED`（全局环境，需批准） | 取消环境变量 |
| HR-07 | 会话日志无保留策略、无界增长 | 磁盘/隐私 | 定期导出+清理流程（需批准） | 手动清理 |
| HR-08 | 子代理审批固定 `never` | 子代理不能升权，可能卡住 | 高风险任务只由 Lead/用户执行 | 调整分工 |
| HR-09 | Skills 描述过多导致 token 成本上升 | 成本 | 限制 description ≤200 字符；数量受控 | 精简/归档 |
| HR-10 | 根 `AGENTS.md` 过大挤占指令预算（64 KB） | 规则被截断 | 根文件 ≤150 行，细则放文档/技能 | 拆分 |
| HR-11 | 角色契约无原生强制，"Chief 越权" | 治理失效 | 单写者规则 + Audit 检查 + QA 独立性 | 审计纠正 |
| HR-12 | Node/npm/pnpm 执行策略问题 | 工具链不可用 | Phase H 前验证；必要时用 `npm.cmd` 或批准安装 | 记录并绕行 |

---

## 11. 需要用户批准的操作清单（执行前必须逐项确认）

> 当前状态：**全部未执行**。标 ✅ 的仅表示"Phase A 已按任务书授权执行"（读取/探测/新增两份 Phase A 文档）。

| ID | 阶段 | 操作 | 为什么需要批准 | 风险 | 回滚 |
|---|---|---|---|---|---|
| AP-01 | B | 修改 `PROJECT_STATE.md`（追加 Harness Track + 变更日志） | 唯一权威状态文件 | 状态被误改 | `git diff` 还原/手工恢复 |
| AP-02 | B | 新建 7 份规则文档 | 建立全项目规则基线，影响所有后续 Agent | 规则冲突/过严 | 删除或修订 |
| AP-03 | C/G | 新建 `.dsh/skills` 15 个 Skill + `SKILLS_CATALOG.md` | 进入模型上下文（token/行为影响） | 指令错误导致误操作 | 删除对应目录 |
| AP-04 | D | 实际创建 teammates 进行角色演练（消耗 token，产生持久成员） | Agent 运行与成员持久化 | 成员占用/消息残留 | 中断轮次；成员保留但可忽略 |
| AP-05 | D | 新建角色契约与权限矩阵 | 治理基线 | 角色越权 | 修订文档 |
| AP-06 | E | 新增 MCP Server（**默认不申请**；如需要则单独批准） | 全局 profile 变更 + 第三方进程无沙箱 | 高危（宿主写/网络） | 移除行/卸载 + 重启 |
| AP-07 | E | 连接测试数据库（需用户提供隔离库与只读/迁移角色） | 数据访问 | 数据污染/泄露 | 使用一次性测试库；回滚脚本 |
| AP-08 | F | 安装 Hook 桥接（F2）或自定义门禁插件（F3） | profile 全局变更、宿主代码 | 全工作区生效、误拦截 | 移除 bundle/行 + 重启 |
| AP-09 | F | 新增本地 `.git/hooks/pre-commit` | Git 行为变更 | 提交被阻断 | 删除 hook 文件 |
| AP-10 | F/H | 安装依赖（如 pytest/uv 等） | 供应链/环境变更 | 版本冲突 | 卸载/锁版本 |
| AP-11 | F/H | 任何 `git commit` / `push` / `reset` | 仓库历史与远端 | 历史/数据丢失 | 用户确认后执行；备份分支 |
| AP-12 | H/任意 | 批量文件覆盖或删除 | 不可逆风险 | 数据丢失 | 备份 + git 历史 |
| AP-13 | 任意 | 修改全局/profile/环境变量（如 `DSH_TELEMETRY_DISABLED`、`~/.gitconfig`） | 影响所有会话/项目 | 全局行为变化 | 还原配置 |
| AP-14 | 任意 | 放宽沙箱（`danger-full-access`）或改审批策略 | 安全边界 | 越权写/执行 | 恢复正常预设 |
| AP-15 | 任意 | 连接外部账号/服务/插件市场 | 数据出境/授权 | 泄密/越权 | 撤销授权/卸载 |
| AP-16 | 任意 | 对 Legacy 的任何写操作 | 任务书最高优先级约束 | 破坏历史资产 | **原则上不批准**；如确需，先备份并单独审批 |

**Phase A 已执行且无需额外批准：** 读取类探测、`git status`、Legacy 只读 `git status`（命令级 safe.directory）、创建并删除探针技能、新增 `HARNESS_CAPABILITY_AUDIT.md` 与本文件。

---

## 12. 待用户决策的问题（请逐项选择）

| ID | 问题 | 推荐选项 | 备选 | 影响 |
|---|---|---|---|---|
| HD-01 | Skills 根目录 | `.dsh/skills`（rank 100，已验证） | `.agents/skills`（跨工具兼容） | 目录结构与迁移成本 |
| HD-02 | Hooks 门禁路线 | **F1 脚本基线**，稳定后再评估 F2/F3 | F2 桥接 / F3 自定义插件 | 强制力 vs 全局风险 |
| HD-03 | MCP 是否安装 | **默认 0 安装** | 仅 PostgreSQL 只读 MCP | 安全面与数据边界 |
| HD-04 | 测试数据库来源/凭据 | 新建隔离测试库 + 专用角色 | 暂不提供（DB 相关工作阻塞） | Phase E/H 依赖 |
| HD-05 | Python 测试栈（pytest/uv） | 批准后安装并锁版本 | 用标准库 unittest | 依赖供应链 |
| HD-06 | 首次 Git 提交范围与时机 | Phase B 完成后一次性提交规则文件 + 两份 Phase A 文档 | 保持未跟踪 | 历史起点 |
| HD-07 | 并发 teammate 数 | 4 | 2（更稳）/6（更快，冲突风险高） | 速度/冲突 |
| HD-08 | 桌面遥测是否禁用 | 视用户隐私要求；如禁用需批准全局环境变量 | 保持默认 | 数据外流/诊断能力 |
| HD-09 | 证据存放 | 仓库 `evidence/`（脱敏后提交） | 仅本地不提交 | 可审计性/仓库体积 |
| HD-10 | `AGENTS.local.md` overlay | 使用（个人本地偏好不提交） | 不使用 | 团队一致性 |
| HD-11 | 是否允许 Agent 使用 `web_search`/`web_fetch` | 默认允许但受 SECURITY_RULES 约束 | 仅本地检索 | 外部信息风险 |
| HD-12 | 是否将 `maxMembers` 从 8 提高 | 保持 8 | 提高（需改 profile，需批准） | 并发上限 |

---

## 13. Phase A 验收核对（本阶段）

| 验收项 | 状态 | 证据 |
|---|---|---|
| 1. Harness 能力盘点（Skills/MCP/Agents/Plugins/Terminal/Hooks/拦截/回调/写范围/日志） | ✅ | `HARNESS_CAPABILITY_AUDIT.md` §3–§4 |
| 2. 检查当前配置方式 | ✅ | 审计 §2 |
| 3. 检查已安装 Skills/MCP/Plugins/Agents | ✅ | 审计 §1、§4.1–§4.4 |
| 4. 确认 Hooks 是否支持 | ✅（未挂载 + 桥接能力 + 事件缺口） | 审计 §4.6 |
| 5. 能力审计报告（四项状态标注、无伪 CONFIRMED） | ✅ | 本目录 |
| 6. 完整配置方案（B–H、文件结构、通道决策、验收） | ✅ | 本文件 |
| 7. 需用户批准的操作清单 | ✅ | §11（AP-01…AP-16） |
| 8. 未执行：MCP 安装 / 全局配置 / DB 连接 / Legacy 修改 / 功能开发 | ✅ | 审计边界声明 + §6 |

**Phase A 结束 → 暂停，等待用户审核与批准。** 用户可整体批准、逐项修改，或先只批准 Phase B。回复 "批准 Phase A / 进入 Phase B" 即可开始下一阶段（仍需按 AP-01/AP-02 确认）。


---

## 14. 增量清点说明（2026-10-31 补充）

本文件作为 Phase A 方案保留。为消除编号冲突，已做两处**仅编号、不改内容**的修正：

- 方案决策 D-01…D-12 → HD-01…HD-12（HD = Harness Decision）。原因：N0_DECISIONS_REQUIRED.md / PROJECT_STATE.md 已占用 D-01…D-10 表示产品/架构决策。
- 风险 R1…R12 → HR-01…HR-12。原因：N0_ASSET_CLASSIFICATION.md 已占用 R-01…R-06 表示 REUSE 资产。

三项清点（资产/任务/规则）见 HARNESS_INVENTORY_REPORT.md；该报告是本方案的增量清点，不重复本文件已有内容。本次未修改任何已执行配置或项目状态。