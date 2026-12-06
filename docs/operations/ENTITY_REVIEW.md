# Assertion 实体复核队列（只读）

`entity_review.py` 列出主语/宾语尚未解析到 `knowledge.entity`（含别名）的断言，供维护者补实体/别名。它**不创建**实体、别名或断言，也不修改数据。

## 用法

```powershell
$env:PGPASSWORD = (Get-Content D:\loregraph-pg-acceptance\pw.txt -Raw).Trim()
$env:PYTHONPATH = 'D:\loregraph-next\src'
python src\loregraph\entity_review.py --database lg_p1_align --out artifacts\tmp\entity-review.jsonl
```

- `--all`：包含已解析断言。
- `--reason <reason>`：只保留含该 blocked reason 的行。
- `--work-id wrk_...`：只保留证据链属于该契约 Work 的行。
- `--limit N`：本页最多 N 条（0=不限制）。
- `--offset N`：跳过前 N 条；与 `--limit` 组合分页。
- 输出 JSONL：`assertion_id`、`subject_ref`、`object_kind`、`object_ref`、`subject_entity_id`、`object_entity_id`、`subject_matches`、`object_matches`、`work_ids`、`reasons`。
- 标准输出含 `queued`（过滤后总数）、`returned`、`offset`、`has_more`、`reason`/`work_id` 与各 reason 计数。
- 排序固定为 `assertion_id`，因此分页可重复；API 与 CLI 共用 `page_rows()`。
- `reasons`：`subject_unresolved` / `subject_ambiguous` / `subject_unapproved` / `object_unresolved` / `object_ambiguous` / `object_unapproved`；literal 宾语不要求实体。
- `subject_matches` / `object_matches` 是 canonical+alias 去重后的全部匹配数；`subject_accepted` / `object_accepted` 只统计 `status='accepted'`。只有恰好 1 个 accepted 匹配才给出实体 ID；歧义或仅 candidate/rejected 时 ID 为空，并分别标记 ambiguous/unapproved。

## 边界

- 只按 `lower(canonical_name)` 或 `entity_alias.alias` 精确匹配，不做模糊/语义匹配。
- 不判断证据是否充分；证据覆盖用 `quality_scan`/`readiness`。
- 输出是人工复核队列，不是自动归并结果；`entity` 表为空时所有断言都会入队。

## 2026-12-05 Contract work_id

`/review/entities` 与 CLI 的每行新增 `work_ids`（`wrk_` 契约 ID）与 `work_ids_internal`（legacy `novel_id`）。通过 evidence→version→document→novel 推导；无证据的行两者为空数组。P2-02 已断言 `work_ids[0]` 以 `wrk_` 开头。


## 2026-12-06 歧义标记

队列不再把“有多个同名实体”的主语当作已解析：`subject_matches>1` 标 `subject_ambiguous`，宾语同理。P2-09 在跨类型同名实体场景下断言 2 条 `subject_ambiguous`，并同时校验 `/review/assertions` 与 readiness 的 `subject_ambiguous=2`。

- `object_literal_empty`、`object_event_unsupported`：宾语为 literal 但为空/空白，不能视为已解析。

- API 响应包含 `reason_names`，用于发现全部复核原因。

## 2026-12-06 候选实体列表

`/review/entity-candidates` 返回绑定 Work 的 candidate 实体，按 subject/object mentions 降序（只统计同 Work 的 candidate/accepted 断言），同分时按 `canonical_name, type, entity_id` 排序，保证 offset 分页稳定。支持 `limit`/`offset`/`work_id`；不含状态变更，也不把 candidate 当作可导出绑定。`entity_review.candidate_rows()` 默认库名是 `postgres`，脚本调用时显式传 `database`；`work_id` 为空的实体、未绑定 Work 的实体不出现；同名跨 type 实体分别计数，不合并。
 与 API 共用同一 SQL；P2-02 用临时候选实体验证分页与 `wrk_` Work 绑定，测试后删除临时数据。
