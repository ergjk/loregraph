# CLI 契约（T-088，v0.1）

> AI 生成声明 / AI-Generated Notice：本文件由 AI 代理在用户授权下生成，需人工复核。

| 项 | 值 |
|---|---|
| 入口 | `python src/loregraph/cli.py <command>` |
| 依赖 | Python 标准库 + 本机 `psql`（无第三方包） |
| 配置 | `--database/--host/--port/--user/--env-file`；或环境变量 `PGHOST/PGPORT/PGUSER/PGPASSWORD/PGDATABASE`；staging 文件 `staging.env` 用 `--env-file` |
| 退出码 | 0 成功；2 参数/配置错误；3 数据库错误；1 其他错误 |

## 子命令

| 命令 | 说明 | 示例 |
|---|---|---|
| `version` | CLI/环境信息 | `python src/loregraph/cli.py version` |
| `status` | DB 计数（novel/version/entity/assertion/canonical/snapshot） | `... status --database loregaph_ci` |
| `search --query Q --position P [--limit N]` | 按阅读位置防剧透搜索（wiki.lg_search） | `... search --query secret --position 3` |
| `wiki --out DIR` | 生成静态 Wiki/时间线/图谱/搜索示例 | `... wiki --out artifacts/wiki` |
| `eval --extraction F --gold G --out M` | 评测指标（调用 eval.py） | `... eval --extraction e.json --gold gold.json --out m.json` |

## 安全与限制

- 密码不打印（`status` 输出中 PGPASSWORD 掩码）；日志不写密钥。
- 不连接生产库；仅隔离/本地或 staging。
- `wiki/eval` 通过子进程调用既有脚本，行为与直接调用一致。
- 本契约随 CLI 版本演进；破坏性变更需登记 DECISIONS。
