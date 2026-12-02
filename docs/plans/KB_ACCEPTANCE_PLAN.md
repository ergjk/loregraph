# DB-first 知识库验收计划（P0/M1–M6 已执行；P1 端到端未完成）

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
- [ ] M1 回滚演练（删新增对象后跑 001–012 回归）未做；
- [ ] 独立 QA 复核（G-09 缺失）。

### P0.3 M2–M6 迁移（2026-12-02，仅本机隔离）
- [x] `migrations/014`–`018` 已实现并应用；M2–M6 六项 SQL 验收全部 exit 0；
- [x] 对齐/纠错/游标/引文/抽取运行版本具备数据库级正向与负向测试；
- [x] 全新库 001–018 一次安装成功（ledger 18 条，latest 018）；
- [x] 重复 apply（已应用部分由 ledger 跳过）exit 0；
- [ ] M2–M6 回滚脚本/演练未做；
- [ ] 真实 v1→v2 导入、真实历史错误纠错、真实重跑对比未做；
- [ ] 独立 QA 未做。

### P1 更新与纠错闭环
- [ ] 多版本导入：v1→v2 新建版本、父链正确、active 切换（仅 schema/约束，未做端到端导入）；
- [ ] 对齐：章节/段落映射生成，unmapped 标记可见（M2 有映射表/校验，无生成器/UI）；
- [ ] 重跑：同版本重跑幂等（M6 有运行版本账，不重复计费/不重复写未验收）；
- [ ] 纠错演练：发现 1 个历史错误 → ChangeRequest → 审核 → ChangeSet → before/after → 回滚（M3 SQL 路径已验，真实错误/UI 未做）；
- [ ] 原文不可变：任何修正不改旧版本，只新增版本（无不可变触发器，未验）；
- [ ] 审计：所有变更可查、可回滚（ChangeSet/审计表已建，完整审计链未验）。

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
| T1 | `PARTIAL` | M1 已有 `document_id/parent_version_id/active` 唯一与视图；M2/M4 有对齐/游标；尚无 v1→v2 端到端导入与证据按版本查询测试 |
| T2 | `NOT_RUN` | 需 T1 + 证据失效标记；`evidence.invalidation_record` 已有，未接契约 |
| T3 | `VERIFIED`（DB 层） | M3-01 已验 CR→review→apply→rollback、重复操作拒绝；真实历史错误/UI/API 未做 |
| T4 | `PARTIAL` | M6 记录 model/prompt/schema/params/token_usage；未接真实抽取重跑与“不重复计费/写入”验收 |
| T5 | `PARTIAL` | M2 有版本对齐表/校验/视图；无跨 Work 真实样本与解释/事实分层验收 |
| T6 | `VERIFIED` | M5 触发器强制逐字切片+hash；契约单测与 DB 写入侧均覆盖；未做批量历史回填 |
| T7 | `PARTIAL` | Schema+validator+JSONL CLI + `contract.v_*`/`read_changes`；未做 DB→JSONL 导出函数/外部脚本回读 |
| T8 | `NOT_RUN` | M1 只有 active/revision 字段；无并发写入/乐观锁测试 |

> T3/T6 的 `VERIFIED` 仅指数据库函数/触发器在隔离测试中的行为，不等于完整产品验收；T1/T4/T5/T7 仍为部分实现。

## 3. 证据要求

- 命令、环境、退出码、关键输出；
- 失败/限制如实记录（`NOT_RUN`/`UNVERIFIED`）；
- 数据只使用授权样本；不连接生产；
- 回归：迁移后跑现有 N5/N6/PROBE-01（RKS 冻结但仍需不破坏）。

## 4. 不做/不承诺

- 不做质量准确率承诺（需正式评测集）；
- 不做多用户并发协作验收（留 issue）；
- 不做生产部署验收。

**状态：** P0.1/P0.2/P0.3 已执行并隔离验证；M1–M6 为 `IMPLEMENTED` + `DB_ACCEPTED`（仅本机隔离）；T3/T6 已验数据库层，T1/T4/T5/T7 仅 PARTIAL，T2/T8 NOT_RUN；无独立 QA、无生产/staging 验收、无回滚演练。
