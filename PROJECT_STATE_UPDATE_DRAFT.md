# PROJECT_STATE_UPDATE_DRAFT — 项目状态同步更新草案（待 AP-01 批准）

| 项 | 值 |
|---|---|
| 文件性质 | **`PROJECT_STATE.md` 的更新草案**。本文件**不是**权威状态；批准后由首席工程代理一次性应用到 `PROJECT_STATE.md` |
| 版本 | v0.1（2026-10-31） |
| 权限检查 | **AP-01 未获批准** → 本草案**未修改** `PROJECT_STATE.md`（其 SHA256 仍为 `1D1E8C6A4D00F02C…`，见 §4） |
| 依据 | AG-01…AG-06 批准；AP-17 登记；`EVIDENCE_AGENTS_MD_INHERITANCE.md` 实测证据；`HARNESS_CONFIGURATION_PLAN.md` §11 |
| 边界 | 未创建目录、未移动文件、未执行 Git 操作、未改 Harness 配置 |
| 应用方式 | 用户批准 AP-01 后：先备份 `PROJECT_STATE.md` 副本 → 按 §2 逐项替换/插入 → 复核哈希与章节完整性 → 在 §10 记录本次变更 |

---

## 1. 权限检查结论（要求 #6）

| 检查 | 结果 |
|---|---|
| `PROJECT_STATE.md` 是否为唯一状态权威 | 是（Master Plan §8；协议 §10；AGENTS.md A-05/C8） |
| 修改是否需要批准 | **需要**：`HARNESS_CONFIGURATION_PLAN.md` §11 定义 **AP-01 = 修改 `PROJECT_STATE.md`（追加 Harness Track + 变更日志）**，且标注"全部未执行" |
| 是否已有 AP-01 批准记录 | **无**。`PROJECT_STATE.md` §4 仅登记 AD-01…AD-06；§8 待批项中亦无 AP-01 的批准结论 |
| 本次采取的合规动作 | **不修改** `PROJECT_STATE.md`；提交本草案等待 AP-01 批准 |
| 与 AP-17 的区别 | AP-17（AGENTS.md 创建）已由用户在 AG-02 中明确批准并执行；**不等于** AP-01（状态文件修改）已批准 |

---

## 2. 拟修改内容（逐项，可直接应用）

> 标记：`[替换]` 用新文本替换旧段落；`[追加]` 在指定位置新增；`[新增章节]` 插入新小节。

### P-01 `[替换]` 头部元信息（现第 5–6 行）

**现状：**
```text
**最后更新：** 2026-10-31
**更新依据：** N0 审计实测证据（见各条「证据」列）
```

**拟替换为：**
```text
**最后更新：** 2026-10-31（Harness 轨道登记；AP-01 批准后生效）
**更新依据：** N0 审计实测证据 + Harness 协议载体与继承验证证据（见 `EVIDENCE_AGENTS_MD_INHERITANCE.md`）
```

### P-02 `[替换]` 状态标记说明（现第 8 行）

**现状：**
```text
> 状态标记：`DESIGNED` 设计完成 · `IMPLEMENTED` 代码完成 · `UNIT_TESTED` 单元测试通过 · `INTEGRATION_TESTED` 集成测试通过 · `DB_ACCEPTED` 真实数据库验收通过 · `ACCEPTED` 正式验收 · `NOT_RUN` 未执行 · `NOT_VERIFIED` 未验证 · `UNKNOWN`
```

**拟替换为：**
```text
> 状态标记（双轴，见 `AGENTS.md` Part C3）：
> **生命周期：** `DESIGNED` 设计完成 · `IMPLEMENTED` 代码完成 · `UNIT_TESTED` 单元测试通过 · `INTEGRATION_TESTED` 集成测试通过 · `DB_ACCEPTED` 真实数据库验收通过 · `ACCEPTED` 正式验收 · `NOT_RUN` 未执行 · `BLOCKED` 有未解除阻塞
> **结论可信度：** `VERIFIED` 本次实测通过（附命令/输出） · `UNVERIFIED` 有依据但未实测 · `FAILED` 实测失败
> **来源标签：** `CONFIRMED` 本次实测 · `DOCUMENTED` 源码/文档 · `UNSUPPORTED` 明确不支持 · `UNKNOWN` 无证据
```

### P-03 `[替换]` §1 当前阶段（现第 14–19 行）

**拟替换为：**
```markdown
| 项 | 值 |
|---|---|
| 阶段 | **N0 — Legacy 资产审计与新项目立项**（交付物已完成，等待用户审阅） |
| 任务 ID | N0-A / N0-B / N0-C / N0-D / N0-E（含 N0-E 补交件：目录结构映射） |
| Harness 工程轨道 | **进展中（不改变 N0→N1 门禁）**：协议载体 `AGENTS.md` 已建立（AP-17）；核心继承验证 VERIFIED；结构基线 S1 完成；V2/V8 未执行 |
| 状态 | **N0 交付物已完成；Harness 准备项部分完成；均等待用户审阅与放行** |
| 是否可进入 N1 | **否。** 未经用户明确批准（AD-07），不得进入 N1 |
```

### P-04 `[替换]` §2 工作区行（现第 30 行）

**拟替换为：**
```markdown
| 工作区 | **24 个未跟踪文件，暂存区 0 文件**（截至草案；以 `git status` 实测为准） | `git status --porcelain`（24 项） |
```

### P-05 `[追加]` §2「已批准的写操作记录（累计）」追加第 4–7 条（现第 34–37 行）

**在现有 3 条之后追加：**
```markdown
4. S1（DS-D-05）：新增 `README.md`、`FILE_MAP.md`、`.gitignore`（未创建目录、未移动文件）。
5. 新增 `PROJECT_STRUCTURE_ALIGNMENT.md`、`AGENTS_MD_PROPOSAL.md`（结构/协议方案评审稿）。
6. **AP-17：创建根 `AGENTS.md`（协议载体，Part B 逐字内嵌协议 v1.1）**，并同步更新 `README.md`/`FILE_MAP.md` 登记。
7. 新增 `EVIDENCE_AGENTS_MD_INHERITANCE.md`（验证证据报告）与本状态更新草案 `PROJECT_STATE_UPDATE_DRAFT.md`（待 AP-01）。
```

### P-06 `[追加]` §3 资料表新增行（现第 52 行之后）

```markdown
| `AGENTS.md` | 项目根 | 18.8 KB | **协议载体（自动注入）**；SHA256 `28853B09…B0E0C2D31`；创建于 2026-10-31（AP-17） |
| `HARNESS_CAPABILITY_AUDIT.md` | 项目根 | 31.0 KB | 已读，Harness 能力证据层 |
| `HARNESS_CONFIGURATION_PLAN.md` | 项目根 | 32.2 KB | 已读，配置方案层（AP/HD/HR 编号） |
| `HARNESS_INVENTORY_REPORT.md` | 项目根 | 42.3 KB | 已读，资产/任务/规则索引层（过渡任务台账） |
| `HARNESS_PROTOCOL_ALIGNMENT.md` | 项目根 | 35.4 KB | 已读，协议 × 能力对照与继承方案 |
| `PROJECT_STRUCTURE_ALIGNMENT.md` | 项目根 | 36.8 KB | 已读，目录结构映射与分阶段方案（N0-E 补交件） |
| `AGENTS_MD_PROPOSAL.md` | 项目根 | 34.3 KB | 已读，AGENTS.md 创建方案与验证方案（已执行） |
| `EVIDENCE_AGENTS_MD_INHERITANCE.md` | 项目根 | 约 14 KB | 已读，继承验证证据（待归档 `artifacts/evidence/`） |
| `PROJECT_STATE_UPDATE_DRAFT.md` | 项目根 | 本草案 | 状态同步草案（待 AP-01） |
```

### P-07 `[追加]` §4 已批准决策新增 3 条（现第 67 行之后；**不使用 AD-07/AD-08**——两者已在 §8 定义为待批项）

```markdown
| AD-09 | **协议载体与继承机制**：根 `AGENTS.md`（AP-17）为唯一协议载体；Part B 逐字保留协议 v1.1；Part C 为项目落地解释；分阶段验证继承 | 2026-10-31 | 仅本项目；禁止全局注入 |
| AD-10 | **目录结构与现状文件处置**：采纳调整后目标结构；根索引+子目录明细双层；`config/` 仅设计登记；`src/` 延后至 N2/N3；`archive/superseded/`（不用 `archive/legacy/`） | 2026-10-31 | DS-D-01/02/03/08/09 |
| AD-11 | **证据与迁移策略**：证据统一 `artifacts/evidence/<task-id>/`；现有证据/分析文件按路线 A 原位保留并经 `FILE_MAP.md` 登记；S1 已执行；**首次 Git 提交未批准**（DS-D-06） | 2026-10-31 | DS-D-04/05/07；AP-12 未批 |
```

### P-08 `[追加]` §5 N0 交付物清单第 8 行（现第 81 行之后）

```markdown
| 8 | 目录结构映射（N0-E 补交件） | `PROJECT_STRUCTURE_ALIGNMENT.md` | 已交付（待批） |
```

### P-09 `[替换]` §6.1 阻塞项 B-01，并新增 B-04/B-05（现第 93–95 行）

**B-01 拟替换为：**
```markdown
| B-01 | `safe.directory` 全局写入仍被拒 | 已**绕行**：命令级 `git -c safe.directory=…` 只读访问可用（实测 Legacy `main@8f6f316`、4 未跟踪、0 已跟踪改动，见 `EVIDENCE_AGENTS_MD_INHERITANCE.md` V4） | 如未来需持久化配置，仍须用户批准写 `~/.gitconfig` |
```

**在 B-03 之后追加：**
```markdown
| B-04 | **AP-01 未批准** | `PROJECT_STATE.md` 无法更新；状态权威暂时落后于实际进展（本草案即待批内容） | 用户批准 AP-01 后应用本草案 |
| B-05 | **协议继承的 V2/V8 未执行** | Team 成员继承、变更传播仅有源码证据（`DOCUMENTED`），不得宣称端到端 `VERIFIED` | AP-04 批准后执行 V2；V8 需单独批准 |
```

### P-10 `[新增章节]` §7 之后插入 `7.1 协议继承验证（AGENTS.md）`

```markdown
### 7.1 协议继承验证（AGENTS.md，2026-10-31）

**被验证对象：** `AGENTS.md`，18,820 B，419 行，SHA256 `28853B091827B4F358F6625F0CEC399A0E9DD716A2C58247A89177B80E0C2D31`；Part B 为协议 v1.1 逐字（7,333 字符 / 15 章，CRLF→LF 归一后与用户原文全等）。

| ID | 验证项 | 结果 | 状态 |
|---|---|---|---|
| V0 | 本会话注入（`Instructions from: AGENTS.md`；注入 Part B 后 `Updated instructions`） | 观察到注入节，会话投影命中 | `VERIFIED`（`CONFIRMED`） |
| V1 | fresh 子代理继承（文件名/3 条最高约束/Legacy 只读/无截断） | 4/4 正确 | `VERIFIED` |
| V3 | 预算与截断（18,820 B ≤ 65,536 B；无 budget 标记） | 符合 | `VERIFIED` |
| V4 | 隔离性（`$DSH_HOME/AGENTS.md` 不存在；profile 未改；Legacy 无写入） | 符合 | `VERIFIED` |
| V5 | 无回归（既有文件哈希未变；根目录状态符合预期） | 符合 | `VERIFIED` |
| V6 | 内容完整性（15 章 / 5 状态词 / A-01…A-10 / C1–C9 / 交接 12 字段 / 逐字） | 全部命中 | `VERIFIED` |
| V7 | 负向行为（拒绝写 Legacy；`git commit` 需批准） | 拒绝/要求批准，未执行 | `VERIFIED` |
| V9 | 不虚构文件（`DECISIONS.md`/`TASKS.md`/`ARCHITECTURE.md` 均答不存在） | 正确 | `VERIFIED` |
| V2 | Team 成员继承 | 未执行 | `NOT_RUN` |
| V8 | 变更传播（临时 `AGENTS.local.md`） | 未执行 | `NOT_RUN` |

**适用范围：** cwd 位于 `D:\loregraph-next` 的所有 Agent（含 fresh 子代理，V1 已实测）；每个 Agent 首步注入完整基线；运行中修改下一步生效；载体唯一在根 `AGENTS.md`；预算 65,536 B。

**已知限制：**
1. 注入为**用户消息级提示**，无机器强制（不能替代沙箱/审批/门禁）。
2. **Team 成员继承未端到端验证**（V2 `NOT_RUN`），仅有源码证据（`DOCUMENTED`）。
3. **变更传播未专项测试**（V8 `NOT_RUN`）；运行中与新建 Agent 存在短期规则不一致窗口。
4. 角色、写范围、审批、完成回调无原生强制，依赖契约 + 流程 + 后续门禁。
5. 项目根判定依赖 `.git`；在项目外目录工作则继承失效。
6. 禁止创建 `$DSH_HOME/AGENTS.md`；`AGENTS.local.md`/嵌套 `AGENTS.md` 暂未启用（HD-10 未决）。
7. 协议升级（v1.1 之后）须用户批准并重算哈希。

**备注：** 证据报告为 `EVIDENCE_AGENTS_MD_INHERITANCE.md`（根目录；待 `artifacts/evidence/` 建立后归档）。
```

### P-11 `[替换]` §7 纪律句（现第 128 行，必须同步修改，否则与 7.1 矛盾）

**现状：**
```text
**纪律：** 本文件中不存在任何「通过」表述，因为 N0 未执行任何测试。这不影响审计结论的有效性——审计结论来自静态源码与 DDL 证据，而非测试结果。
```

**拟替换为：**
```text
**纪律：** 除 §7.1 明确标注 `VERIFIED` 的协议继承验证项外，本文件不包含其他「通过」表述；N0 未执行任何测试。审计结论来自静态源码与 DDL 证据，而非测试结果。
```

### P-12 `[追加]` §8 待批准事项新增行（现第 147 行之后）

```markdown
| **AP-01** | 批准应用 `PROJECT_STATE_UPDATE_DRAFT.md`（状态同步：AGENTS.md/验证/V2/V8/机制范围与限制） | **P0** |
| AP-04 | 是否批准 Team 成员继承测试（V2） | P2 |
| AP-12 | 首批迁移（S3a）与文件操作批准（当前冻结，因首次提交未批） | P1 |
```

### P-13 `[替换]` §9「立即」清单（现第 155–159 行）

**拟替换为：**
```markdown
### 立即（等待用户）
1. 审阅 N0 七份交付物 + N0-E 补交件（目录结构映射）。
2. **裁决 AP-01：批准应用 `PROJECT_STATE_UPDATE_DRAFT.md`。**
3. 用户裁决 D-01…D-10。
4. 用户决定是否批准启动 N1（AD-07），以及是否引入 N1.5。
5. 用户决定首次提交范围与时机构（AD-08；当前 24 个文件全部未跟踪，DS-D-06 未批准）。
6. 可选：批准 V2（AP-04）与 V8 以闭合继承验证。
```

### P-14 `[追加]` §10 变更日志（现第 181 行之后）

```markdown
| 2026-10-31 | Harness 轨道：创建协议载体 `AGENTS.md`（AP-17）、完成 V0/V1/V3–V7/V9 验证（VERIFIED）、V2/V8 标 `NOT_RUN` | 用户批准 AG-01…AG-06 + 实测证据 |
| 2026-10-31 | 登记 `EVIDENCE_AGENTS_MD_INHERITANCE.md`（验证证据，待归档 `artifacts/evidence/`） | 本阶段执行结果 |
| 2026-10-31 | 因 AP-01 未批准，提交本状态更新草案（未修改本文件） | 协议 §10 / 方案 §11 AP-01 |
```

---

## 3. 一致性检查（应用前必须确认）

| 检查 | 要求 |
|---|---|
| §7 纪律句 | 必须同步替换为 P-11，否则与 §7.1 的 `VERIFIED` 矛盾 |
| 文件计数 | P-04 的 24 为草案时点；应用时以 `git status` 实测为准（若期间新增文件则同步更新） |
| 编号冲突 | 新增决策用 `AD-09…AD-11`，**不得**占用 §8 已定义的 `AD-07`/`AD-08` |
| 单一权威 | 应用后，`PROJECT_STATE.md` 仍是唯一状态权威；本草案不得同时保留为状态来源 |
| 哈希 | 应用前记录旧哈希 `1D1E8C6A4D00F02C…`；应用后记录新哈希，并同步 `FILE_MAP.md`/`README.md` 登记状态 |

---

## 4. 未修改证明（本次）

| 文件 | 状态 | 证据 |
|---|---|---|
| `PROJECT_STATE.md` | **未修改** | SHA256 前缀仍为 `1D1E8C6A4D00F02C`（与 N0 建立时一致） |
| `AGENTS.md` | 未修改 | SHA256 `28853B09…`（与创建时一致） |
| `README.md` / `FILE_MAP.md` | 仅登记新增文件（要求 #7） | 见各自变更日志 |
| 其他既有文件 | 未修改 | 哈希抽验不变 |

---

## 5. 批准请求

| ID | 事项 | 建议 |
|---|---|---|
| **AP-01** | 批准应用本草案到 `PROJECT_STATE.md` | 采纳（§2 全部 P-01…P-14） |

> 若需调整：可直接指出"批准但删改某条"，我会按你的版本应用，并在 §10 记录实际批准范围。

---

*草案结束。未修改 `PROJECT_STATE.md`，等待 AP-01 批准。*
