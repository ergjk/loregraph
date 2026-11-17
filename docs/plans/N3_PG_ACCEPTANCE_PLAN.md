# N3 PostgreSQL 验收执行方案（P3 设计稿，N3 启动后实施）

> **AI 生成声明 / AI-Generated Notice：** 本文件由 AI 代理（DeepSeek Harness）在用户授权、评审与登记流程下生成或维护；可能存在未经人工逐字复核的内容。状态事实以 `PROJECT_STATE.md` 为准，决策效力以用户批准与 `DECISIONS.md` 为准；未经用户验收，不构成生产承诺。Content is AI-generated/assisted under user authorization; verify before production use.

| 项 | 值 |
|---|---|
| 状态 | **设计稿（DRAFT，2026-11-17）**；**未执行**、**未启动 N3**；需 N2-12-D6（N3 启动）批准后实施 |
| 依据 | `DECISIONS.md` §1.5（N3-PG-ENV-01：原生 PG 隔离实例）；`SYSTEM_ARCHITECTURE.md` §9（PG-01…PG-12）；`DATA_ARCHITECTURE.md`；`PG_NO_DOCKER_ADDENDUM.md`（P1 实测） |
| 目标 | 在**无 Docker** 条件下，用本机原生 PostgreSQL 18.6 建立可复现、可隔离、可销毁的验收环境，执行 PG-01…PG-12，产出可审计证据 |
| 边界 | 本文件仅设计；不执行 PG、不建生产表、不写业务代码、不改系统服务/全局配置；无安装/外部库/外部模型/Git 写 |

---

## 1. 环境方案（已由 P1 验证）

| 项 | 规定 |
|---|---|
| 引擎 | 本机已装 **PostgreSQL 18.6** 原生二进制（`C:\Program Files\PostgreSQL\18\bin\`）；**不安装 Docker** |
| 数据目录 | **工作区外** `D:\loregraph-pg-acceptance\data`（可配置；禁止放仓库内/禁止提交） |
| 端口 | 默认 **55432**（冲突时 55433…，自动探测并记录） |
| 监听 | 仅 `127.0.0.1`（`listen_addresses='127.0.0.1'`）；不开放外网 |
| 认证 | `scram-sha-256`；独立账号 `loregraph`；密码由脚本生成，写入临时文件（权限最小化），初始化后删除；不落文档/仓库 |
| 系统服务 | **不启动、不修改** `postgresql-x64-18`（保持 Stopped/Disabled）；只用 `pg_ctl -D <独立目录>` |
| 生命周期 | `initdb → config → start → 建测试库/场景 → 断言/证据 → stop → 删除数据目录`；每次运行可重建 |
| 隔离 | 每场景独立数据库 `lg_test_<scenario>`，结束 `DROP DATABASE`；数据目录按轮次可整体删除 |
| 可选扩展 | pgvector 等**不在本方案**；D-10 另行裁决（需时用原生扩展安装流程，另行批准） |

## 2. 脚本接口设计（N3 实施；本轮不写脚本）

**目标路径：** `scripts/harness/pg_local_acceptance.ps1`（N3 阶段新增；本设计只定义接口）。

| 参数 | 默认 | 说明 |
|---|---|---|
| `-Action` | 必填 | `init` / `start` / `stop` / `status` / `smoke` / `run-scenario` / `cleanup` |
| `-DataDir` | `D:\loregraph-pg-acceptance\data` | 必须位于工作区外；脚本校验路径 |
| `-Port` | 55432 | 自动检测占用，冲突则失败并提示 |
| `-Scenario` | 无 | `PG-01`…`PG-12` |
| `-EvidenceDir` | `artifacts/evidence/N3-PG/` | 证据根（N3 批准后创建；含命令/退出码/日志摘要/断言） |
| `-KeepCluster` | `$false` | 调试用；默认运行后清理 |

**约定：**
- 所有动作非交互；非零退出码即失败，输出可解析摘要；
- `init`：路径校验（工作区外/非系统目录）→ 生成临时密码文件 → `initdb`（UTF8/locale=C/scram）→ 收紧 `pg_hba`（仅 localhost）→ 记录版本/参数；
- `start/stop`：`pg_ctl`；停止后校验端口释放；
- `run-scenario`：启动→建库→执行场景→收集证据→清理库→停止（按场景需要保留故障注入前的状态）；
- 禁止启动/停止 Windows 服务；禁止连接非本机地址。

## 3. PG-01…PG-12 场景执行设计

> 每个场景：前置状态、注入、断言、证据、清理。全部在隔离数据目录 + 临时库执行。

| # | 场景 | 注入/步骤 | 断言（通过判据） | 证据 |
|---|---|---|---|---|
| PG-01 | 崩溃恢复 | 起 run → 执行到 checkpoint → kill postgres 进程/容器式停库 | 重启后从 checkpoint 继续；已提交不丢；不重复权威/派生；`UNKNOWN` 不盲重试 | 进程退出码、checkpoint 前后行数、恢复日志 |
| PG-02 | 租约过期接管 | 持有者暂停（模拟失联）→ 租约到期 → 新 worker 接管 | 新持有者成功；旧持有者因 fencing token 写入失败；无重复写 | 租约表/epoch、写入结果、冲突日志 |
| PG-03 | 未知结果对账 | 模型调用/写入超时 → 标 UNKNOWN | 对账后状态确定；同幂等键在释放后可重试；无重复权威 | UNKNOWN 队列记录、对账结果、幂等键 |
| PG-04 | 预算超限 | run 达到预算上限 | 停止新批、`budget_deferred`/`BLOCKED`；记录出口动作；不标 DONE | token_usage、预算状态、出口审计 |
| PG-05 | 失败不降级 | 提交成功后后续步骤失败 | 已提交/已 DONE 状态不变；失败只标记失败批 | 状态前后快照、审计 |
| PG-06 | 并发双写 | 两个 run 竞争同一资源（租约/fencing） | 仅一个成功；另一个等待/失败；无 last-write-wins | 两 run 结果、资源最终值 |
| PG-07 | 备份恢复 | 备份 → 恢复 → 查询 | 恢复到可查询状态；权威/证据历史一致 | pg_dump/恢复日志、校验查询 |
| PG-08 | 迁移回滚 | 应用一版 schema/迁移 → 回滚 | 数据+schema 回到前一版本；无静默丢失 | 迁移版本表、diff、回滚日志 |
| PG-09 | D1 阈值阶段重算 | 阈值/档位推进并终结 → 检查下一档 | 触发下一档重算；无漏审；终态不回退 | threshold_stage、触发记录、审计 |
| PG-10 | D6/D7 派生原子性 | 派生导出中途失败/中断 | 单快照原子可用或保留旧快照；三清单一致；无部分落盘 | 快照状态、文件/行校验 |
| PG-11 | D9 revision 固定 | 两 run 使用不同 registry/Blueprint revision | 跨 run 不一致写入被拒并记录；同 run 内一致 | revision_pin、拒绝日志 |
| PG-12 | D8 预留释放/重试 | 预留后崩溃/取消 | 预留释放；同幂等键可重试；无永久泄漏 | budget_reservation、重试结果 |

**故障注入工具（N3 细化）：** 进程 kill（仅本次集群 PID）、`pg_ctl stop -m immediate`、断网模拟（不实现）/超时桩、事务回滚、强制 EXCEPTION；不得影响系统服务/其他数据库。

## 4. 证据与审计格式

`artifacts/evidence/N3-PG/<scenario>/`：
- `command.txt`：完整命令（脱敏密码/连接串）、环境（版本/端口/数据目录）、开始/结束时间；
- `exitcode.txt`、`output.log`（关键输出）、`assertions.md`（判据与实测结果）、`cleanup.log`；
- 证据哈希清单（可选）；`PG-01…12` 未执行前一律 `NOT_RUN`，不得写 VERIFIED。

## 5. 验收与门禁

1. **前置：** 用户批准 N3（N2-12-D6）与真实 PG 验收环境（N2-12-D5 已由 §1.5 采纳原生实例）；基线/ADR 批准状态按 N2-12 结论执行。
2. **执行：** 12 场景全部执行并按 §3 断言判定；任一失败即记录失败原因，不通过。
3. **通过定义：** 全部场景满足断言 + 证据齐全 → 可建议 `DB_ACCEPTED`；否则保持 `NOT_RUN`/`FAILED`，不降级、不伪造。
4. **回滚/清理：** 每场景清理库；运行结束停库、删数据目录、删临时密码；系统服务状态复核不变。
5. **不做：** 不用 SQLite/mock 替代真实 PG；不连外部/生产库；不引入 Docker（除非用户另批）。

## 6. 风险与回退

| 风险 | 处理 |
|---|---|
| Windows 文件锁/权限导致 initdb 失败 | 换 `%LOCALAPPDATA%` 或用户指定路径；失败即停止报告 |
| 端口冲突 | 自动探测/换端口并记录；不占用固定系统端口 |
| kill 影响其他进程 | 只 kill 本脚本启动并记录的 PID；校验 `pg_ctl status` |
| 备份/迁移回滚造成数据丢失 | 只对隔离数据目录操作；先备份到外部临时路径 |
| 时间/预算不足 | 分场景执行，逐项留证据；未执行项标 `NOT_RUN` |
| 用户要求 Docker | 停止本方案，改走另行审批的容器路线 |

## 7. 当前状态与下一步

- **本文件为设计稿**：脚本未实现、PG 未执行、N3 未启动。
- 下一步（需用户批准）：N2-12 架构批准 → N3 启动批准 → 实现 `pg_local_acceptance.ps1` → 执行 PG-01…PG-12 → 验收报告与 `PROJECT_STATE` 更新。
- 本文不改变 ADR/基线状态；不修改 N1/N2 已批准内容。
