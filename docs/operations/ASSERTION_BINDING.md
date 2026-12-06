# Assertion 绑定就绪分析（只读）

> 状态：`IMPLEMENTED + UNIT_TESTED + DB_ACCEPTED`（仅本机隔离库）。不写库、不生成契约 ID、不声称已绑定。

## 1. 问题

`knowledge.assertion` 只有自由文本 `subject_ref`/`object_ref`，没有 `work_id`/`contract_id`；
`knowledge.entity` 也没有 work 绑定。因此契约 `Assertion`/`Entity` 暂时不能导出，
否则只能伪造 ID 或把实体名当契约 ID，二者都违反冻结契约。

本工具只回答“哪些断言具备可绑定条件”，为后续迁移（020）提供数据面依据。

## 2. 用法

```powershell
$env:PYTHONPATH = "D:\loregraph-next\src"
python src\loregraph\assertion_binding.py --database lg_p1_align --json
```

- 只读 SQL；`psql` 仅作传输。
- 输出 `counts`、`accepted`、`blockers`。
- 判定：证据唯一 work + 主语唯一实体/别名匹配 + 宾语 literal 或唯一实体匹配 → `fully_bound`。

## 3. 实测（2026-12-04）

| 库 | total | with_evidence | work_bound | subject_resolved | fully_bound | 主要 blockers |
|---|---:|---:|---:|---:|---:|---|
| `lg_p1_align` | 4 | 4 | 4 | 0 | 0 | subject_missing 4、object_missing 2 |
| `lg_p1_20261203` | 81 | 4 | 4 | 0 | 0 | subject_missing 81、no_evidence_work 77、object_missing 40 |

结论：当前 `knowledge.entity` 为空，主语/实体宾语无法解析；样书 77 条断言无证据。
即使有证据的 4 条，也没有实体可绑定。**不能直接导出 Assertion。**

## 4. API 队列

`GET /review/assertions?limit=N` 返回 `total/queued/rows`；每行含 `reasons`，供人工复核；不写库。

## 5. 限制

- 名称/别名匹配是精确小写比较，不做模糊/编辑距离。
- 同一名称跨实体类型可出现多匹配，保守判为 ambiguous。
- 未处理事件宾语、代词、跨作品同名实体、别名冲突。
- 不代表实体识别质量；没有金标准。

## 6. 后续（需新迁移/用户批准）

1. 迁移 020：给 assertion/entity 增加 `work_id`/`contract_id`/绑定状态/方法/置信度。
2. 先回填“唯一可绑定”的行；其余保持 blocked，禁止伪造。
3. 增加实体归并/别名治理与人工复核；再实现 Assertion/Entity 导出。
4. 验收需金标准与逐条证据，不以本工具计数替代。

## valid evidence requirement

绑定分析现在与 `assertion_readiness` 一致：`evidence_count` 统计全部链接证据，`valid_evidence_count` 只统计 `validation_status='valid'`。存在链接但无 valid 证据时，blocker 为 `no_valid_evidence`，`fully_bound=0`。P2-10 在临时将证据置 pending 时同时断言 readiness `exportable=0` 与 binding `fully_bound=0`。

## 2026-12-06 实体状态口径

绑定只把 `knowledge.entity.status='accepted'` 的实体视为可解析：candidate/rejected 匹配计入 `subject_unapproved`/`object_unapproved`，不能使 `fully_bound=1`。P2-11 用一个 candidate 实体验证 binding/readiness 均为 0 可导出，并确认 `/review/entities` 不给出该实体的 ID。
