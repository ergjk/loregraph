# 结构质量扫描（P3 前置）

`src/loregraph/quality_scan.py` 是只读的结构质量门禁：检查活动版本、契约 ID、证据校验状态、对齐形状、无证据断言/无断言证据。它**不是精度评测**，不替代金标准/人工评估。

## 运行

```powershell
$env:PGPASSWORD = '<local-password>'
python src\loregraph\quality_scan.py --database lg_p1_20261203 --json
python src\loregraph\quality_scan.py --database lg_p1_20261203 --strict
```

参数：`--psql/--host/--port/--user/--database`；`--out` 写文件；`--strict` 让 warning 也返回 1。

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

输出含 `metrics`、`work_summary`（每作品文档/版本/章/span/证据/已链接断言）、`critical[]`、`warnings[]`、`ok`。

## 当前基线

`lg_p1_20261203`：`ok=true`，critical 0；warning 2：77 条无证据断言（ref-only 样书导入）、1 个 ref-only 版本。`lg_p1_align`：4 断言/8 证据全链接，无 warning。

## 边界

- 不检查语义正确性、事实一致性、实体归并质量；这些需要正式金标准/人工评审。
- 不扫描生产/staging；不修复数据；不新增依赖。
- `orphan_assertions` 的根因是 `knowledge.assertion` 尚无 `work_id/contract_id`，且 ref-only 导入没有 span/evidence；在 BL-029 补齐前，这部分断言无法进入契约导出。
- 输出是快照，不作为发布门禁阈值；阈值需用户裁定。
