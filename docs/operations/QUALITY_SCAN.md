# 结构质量扫描（P3 前置）

`src/loregraph/quality_scan.py` 是只读的结构质量门禁：检查活动版本、契约 ID、证据校验状态、对齐形状、无证据断言/无断言证据、断言实体引用是否能在 `knowledge.entity` 中找到、重复实体名。它**不是精度评测**，不替代金标准/人工评估。

## 运行

```powershell
$env:PGPASSWORD = '<local-password>'
python src\loregraph\quality_scan.py --database lg_p1_20261203 --json
python src\loregraph\quality_scan.py --database lg_p1_20261203 --strict
```

参数：`--psql/--host/--port/--user/--database`；`--out` 写文件；`--strict` 让 warning 也返回 1；`--max-warnings N` 在 warning 数超过 N 时返回 1（`N=0` 等价于拒绝任何 warning）。退出规则：有 critical → 1；`--strict` 且有 warning → 1；`len(warnings) > max-warnings` → 1；否则 0。

阈值仍只用于**本地质量门禁**，不代表产品/发布验收标准；正式阈值需用户批准。

## 检查项

| 级别 | 检查 | 触发 |
|---|---|---|
| critical | `duplicate_active_versions` | 同一 Document 多个 active 版本 |
| critical | `missing_contract_ids` | 契约表出现空 contract_id |
| critical | `evidence_invalid` | 证据 `validation_status='invalid'` |
| critical | `alignments_invalid` | active 对齐 from=to、空 mapping 或形状非法 |
| warning | `orphan_assertions` | 断言没有任何证据链接 |
| warning | `orphan_evidence` | 证据没有断言链接 |
| warning | `versions_ref_only` | 版本只存引用、无全文 |
| warning | `assertions_subject_unresolved` | 断言主语文本在实体表中无同名实体 |
| warning | `assertions_object_unresolved` | `object_kind=entity` 的宾语在实体表中无同名实体 |
| warning | `duplicate_entity_names` | 同类型实体存在重复规范化名称 |
| warning | `cross_type_duplicate_entity_names` | 不同 `type` 但同规范化名称；绑定按名称匹配，可能歧义 |
| warning | `entity table is empty` | 有断言但实体表为空，主语/宾语无法解析 |

输出含 `metrics`、`work_summary`（每作品文档/版本/章/span/证据/已链接断言）、`critical[]`、`warnings[]`、`ok`。

## 当前基线

`lg_p1_20261203`：`ok=true`，critical 0；warning 包括 77 条无证据断言（ref-only 样书导入）、1 个 ref-only 版本，以及大量“断言主语/实体宾语未在实体表找到”（P1 导入当前只写断言文本，不创建实体）。`lg_p1_align`：4 断言/8 证据全链接、critical 0，但 4 个主语与 2 个实体宾语均未解析到实体（`knowledge.entity` 为空），因此新增 2 条 warning。

## 边界

- 不检查语义正确性、事实一致性、实体归并质量；这些需要正式金标准/人工评审。
- 不扫描生产/staging；不修复数据；不新增依赖。
- `orphan_assertions` 的根因是 `knowledge.assertion` 尚无 `work_id/contract_id`，且 ref-only 导入没有 span/evidence；在 BL-029 补齐前，这部分断言无法进入契约导出。
- 实体引用检查只做名称匹配，不做别名/类型/跨作品消歧；`knowledge.entity` 当前未由 P1 导入填充，因此“未解析”是**真实缺口**而非误报。补齐实体抽取/归并后再把该项作为发布门禁。
- 输出是快照，不作为发布门禁阈值；阈值需用户裁定。

- 2026-12-04：新增 `accepted_assertions_without_valid_evidence` critical 检查（accepted 断言缺 valid 证据即失败）。

- 2026-12-04：主语/实体宾语未解析统计同时匹配 `entity_alias`，与 readiness 一致。

