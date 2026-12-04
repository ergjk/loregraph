# Assertion 实体复核队列证据（2026-12-04）

## 目标

为 BL-029/BL-030 提供只读复核入口：列出主语/宾语未解析到实体或别名的断言，供维护者补数据；不创建实体、不导出 Assertion。

## 产物

- `src/loregraph/entity_review.py`：只读 CLI，精确匹配 `canonical_name`/`entity_alias.alias`。
- `tests/unit/test_entity_review.py`：2 tests（原因判定、过滤已解析）。
- `docs/operations/ENTITY_REVIEW.md`。

## 实测

环境：Windows、Python 3.14、本机隔离 PostgreSQL 18.6（127.0.0.1:55432）。

```text
python src\loregraph\entity_review.py --database lg_p1_align --out artifacts\tmp\entity-review.jsonl
{"ok": true, "total": 4, "queued": 4, "reasons": {"subject_unresolved": 4, "object_unresolved": 2}, "file": "..."}
```

- 4 条断言全部入队；主语 4 条未解析，实体宾语 2 条未解析；literal 宾语不要求实体。
- JSONL 中文按 UTF-8 写入；PowerShell 控制台直接显示可能乱码，用 Python/编辑器按 UTF-8 读取。

## 限制

- 仅精确名称/别名；无模糊/语义匹配。
- 不判断证据充分性；不修数据、不生成 `ent_`/`asr_`。
- `entity` 表为空时队列等于全量断言。
- 未做 UI、批量归并、金标准。
