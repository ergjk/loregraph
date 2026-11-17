# CI 设计（T-080，GitHub Actions，无 Docker）

| 项 | 值 |
|---|---|
| 目标 | 每次 push/PR 自动验证迁移与核心 SQL 验收（N4/N5/N6），不依赖本地 Docker/依赖安装 |
| 运行环境 | GitHub-hosted `ubuntu-latest`；**不本地安装**；CI 内用 apt 安装 `postgresql`（CI 环境专用，非本地约束） |
| 数据库 | 临时 PostgreSQL 16/17（apt 默认版本）；创建 `loregraph_ci` 库与 `loregraph` 用户 |
| 步骤 | checkout → 安装/启动 PG → 建库用户 → 迁移 001…007（**应用两遍验证幂等**）→ 运行 SQL 验收 → Python 语法编译 → release_check（无密钥/remote 合规） |
| SQL 验收范围 | `N4-01_schema.sql`、`N5-01_rks.sql`、`N5-02_conflict.sql`、`N6-01_seed.sql`+`N6-02_views.sql`；`PG-01…12` 与 `N4-02/N4-03`（stub/模型数据依赖）不在 CI 首批 |
| 不跑 | 真实模型调用（无 key 入 CI）、N7 评测、N8 备份恢复（依赖 pg_ctl 编排）、本地 PowerShell harness |
| 触发 | `push`（main）、`pull_request` |
| 失败处理 | 任一步非零即失败；日志保留 |
| 限制 | apt 版本与本地 18.6 不同；CI 只验证 SQL 语义与幂等，不代表本地验收通过 |
