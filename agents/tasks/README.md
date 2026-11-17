# agents/tasks/ — 单任务工作包索引

| 项 | 值 |
|---|---|
| 双层结构 | 根 `TASKS.md` = 任务索引/状态；本目录 = 单任务工作包明细（DS-D-03） |
| 命名 | `T-xxx-<kebab-title>.md`（编号与根索引一致） |
| 状态 | 目录已建（S2）；工作包按需创建（当前任务以根索引 + 证据为主） |

## 1. 工作包模板

```markdown
# T-xxx <标题>

| 项 | 值 |
|---|---|
| 状态 | TODO / IN_PROGRESS / WAITING / BLOCKED / DONE / ACCEPTED |
| 负责人（role） | |
| 依赖 | |
| 审批 | |

## 目标
## 输入（文件/决策/证据）
## 预期输出（路径与形态）
## write_scopes（advisory）
## 验收标准（含负向用例）
## 证据要求（命令/退出码/输出/git 状态 → artifacts/evidence/T-xxx/）
## 执行记录与结果
## 交接（按 docs/operations/CONTEXT_HANDOFF.md 十二字段）
```

## 2. 规则

- 任务在根 `TASKS.md` 登记后才在本目录建工作包（避免孤岛任务）。
- 证据统一落 `artifacts/evidence/<task-id>/`；本目录只放任务说明与结果摘要。
- 子代理不得修改根 `TASKS.md`（只提案）。
