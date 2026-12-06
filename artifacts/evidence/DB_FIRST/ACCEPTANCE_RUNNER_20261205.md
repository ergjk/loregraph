# P2/P3 验收运行器（2026-12-05）

## 目的

把 P2/P3 验收从手工逐个执行改为固定顺序、单一入口，降低漏跑/路径错误风险。

## 产物

| 文件 | 大小/行 | SHA256 |
|---|---|---|
| `src/loregraph/acceptance_runner.py` | 3,682 B / 119 | `BAA96693…87CD6` |
| `tests/unit/test_acceptance_runner.py` | 1,162 B / 34 | `0EEDF0EE…7E7F5` |
| `artifacts/evidence/DB_FIRST/ACCEPTANCE_RUN_20261205.json` | 2,666 B / 96 | `C03B9DA0…4EC0B` |
| `docs/operations/ACCEPTANCE_RUNNER.md` | 1,052 B / 23 | `B8665D7C…5791` |

## 执行

```powershell
$env:PGPASSWORD = (Get-Content 'D:\loregraph-pg-acceptance\pw.txt' -Raw).Trim()
$env:PGCLIENTENCODING = 'UTF8'
$env:PYTHONPATH = 'D:\loregraph-next\src'
python -m loregraph.acceptance_runner --json --out artifacts\evidence\DB_FIRST\ACCEPTANCE_RUN_20261205.json
```

退出码 0；结果 `{"ok": true, "total": 10, "completed": 10, "failed": []}`。

## 实测结果（`lg_p1_align`）

| 脚本 | 结果 |
|---|---|
| P2-01_export.ps1 | `P2_EXPORT_OK objects=26` |
| P2-02_api.ps1 | `P2_API_OK objects=8 pages=3 changes=2` |
| P2-03_api_concurrency.py | `P2_API_CONCURRENCY_OK requests=32 status=200` |
| P2-04_changeset_export.py | `P2_04_CHANGESET_EXPORT_OK seq=33` + `CLEANUP_OK` |
| P2-05_export_determinism.py | `P2_DETERMINISM_OK objects=25` |
| P2-06_readiness_alias.py | `P2_READINESS_ALIAS_OK before=0 after=1` |
| P2-07_api_auth.ps1 | `P2_API_AUTH_OK` |
| P2-08_binding_entities.py | `P2_08_BINDING_OK total=4 fully_bound=4` |
| P2-09_binding_ambiguity.py | `P2_09_AMBIGUITY_OK subject_ambiguous=2` |
| P3-01_quality.ps1 | `P3_QUALITY_OK assertions=81 warnings=5` |

## 单测

`python -m unittest tests.unit.test_acceptance_runner -q` → `Ran 4 tests ... OK`。

## 限制

- 不启动数据库/不建库；要求已有隔离集群与 `PGPASSWORD`。
- 固定顺序、串行执行，不是并行 CI。
- 只覆盖 P2/P3；M1–M6、P1、PITR/down 仍由各自脚本负责。
- 不连接生产/staging，不产生正式验收结论。

## 2026-12-05 SQL 套件补充

- `--suite sql --database lg_p1_align`：M1-01…M6-01、P0-02、P1-01、P1-02 共 9 项全部 exit 0。
- 结果：`{"ok": true, "suite": "sql", "total": 9, "completed": 9, "failed": []}`；JSON 见 `ACCEPTANCE_RUN_SQL_20261205.json`。
- 单测更新为 5 项（增加 `sql_command` 检查），全量 120 tests。
- SQL 脚本均为 rollback-only 或自清理；down/legacy 脚本刻意不纳入。
- 2026-12-05 追加 P2-10：`p2p3` 套件 11/11 通过；`P2_10_VALID_EVIDENCE_OK`。
