# 批次 2 证据 — 工程化（T-080…T-083，2026-11-17）

| 任务 | 结果 |
|---|---|
| T-080 CI 设计 | `docs/plans/CI_DESIGN.md`（Ubuntu + apt PostgreSQL，无 Docker；迁移幂等 + N4-01/N5-01/N5-02/N6-01/N6-02 + 语法/secret） |
| T-081 CI 实现 | CI 工作流模板 `docs/plans/ci.yml.template`；**推送被 GitHub 拒绝**：当前 gh OAuth token 缺 `workflow` scope（无法创建/更新 `.github/workflows/*`）。状态：`BLOCKED`（需用户 `gh auth refresh -s workflow` 后启用）；已开 GitHub issue 跟踪；其余批次2内容已 push（commit `53e3754`） |
| T-082 离线发布包 | `scripts/harness/build_release.ps1` → `artifacts/releases/loregraph-v0.1.0-20261117-220500.zip`（309,062 B；SHA256 `EE3FE137351AE324AD94433EB19B7DF9489F0105D7BEFA7C45DCA01C9858AFEC`）+ `RELEASE_NOTES.md`；excluded data/keys/原文 |
| T-083 预提交检查 | `scripts/harness/precommit_check.ps1`：AI 声明/secret/python 语法/计数；首次运行 file-count FAIL（新文件未登记，预期），登记后应 PASS |

## 命令与结果

```text
build_release.ps1 -Version 0.1.0
BUILD_RELEASE_OK zip=...sha256=EE3FE137... bytes=309062
```

## 限制

- CI 未在本地/远程触发验证（推送后由 GitHub Actions 执行；本地无 Docker/无 apt）。
- apt PostgreSQL 版本与本地 18.6 可能不同；CI 仅验证 SQL 语义与迁移幂等。
- 发布包为源码/迁移/文档快照，不含数据/密钥/原文；未签名。
- 预提交检查依赖 `release_check.py`（允许 origin 为本仓库）。

## 下一步

登记后重跑 precommit 通过 → 提交 + push → 观察 GitHub Actions 结果；随后批次 3（CLI/API）。
