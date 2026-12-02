# DB-first 迁移计划（M1 已实现，M2–M6 未执行）

> AI 生成声明 / AI-Generated Notice：本文为迁移计划；schema/迁移执行前必须 **AP-07 批准**。**M1/013 已按 AP-07-M1 于 2026-12-02 在本机隔离集群实现并验证；M2–M6 仍未执行。**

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
| M2 | `014_version_alignment.sql` | `source.version_alignment`（章/段级映射、状态） | M1 | 回滚删表；验收：对齐映射、未映射标记 |
| M3 | `015_correction_workflow.sql` | `governance.change_request/change_set/review 扩展`；审计关联 | M1 | 回滚删表；验收：CR→审核→变更→回滚路径 |
| M4 | `016_contract_views.sql` | 对外契约视图/函数（版本、证据、变更集、游标）；JSON 导出函数 | M1–M3 | 回滚删视图/函数；验收：契约字段一致性 |
| M5 | `017_evidence_quote.sql` | `evidence` 增 `quote/quote_hash/validation_status`（或新增表）；引文逐字校验函数 | M0 | 回滚列/表；验收：错误引文被拒 |
| M6 | `018_extraction_run_versions.sql` | `processing_run` 增 prompt_hash/schema_version/params；run↔知识关联 | M0 | 回滚列；验收：重跑版本可对比 |

> 具体字段以契约 v0 为准；`evidence` 是否存全文引文需用户决定（版权/存储），可存 `quote` + 版本引用。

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
- [x] 用户批准 AP-07 schema 变更批次（仅 AP-07-M1）
- [x] N1/ADR 修订完成（G-01…G-03，2026-12-02）
- [x] 隔离环境已初始化/迁移/验收（本机，非生产）
- [ ] 回滚演练（M1 为新增对象，尚未做“删对象后回归”演练）
- [ ] QA 复核（当前无独立 QA，结论均为 Lead 复核）

**状态：** M1 IMPLEMENTED + 隔离 DB 验证；M2–M6 DRAFT/未执行；未连接生产/staging。
