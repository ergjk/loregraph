# FULL REGRESSION — 2026-12-04

## 范围

本机隔离 PostgreSQL 18.6，`127.0.0.1:55432`，数据库 `lg_p1_align`；HEAD `a4d7137`；未连接生产/staging。

## 命令与结果

| 脚本 | 结果 | 退出码 |
|---|---|---|
| `tests/pg/P2-01_export.ps1` | `P2_EXPORT_OK objects=26` | 0 |
| `tests/pg/P2-02_api.ps1` | `P2_API_OK objects=8 pages=3 changes=2` | 0 |
| `tests/pg/P2-03_api_concurrency.py` | `P2_API_CONCURRENCY_OK requests=32 status=200` | 0 |
| `tests/pg/P2-04_changeset_export.py` | `P2_04_CLEANUP_OK requests=0 changesets=0` | 0 |
| `tests/pg/P2-05_export_determinism.py` | `P2_DETERMINISM_OK objects=25 hash=9f52972a…` | 0 |
| `tests/pg/P2-06_readiness_alias.py` | `P2_READINESS_ALIAS_OK before=0 after=1` | 0 |
| `tests/pg/P2-07_api_auth.ps1` | `P2_API_AUTH_OK` | 0 |
| `tests/pg/P3-01_quality.ps1` | `P3_QUALITY_OK assertions=81 orphans=77 warnings=5 strict_exit=1` | 0 |

单元测试：99 tests OK（同日基线）。

## 说明

- `P2-01` 的 26 对象包含临时 `ExtractionRun`（脚本 finally 删除）；`P2-05` 的 25 对象为无临时运行记录时的基线。
- `P2-06` 不接受数据库参数（固定使用 `lg_p1_align`）；首次误传 `lg_p1_align` 报 argparse exit 2，去掉参数后通过。
- `P2-03` 只证明 32 并发请求均 200，不证明延迟/吞吐/结果一致性。
- 未重跑 M1–M6/P1 SQL（本轮未改 schema）；未连接生产/staging；无独立 QA。
- 结论：P2/P3 只读面在本机隔离库上无回归；不是生产验收。

## 2026-12-05 全套只读接口回归

在 `lg_p1_align`（隔离库）顺序执行 10 个脚本，全部 exit 0：

- P2-01 `P2_EXPORT_OK objects=26`
- P2-02 `P2_API_OK objects=8 pages=3 changes=2`
- P2-03 `P2_API_CONCURRENCY_OK requests=32 status=200`
- P2-04 `P2_04_CLEANUP_OK requests=0 changesets=0`
- P2-05 `P2_DETERMINISM_OK objects=25`
- P2-06 `P2_READINESS_ALIAS_OK before=0 after=1`
- P2-07 `P2_API_AUTH_OK`
- P2-08 `P2_08_BINDING_OK total=4 fully_bound=4`
- P2-09 `P2_09_AMBIGUITY_OK subject_ambiguous=2 cross_type_duplicates=1`
- P3-01 `P3_QUALITY_OK warnings=5 strict_exit=1`

限制：P2-08/09 临时插入实体并 finally 清理；仅本机隔离库，不代表生产。

## 2026-12-05 复跑（HEAD 1901cb2）

- 环境：本机隔离 PG 18.6，127.0.0.1:55432，`PGPASSWORD` 从 `D:\loregraph-pg-acceptance\pw.txt` 读取；`PGCLIENTENCODING=UTF8`。
- PowerShell 脚本：P2-01、P2-02、P2-03、P2-07、P3-01；Python 脚本：P2-03、P2-04、P2-05、P2-06、P2-08、P2-09；全部 exit 0。
- 关键输出：`P2_EXPORT_OK objects=26`、`P2_API_OK`、`P2_API_CONCURRENCY_OK 32/200`、`P2_04_CHANGESET_EXPORT_OK seq=31`、`P2_DETERMINISM_OK objects=25 hash=9f52972a…`、`P2_READINESS_ALIAS_OK before=0 after=1`、`P2_08_BINDING_OK total=4 fully_bound=4`、`P2_09_AMBIGUITY_OK subject_ambiguous=2 fully_bound=0`、`P3_QUALITY_OK warnings=5`。
- 注：P2-01 的 26 对象包含临时 ExtractionRun；P2-05 的 25 对象是 `lg_p1_align` 当前无运行记录时的全量，不是矛盾。
