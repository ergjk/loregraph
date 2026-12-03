# 6 小时最终全新库回归（lg_6h_final）

- 日期：2026-12-03 晚 / 2026-12-04 00:05（Asia/Shanghai）
- 目标：从零重建数据库，验证 001–019 安装、P1 v1→v2 导入、全部 SQL 验收、只读导出/质量扫描，而不是只在历史库上“通过”。
- 环境：本机隔离 PostgreSQL 18.6，`127.0.0.1:55432`，用户 `loregraph`；不连接生产/staging。
- 结论：`VERIFIED`（仅本机隔离、空白库；不代表生产/性能/并发/完整 QA）。

## 1. 建库与迁移

```powershell
psql ... -c "DROP DATABASE IF EXISTS lg_6h_final WITH (FORCE);"
psql ... -c "CREATE DATABASE lg_6h_final;"
powershell -File scripts\harness\apply_migrations.ps1 -Database lg_6h_final
```

结果：001–019 全部 `APPLY`，`MIGRATIONS_OK`，exit 0；只有 `IF NOT EXISTS` NOTICE。

## 2. P1 导入

```powershell
python src\loregraph\p1_import.py import --book-json tests\fixtures\p1_mini\book.json --text-dir tests\fixtures\p1_mini\text --database lg_6h_final --json
python src\loregraph\p1_import.py import --book-json tests\fixtures\p1_mini\book.json --text-dir tests\fixtures\p1_mini\text_v2 --database lg_6h_final --parent-version ver_p1_minisha25683357202a53_8966bf2d --change-reason "6h fresh v2" --json
```

- v1：`version_no=1`、`ver_p1_minisha25683357202a53_8966bf2d`、4 spans/4 evidence。
- v2：`version_no=2`、`parent_version=ver_p1_mini...8966bf2d`、4 spans/4 evidence。
- 说明：`--parent-version` 接受父版本 **contract_id**（文档已注明）；传 UUID 会报 `parent version not found`，这是预期语义而非数据缺失。

## 3. 计数与结构

```sql
SELECT ... FROM source.source_version / span / evidence / assertion / version_alignment;
```

结果：`versions=2, active=1, spans=8, valid_evidence=8, assertions=4, alignments=1`；v1 `superseded`、v2 `active`。

## 4. SQL 验收

对 `lg_6h_final` 顺序执行：

```text
M1-01.sql  EXIT=0
M2-01.sql  EXIT=0  M2_ACCEPTANCE_OK
M3-01.sql  EXIT=0
M4-01.sql  EXIT=0
M5-01.sql  EXIT=0
M6-01.sql  EXIT=0
P1-01_correction_alignment.sql  EXIT=0  P1_ACCEPTANCE_OK
P1-02_parent_guard.sql  EXIT=0  P1_PARENT_GUARD_OK
```

## 5. 只读导出与质量扫描

```text
python src\loregraph\contract_export.py export --database lg_6h_final --out "$env:TEMP\fresh-6h-export.jsonl"
{"ok":true,"contract_version":"1.0.0","objects":25,"by_type":{"Work":1,"Document":1,"SourceVersion":2,"Chapter":4,"Span":8,"Evidence":8,"Alignment":1},"unsupported":["Assertion","ChangeCursor","Collection","Entity","Event","Interpretation"]}
EXPORT=0

python src\loregraph\quality_scan.py --database lg_6h_final
critical=[]；warnings=2（assertion subjects 4 / entity objects 2 未解析）；ok=true
QUALITY=0
```

说明：fresh 库未插入 ExtractionRun，故导出 25（P2-01 的 26 含临时运行记录）；质量 warning 来自实体表为空/P1 未做实体归一，不是导入丢失。

## 6. 限制

- 仅 `lg_6h_final`、本机隔离；未做并发/故障/性能/生产/staging。
- 未插入 ExtractionRun、ChangeRequest、ChangeSet；P2/P3 的非空 CR/CS 场景仍由 `lg_final_e2e`/P2-04 覆盖。
- M1–M6 SQL 的 NOTICE 输出未逐条保存；以 exit 0 与标记行为准。
