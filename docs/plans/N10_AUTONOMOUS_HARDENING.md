# N10 自主加固 backlog（2026-11-17，用户授权全量批准，约 3 小时）

> AI 生成声明 / AI-Generated Notice：AI 代理在用户授权下自主维护；以 PROJECT_STATE 与用户决策为准。

约束：不装依赖、无 Docker、不连生产/staging；不替代用户决策；密钥/原文不入库；每批验证→证据→登记→commit→push。

| ID | 任务 | 验收 |
|---|---|---|
| A1 | 全量本地验证脚本 `run_all_checks.ps1`（precommit+单测+harness n5/n6/n8/cli/migrate/bench/dq；n7 可选） | 一次运行汇总 exit 0 |
| A2 | 单元测试（config/db/cli/pipeline/eval；stdlib unittest） | `python -m unittest` PASS |
| A3 | SQL 约束测试（migration 009：entity/assertion 唯一索引） | 重复插入被拒 |
| B1 | 抽取去重与幂等（同一样本重复运行不重复实体/断言） | 两次运行行数稳定 |
| B2 | JSON 解析/重试加固（截断、坏 JSON 修复、有限重试） | 单元测试 + 真实 N7 跑通 |
| B3 | 多次评测方差报告（P/R 均值/方差） | 报告落盘 |
| C1 | 数据完整性约束/部分唯一索引 | migration + 测试 |
| C2 | 审计触发器（governance/assertion 变更写 audit_event） | 触发器测试 |
| C3 | data_quality 扩展（证据/状态/FK 一致性） | DQ 报告 |
| D1 | Wiki 实体页/断言页与搜索排序增强 | 静态产物 + 断言 |
| D2 | 时间线/关系图字段增强 | JSON 校验 |
| D3 | CLI 增加 entity/assertion 查询子命令 | CLI E2E 扩展 |
| E1 | 大规模基准（50k 断言） | 基准报告 |
| E2 | 索引/EXPLAIN 分析 | 报告 + 改进 |
| F1 | 安全自检清单（SECURITY 自动化） | 脚本/清单 |
| F2 | CHANGELOG.md | 文件 |
| F3 | 实现状态映射文档（设计→实现） | 文档 |
| G1 | 发布 v0.3.0（zip+SHA） | 产物 |
| H1 | 阶段标签/提交规范（n10-a/b…） | git tag |
| H2 | pre-push 检查脚本 | 脚本 |

执行顺序：A1/A2 → C1/C2 → B1/B2/B3 → C3/D3 → D1/D2 → E1/E2 → F1/F2/F3 → G1 → H1/H2。
