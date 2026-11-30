# 知识库数据契约 v0（KB Contract v0，2026-11-30）

> AI 生成声明 / AI-Generated Notice：本契约为设计草案（`contract_version: 0.1.0`），**未实现、未迁移、未经用户批准**；批准前不得据此改 schema/代码。状态事实以 `PROJECT_STATE.md` 为准。

## 1. 范围与原则

- 本契约定义**唯一权威知识库**对外/对内交换的数据形状：对象、稳定 ID、证据引用、版本、变更集、变更请求、增量游标。
- 传输无关：HTTP/CLI/MCP/JSONL 都实现同一契约。
- 权威在 PostgreSQL；JSON/Schema 是契约表达，不是第二事实源。
- 原文保真：`Evidence.quote` 必须是**原文的逐字切片**（同一版本内），不得改写/翻译/合并。
- 向后兼容：minor 增量只允许加可选字段/新对象；破坏性变更升 major 并给迁移说明。

## 2. 通用类型

| 类型 | 规则 |
|---|---|
| ID | 不透明字符串，带前缀：`wrk_/doc_/ver_/chp_/spn_/evd_/ent_/asr_/evt_/col_/aln_/chg_/crq_/run_/cur_`；跨版本稳定；不使用数据库自增裸 ID 作为对外 ID |
| 时间 | ISO-8601 UTC（`2026-11-30T12:00:00Z`） |
| 哈希 | `sha256:<hex>`；原文/引文/契约/配置各自独立哈希 |
| 版本 | 四层：`source_version`、`extraction_run`、`knowledge_revision`、`schema_version`；对象上有明确字段 |
| 枚举 | 受控词表（见 §4），不得自由文本 |
| 证据引用 | 一律 `{version_id, span{start,end}, quote, quote_hash}`；缺一不可 |

## 3. 对象定义（v0）

### 3.1 作品 / 文档 / 原文版本

```json
Work        { "id":"wrk_x", "title":str, "author":str?, "language":str?, "created_at":ts }
Collection  { "id":"col_x", "title":str, "work_ids":[wrk], "note":str? }        // 多来源合集（如 左传/史记）
Document    { "id":"doc_x", "work_id":wrk, "source_type":enum, "edition_label":str?,
              "provenance":str?, "license":str?, "language":str? }
SourceVersion { "id":"ver_x", "document_id":doc, "parent_version_id":ver?,
              "content_hash":"sha256:…", "raw_ref":str?, "normalization_version":str,
              "char_count":int, "status":enum(active|superseded|draft),
              "change_reason":str?, "created_at":ts, "created_by":str? }
Chapter     { "id":"chp_x", "version_id":ver, "ordinal":int, "title":str,
              "start":int, "end":int }
Span        { "id":"spn_x", "version_id":ver, "start":int, "end":int,
              "fingerprint":"sha256:…" }
```

- **Version 不可变**；修改原文 = 新建 Version（`parent_version_id` 指向前一版）；
- `raw_ref` 可为工作区外路径或对象存储引用；**原文全文不强制入库**，但必须有可校验哈希；
- `normalization_version` 区分"原始导入"与"规范化文本"，证据坐标指向规范化版本。

### 3.2 证据

```json
Evidence { "id":"evd_x", "version_id":ver, "span_id":spn,
           "quote":str, "quote_hash":"sha256:…",
           "created_by":str?, "created_at":ts }
```

**校验规则：** `quote` 必须等于该 `version` 文本 `[span.start, span.end)` 的切片；`quote_hash` 必须匹配；不匹配即拒绝写入/标记 `invalid_evidence`。

### 3.3 知识对象

```json
Entity   { "id":"ent_x", "work_id":wrk, "type":enum(entity_type),
           "canonical_name":str, "labels":{lang:str}?, "aliases":[str]?,
           "status":enum(candidate|approved|deprecated), "revision":int }
Assertion{ "id":"asr_x", "work_id":wrk,
           "subject":{"kind":"entity","entity_id":ent},
           "predicate":enum(predicate_id),
           "object":{"kind":"entity","entity_id":ent} | {"kind":"literal","value":str},
           "modality":enum(modality), "truth_status":enum(truth_status),
           "evidence_ids":[evd], "status":enum(candidate|accepted|superseded),
           "edition_scope":[ver]?, "revision":int }
Event    { "id":"evt_x", "work_id":wrk, "event_type":enum(event_type)?,
           "label":str, "participants":[ent], "time_ref":str?, "narrative_order":int?,
           "evidence_ids":[evd], "status":enum(...) }
Alignment{ "id":"aln_x", "from_version":ver, "to_version":ver, "kind":enum(chapter|span|tokens),
           "mapping":[{"from":{"start","end"},"to":{"start","end"},"status":enum(mapped|unmapped|conflict)}],
           "created_at":ts }
Interpretation { "id":"int_x", "work_id":wrk, "claim":str, "about_refs":[asr|evt|ver],
           "evidence_ids":[evd], "confidence":enum(low|medium|high), "provenance":"human|model|scholar",
           "status":enum(candidate|accepted|rejected) }   // 解释层，绝不与原文事实混存
```

**规则：**
- 断言主体/客体使用**实体 ID**；literal 仅用于无法实体化的值；
- `predicate/modality/truth_status/entity_type` 受控（§4）；
- 每条断言/事件必须有 ≥1 条有效 evidence（或显式 `evidence_status: pending` 的候选）；
- 跨来源比较（左传 vs 史记）通过 `Collection` + `Alignment` + 多 Work 的断言进行，**不得把不同 Work 的原文当同一版本**。

### 3.4 版本与变更

```json
ChangeRequest { "id":"crq_x", "target_refs":[asr|evt|ent|…], "kind":enum(correct|merge|split|add|remove),
                "proposed":object, "reason":str, "evidence_ids":[evd],
                "submitted_by":str, "status":enum(open|accepted|rejected|needs_more),
                "created_at":ts, "reviewed_by":str?, "review_note":str? }
ChangeSet     { "id":"chg_x", "change_request_id":crq?, "applied_at":ts, "applied_by":str,
                "before":object, "after":object, "revision":int,
                "rollback_of":chg?, "status":enum(applied|rolled_back) }
```

**规则：** 权威写入只能经 `ChangeRequest → ReviewDecision → ChangeSet`；所有变更留 before/after、审计、可回滚；原文版本变更单独走 SourceVersion（新版本）。

### 3.5 抽取运行 / 增量游标

```json
ExtractionRun { "id":"run_x", "version_id":ver, "model":str, "prompt_hash":"sha256:…",
                "schema_version":str, "params":object, "token_usage":object,
                "status":enum(running|done|failed|blocked), "failures":[object],
                "started_at":ts, "finished_at":ts? }
ChangeCursor  { "cursor":"cur_x", "changes":[ChangeSet|SourceVersion], "next_cursor":"cur_y" }
```

## 4. 受控词表（v0；扩展需提案+版本）

| 词表 | 值（v0 示例） |
|---|---|
| entity_type | person, place, org, item, event, concept, work, other |
| predicate_id | 受控注册表（沿用现有 `mentioned_with/located_at/knows/is_a/possesses`，扩展需提案） |
| modality | world_fact, character_belief, hypothesis, reader_claim |
| truth_status | TRUE, FALSE, UNDECIDED, SUSPECTED |
| source_type | original_txt, ebook, scan, ocr, tei, other |
| evidence status | valid, pending, invalid |
| claim kinds | fact, interpretation, comparison |

## 5. 校验与兼容

- 每个 JSON Schema 有 `$id` 与 `contract_version`；
- 写入前校验：ID 唯一、证据逐字匹配、枚举合法、引用存在；
- 变更新增可选字段 → minor；删除/改语义/改 ID 规则 → major；
- 契约变更需更新 `CHANGELOG` 本节并重新评审；**契约评审通过前不得进入迁移实现**。

## 6. 未决/待评审

1. 原文全文是否入库（vs 外部引用+哈希）；
2. `Interpretation` 是否作为一等对象（建议是）；
3. 多 Work 对齐的粒度（章/段/字）；
4. 增量游标采用 changeset id 还是时间戳+revision；
5. JSONL/HTTP 的传输映射（P2 再做）。

**状态：** DRAFT v0.1.0；待用户/评审批准；未实现。
