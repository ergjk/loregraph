# N3 证据 — PostgreSQL harness 端到端冒烟（2026-11-17）

| 项 | 值 |
|---|---|
| 性质 | **N3 验收证据**（骨架层）；不表示 PG-01…12 已执行 |
| 环境 | Windows；原生 PostgreSQL **18.6**（无 Docker）；隔离集群 `D:\loregraph-pg-acceptance\data`（工作区外），`127.0.0.1:55432`，scram，独立账号 `loregraph` |
| 命令 | `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\harness\pg_local_acceptance.ps1 -Action all` |
| 退出码 | **0** |
| 结果 | INIT_OK → START_OK（pid 16088）→ APPLY_OK（**10 表 / 12 函数**）→ `PostgreSQL 18.6 ... 64-bit` → RUNTIME_TABLES=**10** → RUNTIME_FUNCTIONS=**12** → SMOKE_OK → CLEANUP_OK |
| 清理 | 数据目录已删除；临时密码已删除；端口 55432 **RELEASED** |
| 系统服务 | `postgresql-x64-18` = **Stopped / Disabled**（未被启动/修改） |
| 产物 | `migrations/001_runtime.sql`、`migrations/002_runtime_functions.sql`、`scripts/harness/pg_local_acceptance.ps1` |
| 边界 | 无依赖安装、无 Docker、无外部模型、无 Git 写；未连外部/生产库；**PG-01…PG-12 未执行（`NOT_RUN`）** |

## 已知问题与修复记录

1. `pg_ctl start` 若用输出捕获管道（`$out = & pg_ctl ...`）会因 postgres 继承管道导致调用挂起 → harness 改为直接调用（不捕获）。
2. `Start-Process -Wait` 会等待 pg_ctl 的子进程 postgres 退出 → 同样挂起 → 移除 Start-Process，直接 `& pg_ctl ... start`。
3. `pg_ctl status` 在数据目录不存在时写入 stderr，`$ErrorActionPreference='Stop'` 下会抛异常 → cleanup 用 `cmd /c ... status >nul 2>&1` 并检查退出码。

## 下一步

- 实现 PG-01…PG-06、PG-09、PG-11、PG-12 场景（runtime schema 可验证部分）；
- PG-07/08/10 待数据域/迁移/派生域就绪后执行；
- 全部通过前 `DB_ACCEPTED` 不成立。
