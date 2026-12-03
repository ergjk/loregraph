# P3 结构质量扫描验证（2026-12-03）

**AI 生成声明：** 本文件由 AI 代理在用户授权下生成；仅记录本机隔离环境实测。

## 1. 目标与范围
- 目标：在进入正式精度评测前，先建立可重复的**结构质量门禁**：活动版本、契约 ID、证据状态、对齐形状、无证据断言/无断言证据。
- 授权：用户 m03771（6 小时任务）+ m04264（继续完成剩余任务）；仅本机隔离 PostgreSQL。
- 非目标：不评估事实正确率/precision/recall；不替代金标准/人工评审；不扫描生产/staging；不修复数据。

## 2. 实现
- `src/loregraph/quality_scan.py`（标准库 + 复用 `contract_export._psql_json`）：单条只读 SQL 汇总 metrics/work_summary，纯函数 `critical_issues`/`warning_issues` 生成分级。
- `tests/unit/test_quality_scan.py` 2 项；`tests/pg/P3-01_quality.ps1` 对 `lg_p1_20261203` 做 JSON 断言并验证 `--strict` 返回 1。
- 阈值：critical 才使 `ok=false`；warning 仅在 `--strict` 下返回 1。阈值/发布门禁尚未由用户裁定。

## 3. 环境
| 项 | 值 |
|---|---|
| HEAD（实现前） | `aed8c00` |
| Python | 3.14.7 |
| PostgreSQL | 18.6，127.0.0.1:55432，用户 `loregraph` |
| 数据库 | `lg_p1_20261203`（P1 mini + ref-only 样书） |

## 4. 命令与结果
```powershell
python src\loregraph\quality_scan.py --database lg_p1_20261203 --json
# {"metrics":{"works":2,"documents":2,"versions_total":3,"versions_active":2,
#  "versions_ref_only":1,"chapters":14,"spans":8,"evidence_total":8,
#  "evidence_valid":8,"evidence_pending":0,"evidence_invalid":0,
#  "assertions_total":81,"assertions_linked":4,"orphan_assertions":77,
#  "orphan_evidence":0,"duplicate_active_versions":0,
#  "missing_contract_ids":0,"alignments_active":0,"alignments_invalid":0},
#  "critical":[],"warnings":["assertions without evidence links: 77",
#  "ref-only versions (no full text): 1"],"ok":true,...}
# exit 0

powershell -NoProfile -ExecutionPolicy Bypass -File tests\pg\P3-01_quality.ps1
# P3_QUALITY_OK assertions=81 orphans=77 warnings=2 strict_exit=1
# exit 0
```

`lg_p1_align` 结果：`ok=true`、critical/warning 均 0、4 断言全部有证据、8 证据全部有链接。

## 5. 发现
- **77 条无证据断言**：来自 `books/mojiaoxueyuan` 的 ref-only 导入（无全文/span/evidence）。`knowledge.assertion` 目前没有 `work_id/contract_id`，无法归因到作品，也无法导出为契约 Assertion。
- **1 个 ref-only 版本**：符合“默认只存引用”的决策，但意味着该作品的断言无法被证据支持。
- 无重复 active 版本、无缺失契约 ID、无 invalid 证据、无非法对齐。

## 6. 限制与结论
- 状态：`IMPLEMENTED` + `UNIT_TESTED` + `DB_ACCEPTED`（仅结构检查，非精度验收）。
- 结论：结构门禁可用，并暴露了 ref-only 断言不可归因的真实缺口；该缺口需要 BL-029 的 Assertion 契约绑定（`work_id/contract_id`/实体映射）后才能闭合。
- 后续：若要作为发布门禁，需用户裁定阈值；精度评测仍需正式金标准/问题集。
