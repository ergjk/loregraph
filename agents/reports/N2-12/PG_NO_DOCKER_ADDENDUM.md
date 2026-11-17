# 补充记录：无 Docker 的原生 PostgreSQL 验收可行性（P1 实测）

| 项 | 值 |
|---|---|
| 性质 | **N2-12 评审包补充记录**；不改写评审包正文、不改变任何 ADR/基线状态 |
| 日期 | 2026-11-17 |
| 依据 | 用户在计划审批中批准"无 Docker 的 PostgreSQL 验收方案"（P1 隔离集群冒烟验证） |
| 结论 | **D-05 的"真实 PostgreSQL"要求可无 Docker 满足**：使用本机已装 PostgreSQL 18.6 原生二进制，建立**独立数据目录 + 仅 localhost + 非默认端口**的临时集群，非交互创建/启动/停止/删除，**未启动/未修改系统服务与既有数据** |
| 边界 | 未安装任何组件（PG 已存在）；未连外部/生产库；未执行 PG-01…PG-12（仍 `NOT_RUN`）；未写业务代码；无 Git 写 |

## 1. 环境事实（只读 + P1 实测）

| 项 | 结果 |
|---|---|
| Docker / Podman / WSL | 均 `NOT_FOUND` |
| PostgreSQL 原生二进制 | `C:\Program Files\PostgreSQL\18\bin\`：`postgres/initdb/pg_ctl/psql` **18.6** |
| 系统服务 | `postgresql-x64-18`：**Stopped / Disabled**（P1 前后一致，未被启动/修改） |
| 隔离端口 | 55432（P1 使用，停止后 **RELEASED**） |
| 数据目录 | `D:\loregraph-pg-acceptance\data`（**工作区外**；P1 后已删除） |
| 认证 | `scram-sha-256`；仅 `127.0.0.1/32` 与 `::1/128`；`listen_addresses='127.0.0.1'` |

## 2. P1 实测记录（命令、退出码、结果）

| 步骤 | 命令（摘要） | 退出码 | 结果 |
|---|---|---|---|
| 初始化独立集群 | `initdb -D D:\loregraph-pg-acceptance\data -U loregraph --pwfile=<临时文件> --auth=scram-sha-256 -E UTF8 --locale=C` | **0** | Success；数据目录创建于工作区外 |
| 配置 | 追加 `listen_addresses='127.0.0.1'`、`port=55432`、`max_connections=20`；`pg_hba.conf` 仅 localhost/scram | 0 | 仅本机可连 |
| 启动 | `pg_ctl -D ... -l ... -o "-p 55432" start` | **0** | server started；PID 15588；监听 `127.0.0.1:55432` |
| 连接/版本 | `psql ... -c "SELECT version();"` | **0** | `PostgreSQL 18.6 on x86_64-windows, compiled by msvc-19.44.35229, 64-bit` |
| 建库 | `CREATE DATABASE loregraph_smoke;` | **0** | CREATE DATABASE |
| 冒烟查询 | `SELECT 1, current_database(), inet_server_port();` | **0** | `1 | loregraph_smoke | 55432` |
| 删库 | `DROP DATABASE loregraph_smoke;` | **0** | DROP DATABASE |
| 停止 | `pg_ctl -D ... stop -m fast` | **0** | server stopped；端口 RELEASED |
| 服务复核 | `Get-Service postgresql-x64-18` | — | **Stopped / Disabled（与 P1 前一致）** |
| 清理 | 删除外部数据目录与临时密码文件 | 0 | 数据目录不存在；临时密码不存在 |
| 工作区影响 | `git status` / 计数 / N1 哈希 | — | 受管文件仍 109；staged 0；`src/` 不存在；N1 v0.3 `229CB4F7…` 未变 |

## 3. 关键判断

1. **Docker 非硬要求**：D-05 只要求"首轮数据库验收必须使用真实 PostgreSQL"；本实测使用 PG 18.6 原生实例，满足"真实 PG"。
2. **N0 的"容器化 PG"是 Proposal**，不是已批准约束；无 Docker 的"独立数据目录 + pg_ctl"同样满足"可非交互创建/销毁 + 隔离"。
3. **隔离性**：数据目录在工作区外、独立端口、独立账号、仅 localhost、用完即删；系统服务与既有数据零改动。
4. **可复现性**：全部步骤由命令完成，退出码可核；可脚本化为 N3 的 `pg_local_acceptance.ps1`。

## 4. 对 N2-12 / N3 的影响与建议

- **N2-12-D5**（真实 PG 验收环境）：现有证据表明"原生 PG 隔离实例"是可行且更轻的选项；建议在 N3 前将其登记为验收环境方案（**N3-PG-ENV-01**），Docker 保持可选、不引入依赖。
- **N3 执行**：PG-01…PG-12 仍须在 N3 单独批准后执行；本补充记录**不宣称**任何 PG 验收通过（`NOT_RUN`）。
- **不进工作区数据**：N3 的数据目录建议继续放工作区外（如 `D:\loregraph-pg-acceptance\`），或使用可清理的项目外路径；不得提交数据/密码/连接串。
- **待用户决定**：N2-12-D5 是否采纳"原生 PG 隔离实例"作为 N3 验收环境；N3 启动仍需 N2-12-D6 批准。

## 5. 边界声明

- 本记录为补充证据与建议，不是架构基线、不是验收通过记录；未修改任何 ADR/基线状态；
- 未安装任何组件、未连接外部/生产数据库、未启动 Docker、未调用外部模型处理原文、无 Git 写；
- PG-01…PG-12 未执行（`NOT_RUN`）；未启动 N3。
