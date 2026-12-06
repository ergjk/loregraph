# P2/P3 验收运行器

`src/loregraph/acceptance_runner.py` 按固定顺序运行本机 P2/P3 验收脚本，避免手工逐个执行时漏项或写错路径。

## 用法

```powershell
$env:PGPASSWORD = (Get-Content 'D:\loregraph-pg-acceptance\pw.txt' -Raw).Trim()
$env:PGCLIENTENCODING = 'UTF8'
$env:PYTHONPATH = 'D:\loregraph-next\src'
python -m loregraph.acceptance_runner --suite p2p3 --json --out artifacts\evidence\DB_FIRST\ACCEPTANCE_RUN_20261205.json
python -m loregraph.acceptance_runner --suite sql --database lg_p1_align --json --out artifacts\evidence\DB_FIRST\ACCEPTANCE_RUN_SQL_20261205.json
```

- 两个套件：`p2p3`（P2-01…P2-09 + P3-01，10 项）与 `sql`（M1-01…M6-01、P0-02、P1-01、P1-02，9 项）。
- 脚本清单在 `SCRIPTS`/`SQL_SCRIPTS` 中显式列出，不自动发现。
- `.ps1` 用 `powershell -NoProfile -ExecutionPolicy Bypass -File`；`.py` 用当前 Python。
- 任一项非零立即停止，返回 1；前置缺失（`PGPASSWORD` 或脚本不存在）返回 2。
- `--out` 写 UTF-8 JSON；不要用 PowerShell `>` 重定向（会写 UTF-16）。

## 边界

- 只运行本机隔离库脚本，不启动数据库、不建库、不清理业务数据（脚本自身负责）。
- 不是 CI：不并行、不重试、不聚合覆盖率。
- 当前 `p2p3` 10/10、`sql` 9/9 全部通过。
