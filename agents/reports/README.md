# agents/reports/ — 子代理完成报告索引

| 项 | 值 |
|---|---|
| 用途 | 存放子代理/队友提交的**结构化完成报告**（协议 §11 十二字段） |
| 与证据分工 | 本目录 = 报告正文；机器证据（命令输出/git diff/日志）→ `artifacts/evidence/<task-id>/` |
| 命名 | `<task-id>/<role>-<YYYYMMDD>.md`（或 `<task-id>-<role>.md`） |
| 状态 | 目录已建（S2）；报告按需产生 |

## 1. 报告模板

使用 `docs/operations/CONTEXT_HANDOFF.md` §1 的十二字段模板，必含：

- `STATUS: DONE | BLOCKED | NEED_APPROVAL`
- 十二字段齐全（分配目标…建议下一步）
- 证据路径与结论状态（`VERIFIED`/`UNVERIFIED`/`FAILED`/`NOT_RUN`）
- 未完成工作与风险/阻塞

## 2. 规则

- 报告是**证据输入**，不自动成为项目验收（协议 §5；Master §4.3）；由 Lead 复核后进入状态。
- 不得伪造命令/退出码/输出；无法验证的结论标 `UNKNOWN`/`UNVERIFIED`。
- QA 报告需注明独立启动方式（fresh）与复测命令；"作者自测通过"不作为验收。
