# HARNESS_CAPABILITY_AUDIT — DeepSeek Harness 能力审计（Phase A）

| 项 | 值 |
|---|---|
| 审计对象 | DSH Desktop `2.0.16`（Electron 壳）/ `@deepseek-ai/dsh* 0.2.0-rc.1` |
| 运行环境 | Windows 10.0.19041.546，PowerShell 5.1，DSH_HOME=`C:\Users\test123\.dsh`，profile=`desktop` |
| 项目工作区 | `D:\loregraph-next`（workspace-write + approval=ask） |
| 审计日期 | 2026-10-31 |
| 审计方式 | ① 本会话内运行时探针；② 已安装包源码与 README 只读审计（含 3 个并行只读子审计）；③ 磁盘配置/会话/存储实测 |
| 审计边界 | **未**安装任何 MCP / 插件；**未**连接任何数据库；**未**修改全局或 profile 配置；**未**写 Legacy；**未**执行 Git 提交/推送/重置；仅新增本审计与本阶段方案两份工作区文件（探针技能已删除） |
| 证据规则 | `CONFIRMED`=本次运行中实际执行并观察到结果；`DOCUMENTED`=产品文档/包源码支持但未运行验证；`UNKNOWN`=不清楚；`UNSUPPORTED`=明确不支持或不存在。**行号证据来自包源码只读审计，未运行验证的一律不标 CONFIRMED。** |

---

## 0. 结论摘要（决策者先读）

1. **Skills 机制真实可用且已验证。** 项目级 `.dsh/skills/<name>/SKILL.md` 会被实时发现、热加载、删除后目录自动收缩；`skill` 工具可按名加载正文。→ CONFIRMED（§4.1）
2. **原生 Hooks 不是"开箱存在"的。** 运行组合中**未挂载**任何 hook 桥接；包内只有 Claude Code / Codex 钩子桥接（7 / 5 个事件），且**不存在** `before_terminal`、`before_file_write`、`before_db_write`、`after_code_change`、`before_git_commit`、`after_task` 这些原生事件。→ 未挂载 UNSUPPORTED，桥接能力 DOCUMENTED（§4.6）
3. **更强的原生拦截缝存在**：任何第一方插件可在 `tools/pre-execute` 返回 `allow/deny/cancel/ask`，在 `agent/pre-step` 拒绝提示词，在 `agent/turn-stopping` 继续/停止；`dsh-experimental-auto-review` 就是活例。→ DOCUMENTED（§4.7）
4. **MCP 桥接完善但"零权限集成"**：仅 stdio / streamable-http（无 SSE），无 per-server/per-tool 允许/拒绝/审批/沙箱；MCP 服务器由 SDK 直接 spawn **绕过 OS 沙箱**。→ DOCUMENTED（安全影响重大，§4.2）
5. **文件沙箱只限"写"，且只限会话工作区。** 工作区外写入被拒绝（实测），工作区外**读取不受限**（实测）。无 per-agent 路径限制、无保护路径、无 writeScope 强制（任务板 writeScopes 仅为警告）。→ §4.8/§4.11
6. **无原生 Git 工具、无原生 PostgreSQL 集成、无命令级 allow/deny。** Git 与数据库只能走 shell；`rm -rf`/`git push`/`psql` 等没有内置拦截。→ UNSUPPORTED（§4.10）
7. **审批只在"沙箱升权"时触发**；普通工作区内写文件和普通命令在 `ask` 策略下**不会**询问用户。可通过配置把审批固定为 `never`（本会话的委派子代理即固定 `never`）。→ DOCUMENTED（§4.7）
8. **Agent Teams 是"协作 + 任务板"，不是"权限/路径隔离"**：9 个工具、`fresh|fork` 上下文、持久邮箱与任务板；但无自定义角色清单文件、无 per-teammate 模型/工具/路径限制；共享同一工作区，写范围仅靠声明与警告。→ DOCUMENTED/UNSUPPORTED（§4.3）
9. **审计证据可用但有限**：会话日志 `session.v4.jsonl.zstd` 持久、`/export` 可导出（仅浏览器下载）；`workspace/changes` **不记录子代理会话**、shell 直接改动可能漏记；无日志保留/清理策略；桌面端产品遥测默认开启并上报远端。→ DOCUMENTED（§4.9）
10. **插件/MCP 安装对模型不可用**：当前组合禁用了 `plugin_manager` 工具，模型不能自行安装插件或 MCP；任何安装都是"用户经 UI/CLI 或批准后改 profile"的动作。→ CONFIRMED（本会话工具面缺失）/DOCUMENTED（机制）。

**对任务书的直接影响：**任务书假设的 7 类原生 Hooks、Agent 写范围限制、任务完成自动回调、MCP 权限机制、项目级配置，在本 Harness 上**均不成立或需替代实现**。方案必须走"脚本门禁 + 任务板 + 审批矩阵 + 可选的自定义插件/hook 桥接（需用户批准）"路线，不得假称已启用。

---

## 1. 环境事实（实测）

| 项 | 实测值 | 证据 |
|---|---|---|
| OS / Shell | Windows 10.0.19041.546；运行时 `pwsh` 实际报告 PowerShell **5.1**（受限模式语言约束见 §4.5） | `$PSVersionTable` |
| DSH 版本 | Desktop 2.0.16；DSH 包 0.2.0-rc.1 | `resources/app/package.json` |
| DSH_HOME | `C:\Users\test123\.dsh` | `$env:DSH_HOME` |
| Profile | `desktop`（唯一 profile；profile 目录下无 node_modules，依赖为空） | `%DSH_HOME%\profiles\desktop\package.json` |
| 生效 bundle | `dsh-base`、`dsh-web-app`、`dsh-experimental-agent-team-profile`、`dsh-experimental-auto-review` | 同上 `dsh.profile.bundles` |
| 用户补丁层 | `profiles\desktop\cordis.patch.yml`（仅桌面壳/通知/默认模型/UI 设置）；`cordis.yml` 为 `[]` | 文件实测 |
| 权限 | workspace-write + ask；工作区 `D:\loregraph-next` | 会话运行时上下文 |
| 项目 Git | `main`，**unborn HEAD（无提交）**，12 个未跟踪文件（Phase A 前），无 remote | `git status --porcelain` |
| Legacy 仓库 | `D:\loregraph-pipeline-phase6-review\loregraph-pipeline` 存在，3,052 个文件，`main@8f6f316`，4 个未跟踪文件 | 只读探测 |
| 工具链 | git 2.55.0；psql 18.6（服务 `postgresql-x64-18` 运行中，**未连接**）；Python 3.14.7 + pip 26.2.1（**pytest 未安装**）；Node v26.13.0；npm/pnpm 经 PowerShell 调用受执行策略/崩溃干扰，可用性 UNKNOWN | 命令实测 |
| MCP | 未配置任何 server；未安装任何 MCP server 包；仅 `@modelcontextprotocol/sdk` 客户端库随包存在 | 包/配置实测 |
| 插件 | 仅 4 个随包 bundle；无第三方插件 | profile 实测 |
| Skills | 仅 1 个运行时技能 `diagnose-windows-sandbox-acl`（由 `dsh-sandbox-windows-acl` 注册）；项目级 skill 为空 | 会话目录 + 源码 `dsh-sandbox-windows-acl/lib/types-Cl_DXjhk.js:1117` |
| MCP/DB 连接 | 无 | 配置与工具面实测 |

---

## 2. 当前 Harness 的配置方式（盘点）

| 配置面 | 位置/机制 | 现状 | 备注 |
|---|---|---|---|
| Host 组合（插件树） | Cordis Loader YAML 补丁层：bundle `cordis.patch.yml` + profile `cordis.patch.yml` + CLI `--patch` | 4 个 bundle 生效，用户补丁层少量覆盖 | `insert` 加行；按 `id` 覆盖（`config` 整体替换）；`!!js` 可用 |
| 插件状态 | profile `package.json`（`dsh.profile.bundles` / `dependencies`）、`cordis.patch.yml`、`.plugin-manager/` | 无第三方 | 见 `dsh-plugin-manager` README |
| 权限 | `dsh-permission-presets` 预设 → 写入 `dsh-sandbox-policy` + `dsh-user-approval` | workspace-write + ask | 三预设：read-only / workspace-write / danger-full-access |
| Skills | `dsh-skill-filesystem` 扫描根（见 §4.1） | 无项目 skill | 支持热加载 |
| 项目指令 | `dsh-agent-instructions`：`$DSH_HOME/AGENTS.md` + 从项目根到会话 cwd 的 `AGENTS.md`/`CLAUDE.md` 链（+ `.local.md` overlay），预算 65,536 B | **无任何 AGENTS.md** | 项目根=`含 .git 的最近祖先` |
| 会话/证据 | `%DSH_HOME%\sessions\<workspace>\<session-id>\session.v4.jsonl.zstd`；`storages\`（KV/投影缓存）；`/export` | 存在（本会话 247 KB） | 无保留策略 |
| MCP | **无项目级配置文件**；只能作为 profile 补丁行或 agent preset 行 | 0 个 | 不存在 `.mcp.json`、`dsh mcp` CLI |
| Hooks | **无项目级配置**；只能挂桥接插件并向其 `configPath` 传单个 JSON | 未挂载 | 进程级、启动时读一次 |
| 遥测 | 会话遥测默认 `FEEDBACK_ONLY`；桌面产品遥测默认开启，上报 `https://dsh-otel-collector.deepseeksvc.com/v1/logs` | 开启 | `DSH_TELEMETRY_DISABLED` 可退出（全局环境变量） |

**要点：本 Harness 没有"项目级配置文件"概念。** 项目能自带的是：`AGENTS.md`、`.dsh/skills/`（外加 `.agents/skills/`、自定义目录）、任意脚本/文档；插件、MCP、Hooks 都是 **profile/主机级**，一改就影响该 profile 下**所有工作区**（包括 Legacy 工作区）。这决定了后续配置的安全边界设计。

---

## 3. 能力矩阵总表

| # | 能力 | 状态 | 一句话结论 |
|---|---|---|---|
| 1 | Skills 加载/触发/加载正文 | **CONFIRMED** | 项目 `.dsh/skills` 热发现、`skill` 工具加载正文均实测通过 |
| 2 | Skill 优先级与格式 | DOCUMENTED | 5 个默认扫描根 + rank；frontmatter `name`/`description` 必填 |
| 3 | MCP 配置/传输 | DOCUMENTED | stdio + streamable-http；无 SSE；无项目级配置 |
| 4 | MCP 权限/沙箱 | **UNSUPPORTED** | MCP 进程绕过沙箱，无 per-tool 权限，等于授予无约束宿主执行 |
| 5 | Agents：子代理创建/并行/返回 | **CONFIRMED** | 3 个只读子代理并行运行、结果返回、各自持久会话目录 |
| 6 | Agents：Team 工具面 | **CONFIRMED（工具面）** | 9 个 Team 工具当前可用；spawn 行为未演练 |
| 7 | Agents：角色/模型/工具/路径限制 | UNSUPPORTED | 无角色清单文件；Team 无 per-member 模型/工具/路径限制 |
| 8 | Agent 文件写范围限制 | **UNSUPPORTED** | 仅"会话级工作区根"沙箱；无 per-agent/路径级限制 |
| 9 | Plugins 安装/启停/回滚 | DOCUMENTED | 仅 profile 级；插件运行于宿主权限；模型无安装工具 |
| 10 | Terminal 执行 | **CONFIRMED** | 每调用新进程、`workdir`、后台任务、退出码标记、沙箱拒绝标记均实测 |
| 11 | 原生 Hooks | 未挂载 UNSUPPORTED / 桥接 DOCUMENTED | 需显式安装桥接；无任务书要求的 7 个事件 |
| 12 | 工具调用前置拦截 | DOCUMENTED | `tools/pre-execute` 插件缝可用（活例 auto-review） |
| 13 | 任务完成自动回调 | **UNSUPPORTED** | 无完成事件回调；`Stop` 钩子只能"强制再执行一轮" |
| 14 | 运行日志/调用证据 | DOCUMENTED（路径实测） | 会话日志持久；导出仅浏览器；子代理改动漏记 |
| 15 | 审批 | DOCUMENTED | 仅沙箱升权触发审批；普通命令/写入不询问 |
| 16 | Git 能力 | **UNSUPPORTED（原生）** | 仅 shell；无提交/推送门禁 |
| 17 | PostgreSQL 能力 | **UNSUPPORTED（原生）** | 仅 shell/psql；无数据库工具或策略 |
| 18 | 网络边界 | **UNSUPPORTED** | 沙箱只约束文件；网络/进程不在模式词汇内 |

---

## 4. 详细结论

### 4.1 Skills（CONFIRMED）

**运行验证（本次实际执行）：**

1. 创建 `D:\loregraph-next\.dsh\skills\harness-probe\SKILL.md`（合法 frontmatter）。
2. 系统在下一次请求注入的目录中**自动出现** `harness-probe`（完整替换 `<available_skills>`）。
3. 调用 `skill` 工具成功返回 `<skill_content>`，资源基础目录为 `D:\loregraph-next\.dsh\skills\harness-probe`。
4. 删除该目录后目录再次**自动替换**，`harness-probe` 消失。
5. 探针已删除，无残留（`.dsh` 目录已清理）。

**机制（DOCUMENTED，与验证一致）：**

| Rank | 来源 | 路径 |
|---|---|---|
| 100 | project-dsh | `<projectRoot>/.dsh/skills` |
| 200 | project-agents | `<projectRoot>/.agents/skills` |
| 300 | custom | `customSkillDirs` 配置 |
| 400 | user-dsh | `$DSH_HOME/skills` |
| 500 | user-agents | `~/.agents/skills` |
| 600 | bundled | `bundledSkillDir`（当前未配置） |

- 形态：目录 bundle `<name>/SKILL.md` 或平铺 `<name>.md`；**不支持嵌套 `**/SKILL.md`**。
- frontmatter：`name`（kebab-case）与 `description` 必填；可选 `whenToUse`、`metadata`、`disable-model-invocation`、`user-invocable`。
- 目录只含名称 + 截断描述（默认 500 字符）；正文按需加载；加载正文无大小上限。
- 用户可在输入中用 `/skill-name` 直接注入（`user-invocable` 为真时）。
- 项目根 = 含 `.git` 的最近祖先；本仓库满足。

**限制（影响 Skill 设计）：** 目录不含 `whenToUse`；描述会计入每次请求的 token；正文修改不会通知模型（需重新调用）；删除/改名会触发全量目录替换。

### 4.2 MCP（DOCUMENTED / 部分 UNSUPPORTED）

- **配置方式：** 只能作为 Cordis 插件行挂载（profile `cordis.patch.yml` 或 agent preset `plugins[]`）；无 `.mcp.json`、无项目级文件、无 `dsh mcp` CLI。
- **传输：** 仅 `stdio` 与 `streamable-http`；**SSE 不支持**。
- **字段：** `serverName`（唯一命名空间）、`command/args/env/cwd` 或 `url/headers`、`toolCallTimeoutMs`(60s)、`maxInstructionBytes`(32KB)、`failOnStartupError`、`reconnect.*`。
- **工具命名：** `mcp__<serverName>__<rawName>`，稳定、可跨重启保留历史与权限语义。
- **环境清洗：** stdio 子进程环境剔除 `/KEY|PASSWORD|SECRET|TOKEN/i` 与全部 `DSH_*`，再叠加显式 `env`。
- **权限（关键）：** MCP 工具注册进同一 `ctx.tools` 注册表，但**没有任何 per-server/per-tool 权限、允许/拒绝表、审批或沙箱**。MCP 进程由 MCP SDK 直接 spawn，**不经过 `ctx.sandbox` / OS ACL 沙箱**；HTTP 传输即无约束宿主网络请求。工具运行时的 `tools/pre-execute` 默认 `allow`，真正强制在 fs/shell 后端内部，MCP 不经这些后端。
- **现有安装：** 0 个 MCP server；仅有客户端 SDK。
- **结论：** 在本环境安装任何 MCP server ≈ 给模型**无约束宿主执行**能力（可写任意路径、访问网络/数据库）。若必须使用，只能靠 server 自身权限（只读凭据、只读文件系统、容器/独立用户）+ 人工批准，Harness 不会兜底。

### 4.3 Agents / Agent Teams（CONFIRMED 工具面 + DOCUMENTED 行为；限制 UNSUPPORTED）

**运行验证：** 本次并行创建 3 个只读子代理（`subagent`，后台），均返回结构化报告；各自在 `%DSH_HOME%\sessions\--D-loregraph-next--\<subagent-id>\` 生成独立持久会话日志。子代理上下文独立、不继承本会话历史（spawn 模式）。

**Agent Team（当前组合已启用，`maxMembers=8`）：**

| 工具 | 语义 | 限制 |
|---|---|---|
| `spawn_teammate(name, description, prompt, context)` | Lead 专用；`fresh`（无历史）或 `fork`（继承 Lead 已完成轮次） | 无角色枚举、无模型/工具/路径参数 |
| `send_message` | 运行中在步骤边界 steer；非活跃则启动/恢复；离线排队 | 排队消息不可重发（已持久） |
| `list_agents` / `wait_agent` / `interrupt_agent` | 花名册/等待/中断（Lead 专用） | `inactive` ≠ 完成；`wait_agent` 无活跃成员立即 `noProgress` |
| `team_task_*` | 共享任务板：CAS 版本、依赖、owner、writeScopes | writeScopes **仅重叠警告，不阻止写入、不授予权限** |

- **上下文共享：** 共享文件系统与 cwd，**不共享对话上下文**；无 worktree/锁/合并。
- **持久性：** Team 事件、邮箱、任务板写入 Lead 会话日志并 flush；崩溃/重载可恢复。
- **角色：** 角色只有 `lead | teammate` 两种；**没有自定义命名角色清单文件**。"Product/Architect/…"只能靠 `name + description + prompt` 文本契约实现。
- **子代理：** spawn=全新上下文（继承父 cwd/lineage/模型），fork=父已完成轮次一次性种子；默认最大深度 1、并发 8；子代理审批策略固定 `never`（不能向用户申请升权）；`toolFilter` 可按工具名子集限制（仅配置层），**不能按文件路径限制**；子代理改动不进 `workspace/changes` 证据。

### 4.4 Plugins（DOCUMENTED）

- 仅 **profile 级**，无项目级；当前仅 4 个随包 bundle，无第三方。
- 插件代码运行在**宿主进程**（沙箱之外），等于宿主权限；安装/启用/卸载本身是高风险动作，失败安装可回滚 package.json + lockfile，失败卸载可能留下部分状态。
- 模型侧 **没有 `plugin_manager` 工具**（当前组合禁用），`cordis_inspect` 也未暴露 → 模型不能自行安装插件/MCP。
- 无 UI 时可用的只读清单：`pluginInventory/list` Remote；写操作需 `danger-full-access` 或人工批准。
- `dsh-plugin-desktop` 是应用级插件行（profile patch 中可见），不由 npm profile 依赖管理。

### 4.5 Terminal（CONFIRMED）

- 每次调用全新 PowerShell 进程；`workdir` 参数指定目录（不保留 `cd` 状态）；`run_in_background` 返回 job id；超时转入后台；输出截断保留尾部；非零退出显示 `[exit code: N]`。
- 沙箱执行器在 Windows 用 ACL 受限令牌：`workspace-write` 仅允许写工作区 + 私有临时目录；拒绝显示 `[sandbox: file access denied under <mode> mode]` 并提供一次性升权（`sandbox_permissions` + justification，需用户批准）。
- 只读模式运行于 ConstrainedLanguage；两种受限模式都不能打开命名管道（影响 Node 子进程捕获输出）。
- **实测：** 工作区内写成功；`Set-Content` 到 `%DSH_HOME%` 被拒绝；工作区外读取（应用安装目录、Legacy 目录）成功。
- **无命令 allow/deny 分类器**；无危险命令内置拦截。

### 4.6 Hooks（未挂载 UNSUPPORTED；桥接能力 DOCUMENTED）

- 三个包随安装存在：`dsh-hook-protocol`、`dsh-hooks-claude-code`、`dsh-hooks-codex`，但**当前 profile 四个 bundle 均未引用它们**（全量 grep 0 命中）→ 当前**没有任何 Hook 在运行**。
- 桥接配置只有 `configPath`（启动时读一次、进程级、无项目/用户分层、无热重载），另有 `pluginRoot`/`projectDir`（Claude Code）或 `model`（Codex）、超时（600s）、stderr 摘要上限。
- 支持事件：
  - Claude Code（30 个中的 7 个）：`SessionStart`、`UserPromptSubmit`、`PreToolUse`、`PostToolUse`、`Stop`、`SubagentStart`、`SubagentStop`。
  - Codex（10 个中的 5 个）：`SessionStart`、`UserPromptSubmit`、`PreToolUse`、`PostToolUse`、`Stop`。
- 映射缝：`agent/created`、`agent/pre-step`、`tools/pre-execute`、`tools/post-execute`、`agent/turn-stopping`、`subagent/start|end`。
- 决策语义（协议库已做运行探针）：退出码 2 → 阻止并以 stderr 为原因；退出码 0 + JSON `permissionDecision=allow|deny|ask`；`hookSpecificOutput.hookEventName` 不匹配则丢弃；多钩子合并 `deny > ask > allow`；`additionalContext` 注入；`updatedInput` **解析后告警但忽略**；`{"continue": false}` 折叠为 stop 但**没有运行级效果**；只执行 `type:"command"`。
- 审计：每个匹配钩子产生 `hook/invoked` + `hook/result` 会话事件（turn、point、dialect、matcher、decision、exitCode、stderr 摘要、durationMs），由不变式校验；**SessionStart 在轮次外，不产生事件对**。
- **任务书要求的 7 个 Hook 事件在此 Harness 中不存在**；最接近的是"按工具名匹配的 PreToolUse/PostToolUse + 自行解析 `tool_input` 中的命令/路径"。

### 4.7 工具调用前置拦截与审批（DOCUMENTED）

- **可用的原生拦截缝（权威）：**
  - `tools/pre-execute` waterfall → `allow | deny{reason} | cancel | ask{reason}`；`ctx.tools.guard(fn)` 同步守卫。
  - `tools/post-execute` → 接受/替换/阻断 + 附加上下文。
  - `agent/pre-step` → 拒绝提示词；`agent/turn-stopping` + `agent.steer()` → 继续/停止；`agent/created`、`subagent/start|end` 生命周期。
  - `dsh-experimental-auto-review`（当前已挂载）即为 `tools/pre-execute` 活例：按模型自评的"逐调用审查"，Auto 模式下每次调用前多一次 LLM 请求，风险分级 allow/deny。
- **审批：**
  - 预设 = (沙箱模式, 审批策略) 捆绑：read-only→(read-only, ask)；workspace-write→(workspace-write, ask)；danger-full-access→(danger-full-access, never)。
  - `ask` 只对"沙箱升权请求"弹窗；**普通工作区内写文件和普通命令不弹窗**。
  - `never` 在分发前确定性拒绝，等同无头严格模式。
  - 应答者缺失/失败 → `unavailable`，失败关闭。
  - 审批请求/结果写入会话审计日志（`approval/asked`、`approval/decided`）。
- **结论：**"每个危险动作都先问用户"在当前实现中**不存在**；要靠规则/技能/门禁脚本/自定义插件补足。

### 4.8 文件修改范围限制（UNSUPPORTED per-agent）

- 唯一强制边界是**会话级** `workspaceRoot`（=会话 cwd）+ 临时目录；`workspace-write` 下写操作规范化后必须在其中。
- 读取**完全不受围栏限制**（实测可读应用目录与 Legacy 目录）。
- 无 `readOnly` 目录、无 `protected`/`deny` 路径、无 per-agent 允许路径、无 `writeScopes` 强制。
- 包内自述：该围栏是"containment, not a security boundary"；Windows 硬链接、读取不受限、`NUL` 可写是已知缺口。
- 结论：**"Agent 文件所有权"只能靠任务板声明 + Lead 复核 + 后续可选门禁插件/钩子，Harness 不强制。**

### 4.9 运行日志与调用证据（DOCUMENTED；路径实测）

- 日志根：`%DSH_HOME%\sessions\<escaped-workspace>\<session-id>\session.v4.jsonl.zstd`；格式 v4、checksummed zstd 帧内的 JSONL、仅追加、按批 fsync。本会话实测存在（247,055 B）。
- 工具退出码等执行事实进入会话事件；审批事件、hook 事件、沙箱模式事件也是持久事件。
- 导出：`/export` → `GET /api/session.export?sessionId=...&includeDescendants=true` → ZIP（含子会话树与附件）；**仅浏览器下载**，无 CLI/宿主路径导出。
- `workspace/changes` 只记录"本轮改了哪些文件"的摘要事件：摘要/diff 存宿主内存、会话释放即失；**不记录子代理会话**；shell 直接改动可能漏。→ QA 必须以 `git status/diff` 独立取证。
- 无保留/清理/GC 策略 → 磁盘无界增长。
- 会话遥测默认 `FEEDBACK_ONLY`（仅用户反馈后释放日志前缀）；**桌面产品遥测默认开启并上报远端**；`DSH_TELEMETRY_DISABLED` 可全量退出（进程级全局环境，需用户批准修改）。
- 跨会话读取：无受支持 API；审计者只能通过文件系统/`/export` 由人导出。→ UNKNOWN（是否可用 fs 读 `%DSH_HOME%`：本会话实测可读，但不应作为正式审计接口）。

### 4.10 Git 与 PostgreSQL（UNSUPPORTED 原生）

- **Git：** 无原生工具；只能 `pwsh`/`bash` 调 `git`。无提交前 diff 检查、无敏感文件检查、无分支保护、无提交/推送拒绝。
- **PostgreSQL：** 无驱动、无数据库工具、无 schema/迁移策略、无生产库保护。
  - 本机安装了 PostgreSQL 18 客户端且服务运行中；**本次未连接**，Legacy 库内容 = UNKNOWN。
- **实测可用技巧：** Legacy 仓库因 Windows 所有权差异报 `dubious ownership`，可用**命令级** `git -c safe.directory='D:/...' -C '<legacy>' status` 只读访问（实测 exit 0，HEAD `8f6f316`），无需写全局 `~/.gitconfig`。
- **网络/进程不在沙箱模式词汇内** → 无法用 Harness 阻止 `psql`/`git push`/`curl`；只能靠规则、包装脚本、审批与凭据隔离。

### 4.11 项目指令加载（DOCUMENTED）

- `dsh-agent-instructions` 在首次请求注入：`$DSH_HOME/AGENTS.md`（用户全局）→ 项目根到会话 cwd 每层的 `AGENTS.md`/`CLAUDE.md`（去重）→ 同名 `.local.md` overlay。
- 预算 `maxBytes=65536`：优先保留更具体的文件；超出时省略宽泛文件、截断最具体文件并提示。
- 无 watcher；新目录只在成功 `read/write/edit` 触及后被发现。
- 嵌套文件支持（如 `packages/app/AGENTS.md`），但 shell 里的 `cd` 不会触发发现。
- 当前项目**没有任何 AGENTS.md** → 现在对 Agent 的约束只来自本会话系统提示与本任务书。

### 4.12 自动回调与外部事件（UNSUPPORTED for completion）

- `dsh-webhook` / `dsh-webhook-github` 存在但未挂载：用途是"外部事件 → 创建新会话"，**不是任务完成回调**；运行时不等待 idle、不检查回复、无完成状态。
- 能在"任务结束点"运行的只有 `agent/turn-stopping`（Stop 钩子），且只能"强制再执行一轮"，不能调用外部完成回调。
- 结论：任务完成后的证据归档/通知必须由技能流程与脚本完成（"完成后自检 + 写 evidence"），或由未来经批准的自定义插件实现。

---

## 5. 与任务书要求的逐项对照

| 任务书要求 | 实际能力 | 结论 |
|---|---|---|
| Skills 目录/触发/加载 | 已验证 | ✅ 直接支持；采用 `.dsh/skills` |
| MCP 配置/传输/权限 | 桥接支持 2 种传输；**无权限机制** | ⚠️ 技术上可配，安全上需自建约束；建议初期 0 安装 |
| Agents 创建/并行/上下文 | 子代理并行已验证；Team 工具面可用 | ✅ 协作支持；角色/隔离需契约化 |
| 插件安装/连接/权限/卸载 | profile 级、宿主权限、模型无安装工具 | ⚠️ 需人工；高风险，默认不装 |
| Terminal 执行/工作目录/权限 | 已验证 | ✅ 可用；无命令级策略 |
| 原生 Hooks | **不默认存在**；只有 2 种桥接 | ❌ 需安装；事件不匹配 |
| 工具调用前置拦截 | 插件缝存在（auto-review 为证） | ⚠️ 需自研/装插件 |
| 任务完成自动回调 | 无 | ❌ 用脚本/技能替代 |
| Agent 文件修改范围限制 | 仅会话级沙箱 | ❌ per-agent 不支持 |
| Agent 运行日志/调用证据 | 会话日志持久、导出仅浏览器、有缺口 | ⚠️ 部分支持，需补证据流程 |
| 每阶段汇报/审批 | 无原生强制 | ❌ 用流程/文档/门禁脚本 |

---

## 6. 本次审计未验证 / 未尝试（禁止推断）

| 项 | 状态 | 原因/后续 |
|---|---|---|
| Hook 桥接端到端行为（挂载后真实拦截） | UNKNOWN | 挂载需改 profile（需批准）；仅协议库做过运行探针 |
| MCP server 实际连接与工具调用 | UNKNOWN | 未安装、未启动 server（禁止） |
| 网络/进程隔离是否存在 | UNKNOWN（文档称无） | 未做网络探测；不建议依赖 |
| 审批弹窗真实交互（用户批准/拒绝链路） | UNKNOWN | 未触发升权请求；Phase H 可用受控负向测试验证 |
| 插件 UI 安装/卸载流程 | UNKNOWN | 未操作 UI；Phase E/F 若需安装再验证 |
| 命令级权限/自动审查（Auto 模式） | UNKNOWN | 未切 Auto；机制 DOCUMENTED |
| 任意会话日志内容（zstd 解码） | 未读取 | 仅观察文件存在/大小；避免触碰无关会话 |
| Legacy 数据库内容/结构 | UNKNOWN | **未连接任何数据库** |
| 子代理/Teammate 的写范围强制 | 已确认不存在 | 见 §4.3/§4.8 |
| 多工作区下 profile 级钩子的影响面 | UNKNOWN | 本机仅本项目活跃使用；设计需防误伤 |

---

## 7. 证据账本（本次可复现的关键命令与结果）

| # | 探针 | 命令/操作 | 观察结果 |
|---|---|---|---|
| E1 | 写工作区文件 | `write` 创建 `HARNESS_CAPABILITY_AUDIT.md` | 成功（workspace-write 工作区内） |
| E2 | 工作区外写入 | `Set-Content C:\Users\test123\.dsh\sandbox-write-probe.txt` | `访问被拒绝`（未创建） |
| E3 | 工作区外读取 | 读取 `resources\app\node_modules\@deepseek-ai\*\README.zh.md`；列 Legacy 3,052 文件 | 成功（读不受沙箱限制） |
| E4 | Skill 热发现 | 创建/删除 `.dsh/skills/harness-probe/SKILL.md` | 目录两次自动替换，出现/消失 |
| E5 | Skill 加载 | `skill("harness-probe")` | 返回 `<skill_content>` 与 base dir |
| E6 | Terminal | `pwsh` 执行多条命令、`run_in_background` 扫描、`job_kill` | 正常；退出码/后台/终止符合文档 |
| E7 | 子代理 | 并行 3 个只读 `subagent` | 均返回报告；3 个独立会话目录生成 |
| E8 | Team 工具面 | 当前工具目录 | 9 个 Team 工具均存在（`spawn_teammate` 等） |
| E9 | 会话日志 | 列 `%DSH_HOME%\sessions\--D-loregraph-next--\*` | 本会话 `session.v4.jsonl.zstd` 存在 |
| E10 | Legacy 只读 Git | `git -c safe.directory='D:/...' -C '<legacy>' status` | exit 0；`main@8f6f316`；4 个未跟踪 |
| E11 | 组合静态分析 | 4 个 bundle 的 `cordis.patch.yml` + profile patch | 无 hook/mcp 行；Team/auto-review 生效；`maxMembers=8` |
| E12 | Hook 协议语义 | 子审计对 `dsh-hook-protocol` 做 `node` 探针（不写文件、不挂载） | exit2→block；deny 生效；eventName 不匹配丢弃；`continue:false` 无效果 |
| E13 | profile 状态 | 读 `%DSH_HOME%\profiles\desktop\package.json`、`cordis.yml`、`cordis.patch.yml` | 4 bundle；`cordis.yml=[]`；无第三方 |
| E14 | 包源码行号 | 只读审计 `node_modules\@deepseek-ai\*` | 见各节 `package/file:line` 引用 |

---

## 8. 审计对配置方案的刚性约束（输入给 Phase B–H）

1. **项目规则与技能是"可强制"的唯一轻量通道**（加载已验证）→ 规则/技能必须写成可执行检查清单，而非口号。
2. **任何"自动拦截"都必须付出 profile 级安装代价**（hook 桥接或自研插件），且影响所有工作区 → 必须用户批准 + 失败关闭 + 可一键回滚。
3. **MCP 默认 0 安装**；若安装，只允许只读最小权限，且明确"无 Harness 兜底"。
4. **Agent 写范围只能声明 + 复核**；靠任务板 `writeScopes` 警告 + Lead/QA 检查 + 后续门禁。
5. **数据库/Git/网络只能靠流程与脚本约束**；必须包装 `psql`/`git` 并做命令级检查，凭据隔离。
6. **证据必须落盘到仓库 `evidence/`**（命令、退出码、关键输出、`git status/diff`），不能只依赖会话日志。
7. **状态唯一源 = `PROJECT_STATE.md`**；其他文档只链接，不另立进度。
8. **子代理审批固定 `never`** → 高风险/需升权操作只能由 Lead 或用户执行。
9. **profile 级配置全工作区生效** → 门禁脚本必须按 `CLAUDE_PROJECT_DIR`/命令 cwd 分支，绝不误伤 Legacy 或其他工作区。
10. **不伪装能力**：验收文档中凡未运行验证的，一律标注 UNKNOWN/DOCUMENTED，不写"已实现"。

---

*Phase A 结束。下一步见 `HARNESS_CONFIGURATION_PLAN.md`；本文件不含任何"已配置完成"的声明，所有配置动作待用户批准后在后续 Phase 执行。*


---

## 9. 增量清点索引（2026-10-31 补充）

本审计的资产/任务/规则三项清点已增量补充到 HARNESS_INVENTORY_REPORT.md，本文件不重复其内容：

- 资产清单：见该报告 §1（Harness 资产、项目文档、环境/工具、Legacy 资产索引、缺失资产）。
- 任务清单：见该报告 §2（已完成/待批准/已规划/阻塞与依赖）。
- 规则清单：见该报告 §3（规则条目、冲突、缺口、编号命名空间）。

本审计第 1–8 节保持不变，作为上述清单的证据来源。