# 契约 JSONL 导出（P2 只读切片）

**状态：** 已实现并在本机隔离库验证（2026-12-03）。只读，不写数据库，不连接生产/staging。

## 用途
把隔离库中的契约对象导出为 **contract v1.0.0 JSONL**，每行一个 envelope：
`{"contract_version":"1.0.0","object_type":"...","object":{...}}`。
用于外部脚本/AI 接口读取稳定 ID、版本、证据与对齐；输出可用
`python -m loregraph.contract validate <file> --jsonl` 独立复验。

## 命令
```powershell
$env:PGPASSWORD = (Get-Content 'D:\loregraph-pg-acceptance\pw.txt' -Raw).Trim()
$env:PYTHONPATH = 'D:\loregraph-next\src'
python src\loregraph\contract_export.py export `
  --database lg_p1_align `
  --out artifacts\tmp\contract-export.jsonl
```

参数：`--host`（默认 127.0.0.1）、`--port`（默认 55432）、`--user`（默认 loregraph）、
`--psql`、`--out`（必填）、`--type`（可选，可重复，只导出指定对象类型）、`--coverage-out`（可选，写覆盖清单）、`--require-full`
（存在未导出类型时 exit 3）、`--no-validate`、`--quiet`。

## 导出范围
| object_type | 来源 | 说明 |
|---|---|---|
| Work | `source.novel` | `contract_id`、标题、作者/语言（metadata 可选）、`recorded_at` |
| Document | `source.document` | `work_id` 映射为 Work 的 `wrk_`，`source_type=original_txt` |
| SourceVersion | `source.source_version` | 父版本、hash、状态、字符数、内容策略；`content` 仅授权文本 |
| Chapter | `source.chapter_version` | `ordinal` 从 0 起；char 区间 |
| Span | `source.span` | 独立 span 记录；`fingerprint` 二次哈希为契约 `sha256:` 形式 |
| Evidence | `evidence.evidence` + `source.span` | `span` 与 `quote`、`quote_hash`；写入时已由 017 校验 |
| Entity | `knowledge.entity` | `contract_id`（`ent_`）、`work_id`（`wrk_`）、type/canonical_name、aliases、status 映射；020 起可导出 |
| Assertion | `knowledge.assertion` | 021 起 `contract_id`（`asr_`）、`work_id`；主语/宾语需 accepted 实体唯一解析或 literal；valid 证据；candidate/accepted/superseded 映射 |
| Alignment | `source.version_alignment` | 章/段映射，自动或手工生成 |
| ExtractionRun | `contract.v_extraction_run` | 抽取运行版本账；`version_id` 为 SourceVersion 契约 ID |
| Interpretation | `knowledge.interpretation` | `work_id` 映射 Work 契约 ID，`evidence_ids` 映射 `evd_`；`provenance=import` 不导出 |
| ChangeRequest | `governance.change_request` | 治理申请；导出经契约校验器，`target_refs`/`evidence_ids` 必须是契约 ID 形态；legacy 业务 ID 会令整包 `EXPORT_INVALID`（不导出、不静默降级） |
| ChangeSet | `governance.change_set` | 已应用/回滚变更；seq 来自共享行锁序列 |

**Assertion 导出边界：** 021 只导出主语/宾语均可唯一解析到 accepted 实体（或非空 literal）、至少 1 条 valid 契约证据、且恰好 1 个 Work 的断言；candidate 实体、拒绝/歧义/跨 Work/无有效证据的断言不导出。`/readiness` 仍用于解释 blocked 原因，不会把不可导出行伪造为已导出。

### Assertion readiness（只读诊断）

```powershell
python -m loregraph.contract_export readiness --database lg_p1_align --json
```

输出 `assertions_total/subject_resolved/subject_ambiguous/subject_unapproved/literal_objects/entity_objects_resolved/entity_objects_ambiguous/entity_objects_unapproved/with_evidence/with_valid_evidence/with_single_work/exportable/blocked/reasons`。`with_evidence` 只表示有链接；`with_valid_evidence` 只统计 `validation_status=valid` 的证据；`subject_resolved`/`entity_objects_resolved` 只统计“恰好一个 **accepted** 实体匹配”，多个匹配记为 ambiguous；只有非 accepted 匹配则记为 unapproved。exportable 要求主语恰好 1、宾语恰好 1 或非空 literal、至少 1 条 valid 证据且恰好 1 个 Work。它只统计“在不伪造 ID 的前提下可安全映射多少条”，不做导出、不写库。`--require-exportable` 在存在 blocked 行时返回 4。当前 `lg_p1_align`（4 条）与 `lg_p1_20261203`（81 条）均 `exportable=0`，原因：`knowledge.entity`/`entity_alias` 无匹配，主语/实体宾语无法解析；样书另有 77 条无证据链接。别名与 canonical_name 都参与解析。

## 覆盖清单

`--coverage-out` 输出机器可读的 `{contract_version,supported,unsupported}`；JSONL 结果的
`unsupported` 字段列出所有未导出的契约类型及原因。`--require-full` 用于发布门禁：只要
仍有未导出类型就 `exit 3`，避免把“导出 13 类”误称为完整导出。

当前不导出 4 类：
- Collection：无持久绑定；
- Event：缺 contract_id/work_id/participants；
- ChangeCursor：是查询结果而非持久行。

Entity 的 `work_id` 来自 020 的 `knowledge.entity.work_id`；未绑定 Work 的历史实体仍不导出。`status` 映射：`candidate→candidate`、`accepted→approved`、`rejected/superseded→deprecated`（rejected 过滤不导出）。

## 验证
```powershell
python -m loregraph.contract validate artifacts\tmp\contract-export.jsonl --jsonl
powershell -NoProfile -ExecutionPolicy Bypass -File tests\pg\P2-01_export.ps1
```
P2-01 对 `lg_p1_align` 期望 26 个对象：Work 1、Document 1、SourceVersion 2、Chapter 4、Span 8、Evidence 8、Alignment 1、ExtractionRun 1；测试自建并清理一条临时运行记录。

## 限制
- 仅本机隔离库；DSN/密码由环境提供，不写入文件。
- 只导出当前可映射对象；5 类见“覆盖清单”，`--require-full` 会显式失败。
- 不保证跨库稳定排序；按查询顺序输出。
- 不是公共 API，无鉴权/限流；不要暴露到网络。
