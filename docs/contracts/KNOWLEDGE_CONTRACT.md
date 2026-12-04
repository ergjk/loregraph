# 知识库数据契约 v1.0.0（KB Contract v1.0.0 FROZEN，2026-12-02）

> AI 生成声明 / AI-Generated Notice：本契约为已冻结的 P0 数据契约（`contract_version: 1.0.0`），对应决策见 `docs/decisions/DB_KB_DECISIONS_20261202.md`。冻结不等于已实现/已迁移；状态事实以 `PROJECT_STATE.md` 为准。v0.1.1 自审记录见 `docs/contracts/CONTRACT_V0_REVIEW.md`。

## 1. 范围与原则

- 本契约定义**唯一权威知识库**对外/对内交换的数据形状：对象、稳定 ID、证据引用、版本、变更集、变更请求、增量游标。
- 传输无关：HTTP/CLI/MCP/JSONL 都实现同一契约。
- 权威在 PostgreSQL；JSON/Schema 是契约表达，不是第二事实源。
- 原文保真：`Evidence.quote` 必须是**原文的逐字切片**（同一版本内），不得改写/翻译/合并。
- 向后兼容：minor 增量只允许加可选字段/新对象；破坏性变更升 major 并给迁移说明。
- 导出封装：所有跨边界消费必须带 envelope（§5.1），不得裸传对象。

## 2. 通用类型

| 类型 | 规则 |
|---|---|
| ID | 不透明字符串，带前缀：`wrk_/doc_/ver_/chp_/spn_/evd_/ent_/asr_/evt_/col_/aln_/int_/chg_/crq_/run_/cur_`；跨版本稳定；不使用数据库自增裸 ID 作为对外 ID；未列入前缀一律拒绝 |
| 时间 | ISO-8601 UTC（`2026-11-30T12:00:00Z`） |
| 哈希 | `sha256:<hex>`；原文/引文/契约/配置各自独立哈希 |
| 版本 | 四层：`source_version`、`extraction_run`、`knowledge_revision`、`schema_version`；对象上有明确字段 |
| 枚举 | 受控词表（见 §4），不得自由文本；词表带 `vocabulary_version` |
| 证据引用 | 统一为 `{evidence_id, version_id, span{start,end}, quote, quote_hash}`；缺一不可 |
| 区间 | 一律 `[start,end)` 半开区间；`end-start` = 字符数（按 normalization_version 的文本单位） |

## 3. 对象定义（v0.1.1）

### 3.1 作品 / 文档 / 原文版本

```json
Work        { "id":"wrk_x", "title":str, "author":str?, "language":str?,
              "work_date":str?, "recorded_at":ts }
Collection  { "id":"col_x", "title":str, "work_ids":[wrk], "note":str? }        // 多来源合集（如 左传/史记）
Document    { "id":"doc_x", "work_id":wrk, "source_type":enum, "edition_label":str?,
              "provenance":str?, "license":str?, "language":str? }
SourceVersion { "id":"ver_x", "document_id":doc, "parent_version_id":ver?,
              "content_hash":"sha256:…", "raw_ref":str?,
              "content":str?, "content_policy":"ref_only"|"stored_authorized",
              "normalization_version":str,
              "char_count":int, "status":enum(active|superseded|draft),
              "change_reason":str?, "created_at":ts, "created_by":str? }
Chapter     { "id":"chp_x", "version_id":ver, "ordinal":int, "title":str,
              "start":int, "end":int }        // [start,end)
Span        { "id":"spn_x", "version_id":ver, "start":int, "end":int,
              "fingerprint":"sha256:…" }      // [start,end)
```

- **Version 不可变**；修改原文 = 新建 Version（`parent_version_id` 指向前一版）；
- `raw_ref` 可为工作区外路径或对象存储引用；**默认只存引用与哈希，不强制全文入库**；
- `content_policy=stored_authorized` 时才允许 `content` 保存全文；仅限用户/许可明确授权的书目或章节，`content` 必须非空且与 `content_hash` 一致；`ref_only` 禁止 `content`；
- `normalization_version` 区分"原始导入"与"规范化文本"，证据坐标指向规范化版本；
- `work_date` 是作品时间（自由字符串，如"约公元前5世纪"）；`recorded_at` 是入库时间，二者不得混用。

### 3.2 证据

```json
Evidence { "id":"evd_x", "version_id":ver, "span_id":spn,
           "span":{"start":int,"end":int}, "quote":str, "quote_hash":"sha256:…",
           "created_by":str?, "created_at":ts }
```

**校验规则：**

1. `span` 必须等于 `span_id` 对应 `Span` 的 `[start,end)`；不一致即拒绝写入；
2. `quote` 必须等于该 `version` 文本 `[span.start, span.end)` 的切片；`quote_hash` 必须匹配；
3. `quote_hash = sha256(UTF-8, 原文版本精确切片，不做归一化)`；换行/空白按原文保留；
4. 不匹配即拒绝写入/标记 `invalid_evidence`；`normalization_version` 决定坐标所在文本。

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
           "evidence_ids":[evd], "evidence_status":enum(valid|pending|invalid),
           "status":enum(candidate|accepted|superseded),
           "edition_scope":[ver]?, "revision":int }
Event    { "id":"evt_x", "work_id":wrk, "event_type":enum(event_type)?,
           "label":str, "participants":[ent], "time_ref":str?, "narrative_order":int?,
           "evidence_ids":[evd], "status":enum(candidate|accepted|superseded),
           "revision":int }
Alignment{ "id":"aln_x", "from_version":ver, "to_version":ver, "kind":enum(chapter|span),
           "mapping":[{"from":{"start","end"},"to":{"start","end"},"status":enum(mapped|unmapped|conflict)}],
           "created_at":ts }
Interpretation { "id":"int_x", "work_id":wrk, "claim":str, "about_refs":[asr|evt|ver],
           "evidence_ids":[evd], "confidence":enum(low|medium|high), "provenance":"human|model|scholar",
           "status":enum(candidate|accepted|rejected|superseded) }   // 解释层，绝不与原文事实混存
```

**规则：**

- 断言主体/客体使用**实体 ID**；literal 仅用于无法实体化的值；
- `predicate/modality/truth_status/entity_type` 受控（§4）；
- 每条 `accepted` 断言/事件必须有 ≥1 条有效 evidence（`evidence_status=valid`）；候选可为 `pending`；
- 跨来源比较（左传 vs 史记）通过 `Collection` + `Alignment` + 多 Work 的断言进行，**不得把不同 Work 的原文当同一版本**；
- `Interpretation` 与 `Assertion` 不得混存；解释必须有证据，状态独立于事实真值。

### 3.4 版本与变更

```json
ChangeRequest { "id":"crq_x", "target_kind":enum(assertion|event|entity|interpretation|alignment),
                "target_refs":[str], "kind":enum(correct|merge|split|add|remove),
                "proposed":object, "reason":str, "evidence_ids":[evd],
                "submitted_by":str, "status":enum(open|accepted|rejected|needs_more),
                "created_at":ts, "reviewed_by":str?, "review_note":str? }
ChangeSet     { "id":"chg_x", "change_request_id":crq?, "target_kind":enum(...),
                "seq":int64, "applied_at":ts, "applied_by":str,
                "before":object, "after":object, "revision":int,
                "rollback_of":chg?, "status":enum(applied|rolled_back) }
```

**规则：**

- `proposed` 必须是 discriminated schema：P0 仅允许 `replace_field/add/remove` 三种最小操作；`merge/split` 的复杂载荷 P1 再扩展；
- `target_refs` 必须是带前缀的稳定 ID，且必须能解析到当前/历史对象；
- 权威写入只能经 `ChangeRequest → ReviewDecision → ChangeSet`；所有变更留 before/after、审计、可回滚；
- `seq` 是全局单调递增序号，用于增量游标；原文版本变更单独走 `SourceVersion`，但在游标中同样分配 `seq`。

### 3.5 抽取运行 / 增量游标

```json
ExtractionRun { "id":"run_x", "version_id":ver, "model":str, "prompt_hash":"sha256:…",
                "schema_version":str, "params":object, "token_usage":object,
                "status":enum(running|done|failed|blocked), "failures":[object],
                "started_at":ts, "finished_at":ts? }
ChangeCursor  { "cursor":int64,
                "changes":[{"seq":int64, "kind":"changeset"|"source_version",
                            "id":str, "revision":int?}],
                "next_cursor":int64 }
```

**规则：**

- 游标只使用 `seq`；禁止仅用时间戳做游标；`seq` 必须来自 `governance.change_sequence` 行锁分配（分配顺序 = 提交可见顺序），不得直接用 identity/`nextval()`；
- 消费方按 `seq` 递增读取**已提交可见**的 ChangeSet；同一 `seq` 不得重复分配，`next_cursor` 为已返回的最大 `seq` + 1；
- 消费方可按 `since_cursor` 重放；服务端必须保证不重/不丢（在保留窗口内），并允许重复投递（幂等消费）；

## 4. 受控词表（v1.0.0；扩展需提案+版本）

| 词表 | 值（v0.1.1 示例） |
|---|---|
| entity_type | person, place, org, item, event, concept, work, other |
| predicate_id | 受控注册表（沿用现有 `mentioned_with/located_at/knows/is_a/possesses`，扩展需提案） |
| modality | world_fact, character_belief, hypothesis, reader_claim |
| truth_status | TRUE, FALSE, UNDECIDED, SUSPECTED |
| source_type | original_txt, ebook, scan, ocr, tei, other |
| evidence_status | valid, pending, invalid |
| claim kinds | fact, interpretation, comparison |
| change kinds | correct, merge, split, add, remove |
| vocabulary_version | 字符串；词表变更必须升版本 |

## 5. 校验、导出与兼容

### 5.1 导出 envelope

所有契约导出必须包封：

```json
{ "contract_version":"1.0.0", "object_type":"Assertion", "object":{...} }
```

JSONL 每行一个 envelope；HTTP/CLI 的响应使用同一 envelope 结构。禁止裸对象跨边界。

### 5.2 校验

- 每个 JSON Schema 有 `$id` 与 `contract_version`；
- 写入前校验：ID 唯一且前缀合法、证据逐字匹配、枚举合法、引用存在、`seq` 单调；
- 错误码至少：`invalid_evidence`、`unknown_prefix`、`enum_violation`、`dangling_ref`、`stale_cursor`、`schema_version_mismatch`。

**P0.1 实现（2026-12-02）：** `docs/contracts/KB_CONTRACT_SCHEMA.json`（JSON Schema 2020-12，16 类对象与 envelope）+ `src/loregraph/contract.py`（标准库校验器；前缀/证据哈希/accepted 证据/spans/游标；JSONL 批校验；Schema `$ref`/类型覆盖自检）。运行：

```powershell
python src\loregraph\contract.py validate <envelope.json> [--text <源文本.txt>]
python src\loregraph\contract.py validate <batch.jsonl> --jsonl
python src\loregraph\contract.py check-schema
python -m unittest tests.unit.test_contract -v
```

样例在 `tests/fixtures/contracts/`；**21 项测试通过（VERIFIED，2026-12-02）**。这是 P0 工具，不替代 DB 约束与独立复核（G-09 未建立）。

### 5.3 兼容

- 新增可选字段/新对象 → minor；删除/改语义/改 ID 规则/改证据规则 → major；
- 契约变更需更新本节 CHANGELOG 并重新评审；**契约评审通过前不得进入迁移实现**；
- 服务端与客户端必须带 `contract_version` 握手；不兼容时拒绝写入/读取并给明确错误。

## 6. 已裁定决策（G-04，2026-12-02）

> 用户授权 Lead 在全面研究后决定；以下为**已生效**决策，记录于 `docs/decisions/DB_KB_DECISIONS_20261202.md`。改变任一项需新提案并升 major。

1. **D-C01 原文全文（C 混合）**：默认 `content_policy=ref_only`，只存 `raw_ref`+`content_hash`；经授权书目/章节可 `stored_authorized` 并存 `content`。禁止未授权全文入库。
2. **D-C02 `Interpretation` 一等对象（A）**：有独立 ID、状态、证据；不得与 Assertion/Event 混写。
3. **D-C03 对齐粒度（A）**：P0 章级 `chapter`，P1 扩展 `span`；**token 级不做**，Schema 不接受 `tokens`。
4. **D-C04 游标（A + 提交可见序）**：`seq` 单调且由 `governance.change_sequence` 行锁分配；消费者只读已提交可见行，允许重放、要求幂等。不得把裸 identity/`nextval()` 当安全游标。
5. **D-C05 传输（A）**：JSONL 先行（CLI/批处理）；HTTP/MCP 在 P2 映射，不改变对象语义。

## 7. 变更日志

| 版本 | 日期 | 变更 |
|---|---|---|
| 0.1.0 | 2026-11-30 | 初稿：对象/ID/证据/版本/变更/游标 |
| 0.1.1 | 2026-12-02 | G-04 自审修订：证据引用统一、`span` 校验、`evidence_status`、Event/Interpretation 状态完整、ID 补 `int_`、ChangeRequest 最小操作集、ChangeSet/Cursor `seq`、envelope、错误码、半开区间、`work_date/recorded_at`、词表版本 |
| 1.0.0 | 2026-12-04 | **BL-025 校验器加固**：Schema 轻量元检查、Unicode 码点用例、Python/DB 哈希一致性；契约测试 21→24；契约语义/版本不变 |
| 1.0.0 | 2026-12-02 | **冻结**：D-C01…D-C05 裁定；SourceVersion `content/content_policy`；Alignment 移除 token 级；ChangeSet/Cursor 提交可见序约束；Schema/validator 升 1.0.0（21 tests） |

**状态：** FROZEN v1.0.0；已由用户授权决策；G-09 独立复核尚未建立；DDL 已在 M1–M6 本机隔离范围执行并验证。

> 文档勘误（2026-12-02）：§3 `Alignment.kind` 曾残留 `tokens` 笔误；冻结 Schema 与 D-C03 一直是 `chapter|span`。本处已同步，不改变契约语义或版本。
