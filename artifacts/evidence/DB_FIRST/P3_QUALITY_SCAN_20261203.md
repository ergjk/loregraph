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
# 前置：$env:PGPASSWORD = (Get-Content 'D:\loregraph-pg-acceptance\pw.txt' -Raw).Trim()
# {"metrics":{"works":2,"documents":2,"versions_total":3,"versions_active":2,
#  "versions_ref_only":1,"chapters":14,"spans":8,"evidence_total":8,
#  "evidence_valid":8,"evidence_pending":0,"evidence_invalid":0,
#  "assertions_total":81,"assertions_linked":4,"orphan_assertions":77,
#  "assertions_subject_unresolved":81,"assertions_object_unresolved":40,
#  "duplicate_entity_names":0,"orphan_evidence":0,"duplicate_active_versions":0,
#  "missing_contract_ids":0,"alignments_active":0,"alignments_invalid":0},
#  "critical":[],"warnings":["assertions without evidence links: 77",
#  "ref-only versions (no full text): 1",
#  "assertion subjects not found in entity table: 81",
#  "assertion entity objects not found in entity table: 40"],"ok":true,...}
# exit 0

powershell -NoProfile -ExecutionPolicy Bypass -File tests\pg\P3-01_quality.ps1
# P3_QUALITY_OK assertions=81 orphans=77 warnings=4 strict_exit=1
# exit 0
```

`lg_p1_align` 结果：`ok=true`、critical/warning 均 0、4 断言全部有证据、8 证据全部有链接。

## 5. 发现
- **77 条无证据断言**：来自 `books/mojiaoxueyuan` 的 ref-only 导入（无全文/span/evidence）。`knowledge.assertion` 目前没有 `work_id/contract_id`，无法归因到作品，也无法导出为契约 Assertion。
- **81 主语 / 40 实体宾语未解析**：`knowledge.entity` 为空，断言文本未实体化；这是 P3 归一/实体解析缺口，不改变断言事实判断。
- **1 个 ref-only 版本**：符合“默认只存引用”的决策，但意味着该作品的断言无法被证据支持。
- 无重复 active 版本、无缺失契约 ID、无 invalid 证据、无非法对齐。

## 6. 限制与结论
- 状态：`IMPLEMENTED` + `UNIT_TESTED` + `DB_ACCEPTED`（仅结构检查，非精度验收）。
- 结论：结构门禁可用，并暴露了 ref-only 断言不可归因的真实缺口；该缺口需要 BL-029 的 Assertion 契约绑定（`work_id/contract_id`/实体映射）后才能闭合。
- 后续：若要作为发布门禁，需用户裁定阈值；精度评测仍需正式金标准/问题集。

## 7. 补强：实体引用与重复实体（2026-12-03 晚）

新增三项 warning：
- `assertions_subject_unresolved`：断言主语文本在 `knowledge.entity.canonical_name` 中找不到同名实体。
- `assertions_object_unresolved`：`object_kind='entity'` 的宾语找不到同名实体。
- `duplicate_entity_names`：同 `type` + 小写 `canonical_name` 的实体多于 1 个。

实测（`lg_p1_align`）：
```text
metrics.assertions_subject_unresolved = 4
metrics.assertions_object_unresolved = 2
metrics.duplicate_entity_names = 0
warnings = ["assertion subjects not found in entity table: 4",
            "assertion entity objects not found in entity table: 2"]
ok = true, critical = []
```
`lg_p1_align` 的 `knowledge.entity` 为空（0 行）；P1 导入当前只写 `knowledge.assertion.subject_ref/object_ref` 文本，不创建实体。故这不是扫描误报，而是 **P1 → 契约 Entity 的未闭合缺口**：后续 BL-029 必须先补实体抽取/归并或显式实体映射，才能导出契约 Assertion 的 `EntityRef`。

`lg_p1_20261203` 复跑：`assertions_subject_unresolved=81`、`assertions_object_unresolved=40`，warnings 由 2 增至 4；`P3_QUALITY_OK assertions=81 orphans=77 warnings=4 strict_exit=1`，exit 0。

单测仍为 2 项（纯函数），全量 74 tests PASS。

## 8. 质量阈值门禁（2026-12-04 补强）

- `quality_scan.py` 增加纯函数 `gate_status(report, *, strict=False, max_warnings=None)`：有 critical → 1；`--strict` 且有 warning → 1；warning 数超过 `--max-warnings` → 1；否则 0。
- `tests/unit/test_quality_scan.py` 增加 `test_gate_status`（干净/有 warning/strict/上限边界），该文件 3 tests。
- 实测 `lg_p1_align`：实际 warnings=2（4 个主语、2 个实体宾语未解析）；`--max-warnings 1` → exit 1，`--max-warnings 2`/`3` → exit 0。命令使用 `--out`（UTF-8）而非 PowerShell `>`（会写 UTF-16）。
- 限制：该阈值不是产品发布标准；未接 CI，未覆盖 warning 分类权重，未改变 DB 数据。

结论：质量扫描从“报告”增加为可选本地门禁；`critical=0` 前提下可按 warning 数拦截。

## 9. 实体表为空显式告警（2026-12-04）

- metrics 新增 `entities_total`、`entity_aliases_total`；当 `assertions_total>0` 且 `entities_total=0` 时增加 warning：`entity table is empty: N assertions cannot resolve subjects/objects`。
- `lg_p1_20261203`：warnings 由 4 变 5（新增实体表为空）；`P3_QUALITY_OK assertions=81 orphans=77 warnings=5 strict_exit=1`，exit 0。
- `lg_p1_align`：warnings 3（4/2 未解析 + 实体表为空）。
- 该告警只说明结构缺口，不改变断言/实体数据；实体归并仍待 BL-030。

## 10. accepted 断言必须绑定有效证据（2026-12-04）

- 新增 metric `accepted_assertions_without_valid_evidence` 与 critical 检查：`state='accepted'` 但无 `validation_status='valid'` 的证据链即 critical。
- 探针：临时插入 `quality_probe` accepted 断言后扫描，得到 `critical=["accepted assertions without valid evidence: 1"]`、`ok=false`、exit 1；清理后恢复。
- 未改 schema；与契约“accepted 必须有有效证据”一致。

## 11. 质量扫描别名一致性（2026-12-04）

- `assertions_subject_unresolved`/`assertions_object_unresolved` 改为同时排除 canonical_name 与 entity_alias.alias，与 `assertion_readiness` 保持一致。
- `P2-06_readiness_alias.py` 增加扫描断言：临时别名断言后 `assertions_subject_unresolved` 不应增加；实测 `P2_READINESS_ALIAS_OK before=0 after=1`。

### 2026-12-05 跨 type 重名告警

- 新增 `cross_type_duplicate_entity_names` warning：同名不同 type 会被绑定层按名称匹配，可能歧义；`P2-09` 插入 person/place 同名后实测 metric=1、warning 文案存在。
- `P3-01` 在无实体库上 warning 数不变（5）；`lg_p1_align` 仍 4 主语/2 宾语未解析。
