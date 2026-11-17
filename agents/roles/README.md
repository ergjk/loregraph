# agents/roles/ — 角色契约索引（Phase D 交付）

| 项 | 值 |
|---|---|
| 状态 | **2 份 N1/N2 角色契约已建（2026-10-31）**：`architecture-agent.md`、`architecture-reviewer-qa.md`；其余 5 角色正文待 Phase D（AP-05/HD-07） |
| 依据 | `HARNESS_CONFIGURATION_PLAN.md` §4 Phase D、§8 权限矩阵；`AGENTS.md` C5 |
| 机制 | 角色为文本契约，**无原生强制**；权限边界靠 `write_scopes`（advisory）+ Lead/QA 复核 + 后续门禁 |

## 0. 已建立契约（2）

| 契约 | 角色 | 状态 | 独立性 |
|---|---|---|---|
| [architecture-agent.md](architecture-agent.md) | **Architecture Agent（`architect`）**：产品需求、领域模型、系统架构设计 | 契约已建；**会话成员未实例化**（需批准） | 设计者；不得自我验收 |
| [architecture-reviewer-qa.md](architecture-reviewer-qa.md) | **Architecture Reviewer / QA（`arch-reviewer`）**：挑战假设、边界与架构风险评审 | 契约已建；**会话成员未实例化**（需批准） | fresh 独立评审；不改设计稿 |

## 1. 计划角色（7）

| 角色 | 可写范围（计划） | 关键约束 |
|---|---|---|
| Chief（Lead） | `PROJECT_STATE.md`、集成区、`AGENTS.md` Part C/D | 唯一状态写者；派发/汇总/请求审批 |
| Product | `docs/product/**` | 需求/边界/场景；不写代码 |
| Architect | `docs/architecture/**`、ADR 提案 | 不改 `DECISIONS.md` 正文 |
| Engineering | 授权模块代码 + 单测 | 不改状态/架构 |
| Database | schema/迁移目录 + 测试 | 不连生产；测试库需批准 |
| QA | `artifacts/evidence/**/qa-*`、`agents/reports/**` | fresh 启动；不接受作者自测 |
| Audit & Docs | 审计报告/文档 | 不改状态，只提案 |

## 2. 交付要求（Phase D）

- 每角色一份契约：职责、可读/可改/禁止范围、工具权限、交接格式（`docs/operations/CONTEXT_HANDOFF.md`）、升级条件。
- 同步建立 `docs/operations/PERMISSION_MATRIX.md`（角色 × 操作）。
- 演练证据：Lead + 2 成员（Architect + QA）一次"定义→实现→独立验收"（AP-04 类批准）。
