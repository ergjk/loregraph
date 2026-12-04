# P2 契约 JSONL 导出验证（2026-12-03）

**AI 生成声明：** 本文件由 AI 代理在用户授权下生成；仅记录本机隔离环境实测，不构成生产/接口承诺。

## 1. 目标与授权
- 目标：为 DB-first P2（AI 可读接口）提供最小只读切片，验证冻结契约 v1.0.0 能由现有隔离库稳定导出并自校验。
- 授权：用户 m03771（今晚 6 小时任务）+ m04264（继续完成剩余任务）；仅本机隔离 PostgreSQL，不连接生产/staging。
- 不新增依赖、不新增迁移、不写数据库。

## 2. 环境
| 项 | 值 |
|---|---|
| 工作目录 | `D:\loregraph-next` |
| HEAD | `bf8601a`（导出实现前；本次改动未提交） |
| Python | 3.14.7 |
| PostgreSQL | 18.6，127.0.0.1:55432，用户 `loregraph` |
| 数据库 | `lg_p1_align`（P1 mini v1/v2 + 自动章级对齐） |

## 3. 实现
- `src/loregraph/contract_export.py`：psql 只读查询 → 构造 envelope → `loregraph.contract` 校验；CLI `export`。
- 导出类型：Work / Document / SourceVersion / Chapter / Evidence / Alignment / ChangeSet。
- Assertion 未导出：`knowledge.assertion` 无 `contract_id`/`work_id`，subject/object 仍为 legacy 文本；不伪造 ID。
- `tests/unit/test_contract_export.py`：3 项单元测试。
- `tests/pg/P2-01_export.ps1`：对 `lg_p1_align` 导出并断言 17 个对象、逐行契约校验。

## 4. 命令与结果
```powershell
$env:PGPASSWORD=(Get-Content 'D:\loregraph-pg-acceptance\pw.txt' -Raw).Trim()
python src\loregraph\contract_export.py export --database lg_p1_align --out artifacts\tmp\contract-export.jsonl
# {"ok": true, "contract_version": "1.0.0", "objects": 17,
#  "by_type": {"Work": 1, "Document": 1, "SourceVersion": 2, "Chapter": 4,
#              "Evidence": 8, "Alignment": 1}, "file": "artifacts\\tmp\\contract-export.jsonl"}
# exit 0
```

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File tests\pg\P2-01_export.ps1
# {"ok": true, "checked": 17, "errors": []}
# P2_EXPORT_OK objects=17 by_type={"Alignment": 1, "Chapter": 4, "Document": 1,
#   "Evidence": 8, "SourceVersion": 2, "Work": 1}
# exit 0
```

```powershell
python -m unittest discover -s tests\unit
# Ran 75 tests in ~0.9s
# OK
```
退出码：测试进程 0；PowerShell 管道 `Select-String` 因匹配行状态显示 1，不是测试失败。

## 5. 覆盖清单（2026-12-03 补强）
2026-12-03 晚补强：新增 `coverage()`、`--coverage-out`、`--require-full`，避免“只导 7 类却称完整”。

```powershell
python src\loregraph\contract_export.py export --database lg_p1_align `
  --out artifacts\tmp\export-coverage.jsonl `
  --coverage-out artifacts\tmp\export-coverage.json
# {"ok": true, "objects": 17, ... "unsupported": ["Assertion", "ChangeCursor",
#   "ChangeRequest", "Collection", "Entity", "Event", "ExtractionRun",
#   "Interpretation", "Span"]}
# exit 0

python src\loregraph\contract_export.py export --database lg_p1_align `
  --out artifacts\tmp\export-require-full.jsonl --require-full
# EXPORT_INCOMPLETE unsupported=Assertion,ChangeCursor,ChangeRequest,Collection,
#   Entity,Event,ExtractionRun,Interpretation,Span
# exit 3
```

覆盖清单明确 9 类未导出及原因；`--require-full` 作为发布门禁，当前会失败，符合“未完成不得称完整”的约束。

## 6. 覆盖与限制
- 覆盖：稳定契约 ID、父版本、章级区间、证据 span/quote/hash、自动对齐、状态字段；输出逐行通过 Schema + 领域校验。
- 未覆盖：Assertion/Event/Interpretation/ExtractionRun 导出；跨库排序稳定性；分页/游标；鉴权/限流；公共 API；生产/staging。
- `Chapter` 的 `ordinal` 由库内 `order_index-1` 生成，未回写数据库。
- 输出文件是临时验证产物，不提交；`artifacts/tmp/contract-export.jsonl` 仅本地存在。

## 7. 结论
- 状态：`IMPLEMENTED` + `UNIT_TESTED` + `DB_ACCEPTED`（仅 `lg_p1_align` 只读导出）。
- 结论：契约 v1.0.0 可由隔离库导出并通过独立校验；这是 P2 的只读最小切片，不是完整 AI 接口，也不是生产验收。
- 后续：Assertion/Entity/Event/Interpretation/ChangeRequest/ExtractionRun 导出、分页/游标、稳定排序、错误码与鉴权。

## 8. Span 导出补充（2026-12-03 晚）
为减少 Evidence 内嵌 span 与契约 Span 对象的不一致，新增 `source.span` 独立导出：
- 查询仅取 `contract_id`/父版本 `contract_id` 非空且 `end_offset > start_offset` 的 span；
- 旧 `fingerprint` 文本再次 `sha256` 为契约 `sha256:<64hex>`（不修改库内原值）；
- 支持类型从 7 类变为 8 类，未导出从 9 类降为 8 类。

```powershell
$env:PGPASSWORD=(Get-Content 'D:\loregraph-pg-acceptance\pw.txt' -Raw).Trim()
python src\loregraph\contract_export.py export --database lg_p1_align `
  --out artifacts\tmp\p2-span.jsonl --coverage-out artifacts\tmp\p2-span-coverage.json
# {"ok": true, "objects": 25, "by_type": {"Work":1,"Document":1,"SourceVersion":2,
#   "Chapter":4,"Span":8,"Evidence":8,"Alignment":1},
#  "unsupported": ["Assertion","ChangeCursor","ChangeRequest","Collection",
#                  "Entity","Event","ExtractionRun","Interpretation"]}

powershell -NoProfile -ExecutionPolicy Bypass -File tests\pg\P2-01_export.ps1
# {"ok": true, "checked": 25, "errors": []}
# P2_EXPORT_OK objects=25 by_type={"Alignment":1,"Chapter":4,"Document":1,
#   "Evidence":8,"SourceVersion":2,"Span":8,"Work":1}
# exit 0
```

范围：Span 只补对象覆盖，不代表 Assertion 映射完成；`--require-full` 仍因 8 类未导出而 exit 3。`P2-01` 已同步期望 25 个对象。

## 9. 补 ExtractRun（2026-12-03 晚）

`contract.v_extraction_run` 已包含 `id/version_id/model/prompt_hash/schema_version/params/token_usage/status/failures/started_at/finished_at`，且 `version_id` 为 SourceVersion 契约 ID，满足冻结契约。新增导出查询：

```sql
SELECT id, version_id, model, prompt_hash, schema_version, params, token_usage,
       status, failures, to_char(started_at AT TIME ZONE 'UTC', ...), ...
FROM contract.v_extraction_run
```

验证（`lg_p1_align`；P2-01 临时插入并清理一条运行记录）：

```text
{"ok": true, "objects": 26,
 "by_type": {"Work":1,"Document":1,"SourceVersion":2,"Chapter":4,
             "Span":8,"Evidence":8,"Alignment":1,"ExtractionRun":1},
 "unsupported": ["Assertion","ChangeCursor","ChangeRequest","Collection",
                 "Entity","Event","Interpretation"]}
P2_EXPORT_OK objects=26 by_type={...,"ExtractionRun":1,...}
exit 0
```

支持类型 9 类，未导出 7 类；`--require-full` 仍因 7 类未导出而 exit 3。范围：只补运行账导出，不代表 Assertion/Entity/Event/Interpretation/ChangeRequest 映射完成，也不代表真实模型运行已发生。

## 10. 补 ChangeSet 导出（2026-12-03 晚）

此前的 `P2-01` 导出 ChangeSet 类型但计数为 0，未验证真实 CR→review→apply 后的对象。新增 `tests/pg/P2-04_changeset_export.py`：在隔离库创建一个 `correct` CR，经 `review_change_request`/`apply_change_request` 形成真实 ChangeSet，调用正常 JSONL 导出器，断言：恰好 1 个 ChangeSet；`before`/`after` 精确匹配；`seq` 为大于 0 的整数；`id` 匹配 `^chg_[A-Za-z0-9_-]{24}_[0-9a-f]{8}$`。随后 `rollback_change_set`、删除探针行，并在测试内查询断言 `change_request`/`change_set` 均为 0；任一清理失败或残留行都会使测试 exit 1。

```text
python tests\pg\P2-04_changeset_export.py lg_final_e2e
# P2_04_CHANGESET_EXPORT_OK id=chg_7fd3d09a-2d34-4391-a65c-_78e80dd5 seq=15
# P2_04_CLEANUP_OK requests=0 changesets=0
# exit 0
# 复跑：P2_04_CHANGESET_EXPORT_OK id=chg_29b1584c-e63e-4410-a0fe-_457e5e5a seq=17
#       P2_04_CLEANUP_OK requests=0 changesets=0；exit 0
```

范围：只验证 ChangeSet 对象可导出/可校验及清理；`seq` 是全局变更序（含探针消耗），不是业务版本号。同日 P2-01 的 26 对象计数未包含此探针，不改变 P1-03 的并发不变量结论，也不代表 ChangeRequest 已导出（仍为 7 类未导出之一）。

## 11. 补 ChangeRequest 导出（2026-12-03 晚）

`ChangeRequest` 此前列为不导出，理由写的是“target_refs 需已验证契约 ID”。但该对象本身是治理申请记录，`target_refs` 是申请目标原样值；历史 P1 CR 可能指向 legacy assertion 业务 ID，而冻结契约要求 `asr_` ID 形态，因此这类行会被导出校验拒绝。新增只读查询：

```sql
SELECT contract_id AS id, target_kind, target_refs, kind, proposed, reason,
       evidence_ids, submitted_by, status, created_at, reviewed_by, review_note
FROM governance.change_request
WHERE contract_id IS NOT NULL
```

`P2-04` 现在同时断言：导出中恰好 1 条 ChangeRequest，`target_kind='assertion'`，`target_refs=['asr_p2_probe']`。`lg_final_e2e` 实测：

```text
P2_04_CHANGESET_EXPORT_OK id=chg_dcec5260-6be1-453b-9741-_8cebb27d seq=19 request=crq_77e2a5a2-a0ea-4af7-bdd3-_9e1f2f35
P2_04_CLEANUP_OK requests=0 changesets=0
exit 0
```

当前支持 10 类、未导出 6 类（Collection/Entity/Assertion/Event/Interpretation/ChangeCursor）。`--require-full` 仍因 6 类未导出 exit 3。限制：导出经冻结 Schema 校验 `target_refs`/`evidence_ids` 的 ID 形态，但不校验目标是否存在、是否属于同一 Work，也不做业务语义判断；legacy 业务 ID（如真实 assertion UUID）会令导出失败，探针使用 contract-shaped `asr_p2_probe`。这不代表 Assertion 映射完成，也不代表治理审批语义已通过契约测试。


## 12. 导出确定性（2026-12-04）

`build_envelopes` 现按 `_QUERIES` 类型顺序 + 对象 `id` 排序，消除无 `ORDER BY` 查询的隐含物理顺序。实测：

```text
P2_DETERMINISM_OK objects=25 hash=9f52972aac5b2def1e93c8bc295c7200d9db066d360437a2600ab3feed733835
exit 0
```

两次导出字节完全一致；限制：只验证同一数据库同一时刻的确定性，不覆盖数据变更/并发写入或跨平台字节序。

## 12. Assertion readiness 诊断（2026-12-04）

- 新增 `contract_export assertion_readiness()` 与 `readiness` 子命令；只读 SQL 统计 total/subject_resolved/literal_objects/entity_objects_resolved/with_evidence/exportable/blocked/reasons。
- `lg_p1_align`：4 条，subject_resolved=0、literal_objects=2、entity_objects_resolved=0、with_evidence=4、exportable=0；`blocked=4`，原因 subject/entity object 未解析。
- `lg_p1_20261203`：81 条，subject_resolved=0、literal_objects=41、entity_objects_resolved=0、with_evidence=4、exportable=0；`blocked=81`，另 77 条无证据链接。
- 结论：Assertion 仍不导出；先补实体归并/`work_id`/证据绑定，不能用合成 ID 造假。

## 12. Interpretation 导出（2026-12-04）

- 新增 `_query_interpretations()`：`contract_id`/`work_id`（映射 `source.novel.contract_id`）/claim/about_refs/evidence_ids（映射 `evd_`）/confidence/provenance/status；`provenance='import'` 不导出（契约枚举无 import）。
- 在 `lg_p1_align` 临时插入 `int_p2_probe` 后导出：26 对象（含 Interpretation 1），校验通过；随后删除。
- 未导出降为 5 类（Assertion/ChangeCursor/Collection/Entity/Event）。

## 13. readiness 别名解析（2026-12-04）

- `assertion_readiness` 的 subject/entity object 解析从“仅 canonical_name”改为 `canonical_name UNION entity_alias.alias`；否则别名命中会被误报为未解析。
- `tests/pg/P2-06_readiness_alias.py` 临时插入 entity + alias + assertion + evidence link，断言 `subject_resolved`/`exportable` 各 +1，finally 清理；实测 `P2_READINESS_ALIAS_OK before=0 after=1`。
- 仍为只读诊断；不导出 Assertion。

## 14. 类型过滤（2026-12-04）

- `export --type NAME`（可重复）仅写出指定对象类型；None/空保持全部。
- 纯函数 `filter_envelopes` 单测覆盖全量/空/单类型；`test_contract_export.py` 9 项通过。
- 实测 `--type Evidence`：`objects=8 by_type={"Evidence":8}`，exit 0；输出 8 行。
- 过滤不改变 `/coverage` 与 `--require-full` 语义：未导出的契约类型仍会报 `EXPORT_INCOMPLETE`。

### 13. psql 查询超时（2026-12-04）

- `_psql_json` 统一 `timeout=30`；`TimeoutExpired` 转 `ExportError`，API 返回 503，不挂起请求线程。
- 单测 `test_psql_timeout_is_export_error` 覆盖异常转换。

