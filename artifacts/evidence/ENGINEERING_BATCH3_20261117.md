# 批次 3 证据 — 应用层（T-084…T-088，2026-11-17）

| 任务 | 结果 |
|---|---|
| T-084 CLI 入口 | `src/loregraph/cli.py`：version/status/search/wiki/eval；退出码 0/1/2/3 |
| T-085 DB API | `src/loregraph/db.py`：psql 封装、`DBError`、密码掩码 |
| T-086 CLI E2E | `tests/cli/test_cli.py` → **CLI_TEST_PASS**（status 计数 2、位置3 无泄漏、位置4 可见、非法位置 exit 2、version） |
| T-087 配置/脱敏 | `src/loregraph/config.py`：CLI/env-file/env 优先级；PGPASSWORD 输出为 `***` |
| T-088 CLI 契约 | `docs/plans/CLI_CONTRACT.md` |

## 命令

```text
powershell ... pg_local_acceptance.ps1 -Action cli
CLI_TEST_PASS
CLI_OK
exit = 0
```

## 缺陷与修复（记录）

1. `config.db_config` 把 argparse `Namespace` 当 dict 用 → AttributeError；改为支持 Namespace/dict。
2. 密码掩码保留首尾字符导致测试判定"未脱敏" → 改为固定 `***`。

## 限制

- CLI 走本机 `psql` 子进程，无第三方驱动；仅本地/隔离或 staging。
- `wiki`/`eval` 通过子进程调用既有脚本，未做统一错误映射（错误码透传）。
- 无 shell 自动补全/交互模式；未做 Windows/Linux 全平台验证（本机 Windows 通过）。
