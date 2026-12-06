# Cold-start verification（2026-12-06）

## 目标

验证当前 HEAD 可在无本地未提交状态、无已建库数据的情况下，从零安装 001–019 并通过 M1–M6 数据库验收与 127 项单测。仅本机隔离 PostgreSQL（127.0.0.1:55432），不连接生产/staging。

## 环境

- 源仓库：`D:\loregraph-next`
- 被测提交：`0bc6f54`（冷克隆时的 HEAD）
- 冷克隆：`%TEMP%\lg-cold-20261206200940`（`git clone --no-hardlinks .`）
- Python 3.14.7；PostgreSQL 18.6（隔离集群，用户 loregraph）
- 新库：`lg_cold_127`

## 命令与结果

```powershell
git clone --no-hardlinks . $env:TEMP\lg-cold-20261206200940
# clone exit 0
$env:PYTHONPATH = "$clone\src"
python -m unittest discover -s tests\unit
# Ran 127 tests in 1.509s / OK / exit 0

psql ... -c "CREATE DATABASE lg_cold_127;"
powershell -File scripts\harness\apply_migrations.ps1 -Database lg_cold_127
# APPLY 001…019；MIGRATIONS_OK；exit 0

# 依次执行 tests/pg/M1-01.sql … M6-01.sql
# M1_ACCEPTANCE_OK works=2 documents=2 versions=2 evidence=1 sequence_last=4
# M2_ACCEPTANCE_OK alignment=aln_...
# M3_ACCEPTANCE_OK request=... change=... rollback=...
# M4_ACCEPTANCE_OK cursor_next=2 v2_seq=3
# M5_ACCEPTANCE_OK valid_and_pending_checks
# M6_ACCEPTANCE_OK run=run_... version=ver_...
```

## 结论

`VERIFIED`（隔离范围）：冷克隆单测 127/127、迁移 001–019 从零成功、M1–M6 六项 SQL 验收全部 exit 0；P1 冷启动导入 v1/v2 并通过 P1-01。

## 限制

- P1 冷启动补充见文末；P2 API 未在冷库重跑（依赖其自有夹具/种子），已在 `lg_p1_align` 验证。
- 未做 M1–M6 回滚演练、并发/独立 QA，未连接 staging/生产。
- 冷克隆与新库已在验证后清理（不保留临时数据）。

## P1 冷启动补充（同轮）

- 另建 `lg_cold_p1`，从 001–019 `MIGRATIONS_OK`。
- 在冷克隆中运行 `p1_import.py`：v1 `stored_authorized`、4 spans/4 evidence/4 assertions，v1 contract `ver_p1_minisha25683357202a53_8966bf2d`；v2 以 v1 为父版本，v2 contract `ver_p1_minisha2564384b60eedd_f76452f9`，v1 `superseded`、v2 `active`。
- `P1-01_correction_alignment.sql` → `P1_ACCEPTANCE_OK`，exit 0（含 CR→review→apply→rollback 与章级 Alignment）。
- 临时库与冷克隆已清理。仍未在冷库重跑 P2 API（P2 依赖其自有夹具/种子）。

## 2026-12-06 增量复核（HEAD 9dc04f0）

- 在 `9dc04f0` 冷克隆中复跑 `python -m unittest discover -s tests\unit -q`：129 tests OK，exit 0。
- 覆盖新增的实体/断言复核分页单测；未重跑数据库迁移矩阵（001–019 与 M1–M6 已在 `c35f0ff` 验证，之后仅 API/测试变更）。
