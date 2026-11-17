# artifacts/ — 工件与证据根索引

| 项 | 值 |
|---|---|
| 依据 | DS-D-04：证据统一 `artifacts/evidence/<task-id>/`；AD-11 |
| 原则 | 证据/工件不进 `docs/`；`docs/` 放人类文档 |
| 状态 | `artifacts/evidence/` 已建立（AP-04 首批）；其余子目录索引已建，内容按阶段产生 |

## 1. 子目录

| 目录 | 用途 | 状态 |
|---|---|---|
| `artifacts/evidence/` | 任务证据（命令、退出码、输出、git diff、QA 报告） | **已建立**（`AP-04/` 有 V2 证据） |
| `artifacts/audit/` | 审计工件（N0 组、Harness 证据组；迁移待 AP-12） | 索引已建 |
| `artifacts/evaluation/` | 评估/样本结果（N4/N5） | 索引已建 |
| `artifacts/releases/` | 发布工件（N6） | 索引已建 |

## 2. 证据目录结构（计划规范，Phase F 细化）

```text
artifacts/evidence/<task-id>/
├─ README.md          # 任务、角色、时间、结论
├─ commands.md        # 命令 + 退出码 + 关键输出
├─ git-status.txt     # 前后 git status
├─ qa-report.md       # 独立复测（QA 建立后）
└─ acceptance.md      # 对照验收标准逐条 PASS/FAIL
```

## 3. 规则

- 证据脱敏后入库（HD-09 待决）；敏感值不得落盘。
- 证据文件不得覆盖或删除（历史保留）；新证据用新 task-id 目录。
- 本目录文件须在根 `FILE_MAP.md` 登记（至少登记目录级用途与关键证据文件）。
