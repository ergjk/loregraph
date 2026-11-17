# PROTOCOL_CHANGELOG — `AGENTS.md` 版本与变更记录

| 项 | 值 |
|---|---|
| 记录对象 | 根 `AGENTS.md`（唯一协议载体，自动注入） |
| 权威 | `AGENTS.md` 正文本身；本文件只记录**版本、变更、批准依据**，不复制正文 |
| 变更权限 | Part A/B（行为规则/权限边界/协议原文）→ **用户明确批准**；Part C/D（事实与落地解释）→ 首席工程代理维护（AG-06） |
| 影响 | 修改后运行中 Agent 下一步收到 `Updated instructions`；新 Agent 首步获得新基线 |

## 1. 版本历史

| 版本 | 日期 | 变更 | 批准/依据 |
|---|---|---|---|
| v1.0.0 | 2026-10-31 | 初始：Part A 最高约束 + Part B 协议 v1.1 逐字 + Part C 项目落地层 | 用户批准 AG-01…AG-06（AP-17） |
| v1.0.1 | 2026-10-31 | **仅 Part C 事实维护**：C1 中 `DECISIONS.md`/`TASKS.md` 由"不存在"更新为"存在（根索引）"，补充 `BACKLOG.md`/`docs/` 位置；C6 任务与 backlog 落点更新为已建结构；Part D 记录本行。**Part A/B 未改动** | S2 用户授权（低风险文档/结构建设）；Part C 维护权（AG-06）；V0/V1/V2/V3–V7/V9 验证针对 Part A/B，效力不变 |
| v1.0.2 | 2026-10-31 | **仅 Part C 新增 C10**「资料复用与读取纪律（Read Once, Reference Many）」；细则落 `ENGINEERING_RULES.md` §5、`docs/operations/CONTEXT_HANDOFF.md` §2。**Part A/B 未改动** | 用户指令（2026-10-31）；Part C 维护权（AG-06） |
| v1.0.3 | 2026-10-31 | **仅 Part C 新增 C11**「无进展停止与升级（精简）」；细则落 `ENGINEERING_RULES.md` §6（3 次规则、第一次升级、六要素停止报告、禁止绕过）。**Part A/B 未改动**；未安装/启用任何插件 | 用户指令（2026-10-31）；Part C 维护权（AG-06） |
| v1.0.4 | 2026-10-31 | **仅 Part C 新增 C12**「Token 使用控制（精简）」；细则落 `ENGINEERING_RULES.md` §7、`TASKS.md` §4.5 归属登记。**Part A/B 未改动**；未改 Harness 全局配置/插件 | 用户指令 + 总控 ChatGPT 工程裁定（2026-10-31） |

## 2. 变更流程

1. 提出变更（Lead 或用户）→ 判定属于 Part A/B 还是 Part C/D。
2. Part A/B：用户批准 → 修改 → 更新本表 → 重算 `AGENTS.md` SHA256 → 更新 `PROJECT_STATE.md` §3/§7.1 → 必要时重跑验证（V6 内容完整性 + V1 抽样）。
3. Part C/D：Lead 维护 → 更新本表 → 重算哈希 → 更新 `PROJECT_STATE.md` §3（§7.1 注明"被验证对象版本"）。
4. 任何情况下不得在本文件复制协议正文（避免双源漂移）。
