# RUNBOOK（本地/隔离环境运行手册，T-099）

> AI 生成声明 / AI-Generated Notice：本文件由 AI 代理在用户授权下生成，需人工复核。

## 1. 前置

- Windows + PowerShell；本机 PostgreSQL 18.x 二进制（默认 `C:\Program Files\PostgreSQL\18\bin`）。
- 不安装依赖、不使用 Docker、不连接生产库。
- 密钥放 `D:\loregraph-secrets\`（`model.env`/`staging.env`），**不入库**。

## 2. 快速验收

```powershell
# 迁移台账/幂等
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\harness\pg_local_acceptance.ps1 -Action migrate
# 数据质量
... -Action dq
# 规模基准（合成）
... -Action bench
# CLI E2E
... -Action cli
# N5 RKS / N6 Wiki / N7 评测（N7 需 model.env）/ N8 备份+安全
... -Action n5 ; -Action n6 ; -Action n7 ; -Action n8
```

每个 action 自建/清理隔离集群与测试库；结束后确认系统服务仍为 Stopped/Disabled、端口释放。

## 3. 迁移

```powershell
# 启动集群（由 harness 初始化后）
powershell ... scripts\harness\apply_migrations.ps1 -Database <db>
```

幂等：已登记版本 SKIP；`admin.schema_migration` 记录 checksum。

## 4. 发布包

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\harness\build_release.ps1 -Version 0.2.0
```
产物：`artifacts/releases/*.zip` + `RELEASE_NOTES.md`（含 SHA256）；不含数据/密钥/原文。

## 5. 回滚

- 数据：删除隔离数据目录/测试库（工作区外）。
- 代码：`git checkout <tag>`（本地；不 push 回退）。
- 外部模型：无需撤销（无状态），删除/轮换 key 由用户负责。

## 6. 故障排查

| 现象 | 处理 |
|---|---|
| `cluster already initialized` | 先 `-Action cleanup` |
| 端口占用 | harness 会失败；改用 `-Port` 或清理占用 |
| `psql not found` | 检查 `-PgBin`/PATH |
| N7 失败 | 检查 `D:\loregraph-secrets\model.env` 与网络/额度 |
| release_check 失败 | 检查 remote/密钥模式/AI 声明 |

## 7. 不做

- 不连生产库；不装依赖（需批准）；不 push 密钥；不把原文提交仓库。
