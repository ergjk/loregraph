# P1 导入与版本化（本地隔离）

**状态：** IMPLEMENTED + 本机隔离 DB_ACCEPTED（2026-12-03）
**范围：** `book.json` → Work/Document/SourceVersion/ChapterVersion/Span/Evidence/Assertion/候选 Entity；有父版本时自动生成章级 Alignment；不包含 AI 抽取、生产写入。

## 1. 入口

```powershell
python src\loregraph\p1_import.py import `
  --book-json books\mojiaoxueyuan\book.json `
  --text-dir <可选：章节文本目录> `
  --database <隔离库名> `
  [--parent-version <父版本 contract_id 或 UUID>] `
  [--change-reason <原因>] `
  [--dry-run] [--json]
```

数据库连接默认 `127.0.0.1:55432`、用户 `loregraph`、库 `postgres`；可用
`--host/--port/--user/--database/--password/--psql` 覆盖。密码也可由 `PGPASSWORD` 提供。

## 2. 两种内容策略

| 模式 | 触发 | `content` | `content_policy` | 证据 |
|---|---|---|---|---|
| `ref_only` | 不传 `--text-dir` | NULL | `ref_only` | 不生成 span/evidence |
| `stored_authorized` | 传入文本目录 | 全文按章拼接 | `stored_authorized` | 每个断言必须有逐字 quote，生成 span/evidence |

文本目录按 `book.json` 的 `chapter.no` 读取 `<no>.txt`；换行统一为 `\n`，章间以一个换行拼接。
`ref_only` 的 content hash 是 `sha256("book-json:" + canonical book.json)`；文本模式是全文 sha256。
当前样书 `books/mojiaoxueyuan` 只有 book.json，因此只能 `ref_only`。

### 2.1 候选实体

`book.json` 每章的 `entities` 会在同一事务内写入 `knowledge.entity`，状态固定为
`candidate`（不自动接受）。`(type, lower(canonical_name))` 去重；已有同名同类实体时跳过，因此重复导入
不会重复建实体。`type` 只接受 `person/place/org/item/event/concept/work/other`；非法实体导致整单失败。
`--skip-entities` 可跳过实体写入，用于只验证断言/证据路径。

## 3. 版本语义

- 首次导入：`version_no=1`，`status=active`，无父版本。
- 使用 `--parent-version`：可传契约 `ver_...` 或数据库 `version_id` UUID（CLI 会先解析为 contract_id）；父版本必须先存在且属于同一 Document；父版本从 `active` 改为
  `superseded`，新版本 `version_no = max + 1`，`parent_version_id` 指向父版本。
- 同一 Document 同一 content hash 且同一父版本（或当前 active 版本）再次导入：返回
  `already_imported`，不新增行。
- 每个版本有稳定的 `contract_id`（`ver_...`）；父版本变更时不会覆盖旧版本内容。
- 有父版本时，同一事务内按 `chapter_version.order_index` 自动生成一条章级
  `source.version_alignment`（`algorithm_version=chapter-order-v1`）；映射元素为
  `{from:{start,end},to:{start,end},status:"mapped"}`。已有同对 active 映射时跳过。
- `chapter_version` 记录章级 char 区间；`span` 用半开区间 `[start,end)`；`evidence.quote_hash`
  是逐字 quote 的 sha256，`quote` 由 M5 触发器校验；测试库中 8 条证据均为 `valid`。

## 4. 写入范围

单事务写入：

1. `source.novel`（Work 适配）与 `source.document`；
2. `knowledge.entity`（候选态；按 type+名称去重；不自动接受）；
3. `source.source_version`（内容、policy、parent、change_reason）；
4. `source.chapter` 与 `source.chapter_version`；
5. `source.version_alignment`（仅在有父版本时，章级映射）；
6. `source.span`、`evidence.evidence`（逐字引文）；
7. `knowledge.assertion`（候选态；不自动接受；021 起写 `contract_id`/`work_id`）；
8. `knowledge.evidence_assertion_link`。

不写 canonical/review 表，不自动提升断言，不生成 Interpretation。

## 5. 已知限制

- 不做 AI 抽取；只导入已有 book.json。
- 自动对齐只到章级，按 `order_index` 1:1 建立；不做章内段落/句子对齐，也不做语义校验。
- 不替代治理审核；纠错链路需显式 `governance.change_request`。
- 实体只写 `candidate`，不自动转 `accepted`；binding/readiness 仍只认 accepted。
- 仅在本机隔离 PostgreSQL 验证；未接 staging/生产；未做 M1–M6 回滚演练和独立 QA。
- 跨 Document 父版本由 CLI 预检和 019 `source_version_parent_same_document` 触发器双重拒绝（包括目标 Work 尚无 Document 的情况）；019 已独立验证。
- `content` 只应在文本授权明确时使用；默认优先 `ref_only`。

## 6. 验收证据

- `artifacts/evidence/DB_FIRST/P1_IMPORT_20261203.md`
- `tests/unit/test_p1_import.py`（纯标准库，无 DB）
- `tests/pg/P1-01_correction_alignment.sql`（隔离库，事务内回滚）
- `tests/pg/BL-027_concurrency.ps1`（隔离库，变更序号串行分配探针）
