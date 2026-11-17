# HARNESS_INVENTORY_REPORT — 资产 · 任务 · 规则 三项清点（增量报告）

| 项 | 值 |
|---|---|
| 报告性质 | **增量清点**：承接已完成的 Harness 能力盘点（`HARNESS_CAPABILITY_AUDIT.md`）、配置方案（`HARNESS_CONFIGURATION_PLAN.md`）、N0 成果（`PROJECT_STATE.md` 及 N0 六份文档）与执行记录，只补缺口 |
| 版本 | v0.1（2026-10-31） |
| 方法 | 只读：读取既有报告/清单/配置/执行记录 + 本次运行态复核；**未安装、未改配置、未开发、未执行破坏性操作** |
| 状态词 | `COMPLETED` 已有成果覆盖且证据仍有效 ｜ `PARTIAL` 部分覆盖 ｜ `UNVERIFIED` 证据不足/未验证 ｜ `MISSING` 缺失 ｜ `CONFLICT` 存在冲突 |
| 本文件与其他文件的关系 | ① 不重复 `HARNESS_CAPABILITY_AUDIT.md` 的 §1–§8 证据，只做**登记与索引**；② 不替代 Phase B 将创建的 `TASKS.md` / `DECISIONS.md` / 规则文档，本文件是它们的**种子与追溯索引**；③ 不修改 `PROJECT_STATE.md`（需 AP-01 批准）；④ 已对 `HARNESS_CONFIGURATION_PLAN.md` 做仅编号修正（`D-`→`HD-`、`R`→`HR-`），不影响原内容 |

---

## 0. 覆盖情况（正式补充前先读）

### 0.1 此前已经完成了什么（继承的成果，不重复执行）

| # | 已有成果 | 覆盖内容 | 证据位置 | 状态 |
|---|---|---|---|---|
| 1 | Harness 能力盘点 | Skills/MCP/Agents/Plugins/Terminal/Hooks/拦截/审批/证据/沙箱/网络边界；含 14 项运行时探针与 3 份并行只读子审计 | [HARNESS_CAPABILITY_AUDIT.md](HARNESS_CAPABILITY_AUDIT.md) §1–§8 | COMPLETED |
| 2 | Harness 配置方案 | B–H 阶段计划、文件结构、配置通道、15 Skills + 7 角色规划、门禁 A–E、权限矩阵草案、AP-01…AP-16 | [HARNESS_CONFIGURATION_PLAN.md](HARNESS_CONFIGURATION_PLAN.md) | COMPLETED（待批准） |
| 3 | 能力边界与替代路线 | MCP 零权限、Hooks 未挂载、无 per-agent 写范围、无完成回调、审批仅升权等刚性约束 | 审计 §8 | COMPLETED |
| 4 | N0 资产清点 | Legacy 五类资产 27 项分类（REUSE 6 / ADAPT 9 / REIMPLEMENT 5 / DEPRECATE 6 / MIGRATE 1） | [N0_ASSET_CLASSIFICATION.md](N0_ASSET_CLASSIFICATION.md) | COMPLETED（含 1 处计数冲突，见 C-03） |
| 5 | N0 审计与证据 | 只读审计、风险 D1–D14、产品差距、架构提案、待决策 D-01…D-10 | N0 六份文档 | COMPLETED |
| 6 | 项目状态与执行记录 | 阶段/环境/已批准决策 AD-01…AD-06/阻塞 B-01…B-03/测试状态/Git 状态 | [PROJECT_STATE.md](PROJECT_STATE.md) | COMPLETED（部分条目已过期，见 §0.4） |
| 7 | 本次运行态复核 | 工作区/Git/Legacy 只读/DSH 配置/工具链/组合静态分析/ID 冲突扫描 | 本报告 §1 与审计证据账本 | COMPLETED |

### 0.2 本次三项清点的覆盖判定

| 清点项 | 此前覆盖 | 缺口 | 本次处理 |
|---|---|---|---|
| **资产清点** | Harness 能力资产 **COMPLETED**（审计 §1/§3/§4）；Legacy 分类 **COMPLETED**（N0 文档）；环境事实 **PARTIAL**（审计 §1 有，但未登记为资产）；项目文档资产 **PARTIAL**（存在但无统一登记）；证据资产 **PARTIAL**；缺失资产 **MISSING** | 无统一资产登记表、无 ID/所有者/维护触发、无缺失清单、Legacy 索引未与 N0 文档挂接 | §1 建立 `AST-*` 登记表（含 Harness 24 / 项目文档 15 / 环境 8 / 证据 5 / Legacy 索引 1 组 / 缺失 18），**只登记不重述能力细节** |
| **任务清点** | N0-A…N0-E 与 7 项交付 **COMPLETED**；Phase A 任务 **COMPLETED**；Phase B–H 计划 **PARTIAL**（仅方案 §4）；产品路线 N1–N6 **PARTIAL**（Master Plan §2）；审批项 **PARTIAL**（散在 3 份文档） | 无统一任务台账、无依赖图、无「完成/待批准/阻塞」一致状态、无任务级证据链接、无任务 ID 规范 | §2 建立 `T-*` 台账（已完成 12 / 待用户 8 组 / 已规划 25 / 阻塞 8），附依赖图 |
| **规则清点** | 规则散落在 Master Plan §0/§4–§8、任务书 §3/§7/§8、PROJECT_STATE、方案 §1/§8/§11、审计 §8、N0 文档 | 无统一规则条目、无强制力分类、无冲突检测、无缺失规则清单、无运行时规则登记 | §3 建立 `RUL-*` 条目（48 条，按 11 组）、冲突 C-01…C-12、缺失 GAP-R-01…17、ID 命名空间方案 |

### 0.2.1 覆盖量化（登记口径）

| 清点项 | 应登记量 | 本次补后 | 仍缺 / 未验证 |
|---|---|---|---|
| 资产清点 | 71 项（Harness 24 / 项目文档 15 / 环境 8 / 证据 5 / 缺失 18 / Legacy 索引 1 组） | **71/71 已登记**；Harness 能力复用既有审计，未重复盘点 | 缺失资产 18 项待建；AST-E-08（npm/pnpm）UNVERIFIED |
| 任务清点 | 53 项（DONE 12 / WAITING 8 / PLANNED 25 / BLOCKED 8） | **53/53 已登记**，来源全部可追溯 | 无 TASKS.md 落地；工期/优先级字段未定 |
| 规则清点 | 48 条既有规则 + 17 项缺口 | **48/48 已登记**；12 项冲突、17 项缺口已列 | L6 层（AGENTS.md/Skills）缺失；C-01/C-03/C-05/C-08 待裁决 |

---

### 0.3 仍然缺失的内容（汇总）

- **治理文件**：`AGENTS.md`、`DECISIONS.md`、`TASKS.md`、`ARCHITECTURE.md`、`ENGINEERING_RULES.md`、`SECURITY_RULES.md`（Phase B）。
- **Harness 文件**：`.dsh/skills/`（15 个）、`.agents/roles/`（7 个）、`scripts/harness/`、`evidence/`、`SKILLS_CATALOG.md`、`MCP_DESIGN.md`、`AGENT_ROLES.md`、`QUALITY_GATES.md`、`PERMISSION_MATRIX.md`、`HARNESS_SETUP_ACCEPTANCE.md`。
- **输入落盘**：本次「Harness 工程能力配置任务书」仅存在于会话，未形成项目文件（GAP-R-01）。
- **编号治理**：ID 命名空间冲突未成文（C-01/C-02/C-08/C-09）。
- **工程实体**：业务代码、测试、CI、数据库迁移、产品/领域文档（N1 之后）。

### 0.4 需要重新验证 / 状态刷新（证据不足或已变化）

| # | 项 | 此前记录 | 现状 | 处理建议 |
|---|---|---|---|---|
| V-01 | Legacy Git 只读访问（B-01） | 「safe.directory 写入被拒 → Legacy git status = NOT_VERIFIED」 | 本次实测命令级 `git -c safe.directory=...` **可用**：`main@8f6f316`、3,052 文件、**4 个未跟踪文件、0 个已跟踪改动** | 待 AP-01 批准后更新 `PROJECT_STATE` §2/§6（B-01 降级为「已绕行，仅全局写入仍被拒」） |
| V-02 | 工作区文件数/Git 状态 | `PROJECT_STATE` §2：「12 个未跟踪」 | 当前 **15 个未跟踪**（新增审计、方案、本报告） | 同上，随 AP-01 更新 |
| V-03 | 决策/风险编号 | 方案使用 `D-01…D-12`、`R1…R12` | 已改 `HD-01…HD-12`、`HR-01…HR-12`（本次，仅编号） | 已处理；需用户认可命名规范（§3.5） |
| V-04 | 项目级 Skills | 探针验证机制可用，随后删除探针 | 当前 `.dsh/skills` **不存在**（0 个项目 Skill） | Phase C 创建后重新验证 8 个 P0 Skill 可加载 |
| V-05 | 沙箱写围栏 | Phase A 实测工作区外写被拒、读不受限 | 未改配置 → 仍有效 | 每次 profile/Hook/MCP 变更后重验 |
| V-06 | npm / pnpm 可用性 | 审计记为 UNKNOWN（PowerShell 执行策略/崩溃干扰） | 未重测 | Phase C 前用 `npm.cmd`/`pnpm.cmd` 复核；不通则记录绕行方案 |
| V-07 | 桌面遥测/会话日志策略 | 产品遥测默认开启；会话日志默认 FEEDBACK_ONLY；无保留策略 | 未变 | 用户决定（HD-08），成文前保持默认 |
| V-08 | Legacy 数据库内容 | `UNKNOWN`（未连接） | 未变 | 需用户提供隔离测试库（HD-04/AP-07）后才可验证 |
| V-09 | DSH 版本/组合 | Desktop 2.0.16、4 bundle、无 Hook/MCP 安装 | 未变 | 应用升级或改动 profile 后重验（审计 §1） |

> 无需重验：Hooks 未挂载、MCP 0 安装、插件仅 4 bundle、Agent Teams 工具面——本次未发生配置变更。

### 0.5 本次新增/更新的文件（增量原则）

| 文件 | 动作 | 关系说明 |
|---|---|---|
| `HARNESS_INVENTORY_REPORT.md` | **新建（本文件）** | 三项清点的**唯一登记与索引**；不重复审计证据；未来 Phase B 的 `TASKS.md`/规则文档从中抽取，本文件保留为追溯与维护索引 |
| `HARNESS_CONFIGURATION_PLAN.md` | 更新（§14 说明 + 编号 `D-`→`HD-`、`R`→`HR-`） | 仅消除与 N0 `D-01…D-10`、`R-01…R-06` 的命名冲突，内容不变 |
| `HARNESS_CAPABILITY_AUDIT.md` | 更新（追加 §9 索引，3 行） | 只加指向本报告的索引，§1–§8 证据不变 |
| `PROJECT_STATE.md`、`N0_ASSET_CLASSIFICATION.md` | **本次不改**（需批准） | 状态刷新（AP-01）与 N0 文档修正（建议 AP-17）均在 §5 列出 |

---

## 1. 资产清单（Asset Inventory）

> 本表是**登记**，不是能力说明；能力细节与证据保持在 `HARNESS_CAPABILITY_AUDIT.md` 对应小节。

### 1.1 Harness 资产（AST-H）

| ID | 资产 | 位置/形态 | 状态 | 证据/备注 |
|---|---|---|---|---|
| AST-H-01 | DSH Desktop + DSH 包 | `2.0.16` / `0.2.0-rc.1` | COMPLETED | 审计 §1 |
| AST-H-02 | DSH_HOME 与 desktop profile | `C:\Users\test123\.dsh\profiles\desktop` | COMPLETED | 审计 §2 |
| AST-H-03 | 生效 bundle 组合 | base + web-app + agent-team-profile + auto-review | COMPLETED | 审计 §1 |
| AST-H-04 | profile 用户补丁层 | `cordis.patch.yml`（模型/通知/UI 覆盖）；`cordis.yml=[]` | COMPLETED | 审计 §2 |
| AST-H-05 | 权限预设与当前选择 | read-only / workspace-write / danger-full-access；当前 workspace-write + ask | COMPLETED | 审计 §4.7 |
| AST-H-06 | 沙箱执行链 | fs-sandbox + pwsh-sandbox + windows-acl + sandbox-policy | COMPLETED | 审计 §4.5/§4.8 |
| AST-H-07 | Skills 注册表与发现机制 | `dsh-skill` + `dsh-skill-filesystem`（5 根 + rank） | COMPLETED | 审计 §4.1（热加载实测） |
| AST-H-08 | 运行时 Skill | `diagnose-windows-sandbox-acl` | COMPLETED | 会话目录 + 源码 |
| AST-H-09 | 项目级 Skill 根 | `.dsh/skills/`（**当前不存在**） | MISSING | Phase C 创建 |
| AST-H-10 | 项目指令链 | `AGENTS.md`/`CLAUDE.md` 链 + 用户全局 `$DSH_HOME/AGENTS.md`，预算 64 KB | PARTIAL | 机制可用，**内容缺失** |
| AST-H-11 | Agent Teams | 9 个工具、maxMembers 8、任务板/邮箱持久 | COMPLETED | 审计 §4.3 |
| AST-H-12 | 子代理 provider | spawn（fresh）+ fork（继承）；并发 8、深度 1 | COMPLETED | 本次 3 子代理实测 |
| AST-H-13 | Auto review 层 | bundle 已挂载；当前会话未选 Auto | COMPLETED | 审计 §4.7 |
| AST-H-14 | MCP 客户端与资源服务 | 已安装；**0 server 配置** | COMPLETED（能力）/0 安装 | 审计 §4.2 |
| AST-H-15 | Hook 协议与桥接 | 3 包已安装；**未挂载** | COMPLETED（能力）/未挂载 | 审计 §4.6 |
| AST-H-16 | 插件管理面 | profile bundle、UI Plugins 页、`plugin_manager`（当前未暴露给模型） | COMPLETED | 审计 §4.4 |
| AST-H-17 | Terminal | pwsh 工具 + 沙箱 + 前台/后台任务 | COMPLETED | 审计 §4.5 |
| AST-H-18 | 文件工具与观察策略 | read/write/edit/glob/grep + 先读后写拦截 | COMPLETED | 审计 §4.8 |
| AST-H-19 | 会话持久化 | `session.v4.jsonl.zstd` + 投影缓存 | COMPLETED | 审计 §4.9 |
| AST-H-20 | 会话导出与变更追踪 | `/export`（浏览器下载）+ `workspace/changes`（有缺口） | PARTIAL | 审计 §4.9 |
| AST-H-21 | 遥测 | 会话 FEEDBACK_ONLY；桌面产品遥测开启并上报远端 | COMPLETED（事实）/待决策 | 审计 §4.9 |
| AST-H-22 | 审批 seam 与审计事件 | `approval/asked`/`approval/decided`；仅升权触发 | COMPLETED | 审计 §4.7 |
| AST-H-23 | Web 工具 | `web_search` / `web_fetch`（按 preset） | COMPLETED | 本会话工具面 |
| AST-H-24 | 规划/协作工具 | todo、goal、plan、workflow、present、ask_user | COMPLETED | 本会话工具面 |

### 1.2 项目文档资产（AST-P）

| ID | 文件 | 角色/权威层级 | 状态 | 维护者 |
|---|---|---|---|---|
| AST-P-01 | `LOREGRAPH_NEXT_MASTER_PLAN.md` | 产品/治理最高基线（权威层级 #2） | COMPLETED | 用户 + 主代理 |
| AST-P-02 | `LOREGRAPH_SYSTEM_ARCHITECTURE.md` | 设计参考（草案） | COMPLETED（草案） | 架构 |
| AST-P-03 | `LOREGRAPH_OVERALL_ARCHITECTURE_DRAFT.md` | 设计参考（草案） | COMPLETED（草案） | 架构 |
| AST-P-04 | `LOREGRAPH_NEXT_HARNESS_TASKBOOK.md` | N0 执行基线（旧任务书） | COMPLETED | 主代理 |
| AST-P-05 | `PROJECT_STATE.md` | **唯一状态权威**（N0 状态） | COMPLETED（条目待刷新 V-01/V-02） | 主代理唯一写者 |
| AST-P-06 | `N0_LEGACY_AUDIT_REPORT.md` | N0 审计报告 | COMPLETED | 审计 |
| AST-P-07 | `N0_ASSET_CLASSIFICATION.md` | Legacy 五类资产分类（27 项） | COMPLETED（计数/编号冲突 C-01/C-03） | 审计 |
| AST-P-08 | `N0_TECHNICAL_RISK_REGISTER.md` | Health 风险 D1–D14 + Schema 缺陷 S1–S15 | COMPLETED | 审计 |
| AST-P-09 | `N0_PRODUCT_GAP_ANALYSIS.md` | 产品差距 + 三概念核查 | COMPLETED | 产品 |
| AST-P-10 | `N0_NEXT_ARCHITECTURE_PROPOSAL.md` | Next 架构提案（非基线） | COMPLETED（提案） | 架构 |
| AST-P-11 | `N0_DECISIONS_REQUIRED.md` | 待决策 D-01…D-10 | COMPLETED（待用户） | 主代理 |
| AST-P-12 | `LOREGRAPH_NEXT_STARTUP_PACKAGE.zip` | 原始启动包（4 文件） | COMPLETED | 归档 |
| AST-P-13 | `HARNESS_CAPABILITY_AUDIT.md` | Phase A 能力审计（证据源） | COMPLETED | Harness |
| AST-P-14 | `HARNESS_CONFIGURATION_PLAN.md` | Phase A 配置方案（待批准） | COMPLETED（待批准） | Harness |
| AST-P-15 | `HARNESS_INVENTORY_REPORT.md` | 本报告：三项清点索引 | COMPLETED | Harness |

### 1.3 环境与工具资产（AST-E）

| ID | 资产 | 值 | 状态 | 备注 |
|---|---|---|---|---|
| AST-E-01 | 项目工作区 | `D:\loregraph-next`；`main`，unborn HEAD，15 未跟踪 | COMPLETED | V-02 待状态刷新 |
| AST-E-02 | Legacy 仓库（只读） | `D:\loregraph-pipeline-phase6-review\loregraph-pipeline`，`main@8f6f316`，3,052 文件，4 未跟踪 | COMPLETED | 只读；命令级 safe.directory |
| AST-E-03 | Git | 2.55.0.windows.5 | COMPLETED | — |
| AST-E-04 | PostgreSQL 客户端/服务 | psql 18.6；服务 `postgresql-x64-18` 运行中 | COMPLETED（未连接） | 禁止未经批准连接 |
| AST-E-05 | Python | 3.14.7 + pip 26.2.1；**pytest 未安装** | PARTIAL / V-06 | HD-05 待决策 |
| AST-E-06 | Node | v26.13.0（`D:\New Folder\node.exe`） | COMPLETED | — |
| AST-E-07 | PowerShell | 5.1（运行时 `pwsh` 实际版本） | COMPLETED | 脚本需 5.1 兼容 |
| AST-E-08 | npm / pnpm | 未验证（执行策略/崩溃干扰） | UNVERIFIED | V-06 |

### 1.4 证据资产（AST-V）

| ID | 资产 | 位置 | 状态 |
|---|---|---|---|
| AST-V-01 | 本次会话日志 | `%DSH_HOME%\sessions\--D-loregraph-next--\<session>\session.v4.jsonl.zstd` | COMPLETED（路径实测） |
| AST-V-02 | 子代理会话日志 | 同目录 3 个 `<subagent-id>` 持久会话 | COMPLETED |
| AST-V-03 | 审计证据账本（E1–E14） | 审计 §7 | COMPLETED |
| AST-V-04 | N0 审计证据索引 | `N0_LEGACY_AUDIT_REPORT.md` §6.1 | COMPLETED |
| AST-V-05 | 项目证据目录 | `evidence/`（**不存在**） | MISSING（Phase F/H 建立） |

### 1.5 Legacy 资产索引（AST-L，不重复分类内容）

`N0_ASSET_CLASSIFICATION.md` 的 27 项资产按 ID 索引如下（细节、证据、风险见原文）：

| 分类 | ID 区间 | 数量 | 状态 |
|---|---|---|---|
| REUSE | R-01…R-06 | 6 | COMPLETED |
| ADAPT | A-01…A-09 | 9 | COMPLETED |
| REIMPLEMENT | I-01…I-05 | 5 | COMPLETED |
| DEPRECATE | D-01…D-06（建议改 `DEP-01…DEP-06`） | 6（总览误写 4 → C-03） | CONFLICT |
| MIGRATE | M-01 | 1 | COMPLETED（数据存在性 UNKNOWN） |

> Legacy 资产只用于审计/经验提取/分类；**不得转成 Next 任务**。迁移方案（M-01）待 D-06 裁决后再议。

### 1.6 缺失资产（AST-M）

| ID | 缺失资产 | 影响 | 计划阶段 |
|---|---|---|---|
| AST-M-01 | 当前「Harness 工程能力配置任务书」文件 | 任务来源不可追溯（仅会话） | 建议立即落盘（§5 Q3） |
| AST-M-02 | `AGENTS.md` | Agent 无项目根契约 | Phase B |
| AST-M-03 | `DECISIONS.md`（ADR 台账） | 决策分散 | Phase B |
| AST-M-04 | `TASKS.md`（任务台账） | 任务分散（本报告为种子） | Phase B |
| AST-M-05 | `ARCHITECTURE.md`（稳定基线） | 仅有草案/提案 | Phase B |
| AST-M-06 | `ENGINEERING_RULES.md` | 工程规则未成文 | Phase B |
| AST-M-07 | `SECURITY_RULES.md` | 安全规则未成文 | Phase B |
| AST-M-08 | `SKILLS_CATALOG.md` | Skills 无目录 | Phase C |
| AST-M-09 | `.dsh/skills/`（15 个 Skill） | 无项目技能 | Phase C/G |
| AST-M-10 | `MCP_DESIGN.md` | 无 MCP 设计/边界 | Phase E |
| AST-M-11 | `AGENT_ROLES.md` + `.agents/roles/` | 角色仅存在于本报告/方案 | Phase D |
| AST-M-12 | `PERMISSION_MATRIX.md` | 权限矩阵仅草案 | Phase D |
| AST-M-13 | `QUALITY_GATES.md` + `scripts/harness/` | 无门禁实现 | Phase F |
| AST-M-14 | `evidence/` | 无项目级证据落盘 | Phase F/H |
| AST-M-15 | `HARNESS_SETUP_ACCEPTANCE.md` | 无最终验收记录 | Phase H |
| AST-M-16 | ID 命名空间登记 | 冲突已发生（C-01/C-08） | Phase B（本报告 §3.5 为草案） |
| AST-M-17 | 业务代码/测试/CI/迁移 | N1 前不应存在 | N3–N6 |
| AST-M-18 | 产品/领域文档 | N1 交付 | N1 |

### 1.7 资产统计与维护规则

- 统计：Harness 24 + 项目文档 15 + 环境 8 + 证据 5 + 缺失 18 + Legacy 索引 1 组（27 项明细另册）≈ **71 项登记**。
- 维护触发：① 每阶段结束；② 任何 profile/插件/MCP/Hook/Git 配置变更；③ DSH 应用升级；④ 新增/删除项目文档；⑤ 用户批准新决策。
- 维护者：Harness（主代理）；Legacy 资产由审计角色只读维护；状态行以 `PROJECT_STATE.md` 为准（本表只登记资产身份，不复制进度）。

---

## 2. 任务清单（Task Inventory）

> 任务来源：Master Plan §2、旧任务书 §4–§5、N0 六份文档、Phase A 方案 §4/§11、本次会话指令。状态语言统一：`DONE / WAITING_USER / PLANNED / BLOCKED`。

### 2.1 已完成（T-DONE）

| ID | 任务 | 产出/证据 | 状态 |
|---|---|---|---|
| T-DONE-01 | N0-A 接管与环境盘点 | 审计 §2；`PROJECT_STATE` §2 | DONE |
| T-DONE-02 | N0-B 只读源码/文档审计 | `N0_LEGACY_AUDIT_REPORT.md` | DONE |
| T-DONE-03 | N0-C 历史风险核验 | `N0_TECHNICAL_RISK_REGISTER.md` | DONE |
| T-DONE-04 | N0-D 资产分类与产品差距 | `N0_ASSET_CLASSIFICATION.md`、`N0_PRODUCT_GAP_ANALYSIS.md` | DONE |
| T-DONE-05 | N0-E 新项目建议 | `N0_NEXT_ARCHITECTURE_PROPOSAL.md`、`N0_DECISIONS_REQUIRED.md` | DONE |
| T-DONE-06 | N0 七份交付物建立 | `PROJECT_STATE` §5 | DONE |
| T-DONE-07 | 工作区与 `git init -b main` | AD-01/AD-02；`main` unborn | DONE |
| T-DONE-08 | Phase A Harness 能力盘点（含探针 E1–E14） | `HARNESS_CAPABILITY_AUDIT.md` | DONE |
| T-DONE-09 | Phase A 配置方案与批准清单 | `HARNESS_CONFIGURATION_PLAN.md` §11 | DONE |
| T-DONE-10 | 3 份并行只读子审计（Hooks/MCP/Agents） | 审计各节与本次会话记录 | DONE |
| T-DONE-11 | ID 冲突修复（方案 `D-`→`HD-`、`R`→`HR-`） | 方案 §14 | DONE（本次） |
| T-DONE-12 | 三项清点（本报告） | 本文件 | DONE（本次） |

### 2.2 等待用户（T-WAIT）

| ID | 事项 | 阻塞范围 | 来源 | 状态 |
|---|---|---|---|---|
| T-WAIT-01 | 审阅/验收 N0 七份交付物 | N1 启动 | `PROJECT_STATE` §8–§9 | WAITING_USER |
| T-WAIT-02 | 产品/架构决策 D-01…D-10（P0 5 项 / P1 3 项 / P2 2 项） | N1（P0）→ N2/N3（P1/P2） | `N0_DECISIONS_REQUIRED.md` | WAITING_USER |
| T-WAIT-03 | AD-07 是否批准启动 N1 | N1 | `PROJECT_STATE` §8 | WAITING_USER |
| T-WAIT-04 | AD-06/AD-08 首次提交范围与时机 | 首次 commit | `PROJECT_STATE` §4/§8 | WAITING_USER |
| T-WAIT-05 | Harness 决策 HD-01…HD-12（已从 D- 改名） | Phase B–H | 方案 §12 | WAITING_USER |
| T-WAIT-06 | 批准项 AP-01…AP-16（按阶段） | 对应阶段执行 | 方案 §11 | WAITING_USER |
| T-WAIT-07 | 批准 Phase A → 进入 Phase B | Phase B | 方案 §13 | WAITING_USER |
| T-WAIT-08 | 审阅本三项清点报告与编号规范 | 后续文档基线 | 本报告 §5 | WAITING_USER |

### 2.3 已规划未启动（T-PLAN）

| ID | 任务 | 依赖 | 产出 | 状态 |
|---|---|---|---|---|
| T-PLAN-HB-01 | 创建 7 份项目规则文档 | T-WAIT-07 + AP-01/02 | `AGENTS.md` 等 | PLANNED |
| T-PLAN-HB-02 | 更新 `PROJECT_STATE` Harness Track（V-01/V-02） | AP-01 | 状态刷新 | PLANNED |
| T-PLAN-HB-03 | 验证 AGENTS.md 注入与状态唯一性 | HB-01 | 验证记录 | PLANNED |
| T-PLAN-HC-01 | 创建 8 个 P0 Skills + `SKILLS_CATALOG.md` | HB-01（HD-01） | 8×`SKILL.md` | PLANNED |
| T-PLAN-HC-02 | 验证全部 Skill 可加载（重建 V-04） | HC-01 | 加载证据 | PLANNED |
| T-PLAN-HD-01 | 创建 `AGENT_ROLES.md` + 7 个角色契约 | HB-01 | 角色文档 | PLANNED |
| T-PLAN-HD-02 | 创建 `PERMISSION_MATRIX.md` | HB-01 + HD-07 | 权限矩阵 | PLANNED |
| T-PLAN-HD-03 | 角色演练（2 teammates：Architect+QA） | AP-04 | 演练证据 | PLANNED |
| T-PLAN-HE-01 | 编写 `MCP_DESIGN.md`（默认 0 安装） | HD-03 | 设计文档 | PLANNED |
| T-PLAN-HE-02 | （可选）安装只读 MCP | AP-06 + HD-03 | 安装与回滚记录 | PLANNED |
| T-PLAN-HF-01 | 编写 `QUALITY_GATES.md` + `scripts/harness/` | HB/HC/HD | 门禁脚本 | PLANNED |
| T-PLAN-HF-02 | 建立 `evidence/` 规范与完成门禁脚本 | HB-01 | 证据模板 | PLANNED |
| T-PLAN-HF-03 | （可选）预处理/`psql` 包装脚本 | HD-02 | 包装脚本 | PLANNED |
| T-PLAN-HF-04 | （可选）Hook 桥接或自定义门禁插件 | AP-08 + HD-02 | 安装记录 | PLANNED |
| T-PLAN-HF-05 | 门禁负向测试（Legacy 写、未批准 commit、生产 psql、越界写） | HF-01/03 | 负向测试证据 | PLANNED |
| T-PLAN-HG-01 | 创建 7 个 LoreGraph 领域 Skills | HC-01 | 7×`SKILL.md` | PLANNED |
| T-PLAN-HG-02 | 用真实小样本走通 2 个领域 Skill | HG-01 | 样本证据 | PLANNED |
| T-PLAN-HH-01 | `HARNESS_SETUP_ACCEPTANCE.md` 全量验收 | 全部 | 验收表 | PLANNED |
| T-PLAN-N1 | 产品定义与领域模型 | AD-07 + D-01…D-05 | N1 文档 | PLANNED |
| T-PLAN-N1.5 | 概念压力测试（建议新增，待 D-09） | N1 草案 | 3 段文本建模 | PLANNED |
| T-PLAN-N2 | 总体架构与技术设计（含 ADR-001…009） | N1 + D-01…D-05 | 架构基线 | PLANNED |
| T-PLAN-N3 | 工程骨架/迁移/测试/CI | N2 + D-10 + 测试库 | 可构建空骨架 | PLANNED |
| T-PLAN-N4 | 核心知识构建流水线 | N2/N3 | 端到端样本 | PLANNED |
| T-PLAN-N5 | 增量与叙事理解 | N4 + D-07 | 跨章节验收 | PLANNED |
| T-PLAN-N6 | Wiki 与产品化 | N5 | 产品级验收 | PLANNED |

### 2.4 阻塞与依赖（T-BLK）

| ID | 阻塞 | 影响任务 | 解除条件 | 状态 |
|---|---|---|---|---|
| T-BLK-01 | 无隔离测试数据库与凭据 | HE/HH/N3、DB 相关 | 用户提供（AP-07/HD-04） | BLOCKED |
| T-BLK-02 | pytest 未安装 | 任何测试证据（HF/HH/N3） | AP-10 + HD-05 | BLOCKED |
| T-BLK-03 | npm/pnpm 可用性未验证 | 前端/JS 工具链（非当前阶段） | V-06 复核 | UNVERIFIED |
| T-BLK-04 | Legacy 库内容 UNKNOWN | D-06 迁移决策 | 批准后只读检查 | BLOCKED（决策依赖） |
| T-BLK-05 | profile 级安装需用户 UI/批准 | Hook/MCP 任何安装 | AP-06/AP-08 | BLOCKED |
| T-BLK-06 | `PROJECT_STATE` 状态过期（B-01/文件数） | 状态可信度 | AP-01 | BLOCKED（待批） |
| T-BLK-07 | N0 P0 决策未裁决 | N1 及后续 | T-WAIT-02/03 | BLOCKED |
| T-BLK-08 | 无统一任务台账 | 任务跟踪 | 本报告 + Phase B `TASKS.md` | PARTIAL（本次缓解） |

### 2.5 依赖图（文字）

```text
N0 ──(用户验收 T-WAIT-01/02/03)──▶ N1 ──▶ N1.5?(D-09) ──▶ N2 ──▶ N3 ──▶ N4 ──▶ N5 ──▶ N6
                                   │
Phase A ──(T-WAIT-07)──▶ HB ──▶ HC ──▶ HD ──┬──▶ HE
                                   │          ├──▶ HF（依赖 HB/HC/HD）
                                   │          └──▶ HG（依赖 HC）
                                   └──────────────▶ HH（依赖全部）
关键前置：D-01…D-05 → N1/N2；D-10 → N3；T-BLK-01 → DB 验收；T-BLK-02 → 测试证据
```

### 2.6 任务清单缺口

- 无 `TASKS.md`（Phase B 建立）；当前以本报告 §2 为唯一汇总。
- 无任务级「输入/输出/依赖/验收/证据」统一模板落地（方案 §6 有模板草案）。
- 无工时/优先级统一字段；N0 工作包（N0-A…E）与 Harness 阶段（Phase A–H）命名空间重叠（C-08）。

---

## 3. 规则清单（Rules Inventory）

### 3.1 规则来源与效力层级

| 层级 | 来源 | 效力 | 是否已落盘 |
|---|---|---|---|
| L0 | 用户最新明确指令/批准 | 最高 | 会话 + `PROJECT_STATE` 已批准记录 |
| L1 | `LOREGRAPH_NEXT_MASTER_PLAN.md` §0/§3 | 产品与治理基线 | ✅ |
| L2 | 已批准 ADR/决策（AD-xx；未来 `DECISIONS.md`） | 决策级 | 部分（AD-01…AD-06） |
| L3 | `PROJECT_STATE.md` 状态事实 | 状态唯一权威 | ✅（待刷新） |
| L4 | 任务书/配置方案/本报告 | 执行安排 | ✅（方案/本报告待批准） |
| L5 | Harness 运行时规则（沙箱/审批/先读后写/子代理 never） | 机器强制（部分） | 由 DSH 实现 |
| L6 | `AGENTS.md` + Skills（待建） | 代理行为约束 | ❌ 缺失 |

### 3.2 规则条目（RUL）

> 强制力：`M`=机器强制 ｜ `P`=流程/评审 ｜ `R`=仅记录/提示。`状态`：ACTIVE / PARTIAL / UNVERIFIED。

**Legacy 隔离**

| ID | 规则 | 来源 | 强制力 | 状态 |
|---|---|---|---|---|
| RUL-LEG-01 | Legacy 仅作历史/证据来源，不是 Next 路线图或前置阶段 | Master §0.1；任务书 §3 | R | ACTIVE |
| RUL-LEG-02 | 不在 Legacy 实现功能、不写文件、不改数据库/迁移 | Master §6.1；任务书 §3；方案 §1.3 | M（写围栏部分）+ P | ACTIVE |
| RUL-LEG-03 | 旧资产必须五类分类且给证据/理由/风险 | 任务书 §3；N0 资产文档 | P | ACTIVE（计数冲突 C-03） |
| RUL-LEG-04 | Legacy 审计代理只读；未经单独批准不得写 | 任务书 §6；Master §6.1 | P | ACTIVE |

**决策与审批**

| ID | 规则 | 来源 | 强制力 | 状态 |
|---|---|---|---|---|
| RUL-APR-01 | 用户是产品负责人与最终审批者 | Master §0.2 | P | ACTIVE |
| RUL-APR-02 | L1 自主 / L2 先分析 / L3 必须事先批准 | Master §5；任务书 §7 | P | ACTIVE |
| RUL-APR-03 | 删除/覆盖/DB 重置/迁移/生产/部署/推送/不可逆操作必须批准 | Master §5/§6；任务书 §7；方案 AP | P | ACTIVE |
| RUL-APR-04 | 提问必须含事实/未知/选项/代价/推荐/延迟影响；不重复问已批准事项 | Master §5 | P | ACTIVE |

**状态与权威**

| ID | 规则 | 来源 | 强制力 | 状态 |
|---|---|---|---|---|
| RUL-STA-01 | `PROJECT_STATE` 是唯一状态权威；其他文档不得复制进度状态 | Master §8；`PROJECT_STATE` 头；方案 §1.1 | P | ACTIVE（文档权威层级表述待澄清 C-06） |
| RUL-STA-02 | 仅主代理写项目状态；子代理只提案 | Master §8；方案 §1.7 | P | ACTIVE |
| RUL-STA-03 | 状态变更必须挂证据，不得凭印象 | Master §8；任务书 §9 | P | ACTIVE |
| RUL-STA-04 | 阶段完成需明确证据 + 用户验收，不以文档/代码存在判定 | Master §2/§7；任务书 §4.4 | P | ACTIVE |

**事实与证据**

| ID | 规则 | 来源 | 强制力 | 状态 |
|---|---|---|---|---|
| RUL-EVI-01 | 事实/提案/计划分开；未知=UNKNOWN、未跑=NOT_RUN、未验收=NOT_ACCEPTED | Master §0.3/§7；任务书 §9 | P | ACTIVE |
| RUL-EVI-02 | 测试记录含命令/环境/DB/时间/输出/通过数/commit；无证据不称通过 | Master §7；任务书 §9 | P | ACTIVE（B-02 未执行测试） |
| RUL-EVI-03 | Mock ≠ 真实 DB 验收；不得删测试/降断言/隐藏失败 | Master §7；N0 建议 §5 | P | ACTIVE |
| RUL-EVI-04 | 历史 PASS 不得表述为当前通过 | 任务书 §4.3；审计 §4.4 | P | ACTIVE |

**领域模型**

| ID | 规则 | 来源 | 强制力 | 状态 |
|---|---|---|---|---|
| RUL-DOM-01 | Event / Narrative Unit / Reader Knowledge State 必须分离，不得合并为同一对象 | Master §1.2；架构草案 §5.2；产品差距 §4 | P | ACTIVE |
| RUL-DOM-02 | 故事时间 ≠ 叙述顺序；读者相信 ≠ 世界事实 | Master §1.2；系统架构 §5.4/§5.5 | P | ACTIVE |
| RUL-DOM-03 | 模型输出是候选知识，不得未经证据与治理成为权威事实 | Master §1.3；产品差距 §5 | P | ACTIVE |
| RUL-DOM-04 | 派生视图不得成为第二套权威事实库 | Master §1.3；任务书 N6 | P | ACTIVE |
| RUL-DOM-05 | 已批准 Blueprint/架构不得被静默修改 | Master §1.3 | P | ACTIVE |

**文件与环境**

| ID | 规则 | 来源 | 强制力 | 状态 |
|---|---|---|---|---|
| RUL-FIL-01 | 使用独立仓库/工作区/配置；不覆盖用户未提交修改 | Master §6.2；任务书 §8 | M（写围栏）+ P | ACTIVE |
| RUL-FIL-02 | 开工前记录 cwd/分支/HEAD/`git status` | Master §6.2；任务书 §8 | P | ACTIVE |
| RUL-FIL-03 | 子代理必须声明可读/可改/禁止范围；同一核心文件单写者 | Master §4.2/§4.3；任务书 §6 | P | ACTIVE（无原生强制，审计 §4.3） |
| RUL-FIL-04 | 批量覆盖/删除必须批准 | Master §5；方案 AP-12 | P | ACTIVE |

**Git**

| ID | 规则 | 来源 | 强制力 | 状态 |
|---|---|---|---|---|
| RUL-GIT-01 | 首次提交未获授权前不 commit（AD-02） | `PROJECT_STATE` §4 | P | ACTIVE（与 AP-11 待协调 C-07） |
| RUL-GIT-02 | commit/push/tag/部署必须明确授权；不得 reset/丢弃工作 | Master §6.4；任务书 §8 | P | ACTIVE |
| RUL-GIT-03 | 默认不推送、不部署、不发布 | 任务书 §8 | P | ACTIVE |
| RUL-GIT-04 | Legacy Git 仅只读；优先命令级 `safe.directory`，不写全局配置 | 方案 AP-13；本次实测 V-01 | P | ACTIVE |

**数据库与秘密**

| ID | 规则 | 来源 | 强制力 | 状态 |
|---|---|---|---|---|
| RUL-DB-01 | 数据库操作前确认库名/环境/角色/持久性/隔离/备份/回滚 | Master §6.3；任务书 §8 | P | ACTIVE |
| RUL-DB-02 | 测试库必须与原始/生产隔离；不得指向生产 | 任务书 §8；方案 §7 | P | ACTIVE |
| RUL-DB-03 | 未确认目标的 SQL/迁移/清理不得执行；N0 不执行 DB 写 | Master §6.3；任务书 §8 | P | ACTIVE |
| RUL-DB-04 | 不输出密钥/密码/令牌/连接串秘密值；不把秘密写入项目/日志 | 任务书 §8；方案 §7 | P | ACTIVE |

**Agent 治理**

| ID | 规则 | 来源 | 强制力 | 状态 |
|---|---|---|---|---|
| RUL-AGE-01 | 子代理最小权限、最小文件范围；不得自批高风险操作 | Master §4.3；方案 §1.6 | M（子代理审批 never）+ P | ACTIVE |
| RUL-AGE-02 | 子代理不得改项目总纲/已批准 ADR/产品范围 | Master §4.3 | P | ACTIVE |
| RUL-AGE-03 | 子代理结论由主代理审核后进入权威状态；结构化交接 | Master §4.3/§8；方案 §6 | P | ACTIVE |
| RUL-AGE-04 | QA 必须独立验证，不得以作者自测作为验收 | 方案 §4 Phase D；本报告 | P | 规则已提出，未成文 |

**Harness 配置与安全**

| ID | 规则 | 来源 | 强制力 | 状态 |
|---|---|---|---|---|
| RUL-HAR-01 | 先设计后安装；MCP/插件/Hook 需设计 + 用户批准 + 回滚 | 方案 §1.5/§11 | P | ACTIVE（待批准） |
| RUL-HAR-02 | 不修改全局/profile 配置；不由 Agent 自行安装插件/MCP | 方案 AP；审计 §4.4 | M（工具未暴露）+ P | ACTIVE |
| RUL-HAR-03 | profile 级配置全工作区生效，必须防误伤 Legacy/其他工作区 | 审计 §8.9；方案 HR-01 | P | ACTIVE |
| RUL-HAR-04 | 网络/进程不受沙箱约束 → 外部服务/DB 访问靠规则与包装脚本 | 审计 §4.5/§4.10 | R | ACTIVE（未成文规则） |
| RUL-HAR-05 | 每阶段汇报 + 等待批准后才进入下一阶段 | 本次会话任务书 §10 | P | ACTIVE（方案 §4） |

**运行时强制规则（机器层，登记备查）**

| ID | 规则 | 来源 | 状态 |
|---|---|---|---|
| RUL-RT-01 | workspace-write：仅会话工作区 + 临时目录可写；写被拒显示 sandbox 标记 | 审计 §4.8（实测） | ACTIVE（M） |
| RUL-RT-02 | 读取不受文件沙箱限制 | 审计 §4.8（实测） | ACTIVE（M） |
| RUL-RT-03 | 审批仅在沙箱升权时触发；普通写入/命令不弹窗 | 审计 §4.7 | ACTIVE（M） |
| RUL-RT-04 | 写前须已读（`FS_NOT_OBSERVED`） | 审计 §4.5 | ACTIVE（M） |
| RUL-RT-05 | 子代理/Teammate 审批策略固定 `never`，不能申请升权 | 审计 §4.3 | ACTIVE（M） |
| RUL-RT-06 | 计划模式禁止修改类操作（本次未使用） | 运行时 | ACTIVE（M） |

### 3.3 冲突清单（CONFLICT）

| ID | 冲突 | 涉及文件 | 严重度 | 建议处理 |
|---|---|---|---|---|
| C-01 | `D-xx` 编号三重占用：产品决策 `D-01…D-10`、DEPRECATE 资产 `D-01…D-06`、方案决策 `D-01…D-12` | N0_DECISIONS / N0_ASSET / 方案 | HIGH | 方案已改 `HD-xx`（本次）；建议 N0 资产改 `DEP-xx`（AP-17） |
| C-02 | `R` 编号格式冲突：资产 `R-01…R-06` vs 方案风险 `R1…R12` | N0_ASSET / 方案 | LOW | 方案已改 `HR-01…HR-12`（本次）；格式规则见 §3.5 |
| C-03 | N0_ASSET 自身计数不一致：总览称 DEPRECATE=4、合计 25；正文列 D-01…D-06 共 6 项、实际 27 | N0_ASSET §1 vs §5/§7 | MEDIUM | 建议修正总览（AP-17），保留分类正文 |
| C-04 | B-01 状态过期：原称 Legacy `git status` 不可读；实测命令级 safe.directory 可读（4 未跟踪、0 已跟踪改动） | PROJECT_STATE §2/§6 vs 本次实测 | MEDIUM | AP-01 状态刷新（降级为「已绕行」） |
| C-05 | M-01 表述冲突：「无任何实际数据证据」 vs 「目标库数据存在性 UNKNOWN」 | N0_ASSET §6 vs N0_DECISIONS D-06 | MEDIUM | 区分「仓库内无数据产物」与「数据库内容未知」，成文澄清 |
| C-06 | 权威层级表述：Master §3 将 PROJECT_STATE 列第 4 层；PROJECT_STATE/方案称「唯一权威状态」 | Master §3 / PROJECT_STATE / 方案 §1.1 | LOW | 区分「状态事实权威」与「决策权威」，在 AGENTS.md 写明 |
| C-07 | AD-02「不创建首次提交」 vs 方案 AP-11「Phase B 后提交」 | PROJECT_STATE §4 / 方案 AP-11 | PENDING | 由 AD-08 裁决后生效，不视为现行冲突 |
| C-08 | 阶段命名重叠：Harness `Phase A–H`、N0 工作包 `N0-A…N0-E`、产品 `N0–N6` | 方案 / 任务书 / Master | MEDIUM | 建议 Harness 阶段统一前缀 `H-Phase A…H` 或 `HPA…HPH`（§3.5） |
| C-09 | 风险编号 `D1…D14`（无连字符）与决策 `D-01…D-10` 视觉相近 | N0 风险登记册 / N0 决策 | LOW | 命名空间规则登记，不要求改名 |
| C-10 | `PROJECT_STATE` 文件数 12 vs 当前 15 | PROJECT_STATE §2 vs git status | LOW | 随 AP-01 刷新（V-02） |
| C-11 | 任务书 §1 资料顺序未包含 `HARNESS_CAPABILITY_AUDIT`/`PLAN`/`INVENTORY` | 旧任务书 §1 | LOW | Phase B 的 `AGENTS.md` 更新阅读顺序 |
| C-12 | N0_ASSET DEPRECATE 引用「D-01…D-06」与决策编号同名，读者可能误跳转 | N0_ASSET §7 | LOW | 同 C-01 |

### 3.4 缺失规则（GAP-R）

| ID | 缺失规则 | 影响 | 建议落点 |
|---|---|---|---|
| GAP-R-01 | 当前 Harness 工程能力配置任务书未落盘 | 任务来源不可追溯 | 建议新增 `HARNESS_CONFIGURATION_TASKBOOK.md` 或并入 AGENTS.md 附录（Q3） |
| GAP-R-02 | 根 `AGENTS.md`（项目契约） | 无统一代理入口规则 | Phase B |
| GAP-R-03 | 工程规则（代码/测试/评审/提交纪律） | 实现阶段无标准 | Phase B `ENGINEERING_RULES.md` |
| GAP-R-04 | 安全规则（Legacy/DB/Git/网络/秘密/插件/MCP） | 安全要求分散 | Phase B `SECURITY_RULES.md` |
| GAP-R-05 | ADR 台账与决策流程 | 决策不可追溯 | Phase B `DECISIONS.md` |
| GAP-R-06 | 任务登记与完成门禁规则 | 无任务生命周期 | Phase B `TASKS.md` + Phase F |
| GAP-R-07 | ID 命名空间登记与命名规则 | 已发生冲突 | Phase B（本报告 §3.5 草案） |
| GAP-R-08 | 证据落盘/索引/保留规则 | 证据依赖会话日志 | Phase F |
| GAP-R-09 | 角色职责/权限矩阵/交接协议成文 | 仅方案草案 | Phase D |
| GAP-R-10 | 质量门禁 A–E 成文与负向测试规则 | 门禁未实现 | Phase F |
| GAP-R-11 | MCP/插件变更加入/撤销规则 | 仅方案提案 | Phase E |
| GAP-R-12 | 遥测/隐私/日志保留规则 | 产品遥测外发未成文 | Phase B/F（HD-08） |
| GAP-R-13 | Python/依赖基线规则（版本锁定/安装审批） | 与 D-10 冲突风险 | Phase B/N3 |
| GAP-R-14 | Git 远端/分支/首次提交规则 | AD-02/AD-08 未闭环 | Phase B |
| GAP-R-15 | 应急响应规则（越界/泄密/覆盖/门禁失败） | 无处置流程 | Phase B `SECURITY_RULES.md` |
| GAP-R-16 | profile 影响面与变更回滚规则成文 | 仅审计 §8 约束 | Phase B/F |
| GAP-R-17 | `AGENTS.local.md` 使用与提交约定 | 团队一致性风险 | Phase B（HD-10） |

### 3.5 ID 命名空间登记（建议，待用户认可）

| 命名空间 | 用途 | 当前占用 | 规范 | 冲突处理 |
|---|---|---|---|---|
| `AD-xx` | 已批准决策 | AD-01…AD-06 | 批准后不变 | 新增 AD-07… |
| `D-xx` | 产品/架构**待**决策 | D-01…D-10 | 决策唯一 | ⚠ 与 DEPRECATE 资产冲突 → 资产改用 `DEP-` |
| `DEP-xx` | Legacy DEPRECATE 资产 | （建议由 D-01…D-06 改） | 2 位 | 待 AP-17 |
| `R-xx`/`A-xx`/`I-xx`/`M-xx` | Legacy 资产分类 | 已占用 | 分类前缀 | 保持 |
| `D1…D14` | Legacy 技术风险（无连字符） | 已占用 | 无连字符 | 保持，与 `D-` 决策区分 |
| `AP-xx` | 用户批准操作清单 | AP-01…AP-16 | 2 位 | 新增 AP-17… |
| `HD-xx` | Harness 决策 | HD-01…HD-12 | 2 位 | 本次已改名 |
| `HR-xx` | Harness 风险 | HR-01…HR-12 | 2 位 | 本次已改名 |
| `T-xxx` | 任务登记（本报告） | T-DONE/WAIT/PLAN/BLK | 前缀+编号 | Phase B 迁移至 `TASKS.md` |
| `AST-xxx` | 资产登记（本报告） | AST-H/P/E/V/M/L | 前缀+编号 | 持续维护 |
| `RUL-xxx` | 规则条目（本报告） | RUL-* | 分组前缀 | Phase B 迁入规则文档 |
| `C-xx` / `GAP-R-xx` / `V-xx` | 冲突/缺口/待重验 | 本报告 | 2 位 | 持续维护 |
| Harness 阶段 | 工程能力配置阶段 | `Phase A–H` | 建议 `H-Phase A…H` | 待 C-08 决议 |

### 3.6 规则维护规则

- 每条规则必须有：ID、来源、适用范围、强制力、状态、负责人/落点文档。
- 规则冲突：先记录、不静默合并；影响产品/架构的冲突交由用户裁决。
- 阶段切换时复核：应删除的规则需写明理由与替代项；不得仅因阶段结束而静默失效。
- 规则状态与 `PROJECT_STATE.md` 解耦：规则清单只登记规则，不记录进度。

---

## 4. 三项清点交叉一致性

| 检查 | 结果 |
|---|---|
| 缺失资产 ↔ 规划任务 | 覆盖：AST-M-02…15 均有对应 T-PLAN；AST-M-01/16/17/18 分别对应 Q3、T-PLAN-HB/规则、N1 后、N1 |
| 缺失规则 ↔ 规划任务 | GAP-R-01…17 均有对应 Phase B/C/D/E/F 落点（GAP-R-13 部分依赖 D-10） |
| 已完成任务 ↔ 证据 | T-DONE-01…12 均有文件或运行态证据（T-DONE-10 证据在会话日志，可导出） |
| 未验证项 ↔ 后续动作 | V-01…V-09 均标注处理动作；无「未验证却标 COMPLETED」项 |
| 编号唯一性 | 方案命名空间已修正；N0 文档冲突待 AP-17 |
| 状态唯一源 | 本报告不复制进度状态；`PROJECT_STATE.md` 仍为唯一状态权威（C-06 待澄清语义） |

**统计**：资产登记 71 项；任务登记 53 项（DONE 12 / WAITING 8 / PLANNED 25 / BLOCKED 8）；规则 48 条；冲突 12 项；缺失规则 17 项；待重验 9 项。

---

## 5. 需要用户审核/决定（本次清点产生）

| # | 事项 | 建议 | 关联 |
|---|---|---|---|
| Q1 | 认可三项清点结构与登记方式（本报告 + 三份旧文件索引） | 认可后本报告作为长期索引维护 | §0.5 |
| Q2 | 批准 `PROJECT_STATE.md` 状态刷新（V-01/V-02/C-04/C-10） | Phase B 首个动作，走 AP-01 | §0.4 |
| Q3 | 是否将「Harness 工程能力配置任务书」落盘为项目文件（GAP-R-01） | 建议新建 `HARNESS_CONFIGURATION_TASKBOOK.md`，仅存档不重复本报告 | §1.6 |
| Q4 | 采纳 ID 命名空间方案（§3.5），含 N0 资产 `D-`→`DEP-` 改名（AP-17） | 采纳；改名仅动编号并加注说明 | §3.5/C-01 |
| Q5 | 澄清 C-05（MIGRATE 表述）与 C-06（权威层级语义） | 在 `AGENTS.md`/`DECISIONS.md` 成文时解决 | §3.3 |
| Q6 | Harness 阶段前缀是否改为 `H-Phase A…H`（C-08） | 建议是，避免与 N0-A…E 混淆 | §3.5 |
| Q7 | 是否接受「资产/任务/规则清单暂存本报告，Phase B 再迁移到 `TASKS.md`/规则文档」的两步走 | 建议接受；避免现在创建重复文件 | §0.5 |

> 本次不触发任何 AP-01/AP-17 的实际修改；上述均待用户批准后执行。

---

## 6. 文件关系与下一步

- 本报告 = **索引/登记层**；`HARNESS_CAPABILITY_AUDIT.md` = **证据层**；`HARNESS_CONFIGURATION_PLAN.md` = **执行方案层**；`PROJECT_STATE.md` = **状态权威层**；N0 文档 = **Legacy 与产品证据层**。四者不重复状态与证据。
- 下一步（待批准）：Phase B 首步执行 AP-01 状态刷新 → 创建 7 份规则文档 → 本报告 §2/§3 内容迁入 `TASKS.md` 与规则文档，并在本报告保留索引与历史。
- 本次未做：安装、配置修改、数据库连接、Legacy 写入、功能开发、Git 提交。

---

*报告结束。等待用户审核；审核通过后再进入下一阶段。*
