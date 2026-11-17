# PROJECT_STRUCTURE_ALIGNMENT — LoreGraph Next 目录结构映射与分阶段实施方案

| 项 | 值 |
|---|---|
| 文件性质 | **增量结构分析报告**：把用户建议的目标目录结构与现有目录、既有审计结论、既有配置方案逐项对照，给出映射与落地计划 |
| 版本 | v0.1（2026-10-31） |
| 方法 | 只读：列目录、读启动包四份文档、读 N0 六份与四份 Harness 报告、记录基线哈希、盘点既有相对链接。**未移动/重命名/删除任何文件；未建目录；未改代码；未改配置** |
| 唯一新增文件 | 本文件（`PROJECT_STRUCTURE_ALIGNMENT.md`） |
| 不覆盖声明 | 既有 16 份根文件全部未修改（基线哈希见 §9.1）；本报告不替代 `HARNESS_*` 与 N0 文档，只做结构层登记 |
| 状态词 | 沿用 `CONFIRMED`（本次实测）/`DOCUMENTED`（文档/源码）/`UNKNOWN`；结构动作状态用 `KEEP`/`MIGRATE`/`ARCHIVE`/`CREATE`/`DEFER`/`FORBID` |
| 边界 | 本次**只提交映射、分类、依赖风险与分阶段方案**。S1 及以后所有动作等待用户批准 |

---

## 0. 结论摘要（决策者先读）

1. **这确实是遗漏，且有明确出处。** `LOREGRAPH_NEXT_HARNESS_TASKBOOK.md` §4.2 **N0-E** 明确要求「新仓库与目录布局」，但 §4.3 的七份必交付物中没有单独文件，`N0_NEXT_ARCHITECTURE_PROPOSAL.md` 也没有目录布局章节（SE-03）。→ 本报告补上这项，作为 **N0-E 的补交件**，不重开 N0。
2. **现状极简：16 个根文件、0 个子目录（除 `.git`）。** 所以现在落结构成本最低，但也最容易"建一套空壳"。→ 原则：**内容驱动创建，不预建空目录**（Git 也不跟踪空目录）。
3. **用户目标结构的 4/5 可直接采纳，5 处必须按审计事实调整：**
   - `config/skills/` **不能**作为运行根（原生只认 `.dsh/skills` rank 100 / `.agents/skills` rank 200）→ 改为 `.dsh/skills/` 运行 + `config/skills/SKILLS_CATALOG.md` 登记；
   - `config/mcp/` 只能放**设计文档**（审计 §2/§4.2：无项目级 MCP 配置概念，MCP 仅 profile 级）；
   - `config/agents/` 与 `agents/roles/` 重复 → 保留 `agents/roles/`，取消 `config/agents/`；
   - 方案 §2 的根 `evidence/` 与目标 `artifacts/` 重复 → 统一为 `artifacts/evidence/<task-id>/`（需裁决，影响 Phase F 脚本路径）；
   - `archive/legacy/` **禁止**存放 Legacy 代码副本（Legacy 只读、不迁移；M-01 待 D-06）→ 改为 `archive/superseded/`（归档被取代的 Next 文档）。
4. **`agents/tasks/` 与 `docs/decisions/ADR/` 不能取代根 `TASKS.md`/`DECISIONS.md`。** 协议 §2/§9/§10 与方案 Phase B 都要求根级台账；建议 **根索引 + 目录明细** 的双层模式。
5. **`docs/operations/AGENT_PROTOCOL.md` 与根 `AGENTS.md` 会形成"双协议正文"**（协议继承载体必须留在根才能被原生发现）→ 建议该目标项改为"协议变更记录 + 指向根 `AGENTS.md` 的索引"，避免双源漂移。
6. **`src/`（7 模块）属 N3 产物，现在不建。** 它也与 `N0_NEXT_ARCHITECTURE_PROPOSAL.md` 提案的 11 模块不一致，而 N1/N2 未批准 → 记为 `PROVISIONAL`，N2 定稿、N3 落地。
7. **迁移必须先有 Git 首次提交。** 当前 `main` 是 unborn HEAD（无任何提交），文件移动/改名无版本回退能力；且批量移动需 `AP-12` 授权。→ 分阶段：**S1–S2 只新建不移动；S3 迁移以 AD-08/HD-06 首次提交为前置**。
8. **历史证据文件（N0 组 6 + Harness 组 4）默认原位保留。** 全仓只有 4 处 Markdown 相对链接（全在 `HARNESS_INVENTORY_REPORT.md`，SE-05），但移动会同时破坏"根路径"文本引用与哈希证据链 → 提供两条路线：**A 原位保留 + `FILE_MAP.md` 登记**（推荐）/ **B 授权"仅超链接更新"后迁移**。

---

## 1. 现状基线（实测）

### 1.1 当前根目录（SE-01，CONFIRMED）

```text
D:\loregraph-next\
├─ .git\                                  # main，unborn HEAD（无提交）
├─ PROJECT_STATE.md                        # 唯一状态权威（N0）
├─ LOREGRAPH_NEXT_MASTER_PLAN.md           # 权威层级 #2
├─ LOREGRAPH_NEXT_HARNESS_TASKBOOK.md      # 执行基线
├─ LOREGRAPH_SYSTEM_ARCHITECTURE.md        # 设计参考（草案）
├─ LOREGRAPH_OVERALL_ARCHITECTURE_DRAFT.md # 设计参考（草案）
├─ LOREGRAPH_NEXT_STARTUP_PACKAGE.zip      # 原始启动包（4 条目，SE-02）
├─ N0_LEGACY_AUDIT_REPORT.md
├─ N0_ASSET_CLASSIFICATION.md
├─ N0_TECHNICAL_RISK_REGISTER.md
├─ N0_PRODUCT_GAP_ANALYSIS.md
├─ N0_NEXT_ARCHITECTURE_PROPOSAL.md
├─ N0_DECISIONS_REQUIRED.md
├─ HARNESS_CAPABILITY_AUDIT.md
├─ HARNESS_CONFIGURATION_PLAN.md
├─ HARNESS_INVENTORY_REPORT.md
└─ HARNESS_PROTOCOL_ALIGNMENT.md           # 上一轮新增（协议对照）
```

- 文件数：**16**；目录数：**1**（`.git`）；未跟踪：**16**；暂存：**0**；remote：无。
- `README.md`、`AGENTS.md`、`TASKS.md`、`DECISIONS.md`、`ARCHITECTURE.md` 均**不存在**。

### 1.2 遗漏追溯（SE-02/SE-03，CONFIRMED）

| 检查 | 结果 |
|---|---|
| 启动包 zip 内容 | 仅 4 条目：Master Plan / System Architecture / Overall Architecture Draft / Harness Taskbook。**无结构规范文件** |
| 任务书是否要求目录布局 | §4.2 **N0-E** 要求「新仓库与目录布局」；§4.3 七项必交付中无独立结构文件 → 属**交付内容遗漏**，不是缺文件引用 |
| N0 架构提案是否含目录树 | §1–§9 无目录布局章节；§3 只有 11 个逻辑模块边界表 |
| 既有结构说明 | `HARNESS_CONFIGURATION_PLAN.md` §2 只有 **Harness 工程文件**结构（15 项），不是项目总体结构 |

### 1.3 既有链接与引用面（SE-05，CONFIRMED）

- 全仓 Markdown 相对链接仅 **4 处**，全部在 `HARNESS_INVENTORY_REPORT.md`（指向 `HARNESS_CAPABILITY_AUDIT.md`、`HARNESS_CONFIGURATION_PLAN.md`、`N0_ASSET_CLASSIFICATION.md`、`PROJECT_STATE.md`）。
- 其余均为**文件名文本引用**（反引号/表格），迁移后会"名字对不上路径"，但不会渲染成断链。
- 会话日志按 workspace 路径 `%DSH_HOME%\sessions\--D-loregraph-next--\` 存储；移动**项目内文件**不影响会话证据（审计 §4.9）。

---

## 2. 目标结构评估（逐项）

> 判定：`采纳`（照做）｜`调整`（按审计事实改名/换位）｜`延后`（本阶段不建，等批准）｜`删除`（与审计冲突或重复）｜`补充`（用户结构缺、但 Harness 必需）

| 目标项 | 判定 | 说明与依据 |
|---|---|---|
| `PROJECT_STATE.md` 根 | 采纳 | 协议 §2/§10、Master §8、方案 §1.1 均要求根级唯一权威；不可移入 docs/ |
| `README.md` 根 | 采纳（补充优先级最高） | 当前缺失；是结构落地后的导航入口 |
| `docs/product/` | 延后 | 内容属 N1 交付（AD-07 + D-01…D-05）；禁止建空壳 |
| `docs/architecture/` | 采纳（部分延后） | 可先迁入两份草案 + N0 提案；`DOMAIN_MODEL.md`/`DATA_ARCHITECTURE.md` 属 N2 → 延后 |
| `docs/decisions/ADR/` | 调整 | ADR 正文放此；**决策索引/批准记录仍为根 `DECISIONS.md`**（协议 §10、方案 Phase B）→ 双层 |
| `docs/plans/MASTER_PLAN.md` | 采纳 | 迁移后**正好**满足协议 §2 的 `MASTER_PLAN.md` 命名（缓解 PA-C-04） |
| `docs/plans/ROADMAP.md` | 延后/可选 | 内容与 Master Plan §2 重复；建议只在 N1 后做"索引视图"，避免双源 |
| `docs/operations/AGENT_PROTOCOL.md` | **调整（关键）** | 协议正文必须放根 `AGENTS.md`（原生发现）；此目标项改为 `PROTOCOL_CHANGELOG.md`（版本/变更/指向根索引），否则双源漂移 |
| `docs/operations/CONTEXT_HANDOFF.md` | 采纳（Phase B） | 协议 §11 十二字段交接模板 + 连续性检查清单（与 `HARNESS_PROTOCOL_ALIGNMENT.md` §5.2 一致，不另起模板） |
| `agents/roles/` | 采纳 | 取代方案 §2 的 `.agents/roles`（非原生，无运行时作用；`.agents/skills` 是另一个原生根，勿混） |
| `agents/tasks/` | 调整 | 单任务工作包明细；**根 `TASKS.md` 仍是台账索引**（协议/方案要求）→ 双层 |
| `agents/reports/` | 采纳 | 子代理完成报告（协议 §11 十二字段） |
| `config/agents/` | **删除** | 与 `agents/roles/` 语义重复 |
| `config/skills/` | **调整** | 运行根必须 `.dsh/skills/`（rank 100，热加载已验证，审计 §4.1）；`config/skills/` 仅放 `SKILLS_CATALOG.md` 登记 |
| `config/mcp/` | 调整 | 仅放 `MCP_DESIGN.md`；审计 §2/§4.2：**无项目级 MCP 配置概念**，且默认 0 安装 |
| `config/` 整体定位 | 补充说明 | 必须写 README：**`config/` 非 Harness 运行时配置**，仅为设计/登记；运行配置在 profile 级（改它需 AP-13） |
| `src/`（7 模块） | **延后** | N3 产物；且与 N0 提案 11 模块不一致、N2 未批准 → 见 §6 DS-C-08 |
| `tests/`（4 层） | 延后 | N3；`acceptance` 需真实隔离库（T-BLK-01） |
| `migrations/` | 延后 | N3；迁移工具与 schema 未定（D-10、N0 提案 §4.1） |
| `scripts/` | 采纳 | 与方案 §2 `scripts/harness/` 兼容 |
| `data/samples/` + `.gitkeep` | 调整 | 只放小体积、已授权、脱敏样本；大文件与环境配置不入库（需 `.gitignore`，见 DS-C-11） |
| `artifacts/audit/` | 采纳 | 承接 N0 组与 Harness 证据组（迁移策略见 §8 S3） |
| `artifacts/evaluation/` | 延后 | N1.5/N4/N5 |
| `artifacts/releases/` | 延后 | N6 |
| `archive/legacy/` | **删除/改名** | Legacy 只读、不迁移、不复制（RUL-LEG-02、M-01 待 D-06）→ 改 `archive/superseded/`（Next 旧文档） |
| 根 `TASKS.md`/`DECISIONS.md`/`BACKLOG.md`/`ENGINEERING_RULES.md`/`SECURITY_RULES.md` | 补充 | 方案 Phase B 已列，但用户结构未体现；协议 §2/§9/§10 依赖它们 |
| 根 `AGENTS.md` | 补充（必需） | 协议继承唯一载体，必须根级（见 `HARNESS_PROTOCOL_ALIGNMENT.md`） |
| 根 `FILE_MAP.md` | 补充 | 记录"旧路径 → 新路径"，保护历史报告引用与证据链 |
| 根 `.gitignore` | 补充 | 排除 `data/` 大文件、证据中的敏感输出、临时文件 |
| `.dsh/skills/` | 补充（必需） | 原生 Skill 根；隐藏目录，用户树未列出但运行必需 |

### 2.1 调整后的目标结构（推荐落地版）

> 标注：`[已有]` 现状文件；`[S1]`–`[S5]` 落地阶段；`[延后]` 需前置决策。

```text
D:\loregraph-next\
├─ .git\
├─ AGENTS.md                        [S1] 协议自动注入载体（必须根级）
├─ PROJECT_STATE.md                 [已有] 唯一状态权威
├─ README.md                        [S1] 导航 + 权威层级 + 目录说明
├─ FILE_MAP.md                      [S1] 旧→新路径映射（保护历史引用）
├─ .gitignore                       [S1]
├─ TASKS.md                         [S2/Phase B] 任务台账索引
├─ DECISIONS.md                     [S2/Phase B] 决策索引/批准记录
├─ BACKLOG.md                       [S2/Phase B] 协议 §9 持久 backlog
├─ ENGINEERING_RULES.md             [S2/Phase B]
├─ SECURITY_RULES.md                [S2/Phase B]
├─ docs\
│  ├─ product\                      [延后 N1] PRODUCT_VISION / REQUIREMENTS
│  ├─ architecture\
│  │  ├─ SYSTEM_ARCHITECTURE.md     [S3a ← 迁移草案；N2 后升为基线]
│  │  ├─ OVERALL_ARCHITECTURE_DRAFT.md [S3a ← 迁移]
│  │  ├─ N0_ARCHITECTURE_PROPOSAL.md  [S3b ← 迁移（提案态）]
│  │  ├─ DOMAIN_MODEL.md            [延后 N2]
│  │  └─ DATA_ARCHITECTURE.md       [延后 N2]
│  ├─ decisions\
│  │  ├─ PENDING_DECISIONS.md       [S3b ← N0_DECISIONS_REQUIRED.md]
│  │  └─ ADR\                       [S4 ← N2 ADR-001…]
│  ├─ plans\
│  │  ├─ MASTER_PLAN.md             [S3a ← 迁移]
│  │  ├─ HARNESS_CONFIGURATION_PLAN.md [S3b ← 迁移]
│  │  └─ ROADMAP.md                 [可选，N1 后]
│  └─ operations\
│     ├─ HARNESS_TASKBOOK.md        [S3a ← 迁移（后续 ARCHIVE）]
│     ├─ TECHNICAL_RISK_REGISTER.md [S3b ← 迁移（活文档）]
│     ├─ CONTEXT_HANDOFF.md         [S2/Phase B]
│     ├─ PROTOCOL_CHANGELOG.md      [S2] 原 AGENT_PROTOCOL 目标项调整（DS-C-11）
│     ├─ QUALITY_GATES.md           [S2/Phase F]
│     ├─ PERMISSION_MATRIX.md       [S2/Phase D]
│     └─ harness\                   [S3b] HARNESS_CAPABILITY_AUDIT / INVENTORY / PROTOCOL_ALIGNMENT
├─ .dsh\skills\<name>\SKILL.md      [S2/Phase C] 原生 Skill 根（15 个）
├─ agents\
│  ├─ roles\                        [S2/Phase D] 角色契约（含 AGENT_ROLES 索引）
│  ├─ tasks\                        [S2/Phase B/D] 单任务工作包
│  └─ reports\                      [S2/Phase D] 子代理完成报告
├─ config\                          [S2] 仅设计/登记，非运行时配置（README 声明）
│  ├─ skills\SKILLS_CATALOG.md      [S2/Phase C]
│  └─ mcp\MCP_DESIGN.md             [S2/Phase E]
├─ scripts\harness\*.ps1            [S2/Phase F]
├─ artifacts\
│  ├─ audit\                        [S3b] n0\ 与 harness\ 证据组
│  ├─ evidence\<task-id>\           [S2/Phase F] 取代方案根 evidence/
│  ├─ evaluation\                   [延后 N4/N5]
│  └─ releases\                     [延后 N6]
├─ src\                             [延后 N3] 模块名以 N2 批准为准
├─ tests\                           [延后 N3]
├─ migrations\                      [延后 N3]
├─ data\samples\                    [延后 N4，或先放已授权小样本]
└─ archive\
   ├─ startup_package\              [S3a ← 迁移 zip]
   └─ superseded\                   [S5] 被取代的 Next 文档（禁存 Legacy 代码）
```

---

## 3. 现有文件 → 目标映射表

> 动作：`KEEP` 原位不动｜`MIGRATE` 迁移｜`ARCHIVE` 归档｜`CREATE` 新建（本报告不执行）
> 批次：`S3a` = 非证据组（低风险，先做）；`S3b` = 证据/分析组（需引用更新或采用 FILE_MAP 路线）

| # | 现有文件 | 目标位置 | 动作 | 批次 | 迁移后需更新的引用 | 备注 |
|---|---|---|---|---|---|---|
| 1 | `PROJECT_STATE.md` | 根（不变） | **KEEP** | — | 无 | 协议/Master 要求根级；移入 docs 会破坏所有引用 |
| 2 | `LOREGRAPH_NEXT_MASTER_PLAN.md` | `docs/plans/MASTER_PLAN.md` | MIGRATE | S3a | `PROJECT_STATE` §3；各文档的"Master Plan"文本引用（名称级，可用 FILE_MAP 兜底） | 迁移后对齐协议 §2 命名 |
| 3 | `LOREGRAPH_SYSTEM_ARCHITECTURE.md` | `docs/architecture/SYSTEM_ARCHITECTURE.md` | MIGRATE | S3a | `PROJECT_STATE` §3；任务书 §1 阅读顺序 | 保留"草案"标注，N2 前不得称基线 |
| 4 | `LOREGRAPH_OVERALL_ARCHITECTURE_DRAFT.md` | `docs/architecture/OVERALL_ARCHITECTURE_DRAFT.md` | MIGRATE | S3a | 同上 | 同上 |
| 5 | `LOREGRAPH_NEXT_HARNESS_TASKBOOK.md` | `docs/operations/HARNESS_TASKBOOK.md` | MIGRATE | S3a | 任务书自身被 §1 引用；`HARNESS_*` 报告有文本引用 | 被协议/规则文档部分取代后 → `archive/superseded/` |
| 6 | `LOREGRAPH_NEXT_STARTUP_PACKAGE.zip` | `archive/startup_package/` | ARCHIVE | S3a | `PROJECT_STATE` §3 | 原样保存，不解压不改动 |
| 7 | `N0_LEGACY_AUDIT_REPORT.md` | `artifacts/audit/n0/` | MIGRATE | S3b | `PROJECT_STATE` §5；清点报告文本引用 | 证据文件：优先 FILE_MAP 路线 |
| 8 | `N0_ASSET_CLASSIFICATION.md` | `artifacts/audit/n0/` | MIGRATE | S3b | **`HARNESS_INVENTORY_REPORT.md` 有 1 处相对链接** | 同上（唯一硬链接断点之一） |
| 9 | `N0_PRODUCT_GAP_ANALYSIS.md` | `artifacts/audit/n0/` | MIGRATE | S3b | `PROJECT_STATE` §5 | 同上 |
| 10 | `N0_TECHNICAL_RISK_REGISTER.md` | `docs/operations/TECHNICAL_RISK_REGISTER.md` | MIGRATE | S3b | `PROJECT_STATE` §6；清点引用 | **活文档**（不是归档），后续持续维护 |
| 11 | `N0_NEXT_ARCHITECTURE_PROPOSAL.md` | `docs/architecture/N0_ARCHITECTURE_PROPOSAL.md` | MIGRATE | S3b | 清点引用 | 提案态；N2 的输入 |
| 12 | `N0_DECISIONS_REQUIRED.md` | `docs/decisions/PENDING_DECISIONS.md` | MIGRATE | S3b | `PROJECT_STATE` §8 | 裁决完毕的条目迁入根 `DECISIONS.md` |
| 13 | `HARNESS_CAPABILITY_AUDIT.md` | `artifacts/audit/harness/` | MIGRATE | S3b | 清点报告相对链接 ×1 | 证据层，§1–§8 不可改 |
| 14 | `HARNESS_CONFIGURATION_PLAN.md` | `docs/plans/HARNESS_CONFIGURATION_PLAN.md` | MIGRATE | S3b | 清点报告相对链接 ×1 | 执行方案层 |
| 15 | `HARNESS_INVENTORY_REPORT.md` | `docs/operations/harness/` | MIGRATE | S3b | 自身 4 处相对链接需改指向 | 或按路线 A 永久留根（见 §8 S3） |
| 16 | `HARNESS_PROTOCOL_ALIGNMENT.md` | `docs/operations/harness/` | MIGRATE | S3b | 无硬链接 | 协议对照层 |

**统计：** KEEP 1 ｜ MIGRATE–S3a 4 ｜ ARCHIVE–S3a 1 ｜ MIGRATE–S3b 10 ｜ 合计 **16**（与实测一致）。

### 3.1 本报告不创建、但结构需要的文件（后续阶段）

| 文件 | 阶段 | 前置批准 |
|---|---|---|
| `README.md`、`.gitignore`、`FILE_MAP.md` | **S1** | AP-02 延伸（建议 AP-18） |
| `AGENTS.md` | S1（另一条线） | PA-D-01…04（见 `HARNESS_PROTOCOL_ALIGNMENT.md`） |
| `TASKS.md`/`DECISIONS.md`/`BACKLOG.md`/`ENGINEERING_RULES.md`/`SECURITY_RULES.md`/`docs/operations/CONTEXT_HANDOFF.md`/`PROTOCOL_CHANGELOG.md` | S2（Phase B） | AP-01/AP-02 |
| `.dsh/skills/*`、`config/skills/SKILLS_CATALOG.md` | S2（Phase C） | AP-03、HD-01 |
| `agents/roles/*`、`agents/reports/*`、`docs/operations/PERMISSION_MATRIX.md` | S2（Phase D） | AP-05、HD-07 |
| `config/mcp/MCP_DESIGN.md` | S2（Phase E） | HD-03（默认 0 安装） |
| `scripts/harness/*`、`artifacts/evidence/`、`docs/operations/QUALITY_GATES.md` | S2（Phase F） | AP-08/AP-09（按需） |
| `docs/product/*`、`docs/architecture/DOMAIN_MODEL.md`、`DATA_ARCHITECTURE.md`、`docs/decisions/ADR/*` | S4（N1/N2） | AD-07、D-01…D-05 |
| `src/*`、`tests/*`、`migrations/*`、`data/*` | S5（N3） | N2 批准、D-09/D-10、T-BLK-01/02 |

---

## 4. 分类汇总（新建 / 迁移 / 保留 / 归档）

| 分类 | 数量 | 明细 |
|---|---|---|
| **保留（原位）** | 1 | `PROJECT_STATE.md` |
| **迁移（S3a 非证据）** | 4 | Master Plan、System Architecture、Overall Architecture Draft、Taskbook |
| **归档（S3a）** | 1 | 启动包 zip → `archive/startup_package/` |
| **迁移（S3b 证据/分析）** | 10 | N0 ×6、Harness ×4 |
| **新建（S1，本阶段可直接做）** | 3 | `README.md`、`FILE_MAP.md`、`.gitignore`（+ 另线 `AGENTS.md`） |
| **新建（S2 Phase B–F）** | ~30 | 见 §3.1 |
| **新建（S3）** | 2 | `docs/`、`artifacts/audit/{n0,harness}/`、`archive/{startup_package,superseded}/` |
| **延后（S4/S5）** | 3 组 | `docs/product`、`docs/architecture` 正文、`src/tests/migrations/data` |
| **禁止创建** | 3 | `config/agents/`、`archive/legacy/`（存 Legacy 副本）、任何空壳目录 |

---

## 5. 与既有方案 §2 的调和表（避免第二套结构）

> `HARNESS_CONFIGURATION_PLAN.md` §2 是**已提案的 Harness 工程文件结构**（15 项，待批准）。用户目标结构是**项目总体结构**。二者必须合流为一份。

| 方案 §2 目标 | 新结构落点 | 调整动作 |
|---|---|---|
| `AGENTS.md` | 根 `AGENTS.md` | 不变（必须根级） |
| `PROJECT_STATE.md` | 根 | 不变 |
| `ARCHITECTURE.md` | `docs/architecture/SYSTEM_ARCHITECTURE.md` | 改名并入（避免两份架构正文） |
| `DECISIONS.md` | 根索引 + `docs/decisions/ADR/` | 拆分（索引/正文） |
| `TASKS.md` | 根索引 + `agents/tasks/` | 拆分（台账/工作包） |
| `ENGINEERING_RULES.md`、`SECURITY_RULES.md` | 根 | 不变 |
| `HARNESS_CAPABILITY_AUDIT.md` | `artifacts/audit/harness/` | 迁移（S3b） |
| `HARNESS_CONFIGURATION_PLAN.md` | `docs/plans/` | 迁移（S3b） |
| `SKILLS_CATALOG.md` | `config/skills/SKILLS_CATALOG.md` | 换位 |
| `MCP_DESIGN.md` | `config/mcp/MCP_DESIGN.md` | 换位（仅设计） |
| `AGENT_ROLES.md` | `agents/roles/AGENT_ROLES.md`（索引） | 换位 |
| `QUALITY_GATES.md` | `docs/operations/QUALITY_GATES.md` | 换位 |
| `PERMISSION_MATRIX.md` | `docs/operations/PERMISSION_MATRIX.md` | 换位 |
| `HARNESS_SETUP_ACCEPTANCE.md` | `artifacts/audit/HARNESS_SETUP_ACCEPTANCE.md` | 换位 |
| `.dsh/skills/` | `.dsh/skills/` | 不变（原生根，不可改） |
| `.agents/roles/` | `agents/roles/` | **改**（方案 §2 的 `.agents/roles` 作废） |
| `scripts/harness/*.ps1` | `scripts/harness/` | 不变 |
| `evidence/<task-id>/` | `artifacts/evidence/<task-id>/` | **改**（需 DS-D-04 裁决） |
| `docs/`（N1 后按需） | `docs/`（按用户结构） | 细化 |

> 结论：**不新建第二套 Harness 结构**；方案 §2 以本表为唯一落点，后续在其文档中增量标注（需用户批准后由方案维护者更新，不由本报告代改）。

---

## 6. 冲突与调整清单（DS-C）

| ID | 冲突/风险点 | 事实依据 | 严重度 | 建议处理 |
|---|---|---|---|---|
| **DS-C-01** | `config/skills/` 不能作为 Skill 运行根 | 审计 §4.1：原生根 rank 100 `.dsh/skills`、200 `.agents/skills`，无 `config/skills`；自定义需改 profile `customSkillDirs`（AP-13） | HIGH | 运行根 `.dsh/skills/`；`config/skills/` 仅放 CATALOG |
| **DS-C-02** | `config/agents/` 与 `agents/roles/` 重复 | 审计 §4.3：无角色清单原生机制，两者都只是文档 | MEDIUM | 保留 `agents/roles/`，删除 `config/agents/` |
| **DS-C-03** | `agents/tasks/` 可能取代根 `TASKS.md` | 协议 §2/§9、方案 Phase B 要求根台账 | MEDIUM | 根索引 + 目录明细双层（DS-D-03） |
| **DS-C-04** | `docs/decisions/ADR/` 与根 `DECISIONS.md` 双源 | 协议 §10 要求 `DECISIONS.md`；ADR 需长正文 | MEDIUM | 根为索引/批准记录，ADR 目录为正文（DS-D-03） |
| **DS-C-05** | `artifacts/` 与方案根 `evidence/` 重复 | 方案 §9 用 `evidence/<task-id>/`；目标用 `artifacts/` | MEDIUM | 统一 `artifacts/evidence/`（DS-D-04），同步改 Phase F 脚本路径 |
| **DS-C-06** | `config/` 易被误解为"Harness 项目级配置" | 审计 §2/§4.2：**无项目级配置概念**；MCP/插件/Hook 均 profile 级 | HIGH | `config/` 仅设计/登记，README 显式声明；运行配置改动走 AP-13 |
| **DS-C-07** | `archive/legacy/` 诱导复制 Legacy | Legacy 只读、不迁移（RUL-LEG-02）；M-01 待 D-06 | HIGH | 删除该目标项；`archive/superseded/` 只收 Next 旧文档；Legacy 索引只留路径指针 |
| **DS-C-08** | `src/` 7 模块 ≠ N0 提案 11 模块，且 N2 未批准 | `N0_NEXT_ARCHITECTURE_PROPOSAL.md` §3；Master §2 N2/N3 | HIGH | `src/` 标 `PROVISIONAL`；N2 定稿、N3 创建；**现在不建空壳**（DS-D-08） |
| **DS-C-09** | `docs/operations/AGENT_PROTOCOL.md` 与根 `AGENTS.md` 双正文 | 协议继承必须根级（`HARNESS_PROTOCOL_ALIGNMENT.md` §3.2） | HIGH | 目标项改为 `PROTOCOL_CHANGELOG.md`（DS-D-02） |
| **DS-C-10** | `data/samples/` 体积/版权/脱敏 | 无既有样本授权记录；Git 仓库体积风险 | MEDIUM | 仅小样本（建议 ≤1 MB/文件、总量 ≤10 MB、已授权脱敏）；`.gitignore` 管大文件 |
| **DS-C-11** | 缺 `.gitignore` | 目前无提交，尚无影响，但一旦提交就会把证据输出/大文件带入 | MEDIUM | S1 创建（排除 `data/` 大文件、`artifacts/evidence/**/output/*.log` 等，按 HD-09 定） |
| **DS-C-12** | 空壳目录导致"看起来已完成"的假象 | Master §2"阶段完成不能仅凭文档/代码存在判定" | MEDIUM | 内容驱动创建；结构验收含"零空目录"检查 |
| **DS-C-13** | 迁移不可回滚 | `git rev-parse HEAD` 失败（无提交） | HIGH | S3 前置：AD-08/HD-06 首次提交 + 迁移前备份 |
| **DS-C-14** | 迁移破坏历史证据引用 | 4 处相对链接 + 大量文本文件名引用 + 哈希链 | MEDIUM | 路线 A（原位保留 + FILE_MAP）或路线 B（授权仅超链接更新）（DS-D-07） |

### 6.1 与协议继承方案的关系

- `AGENTS.md`（协议载体）**必须在根**，与本次结构调整无冲突；`HARNESS_PROTOCOL_ALIGNMENT.md` M1 与本报告 S1 可同批执行，但**各自独立批准**。
- 本报告不改变 `HARNESS_PROTOCOL_ALIGNMENT.md` 的任何结论；只补充"文件放哪里"。

---

## 7. 依赖、风险与阻断

### 7.1 阶段依赖（不可跳）

```text
S0 本报告（只读）
 └─▶ S1 根级导航文档（README/FILE_MAP/.gitignore）        [AP-02 延伸]
       └─▶ S2 Phase B 治理文档 + Phase C/D/E/F Harness 目录 [各 AP]
             ├─▶ S3 迁移（需 AD-08/HD-06 首次提交 + AP-12）  
             │     ├─ S3a 非证据组（4+1）
             │     └─ S3b 证据组（10，需 DS-D-07 路线）
             └─▶ S4 N1/N2 文档（AD-07 + D-01…D-05）
                   └─▶ S5 N3 工程骨架（N2 批准 + D-09/D-10 + T-BLK-01/02）
                         └─▶ S6 归档（superseded）
```

### 7.2 风险登记（DS-R）

| ID | 风险 | 影响 | 缓解 | 回滚 |
|---|---|---|---|---|
| DS-R-01 | 过早建空壳 → 架构被"目录名"锚定 | 与 N2 决策冲突 | 内容驱动；src/tests/migrations 延后；零空目录验收 | 删空目录（无内容） |
| DS-R-02 | 迁移后引用断裂 | 证据链/文档导航失效 | 路线 A（FILE_MAP）+ 组内同目录迁移 + 链接扫描 | 恢复原位（需先提交） |
| DS-R-03 | 无 Git 历史时移动文件 | 不可逆 | S3 前首次提交；迁移前复制备份 | 备份还原 |
| DS-R-04 | `config/` 被误认为运行时配置 | 有人去改 profile | README 显式声明 + 目录 README | 文档纠正 |
| DS-R-05 | `.dsh/skills` 与 `config/skills` 双源 | 技能漂移 | 单一运行根 + CATALOG 只登记 | 删除重复 |
| DS-R-06 | Legacy 被复制进 `archive/` | 违反 LEG-02/体积/版权 | 目录 README 禁止 + 审计检查 | 删除副本 |
| DS-R-07 | 迁移与 N1/N2 草案混淆 | 草案被当基线 | 保留原"草案/提案"标注，不随迁移升级状态 | 文件头状态标注 |
| DS-R-08 | S1 文档（README/FILE_MAP）与后续迁移不同步 | 导航过期 | FILE_MAP 每次迁移必须同批更新；验收检查 | 更新文档 |
| DS-R-09 | 批量移动触发 AP-12 | 审批缺失即违规 | 明确 S3 需 AP-12；分批 ≤10 文件 | 停止并回滚 |
| DS-R-10 | README 与 PROJECT_STATE 职责混淆 | 双源状态 | README 只导航不记状态；状态唯一 `PROJECT_STATE` | 文档纠正 |

---

## 8. 分阶段实施方案

> 每阶段：产出 → 前置批准 → 验证 → 回滚。**本次只执行 S0。**

### S0 — 结构对齐报告（本次）
- 产出：本文件。
- 变更：仅 1 个新文件，无移动、无目录创建。
- 验证：`git status --porcelain` 新增 1 项；§9.1 基线哈希未变。
- 状态：本次完成，等待批准。

### S1 — 根级导航文档（最小、低风险、纯新增）
- 产出：`README.md`、`FILE_MAP.md`（首版：登记 16 份现有文件与目标、状态"未迁移"）、`.gitignore`。
- 内容要点：
  - `README.md`：项目一句话定位 → 当前阶段（指向 `PROJECT_STATE`）→ 权威层级 → 目录说明（含"`config/` 非运行时配置"、`.dsh/skills` 原生根）→ 阅读顺序（转发协议 §2 的真实文件映射）→ 未落地事项。
  - `FILE_MAP.md`：表格（旧路径 / 新路径 / 状态 / 批次 / 需更新的引用）。
  - `.gitignore`：按 HD-09（证据是否提交）与 DS-C-10 定稿。
- 前置：AP-02 延伸（建议 AP-18）；不依赖 S3。
- 验证：`Test-Path` 3 文件；README 中每个相对链接 `Test-Path` 为真；`git status` 仅 3 项新增；不新增空目录。
- 回滚：删除 3 文件。

### S2 — 治理文档与 Harness 目录（沿用既有 Phase B–F）
- Phase B：根 `TASKS.md`/`DECISIONS.md`/`BACKLOG.md`/`ENGINEERING_RULES.md`/`SECURITY_RULES.md` + `docs/operations/CONTEXT_HANDOFF.md` + `docs/operations/PROTOCOL_CHANGELOG.md`；`agents/tasks/` 起步。
- Phase C：`.dsh/skills/`（15 个）+ `config/skills/SKILLS_CATALOG.md`；删除 `config/agents/` 概念（本就不建）。
- Phase D：`agents/roles/`（7 角色 + `AGENT_ROLES.md` 索引）+ `agents/reports/` + `docs/operations/PERMISSION_MATRIX.md`。
- Phase E：`config/mcp/MCP_DESIGN.md`（默认 0 安装）。
- Phase F：`scripts/harness/*.ps1`、`artifacts/evidence/` 规范、`docs/operations/QUALITY_GATES.md`。
- 前置：AP-01/02/03/05/08/09 按阶段；HD-01/02/03/07/09。
- 验证：逐项 `Test-Path`；Skill 加载探针（8 个 P0 抽样 3）；`git status` 与预期清单一致；零空目录。
- 回滚：按阶段删除目录/文件（各自 AP 已列）。

### S3 — 文档迁移（依赖首次提交与 AP-12）
- **S3 前置（硬条件）**：① 首次 Git 提交完成（AD-08/HD-06）；② 迁移前对 16 份文件做备份副本（`archive/_pre_migration_backup/` 或仓库外）；③ 用户批准迁移路线（DS-D-07）。
- S3a（非证据组，5 个文件）：Master Plan → `docs/plans/`；两份架构草案 → `docs/architecture/`；Taskbook → `docs/operations/`；zip → `archive/startup_package/`。
  - 附带更新：`PROJECT_STATE` §3（AP-01 一并）、`FILE_MAP.md`、README 链接。
- S3b（证据/分析组，10 个文件）：
  - 路线 A（推荐）：**原位保留**，仅在 `FILE_MAP.md` 登记"永久保留原因（证据链/哈希）"，并在 README 说明根目录保留的历史文件清单。**零断链、零哈希变化。**
  - 路线 B：迁移到 `artifacts/audit/{n0,harness}/`、`docs/operations/harness/` 等；需授权**仅超链接更新**（`HARNESS_INVENTORY_REPORT.md` 最多 4 处 + `PROJECT_STATE` 引用），并重算哈希登记；历史结论正文不改。
- 验证：`grep` 全仓相对链接后逐条 `Test-Path` → 0 断链（路线 A 天然满足）；`Get-FileHash` 与 §9.1 对比（路线 A 全等；路线 B 仅登记更新文件）；`git status --renames` 符合预期。
- 回滚：`git revert`/`git restore`（首次提交后可用）；备份还原。

### S4 — N1/N2 文档落位（延后）
- 产出：`docs/product/PRODUCT_VISION.md`、`REQUIREMENTS.md`；`docs/architecture/DOMAIN_MODEL.md`、`DATA_ARCHITECTURE.md`；`docs/decisions/ADR/ADR-001…`；可选 `ROADMAP.md`。
- 前置：AD-07（启动 N1）+ D-01…D-05 裁决 + N2 批准。
- 禁止：现在建占位文件。

### S5 — N3 工程骨架（延后）
- 产出：`src/`（模块名以 N2 批准为准）、`tests/{unit,integration,acceptance,fixtures}`、`migrations/`、`data/samples/`、CI。
- 前置：N2 批准 + D-09/D-10 + T-BLK-01/02（隔离库、pytest）。
- 验收：空骨架可复现构建/测试；DB 隔离验收（Master §2 N3 退出条件）。

### S6 — 归档（延后）
- `archive/superseded/`：被规则文档取代的 Taskbook 等；`archive/legacy/` **不建**（DS-C-07）。

---

## 9. 验证方法

### 9.1 基线（本次实测，迁移前后必须一致/可比）

`SHA256` 前 16 位：

| 文件 | 哈希 |
|---|---|
| `PROJECT_STATE.md` | `1D1E8C6A4D00F02C` |
| `LOREGRAPH_NEXT_MASTER_PLAN.md` | `6328276D07E312D5` |
| `LOREGRAPH_NEXT_HARNESS_TASKBOOK.md` | `52E45D34CF642420` |
| `LOREGRAPH_SYSTEM_ARCHITECTURE.md` | `BDED8652D4F066E2` |
| `LOREGRAPH_OVERALL_ARCHITECTURE_DRAFT.md` | `6800F0B3C9A76036` |
| `LOREGRAPH_NEXT_STARTUP_PACKAGE.zip` | `135590A18EE58A4D` |
| `N0_LEGACY_AUDIT_REPORT.md` | `46EEE00AD5E32403` |
| `N0_ASSET_CLASSIFICATION.md` | `1B5B38F488C45CEC` |
| `N0_TECHNICAL_RISK_REGISTER.md` | `13F5DECCEB6B7356` |
| `N0_PRODUCT_GAP_ANALYSIS.md` | `305DF4B082436427` |
| `N0_NEXT_ARCHITECTURE_PROPOSAL.md` | `B3F1B04424AA4A49` |
| `N0_DECISIONS_REQUIRED.md` | `7E98F90DA01FE0AE` |
| `HARNESS_CAPABILITY_AUDIT.md` | `8A3C14AA9DB8E573` |
| `HARNESS_CONFIGURATION_PLAN.md` | `462FA8D144D613D4` |
| `HARNESS_INVENTORY_REPORT.md` | `687E325B96B27795` |
| `HARNESS_PROTOCOL_ALIGNMENT.md` | `92164552D92BBCAA` |

### 9.2 每阶段通用验证命令

```powershell
# 1) 根目录白名单与零空目录
Get-ChildItem -Force D:\loregraph-next
Get-ChildItem D:\loregraph-next -Recurse -Directory -Force |
  Where-Object { -not (Get-ChildItem $_.FullName -Force) } |
  Select-Object FullName          # 期望：无输出（零空目录）

# 2) 变更面
git status --porcelain             # 期望：仅本阶段声明的文件/目录

# 3) 证据哈希（路线 A 迁移期望全等）
Get-FileHash *.md,*.zip -Algorithm SHA256

# 4) 链接完整性（逐文件解析相对链接并 Test-Path）
#    建议在 scripts/ 建立后固化为 check-links.ps1；当前可手工抽查

# 5) 原生机制回归
#    - AGENTS.md 注入：fresh 子代理探针（见 HARNESS_PROTOCOL_ALIGNMENT.md §7 V1）
#    - .dsh/skills 加载：skill 工具抽样加载 3 个
```

### 9.3 结构完成判据（S3 结束后）

1. 根目录只剩"白名单"：`AGENTS.md`、`PROJECT_STATE.md`、`README.md`、`FILE_MAP.md`、`.gitignore`、`TASKS.md`、`DECISIONS.md`、`BACKLOG.md`、`ENGINEERING_RULES.md`、`SECURITY_RULES.md` + 约定目录。
2. `FILE_MAP.md` 覆盖 16/16 现有文件的最终位置或"永久保留"理由。
3. 全仓相对链接 0 断链；历史证据文件哈希未变或变更已登记。
4. 零空目录；`src/tests/migrations` 尚不存在（N3 前）。
5. `config/` 目录 README 明确"非运行时配置"。
6. `.dsh/skills` 与 `agents/roles` 可被原生机制/派发流程实际使用（探针证据）。

---

## 10. 待用户批准事项（DS-D）

| ID | 事项 | 建议 | 关联 |
|---|---|---|---|
| **DS-D-01** | 认可"调整后的目标结构"（§2.1），含 5 处按审计事实的调整 | 采纳 | DS-C-01/02/05/06/07 |
| **DS-D-02** | `docs/operations/AGENT_PROTOCOL.md` 改为 `PROTOCOL_CHANGELOG.md`（协议正文唯一在根 `AGENTS.md`） | 采纳"索引+变更记录" | DS-C-09 |
| **DS-D-03** | 采用"根索引 + 目录明细"双层：`TASKS.md`/`DECISIONS.md` ↔ `agents/tasks/`/`docs/decisions/ADR/` | 采纳 | DS-C-03/04 |
| **DS-D-04** | 证据根位置：`artifacts/evidence/<task-id>/`（取代方案根 `evidence/`） | 采纳 `artifacts/evidence/`，并同步改 Phase F 脚本路径 | DS-C-05 |
| **DS-D-05** | 批准 **S1**（README + FILE_MAP + `.gitignore`，纯新增，不移动） | 采纳，登记 `AP-18` | 方案 AP-02 |
| **DS-D-06** | 批准首次 Git 提交（AD-08/HD-06），作为 S3 前置 | 建议批准（否则迁移不可回滚） | DS-C-13 |
| **DS-D-07** | 迁移路线：**A 证据组原位保留 + FILE_MAP**（推荐）／ B 授权"仅超链接更新"后迁移 | 采纳 A；B 留待后续 | DS-C-14 |
| **DS-D-08** | `src/` 7 模块延后到 N2/N3，不按当前命名预建 | 采纳（模块名以 N2 批准为准） | DS-C-08 |
| **DS-D-09** | 删除 `archive/legacy/` 目标项，改为 `archive/superseded/` | 采纳 | DS-C-07 |
| **DS-D-10** | `config/` 定位：设计/登记目录，无运行时效果（README 声明） | 采纳 | DS-C-06 |
| DS-D-11 | `data/samples/` 入库门槛（≤1 MB/文件、总量 ≤10 MB、已授权脱敏） | 采纳 | DS-C-10 |

---

## 11. 本次未做与边界

- 未创建任何目录（含 `docs/`、`agents/`、`config/`、`artifacts/`、`archive/`、`src/`、`.dsh/`）。
- 未移动、重命名、删除任何文件；16 份根文件哈希未变（§9.1）。
- 未改 `PROJECT_STATE.md`（状态变更需 AP-01）。
- 未建 `README.md`/`FILE_MAP.md`/`.gitignore`/`AGENTS.md`。
- 未执行 Git 写操作（无 add/commit/push/reset）。
- 未改任何 Harness 配置、未安装任何依赖/插件/MCP。

---

## 12. 与既有报告的关系

- 本报告 = **结构层**（新增）：只回答"文件放哪里、怎么搬、依赖什么"。
- `HARNESS_PROTOCOL_ALIGNMENT.md` = **协议对照层**：回答"规则怎么被所有 Agent 继承"。
- `HARNESS_CONFIGURATION_PLAN.md` §2 = Harness 工程文件结构（15 项）：由本报告 §5 调和表并入总体结构，**不产生第二套**。
- `HARNESS_INVENTORY_REPORT.md` = 资产/任务/规则索引：本报告新增编号需其维护者后续登记（`DS-*`、`S0–S6`、`MIG` 批次），本报告不自改其内容。
- `PROJECT_STATE.md` = 状态权威：结构实施进度应在 S1 后由 AP-01 一并登记。

---

*报告结束。等待用户批准 DS-D-05（S1）及其他裁决项后执行；本阶段未移动任何文件。*
