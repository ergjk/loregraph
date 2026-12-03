# P1/P2/P3 最终回归证据（2026-12-03）

**状态：** `VERIFIED`（仅本机隔离库 `lg_p1_align`；不代表生产/staging）
**执行者：** Lead（非独立 QA；独立复核见 `QA_RELEASE_2_20261203.md`）
**时间：** 2026-12-03 23:05–23:10（Asia/Shanghai）

## 1. 环境

- PostgreSQL 18.6，127.0.0.1:55432，用户 `loregraph`，库 `lg_p1_align`；连接密码来自本机 `D:\loregraph-pg-acceptance\pw.txt`（不写入仓库）。
- Python 3.14.7；工作区 HEAD `1809689`（执行前），无生产/staging 连接。

## 2. SQL 验收（逐条脚本，`ON_ERROR_STOP=1`）

| 脚本 | 结果 |
|---|---|
| `tests/pg/M1-01.sql` | exit 0，`M1_ACCEPTANCE_OK` |
| `tests/pg/M2-01.sql` | exit 0，`M2_ACCEPTANCE_OK alignment=aln_eecf3be4-...` |
| `tests/pg/M3-01.sql` | exit 0，`M3_ACCEPTANCE_OK request=... change=... rollback=...` |
| `tests/pg/M4-01.sql` | exit 0，`M4_ACCEPTANCE_OK cursor_next=20 v2_seq=21` |
| `tests/pg/M5-01.sql` | exit 0，`M5_ACCEPTANCE_OK valid_and_pending_checks` |
| `tests/pg/M6-01.sql` | exit 0，`M6_ACCEPTANCE_OK run=run_407b9199-...` |
| `tests/pg/P1-01_correction_alignment.sql` | exit 0，`P1_ACCEPTANCE_OK doc=5b6e78e3-... alignment=78fabc48-... change=318c7cf2-... rollback=df4d6b5c-...` |
| `tests/pg/P1-02_parent_guard.sql` | exit 0，`P1_PARENT_GUARD_OK` |

## 3. P1/P2/P3 端到端脚本

- `tests/pg/P1-03_review_race.ps1` → `P1_REVIEW_RACE_OK review=accept-only revision=2 applies=1 review_block_ms=3043 apply_block_ms=2090`，exit 0。
- `tests/pg/P2-01_export.ps1` → `P2_EXPORT_OK objects=26 by_type={"Alignment":1,"Chapter":4,"Document":1,"Evidence":8,"ExtractionRun":1,"SourceVersion":2,"Span":8,"Work":1}`，exit 0；JSONL 逐行校验 `{"ok": true, "checked": 26, "errors": []}`。
- `tests/pg/P2-02_api.ps1` → `P2_API_OK objects=8 pages=3 changes=2 contract=1.0.0`，exit 0。
- `tests/pg/P2-03_api_concurrency.py` → `P2_API_CONCURRENCY_OK requests=32 status=200`，8 workers，failures 0，exit 0。
- `tests/pg/P3-01_quality.ps1` → `P3_QUALITY_OK assertions=81 orphans=77 warnings=4 strict_exit=1`，exit 0（`--strict` 按预期返回 1，脚本断言后退出 0）。

## 4. 单测与门禁（同一工作树）

- `python -m unittest discover -s tests\unit` → `Ran 80 tests` + `OK`，exit 0。
- `precommit_check.ps1` → `registered=358 disk=365`、`PRECOMMIT_OK`，exit 0。
- `check_file_hashes.py --check` → `rows=287 mismatches=0 missing=0`，exit 0。

## 5. 结论

在本机隔离库上，M1–M6、P1-01/P1-02、P1-03 并发冲突、P2 导出 26 对象/API/32 请求并发、P3 结构扫描均按预期通过；本轮为最终整体回归，不新增数据修复。

## 6. 未覆盖 / 限制

- 未连接生产/staging；未做真实模型重跑、完整 G-09 独立 QA、跨机/RPO/RTO、P2 Assertion/Event/Interpretation 导出、鉴权/生产化。
- P1-03 只覆盖同一 CR 并发 review/apply；不覆盖多 CR、崩溃恢复、连接池竞态。
- P3 只做结构扫描，不做精度评测；`orphans=77` 主要来自 ref-only 样书（无逐字证据可接受）。
- 本证据为 Lead 自测，不等同独立 QA 终验。

## 7. 额外：全新库 001–019 + P1 mini 导入复验

在 `lg_final_e2e`（执行前不存在）上：

- `apply_migrations.ps1 -Database lg_final_e2e` → 001–019 全部 APPLY，`MIGRATIONS_OK`。
- `p1_import.py import --text-dir text` → v1 imported（4 spans/4 evidence/4 assertions，version_no=1）。
- `p1_import.py import --text-dir text_v2 --parent-version ver_p1_minisha25683357202a53_8966bf2d` → v2 imported（parent=v1，4/4/4，version_no=2）。
- M1-01…M6-01、P1-01、P1-02 在 `lg_final_e2e` 全部 exit 0。
- P2-01 → `P2_EXPORT_OK objects=26`；P2-02 → `P2_API_OK objects=8 pages=3 changes=2`；均 exit 0。
- P2-03 → `P2_API_CONCURRENCY_OK requests=32 status=200`（显式传入 `lg_final_e2e`）；P3-01 期望 81 断言，不适用于 4 断言 mini fixture。
- 该复验证明“空库安装 001–019 + CLI v1/v2 导入 + P1/P2 验收”可复现；未做 P3 精度/生产/staging。
