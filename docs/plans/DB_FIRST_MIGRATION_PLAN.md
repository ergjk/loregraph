# DB-first 迁移计划（M1–M6 已实现并隔离验证；P1 导入切片已验）

> AI 生成声明 / AI-Generated Notice：本文为迁移计划；schema/迁移执行前必须 **AP-07 批准**。**M1/013 与 M2–M6/014–018 已按用户 2026-12-02 授权在本机隔离集群实现并验证；2026-12-03 的 P1 导入切片复用既有迁移，未新增 schema；未连接生产/staging。**

## 1. 原则

1. **先契约后迁移**：契约 v0 评审通过后，才设计 DDL；
2. **只增不删**：优先新增表/视图/可空列；破坏性变更单独批；
3. **可回滚**：每批迁移提供回滚脚本/前置快照（隔离环境）；
4. **可验证**：每批有 SQL 验收（正向 + 负向 + 幂等）；
5. **代码与迁移分离**：迁移先于应用代码；旧代码兼容窗口；
6. **不触碰生产**：仅在隔离 PG 演练。

## 2. 迁移批次（编号待定，示意 013+）

| 批次 | 迁移 | 内容 | 依赖 | 回滚/验收 |
|---|---|---|---|---|
| M1 | `013_work_document_version.sql`（**已实现**） | `source.document`；`source_version` 增 `document_id/parent_version_id/contract_id/raw_ref/normalization_version/change_reason/created_by/char_count/content/content_policy`；`chapter_version`；`span/evidence` contract_id；CR/ChangeSet/Interpretation；契约视图 | 契约 v1.0.0 冻结 | 已做：迁移/幂等/旧库回填/active 唯一/seq 触发器/5 视图验收；未做：并发提交序、跨 Document 父链拒绝 |
| M2 | `014_version_alignment.sql`（**已实现**） | `source.version_alignment`（章/段级映射、状态）；`contract.alignment_mapping_valid`；`contract.v_alignment`；通用 contract ID 触发器 | M1 | 已做：自动 ID/active 唯一/非法 mapping/from=to 验收；未做：回滚演练、真实对齐生成器 |
| M3 | `015_correction_workflow.sql`（**已实现**） | `governance.change_request` 扩展、`change_review`、prepare/review/apply/rollback 函数、审计关联 | M1 | 已做：CR→审核→变更→回滚 SQL 路径；未做：UI/API、真实历史错误演练 |
| M4 | `016_contract_views.sql`（**已实现**） | `source_version.change_seq`（与 ChangeSet 共用序号）、`contract.v_changeset`、`contract.read_changes`；JSON 导出留 P2 | M1–M3 | 已做：全量/增量读取/重放/`next_cursor`；未做：HTTP 导出、并发写入压测 |
| M5 | `017_evidence_quote.sql`（**已实现**） | `evidence` 已有 quote/quote_hash/validation_status；新增逐字切片+hash 校验函数与写入触发器 | M0 | 已做：正确/错误/跨版本/ref-only 验收；未做：批量历史回填 |
| M6 | `018_extraction_run_versions.sql`（**已实现**） | `processing_run` 增 contract_id/version_id/model/prompt_hash/schema_version/params/token_usage/failures/finished_at；`contract.v_extraction_run` | M0 | 已做：运行版本写入/状态映射/legacy 排除；未做：真实抽取重跑对比 |

> 具体字段以契约 v1.0.0 为准；D-C01 已裁定为 C 混合（默认 `raw_ref`，授权文本可选 `content`）。

### P1 导入切片（2026-12-03，无新迁移）

- 入口：`src/loregraph/p1_import.py`（标准库 + psql），复用 013–018 的 Work/Document/SourceVersion/ChapterVersion/Span/Evidence/Assertion、ChangeRequest/ChangeSet 与 Alignment 原语。
- 已做（隔离库）：真实 v1→v2 导入、父链与 active 切换、重复导入幂等、逐字引文校验、候选断言写入、手工章级对齐与 CR→审核→应用→回滚。
- 未做：自动对齐生成器、同版本真实抽取重跑、UI/API、并发导入竞争、M1–M6 回滚演练、独立 QA。
- 证据：`artifacts/evidence/DB_FIRST/P1_IMPORT_20261203.md`；验收：`tests/pg/P1-01_correction_alignment.sql`。

## 3. 数据回填

- 现有 `source_version` 无 `document_id`：先建默认 Document（每 novel 一个），回填；
- 现有 evidence 无 quote：从既有样本/引文迁移或标 `legacy`；
- 现有 canonical revision 无 ChangeSet 关联：建"legacy import"批次记录，不伪造历史；
- 回填必须幂等、可重跑、可校验（行数/哈希）。

## 4. 兼容与切换

1. 双写窗口（旧路径读旧表，新契约读视图）；
2. 契约测试通过后切读路径；
3. 旧写入路径下线（单独批准）；
4. AI 接口只在契约稳定后开放。

## 5. 风险

| 风险 | 应对 |
|---|---|
| 迁移破坏现有 RKS/测试 | 迁移后跑 N5/N6/PROBE-01 回归；RKS 标冻结可选 |
| 回填伪造历史 | 标 `legacy`，不声称完整历史 |
| 契约与实现漂移 | 契约测试 + 迁移验收绑定同一版本号 |
| 生产误用 | 仅隔离环境；不连生产；备份/回滚演练 |

## 6. 批准前置

- [x] 契约 v1.0.0 冻结（G-04，2026-12-02）
- [x] 用户批准 AP-07 schema 变更批次（M1–M6；2026-12-02 明确授权“需要授权的，你研究后可以直接执行”）
- [x] N1/ADR 修订完成（G-01…G-03，2026-12-02）
- [x] 隔离环境已初始化/迁移/验收（本机 M1–M6，非生产）
- [ ] 回滚演练（M1–M6 均未做“删对象后回归”演练）
- [ ] 独立 QA 复核（当前无独立 QA，结论均为 Lead 复核）
- [x] P1 导入切片（2026-12-03；复用 013–018，无新迁移）

**状态：** M1–M6 IMPLEMENTED + 隔离 DB 验证；P1 导入切片已验（v1/v2/幂等/证据/纠错/手工对齐）；全新库 001–018 可从零安装；未连接生产/staging；无独立 QA、无回滚演练；自动对齐/真实重跑未做。
