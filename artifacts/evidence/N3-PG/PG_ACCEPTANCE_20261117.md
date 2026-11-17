# N3 PostgreSQL 验收报告（PG-01…PG-12，2026-11-17）

| 项 | 值 |
|---|---|
| 结论 | **PG-01…PG-12 全部 PASS（12/12，exit 0）**；范围为 **DB 级 runtime 验收**（非应用端到端） |
| 环境 | 原生 PostgreSQL **18.6**（无 Docker）；隔离集群工作区外 `D:\loregraph-pg-acceptance\data`，`127.0.0.1:55432`，scram，独立账号；用完即删 |
| 驱动 | `scripts/harness/pg_local_acceptance.ps1 -Action scenarios`（每场景独立库 `lg_test_*` + 迁移 001…004；结束 DROP） |
| 证据 | 外部原始日志：`D:\loregraph-pg-acceptance\evidence\N3-PG\PG-XX\output.txt`、`SUMMARY.txt`；本报告为汇总 |
| 边界 | 无依赖安装、无 Docker、无外部模型、无 Git 写；不连外部/生产库；系统服务 `postgresql-x64-18` 保持 Stopped/Disabled |

## 1. 结果矩阵

| 场景 | 断言要点 | 结果 |
|---|---|---|
| PG-01 崩溃恢复 | checkpoint 后 `pg_ctl stop -m immediate` → 重启：已提交不丢、恢复领取（fencing+1）、最终 DONE | **PASS** |
| PG-02 租约接管 | 有效期内二次领取失败；过期后新所有者接管（token 递增）；旧 owner heartbeat/写入失败 | **PASS** |
| PG-03 未知结果 | UNKNOWN 入队、job NEEDS_REVIEW；对账唯一路径；重复对账被拒 | **PASS** |
| PG-04 预算超限 | 首笔在限内、超限返回 false、run BLOCKED、budget_hit 记录、`budget_continue=false`、不标 DONE | **PASS** |
| PG-05 失败不降级 | DONE 后 `fail_run` 返回 false、状态不变、不再接受提交 | **PASS** |
| PG-06 并发双写 | 第二并发领取失败；租约唯一；错误 owner heartbeat 被拒 | **PASS** |
| PG-07 备份恢复 | `pg_dump` → 新库恢复 → run/job/checkpoint 一致 | **PASS** |
| PG-08 迁移回滚 | 探针迁移应用/回滚；回滚后 runtime 核心表完好 | **PASS** |
| PG-09 D1 阈值 | 档位 terminal 触发 `recompute_triggered`、下一档 pending；未完成 job 阻止终局 | **PASS** |
| PG-10 派生原子性 | 快照发布原子；旧 current 转 stale；空清单发布被拒且不留残行 | **PASS** |
| PG-11 D9 revision | pin 与项目 registry_revision 一致才通过；漂移拒绝 | **PASS** |
| PG-12 D8 预留 | 重复预留阻止；释放后同幂等键可再预留；无 active 泄漏 | **PASS** |

## 2. 命令与退出码

```text
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\harness\pg_local_acceptance.ps1 -Action scenarios
exit = 0
SCENARIOS_TOTAL=12 PASSED=12 FAILED=0 FAILED_IDS=
```

前置：`-Action cleanup` → `-Action init`（集群初始化）；harness 结束自动清理（stop + 删数据目录 + 删临时密码）。

## 3. 已知限制（如实）

1. **DB 级验收**：场景通过 SQL/PLpgSQL 调用 runtime API 验证状态机/租约/预算/恢复语义；尚未有应用层（Python/服务）端到端调用——应用层代码待 D-10/依赖批准。
2. PG-07 使用 plain-format `pg_dump` 恢复到新库；未覆盖时间点恢复（PITR）。
3. PG-08 为探针迁移回滚，非完整 schema 演进演练；完整迁移台账 N4 起补。
4. PG-10 的派生域为**最小实现**（derived_snapshot/item/manifest），完整派生模型待 N4 数据域迁移。
5. 系统服务从未启动/修改；所有数据目录与进程在验收后清理。

## 4. 结论与下一步

- **`DB_ACCEPTED`（runtime 范围）成立**：PG-01…PG-12 全部通过并有证据；**不等于产品级验收**（业务表/应用/UI 未实现）。
- 下一步 N3：应用层骨架与依赖批准（D-10）后接入同一 DB API；补充 N4 数据域迁移；保持无 Docker/无非法依赖。
