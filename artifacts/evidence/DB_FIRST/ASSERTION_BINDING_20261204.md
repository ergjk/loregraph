# Assertion 绑定就绪分析证据 — 2026-12-04

## 目标

在**不新增 schema、不写库、不伪造 ID** 的前提下，评估 legacy `knowledge.assertion`
能否绑定到契约 `work_id`、实体主语/宾语，为后续迁移 020 提供依据。

## 产物

- `src/loregraph/assertion_binding.py`：只读 SQL + 纯函数 `analyze()`。
- `tests/unit/test_assertion_binding.py`：4 项（fully bound / missing / ambiguous+multi-work / no evidence）。
- `docs/operations/ASSERTION_BINDING.md`：用法、判定、限制。

## 命令与结果

```text
$env:PGPASSWORD=...
python src\loregraph\assertion_binding.py --database lg_p1_align --json
```

```json
{"ok":true,"counts":{"total":4,"with_evidence":4,"work_bound":4,"multi_work":0,
"no_work":0,"subject_resolved":0,"subject_ambiguous":0,"subject_missing":4,
"object_literal":2,"object_resolved":0,"object_ambiguous":0,"object_missing":2,
"fully_bound":0},"accepted":{"total":0,"fully_bound":0},
"blockers":{"subject_missing":4,"object_missing":2}}
```

```text
python src\loregraph\assertion_binding.py --database lg_p1_20261203 --json
```

结果：`total=81`、`with_evidence=4`、`work_bound=4`、`subject_missing=81`、
`no_work=77`、`object_missing=40`、`fully_bound=0`；exit 0。

## 验证

```text
python -m unittest tests.unit.test_assertion_binding  -> Ran 4 tests / OK / exit 0
python -m unittest discover -s tests\unit            -> Ran 107 tests / OK / exit 0
```

## 结论

`IMPLEMENTED + UNIT_TESTED + DB_ACCEPTED`（只读分析；本机隔离库）。

- 当前没有任何断言可完整绑定：实体表为空，主语 100% 未解析；样书 77/81 无证据。
- 因此 **Assertion/Entity 导出继续 blocked**，不能用本工具的输出替代真实绑定。
- 该工具不修改数据，仅提供“绑定前缺口”证据。

## 限制 / 未做

- 精确小写名称/别名匹配，不支持模糊、代词、事件宾语、跨作品同名。
- 无实体金标准，无法评估实体识别精度。
- 未创建迁移 020、未回填、未导出 Assertion/Entity。
- 未连接生产/staging。

## API 队列（2026-12-04）

- `GET /review/assertions?limit=N` 返回 blocked rows + reasons；P2-02 断言 `total=4`、`queued>=1`、limit 生效。
- 单测 6 项（新增 details 2 项）；全量 109 tests。

### 2026-12-05 QA 修复

- `work_ids` 改为从 `source.novel.contract_id` 映射的 `wrk_`；内部 ID 另存 `work_ids_internal`。
- 空/空白 literal 宾语、`object_kind='event'` 不再误算 literal/object_missing；event 返回 `object_event_unsupported`。
- 8 项单测通过；`lg_p1_align` 仍 4 blocked（subject_missing 4、object_missing 2）。

### 2026-12-05 实体解析路径验证

- `tests/pg/P2-08_binding_entities.py` 临时插入 5 个 accepted 实体（林舟/信/白发老人/北塔/旧书店），运行分析后断言 `total=4, fully_bound=4, subject_resolved=4, object_resolved=2`，`finally` 按 entity_id 清理；实测 `P2_08_BINDING_OK`，exit 0。
- 清理后 `knowledge.entity` 计数 0；不持久化实体、不改 schema。

### 2026-12-05 歧义路径验证

- `tests/pg/P2-09_binding_ambiguity.py` 插入同名不同 type 的两个 accepted 实体（person/place `林舟`），分析结果 `subject_ambiguous=2, subject_missing=2, fully_bound=0`，`P2_09_AMBIGUITY_OK`，exit 0。
- `knowledge.entity_type_name_uidx` 只阻止同 type 同名；跨 type 同名仍可能出现，绑定层必须报歧义而不是任选。`finally` 按 entity_id 清理，实体计数回到 0。

### 2026-12-05 别名解析路径

- P2-08 的 `旧书店` 改为 canonical `旧书店（分店）` + alias `旧书店`，其余实体不变；分析仍 `fully_bound=4`，证明 binding 的 alias EXISTS 路径生效。
- 事务内插入/清理 alias 与 entity；测试后两张表计数均 0。
