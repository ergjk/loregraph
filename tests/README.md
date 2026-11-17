# tests/ — N3 验收与回归（真实 PostgreSQL）

> **AI 生成声明 / AI-Generated Notice：** 本文件由 AI 代理（DeepSeek Harness）在用户授权、评审与登记流程下生成或维护；可能存在未经人工逐字复核的内容。状态事实以 `PROJECT_STATE.md` 为准，决策效力以用户批准与 `DECISIONS.md` 为准；未经用户验收，不构成生产承诺。Content is AI-generated/assisted under user authorization; verify before production use.

| 项 | 值 |
|---|---|
| 状态 | **N3 已执行（2026-11-17）**：PG-01…PG-12 **12/12 PASS（DB 级）**；证据见 `artifacts/evidence/N3-PG/PG_ACCEPTANCE_20261117.md` 与外部原始日志 |
| 运行方式 | `scripts/harness/pg_local_acceptance.ps1`（原生 PG 18.6 隔离集群；无 Docker；无依赖安装） |
| 证据 | `artifacts/evidence/N3-PG/<scenario>/`（命令/退出码/输出/断言/清理） |
| 约束 | 只连本机隔离实例；每场景独立库；结束清理；**未执行前一律 `NOT_RUN`** |

## 测试矩阵

| ID | 场景 | 关联设计 |
|---|---|---|
| PG-01 | 崩溃恢复（checkpoint 续跑） | SYSTEM §3/§5；D2/D3 |
| PG-02 | 租约过期接管（fencing 拒绝旧持有者） | SYSTEM §4 |
| PG-03 | 未知结果对账（不盲重试） | SYSTEM §5.3；D3/D8 |
| PG-04 | 预算超限出口（DEFERRED/BLOCKED，不标 DONE） | SYSTEM §7 |
| PG-05 | 失败不降级（已提交不变） | SYSTEM §6 |
| PG-06 | 并发双写（单写者） | SYSTEM §4；D2 |
| PG-07 | 备份恢复 | SYSTEM §9 |
| PG-08 | 迁移回滚 | SYSTEM §9 |
| PG-09 | D1 阈值阶段重算 | SYSTEM §8/D1 |
| PG-10 | D6/D7 派生原子性（单快照） | 派生域（N4+） |
| PG-11 | D9 revision 固定 | SYSTEM §8/D9 |
| PG-12 | D8 预算预留释放/重试 | SYSTEM §7/D8 |

> 全部 12 场景已通过 harness 执行；PG-10 使用最小派生域（migrations/004）；结论为 DB 级，不代表应用端到端验收。
