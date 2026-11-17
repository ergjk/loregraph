# agents/ — Agent 治理结构索引

| 项 | 值 |
|---|---|
| 用途 | 角色契约、任务工作包、子代理报告（**文件区**，非运行配置） |
| 重要 | Harness **无原生角色清单机制**：角色 = `name + description + prompt` 文本契约；`write_scopes` 仅为警告（审计 §4.3/§4.8） |
| 状态 | 目录与索引已建（S2）；角色契约正文待 Phase D（AP-05）；任务工作包按需创建 |

## 1. 子目录

| 目录 | 用途 | 状态 |
|---|---|---|
| `agents/roles/` | 角色契约（7 角色待 Phase D）、权限矩阵引用 | 索引已建 |
| `agents/tasks/` | 单任务工作包（`T-xxx.md`；索引在根 `TASKS.md`） | 索引已建 |
| `agents/reports/` | 子代理完成报告（协议 §11 十二字段） | 索引已建 |

## 2. 运行机制（源自审计，勿误判）

- Team 成员由 Lead 创建（`fresh`/`fork`），成员共享 cwd；无 per-member 模型/工具/路径限制。
- 子代理/队友审批固定 `never`：需批准操作 → `STATUS: NEED_APPROVAL` 上报 Lead。
- 角色不产生机器权限；真正的强制来自沙箱（工作区写）+ 后续门禁（Phase F）+ Lead/QA 复核。
- 协议继承：项目根 `AGENTS.md` 自动注入所有本项目 Agent（V0/V1/V2 已验证）。

## 3. 规则

- 角色契约不得与 `AGENTS.md` Part A/C 冲突；冲突以 `AGENTS.md` 为准。
- 新增文件须登记根 `FILE_MAP.md` 与本索引。
