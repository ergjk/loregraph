# 契约测试与验收矩阵（DRAFT → 当前）

**状态：** `ACTIVE`（2026-12-04）
**适用契约：** `KNOWLEDGE_CONTRACT.md` v1.0.0 FROZEN / `KB_CONTRACT_SCHEMA.json` v1.0.0
**目的：** 把“契约对象—导出/API—数据库验收—单测—证据”放在一张表里，供实现、QA 和新会话快速定位缺口；不是生产验收结论。

> 本文只描述当前仓库与隔离库中可复现的测试面；任何未运行项不得写成通过。

## 1. 契约对象覆盖

| 对象 | 导出 | Schema/领域校验 | 数据库来源与测试 | 当前状态/缺口 |
|---|---|---|---|---|
| `Work` | 是 | 是 | `source.novel` → `contract.v_work`；P2-01/P2-02 | 导出/API 已验；作者/语言取自 metadata |
| `Collection` | 否 | 是 | 无稳定持久源 | 未导出，`UNSUPPORTED_TYPES` 明示 |
| `Document` | 是 | 是 | `source.document`；M1-01、P2-01 | 已验；parent 链未在导出中递归 |
| `SourceVersion` | 是 | 是 | `source.source_version`；M1-01、P2-01 | 已验；`content` 仅授权文本 |
| `Chapter` | 是 | 是 | `source.chapter_version`；M1-01、P2-01 | 已验；ordinal 0-based |
| `Span` | 是 | 是 | `source.span`；P2-01 | 已验；旧 fingerprint 二次哈希 |
| `Evidence` | 是 | 是 | `evidence.evidence`；M1-01/M5-01、P2-01 | 已验；quote 必须逐字 |
| `Entity` | 是 | 是 | `knowledge.entity` + 020；P1 导入绑定 Work，导出校验 | 已导出（contract_id/work_id；candidate/approved 映射）；旧无 Work 实体不导出 |
| `Assertion` | 是 | 是 | `knowledge.assertion` + 021；P1 绑定 Work，导出 accepted 实体/valid 证据 | 已导出（candidate/accepted/superseded；不可解析/无证据不导出） |
| `Event` | 否 | 是 | `knowledge.event` | 未导出；无 contract_id |
| `Interpretation` | 是 | 是 | `knowledge.interpretation`；单元 `test_interpretation_is_exported`，集成临时 `int_p2_probe` | 已导出；work/evidence 契约为映射，`provenance=import` 不导出 |
| `Alignment` | 是 | 是 | `source.version_alignment`；M2-01、P2-01 | 已验；手动+章级自动 |
| `ChangeRequest` | 是 | 是 | `governance.change_request`；M3-01、P2-04 | 已验；target_refs 只校验 ID 形态 |
| `ChangeSet` | 是 | 是 | `governance.change_set`；M3-01/M4-01、P2-04 | 已验；清理后 0/0 |
| `ExtractionRun` | 是 | 是 | `contract.v_extraction_run`；M6-01、P2-01 | 已验；临时记录 |
| `ChangeCursor` | 否 | 是 | 值对象（`read_changes`） | 非持久对象，不导出；M4-01 验证 |

**导出覆盖：** 13 类 / 26 对象（`lg_p1_align` 口径，无 Entity/Assertion；`lg_p1_entity2` 30 对象/5 Entity；`lg_assertion_export` 22 对象/4 Assertion）；未导出 3 类：Collection、Event、ChangeCursor。
**API 覆盖：** `/objects?type=` 已导出类型分页；未导出类型 501 + 原因；`/coverage` 暴露清单。 复核端点另含 `/review/entities`、`/review/entity-candidates`、`/review/assertions`（只读）。

## 2. 验收场景（T1–T8）

| 场景 | 当前状态 | 证据/命令 | 缺口 |
|---|---|---|---|
| T1 多版本保留 v1 | `PARTIAL`（DB 原语+导入） | `P1-01_correction_alignment.sql`、`P1_IMPORT` | 无 UI/真实原文多版本 |
| T2 改一行证据待复核 | `NOT_RUN` | — | 无真实编辑/复核链 |
| T3 CR→审核→回滚 | `PARTIAL`（DB 原语） | M3-01、P2-04、P1-03 | 无 UI/API 审批 |
| T4 同版本重跑幂等 | `PARTIAL` | M6-01、`runtime` 表 | 无真实模型重跑/计费 |
| T5 跨 Work 对齐/解释分离 | `PARTIAL` | M2-01、P1 自动章级 | 无跨 Work 真实样本 |
| T6 非逐字引文拒绝 | `VERIFIED`（DB/工具层） | M5-01、`validator` | 不覆盖所有入口 |
| T7 Schema 导出 | `PARTIAL` | P2-01、P2-02、`--require-full`、Entity 020、Assertion 021 | 3 类未导出；Event 映射缺失 |
| T8 revision 冲突不静默覆盖 | `PARTIAL` | M3-01、P1-03 | 无端到端 UI/API 冲突 |

## 3. 运行入口

```powershell
$env:PYTHONPATH = 'D:\loregraph-next\src'
python -m unittest discover -s tests\unit -q
python -m loregraph.contract check-schema
python tests\pg\P2-05_export_determinism.py
```

数据库脚本需 `PGPASSWORD` 与隔离库；命令与限制见各证据文件。`precommit_check.ps1` 只做静态/文件门禁，不等于数据库验收。

## 4. 维护规则

1. 新增/删除导出类型时，同步本表与 `contract_export.UNSUPPORTED_TYPES`。
2. 新增契约对象时，先改 Schema/领域校验，再补矩阵行与至少一个测试。
3. 本表不复制 `PROJECT_STATE` 的阶段结论，只链接证据。
4. 未导出对象必须写明原因；不得用“暂不支持”代替缺口。

- 2026-12-04：`Interpretation` 已导出（work/evidence 契约 ID 映射；provenance=import 不导出），未导出降为 5 类。
- 2026-12-06：`Entity` 已导出（020 contract_id/work_id；P1 绑定 Work），未导出降为 4 类。
- 2026-12-06：`Assertion` 已导出（021 contract_id/work_id；accepted 实体 + valid 证据），未导出降为 3 类。
- 2026-12-06：新增 `/review/entity-candidates`（candidate + Work 绑定 + mentions 排序）；P2-02 覆盖第一页/第二页/limit=0。
