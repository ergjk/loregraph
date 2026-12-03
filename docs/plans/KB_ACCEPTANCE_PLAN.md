# DB-first 知识库验收计划（P0/M1–M6 已执行；P1 导入/自动对齐切片已验，端到端未完成）

> AI 生成声明 / AI-Generated Notice：验收计划；未执行项保持 `NOT_RUN`。所有"通过"须附命令/退出码/证据路径。

## 1. 阶段验收

### P0 数据契约与版本模型
- [x] 契约 v1.0.0 冻结（对象/ID/证据/版本/变更集/游标；D-C01…D-C05 已裁定，2026-12-02）；
- [x] 契约一致性检查：JSON Schema + 标准库校验器（21 tests PASS）；
- [x] 四层版本定义与现有对象映射表评审（`VERSIONING_AND_CHANGESET_MODEL.md`；M1 映射见 `DB_FIRST_M1_DDL_DRAFT.md`）；
- [x] 未破坏既有 001–012；M1 新增 013（隔离库验证）。

### P0.2 M1 迁移（2026-12-02）
- [x] `migrations/013_work_document_version.sql` 已实现并应用于本机隔离集群；
- [x] 契约对象到关系映射（Work/Document/SourceVersion/ChapterVersion/Span/Evidence/CR/ChangeSet/Interpretation）；
- [x] 回填、active 唯一性预清理、旧 evidence pending、5 个只读视图；
- [x] 幂等重跑、旧库夹具回填、seq 触发器、跨作品同哈希、ref_only 内容拒绝；
- [x] M1–M6 破坏性 down/重装演练（013–018，空白隔离库；`BL027_DOWN_FULL_OK`；不保全数据）；
- [ ] 独立 QA 复核（G-09 缺失）。

### P0.3 M2–M6 迁移（2026-12-02，仅本机隔离）
- [x] `migrations/014`–`018` 已实现并应用；M2–M6 六项 SQL 验收全部 exit 0；
- [x] 对齐/纠错/游标/引文/抽取运行版本具备数据库级正向与负向测试；
- [x] 全新库 001–018 一次安装成功（ledger 18 条，latest 018）；
- [x] 重复 apply（已应用部分由 ledger 跳过）exit 0；
- [ ] M2–M6 回滚脚本/演练未做；
- [x] 真实 v1→v2 导入与 CR/对齐数据库路径已验（2026-12-03，`P1_ACCEPTANCE_OK`）；真实历史错误/UI 未做；
- [x] P1 局部独立 QA（`QA_REVIEW_20261203.md`，PASS WITH ISSUES；F1/F2 已修）；完整 G-09 仍未做。

### P0.4 恢复/回滚补充（2026-12-03，仅本机隔离）
- [x] 物理 PITR：独立临时集群 `pg_basebackup` + WAL 归档，恢复到目标时间后仅保留 `before` 标记（`BL_027E_PITR_20261203.md`）；不含跨机/RTO/生产；
- [x] 019 down-path：临时库安装 001–019 → down → 跨 Document 写入被允许 → 重装 019 → `P1_PARENT_GUARD_OK`（`BL_027F_DOWN_20261203.md`）；
- [x] 013–018 破坏性 down/重装：空白隔离库安装 001–019 → down → `DOWN_VERIFY_OK` → 重装 013–019 → `UP_VERIFY_OK`（`BL_027G_DOWN_013_018_20261203.md`）；不保全数据，未做数据逆向；
- [ ] PITR 与 down/双写/备份保留组合：未验。

### P1 更新与纠错闭环（2026-12-03 导入切片）
- [x] 多版本导入：真实 `p1_mini` v1→v2，v2 parent=v1、v1 superseded、证据按版本可查（`P1_ACCEPTANCE_OK`）；
- [x] 重复导入幂等：同 payload/parent 返回 `already_imported`，不新增版本/证据；
- [x] 自动章级对齐：父版本导入同事务生成 `chapter-order-v1` Alignment（`lg_p1_align` 实测 2 章映射）；仍无 unmapped 标注/段落级/UI；
- [x] 父 Document 数据库约束：019 触发器拒绝跨 Document/自父/父缺失；`P1-02_parent_guard.sql` 在现有库与全新库均 `P1_PARENT_GUARD_OK`；
- [x] 变更序号并发探针：两事务 `seq_a=5→seq_b=6`、B 被行锁阻塞 `2578 ms`（`BL027_CONCURRENCY_OK`）；仅两事务/单机；
- [ ] 重跑：未做同版本真实抽取重跑；M6 运行账/导入幂等已验，token 不重复计费未验；
- [x] 纠错演练（数据库原语）：ChangeRequest → review → apply → ChangeSet → rollback（`P1_ACCEPTANCE_OK`）；真实历史错误/UI/API 未做；
- [ ] 原文不可变：导入不改旧版本，但无不可变触发器/篡改负例；
- [ ] 审计：ChangeSet/seq 可查可回滚，完整外部审计链未验。

### P2 AI 接口
- [ ] 契约导出（JSON/JSONL）通过 Schema 校验；
- [ ] 稳定 ID、证据引用、版本/增量游标可用；
- [ ] 外部脚本可读实体/断言/证据/版本/变更；
- [ ] 契约测试（样例 + 负例：缺证据、非法枚举、坏引用被拒）。

## 2. 必测场景（最小集）

| ID | 场景 | 期望 |
|---|---|---|
| T1 | 同一 Document 导入 v2 | v1 保留；v2 parent=v1；证据按版本各自可查 |
| T2 | v2 修改某章一行 | 旧断言证据标"待复核"；不自动改引文 |
| T3 | 发现错误断言 | ChangeRequest 可提交；审核后可回滚 |
| T4 | 重跑抽取（同版本） | 幂等；token 记账；旧知识不重复 |
| T5 | 跨 Work 对照（左传/史记式） | Collection + 对齐；解释性 claim 与事实 claim 分开 |
| T6 | 证据引文校验 | 非逐字引文被拒绝/标 invalid |
| T7 | 契约导出 | Schema 校验通过；外部可读 |
| T8 | 并发修改 | revision 冲突提示；不静默覆盖 |

### 2.1 当前状态（2026-12-02）

| ID | 状态 | 现有证据/缺口 |
|---|---|---|
| T1 | `VERIFIED`（隔离 DB+CLI） | `P1_ACCEPTANCE_OK`：真实 v1→v2、v1 保留/superseded、v2 parent=v1、证据按版本可查；幂等重复导入；019 拒绝跨 Document 父链 |
| T2 | `NOT_RUN` | 需 T1 + 证据失效标记；`evidence.invalidation_record` 已有，未接契约 |
| T3 | `VERIFIED`（DB+CLI 原语） | `M3-01` + `P1_ACCEPTANCE_OK`：CR→review→apply→rollback；真实历史错误/UI/API 未做 |
| T4 | `PARTIAL` | M6 运行账 + P1 导入幂等已验；同版本真实抽取重跑与“不重复计费/写入”未验 |
| T5 | `PARTIAL` | M2 对齐表 + P1 自动章级 Alignment 已验；无跨 Work 真实样本、段落级/语义对齐、解释/事实分层未验 |
| T6 | `VERIFIED` | M5 触发器强制逐字切片+hash；P1 真实导入 8 条 valid 证据；未做批量历史回填 |
| T7 | `PARTIAL` | Schema+validator+JSONL CLI + `contract.v_*`/`read_changes`；未做 DB→JSONL 导出函数/外部脚本回读 |
| T8 | `NOT_RUN` | M1 只有 active/revision 字段；无并发写入/乐观锁测试 |

> T1/T3/T6 的 `VERIFIED` 仅指隔离数据库+CLI 原语/导入切片，不等于完整产品验收；T4/T5/T7 仍为部分实现。

## 3. 证据要求

- 命令、环境、退出码、关键输出；
- 失败/限制如实记录（`NOT_RUN`/`UNVERIFIED`）；
- 数据只使用授权样本；不连接生产；
- 回归：迁移后跑现有 N5/N6/PROBE-01（RKS 冻结但仍需不破坏）。

## 4. 不做/不承诺

- 不做质量准确率承诺（需正式评测集）；
- 不做多用户并发协作验收（留 issue）；
- 不做生产部署验收。

**状态：** P0.1/P0.2/P0.3/P0.4 已执行并隔离验证；M1–M6 为 `IMPLEMENTED` + `DB_ACCEPTED`（仅本机隔离）；P1 导入切片、自动章级对齐、019 父链约束、序号探针、逻辑恢复、物理 PITR、019 down-path、013–018 破坏性 down/重装已验（2026-12-03）；T1/T3/T6 已验证数据库+CLI 原语，T4/T5/T7 PARTIAL，T2/T8 NOT_RUN；无真实抽取重跑、完整 G-09 QA、生产验收。
