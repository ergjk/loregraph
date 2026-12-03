# BL-027c 逻辑备份/恢复演练（P1 隔离库）

**日期：** 2026-12-03（Asia/Shanghai）
**范围：** 本机隔离 PostgreSQL 18.6（127.0.0.1:55432，用户 `loregraph`），数据库 `lg_p1_align`。
**授权：** 用户 2026-12-02“需要授权的，你研究后可以直接执行”；用户 2026-12-03 6 小时任务与“接着往下，把剩余任务完成”。
**不包含：** 生产/staging、迁移 down 脚本、PITR、跨机恢复、完整 QA 验收。

## 1. 目的

BL-027 把“回滚演练”列为 M1–M6/P1 的残留验证。本轮先做可复现的**逻辑备份 + 恢复**演练，证明当前 P1 数据可以从 `pg_dump` 恢复；这不等于迁移回滚脚本验证，也不等于 PITR。

## 2. 命令与结果

环境变量 `PGPASSWORD` 从 `D:\loregraph-pg-acceptance\pw.txt` 读取，未写入本文件。

```powershell
$bin='C:\Program Files\PostgreSQL\18\bin'
$dump=Join-Path $env:TEMP 'lg_p1_align_20261203.dump'
& "$bin\pg_dump.exe" -h 127.0.0.1 -p 55432 -U loregraph -d lg_p1_align -Fc -f $dump
# DUMP_EXIT=0；dump 大小 167,412 B

& "$bin\dropdb.exe" -h 127.0.0.1 -p 55432 -U loregraph --if-exists --force lg_p1_restore
# DROP_EXIT=0
& "$bin\createdb.exe" -h 127.0.0.1 -p 55432 -U loregraph lg_p1_restore
# CREATE_EXIT=0
& "$bin\pg_restore.exe" -h 127.0.0.1 -p 55432 -U loregraph -d lg_p1_restore --no-owner --no-privileges $dump
# RESTORE_EXIT=0
```

恢复库与源库的同一查询结果一致：

```text
document | source_version | span | evidence | assertion | alignment | change_set
1        | 2              | 8    | 8        | 4         | 1         | 0
```

查询命令：

```sql
SELECT (SELECT count(*) FROM source.document),
       (SELECT count(*) FROM source.source_version),
       (SELECT count(*) FROM source.span),
       (SELECT count(*) FROM evidence.evidence),
       (SELECT count(*) FROM knowledge.assertion),
       (SELECT count(*) FROM source.version_alignment),
       (SELECT count(*) FROM governance.change_set);
```

清理：`dropdb --if-exists --force lg_p1_restore` → exit 0；删除临时 dump → 成功。

## 3. 结论

- `VERIFIED`（隔离库、逻辑备份/恢复）：`pg_dump -Fc` → `createdb` + `pg_restore` 后关键表计数与源库一致，无恢复错误。
- 独立 QA 已在 `QA_REVIEW_20261203.md` 附录 A 用自己的恢复库 `qa_restore_20261203` 复跑：`PASS`，计数一致、dump 167,412 B、恢复无报错；该复核只覆盖逻辑恢复。
- BL-027 的“回滚演练”只完成**逻辑恢复**部分；迁移 down/前滚、PITR、故障注入、跨机恢复仍未做。
- 不构成生产备份方案或灾难恢复验收；生产策略需单独评审（保留期、加密、异地、恢复 RTO/RPO）。

## 4. 未覆盖与风险

- 未验证 013–018/021 的 down 迁移，因为项目当前只提供前向迁移；不应把本演练表述为“迁移可回滚”。
- 未测量恢复耗时/RTO；未验证大库、并发写入、WAL 归档。
- 恢复库为同机同实例，未覆盖跨实例/跨版本恢复。
- 独立 QA 附录 A 是对逻辑恢复的复核，不改变主报告 `PASS WITH ISSUES`，也不代表 BL-027 的 down/PITR 完成。

## 5. 补充校验（2026-12-03 20:19）

首轮只比较了 7 类计数；为补强“逻辑恢复”的证据，重新 dump/restore 到 `lg_p1_restore2`，并对 13 张核心表做逐行内容哈希、序列值和约束/触发器计数比对。

命令（临时 SQL 在 `%TEMP%\p1_checksum.sql`，未入库）：

```sql
WITH rows AS (
  SELECT 'source.novel:'||row_to_json(t)::text AS x FROM source.novel t
  UNION ALL SELECT 'source.document:'||row_to_json(t)::text FROM source.document t
  UNION ALL SELECT 'source.source_version:'||row_to_json(t)::text FROM source.source_version t
  UNION ALL SELECT 'source.chapter:'||row_to_json(t)::text FROM source.chapter t
  UNION ALL SELECT 'source.chapter_version:'||row_to_json(t)::text FROM source.chapter_version t
  UNION ALL SELECT 'source.span:'||row_to_json(t)::text FROM source.span t
  UNION ALL SELECT 'source.version_alignment:'||row_to_json(t)::text FROM source.version_alignment t
  UNION ALL SELECT 'evidence.evidence:'||row_to_json(t)::text FROM evidence.evidence t
  UNION ALL SELECT 'knowledge.assertion:'||row_to_json(t)::text FROM knowledge.assertion t
  UNION ALL SELECT 'knowledge.link:'||row_to_json(t)::text FROM knowledge.evidence_assertion_link t
  UNION ALL SELECT 'governance.change_request:'||row_to_json(t)::text FROM governance.change_request t
  UNION ALL SELECT 'governance.change_review:'||row_to_json(t)::text FROM governance.change_review t
  UNION ALL SELECT 'governance.change_set:'||row_to_json(t)::text FROM governance.change_set t
)
SELECT count(*) AS rows, md5(string_agg(x, E'\n' ORDER BY x)) AS content_md5 FROM rows;
SELECT 'change_seq='||last_seq FROM governance.change_sequence;
SELECT 'constraints='||count(*) FROM pg_constraint WHERE connamespace IN
  ('source'::regnamespace,'evidence'::regnamespace,'knowledge'::regnamespace,'governance'::regnamespace,'contract'::regnamespace);
SELECT 'triggers='||count(*) FROM pg_trigger WHERE NOT tgisinternal AND tgrelid IN
  (SELECT oid FROM pg_class WHERE relnamespace IN
   ('source'::regnamespace,'evidence'::regnamespace,'knowledge'::regnamespace,'governance'::regnamespace,'contract'::regnamespace));
```

结果（源库 `lg_p1_align` / 恢复库 `lg_p1_restore2`）：

```text
rows|content_md5                    change_seq constraints triggers
39  |5b87232e63054a883fcd1b70d8d7c61f 12         263         16
39  |5b87232e63054a883fcd1b70d8d7c61f 12         263         16
```

两库逐项一致；`pg_dump` 167,412 B、`pg_restore` exit 0，查询 exit 0。随后 `dropdb --if-exists --force lg_p1_restore2` 并删除临时 dump。该补充仍不覆盖 down/PITR/跨机/RTO，也不替代完整 QA。
