# CONTEXT_HANDOFF — 任务交接与上下文连续性模板

| 项 | 值 |
|---|---|
| 依据 | 协议 §11（十二字段）、`AGENTS.md` Part C4（派发/回传）、协议 §3（连续性） |
| 用途 | 子代理/队友 → Lead 的完成报告；Lead → 下一个执行者的上下文交接；跨会话续接 |
| 证据 | 命令与输出证据落 `artifacts/evidence/<task-id>/`；本模板只记录结构化索引 |

## 1. 回传模板（子代理 → Lead，协议 §11 十二字段）

```markdown
### HANDOFF <task-id> by <role>
STATUS: DONE | BLOCKED | NEED_APPROVAL

1. 分配目标：
2. 实际完成工作：
3. 复用的历史成果（文件/编号/结论）：
4. 新建文件（路径）：
5. 修改文件（路径）：
6. 决策（做出/提议）：
7. 执行命令（命令 ⇒ 退出码；详见证据路径）：
8. 验证证据（路径 + 结论状态 VERIFIED/UNVERIFIED/FAILED/NOT_RUN）：
9. 未完成工作：
10. 风险与阻塞：
11. Backlog 更新（新增/更新条目 ID）：
12. 建议下一步：
```

## 2. 上下文连续性检查清单（开工前）

1. 读 `PROJECT_STATE.md`：阶段、阻塞、待批准、最近变更（§10）。
1b. 先查 `FILE_MAP.md` 定位权威资料（Read Once, Reference Many）；**只读所需章节**，不默认全量读取历史文件。
2. 查 `TASKS.md` 与 `BACKLOG.md`：是否已有对应任务/未完成项。
3. 查索引：`HARNESS_INVENTORY_REPORT.md`（历史全量）与相关证据（`artifacts/evidence/`）；**引用路径/哈希/结论编号，不重复整篇读取**。
4. 查 `DECISIONS.md`：相关已批准决策与审批编号。
5. 判断证据是否仍有效（文件哈希/时间/版本）；仅补真实缺口（协议 §3）。
6. 确认授权范围：可读/可改/禁止/审批需求（`AGENTS.md` Part C4）。
7. 子代理派发：给出**明确文件清单 + 必要章节**；不把整篇报告复制进主会话（`AGENTS.md` C10；`ENGINEERING_RULES.md` §5）。

## 3. 交接规则

- 交接方必须给出证据路径与状态词；不得只写"已完成"。
- 交接只含**新增内容、差异、证据位置、风险、待决事项**；不复制整篇报告或全文（Read Once, Reference Many）。
- 接收方复核后写入 `PROJECT_STATE.md`（仅 Lead）与 `TASKS.md` 状态。
- 涉及审批的操作，交接中必须标记 `NEED_APPROVAL` 并说明请求对象（用户）。
- 不在交接中复制状态表；只引用 `PROJECT_STATE.md` 章节。
