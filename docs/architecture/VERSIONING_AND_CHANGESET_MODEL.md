# 版本与变更模型（四层版本 + 类 Git 语义，2026-11-30 草案）

> AI 生成声明 / AI-Generated Notice：设计草案，未实现；与 `docs/contracts/KNOWLEDGE_CONTRACT.md` 配套。状态事实以 `PROJECT_STATE.md` 为准。

## 1. 四层版本

| 层 | 对象 | 不可变性 | 关键字段 | 变更动作 |
|---|---|---|---|---|
| L1 原文/文档 | Work/Document/SourceVersion | SourceVersion 不可变 | content_hash、parent_version_id、raw_ref、normalization_version | 导入新版本（新建，不覆盖） |
| L2 抽取运行 | ExtractionRun | 不可变 | model/prompt_hash/schema_version/params/token/failures | 重跑生成新 run |
| L3 知识修订 | Entity/Assertion/Event/Interpretation | 逻辑可变但留历史 | revision、status、evidence_ids、edition_scope | ChangeRequest→ChangeSet |
| L4 库结构 | migrations/ledger | 追加 | schema_migration、checksum、contract_version | 迁移（AP-07 批准） |

## 2. 版本链与标识

```
Work 1 ── n Document（来源/版本载体）
             └─ SourceVersion v1 ──> v2 ──> v3 （parent 链，不可变）
                                         └─ Alignment(v2→v3)
知识对象（Entity/Assertion/Event）不跟随 Version 重建；通过 Evidence(version, span, quote) 锚定；
变更通过 ChangeSet（before/after、revision、rollback_of）记录。
```

- **稳定 ID**：知识对象 ID 跨版本不变；版本差异通过 `revision`/`edition_scope`/evidence 表达；
- **坐标**：只在本 SourceVersion 内有效；跨版本必须经 Alignment；
- **同一作品多来源**：Document 区分来源（原稿/刻本/修订/译本），Version 链在各 Document 内。

## 3. 跨版本对齐（Alignment）

- 输入：from_version、to_version（同 Document 或跨 Document/跨 Work）；
- 生成：章级/段级/字符级映射（v0 先章级+相似度，字符级后续）；
- 状态：`mapped / unmapped / conflict`；**不自动"修复"断言**，未映射的证据标记待复核；
- 解释：`conflict` 不阻断知识库，进入审核队列。

## 4. 变更流程（类 Git，但含审批）

```
检测（校验/冲突/重复/覆盖率/人工）
  → ChangeRequest（kind、target、before 建议、证据、理由、提交人）
  → ReviewDecision（accept/reject/needs_more；角色/权限）
  → ChangeSet（applied_by、before/after、revision、rollback_of）
  → 审计（不可改日志）+ 可回滚
```

**规则：**
- 原文内容永远不会被 ChangeRequest 直接修改——只能新建 SourceVersion；
- 知识写入必须经 ChangeSet；旁路写入视为违规；
- 并发：按 `revision` 乐观锁；冲突则需重新提交；
- 回滚：新建 `ChangeSet(rollback_of=…)`，不删历史。

## 5. 状态机

- SourceVersion：`draft → active → superseded`（active 可按 Document 指定；切换需 ChangeRequest）；
- ExtractionRun：`running → done | failed | blocked`；
- ChangeRequest：`open → accepted → applied` 或 `rejected` / `needs_more`；
- ChangeSet：`applied → rolled_back`（回滚产生新 ChangeSet，原记录保留）。

## 6. 与 Git 的分工（已确认方向）

| 能力 | Git | PG/契约层 |
|---|---|---|
| 原文文件版本/审阅 | ✅ commit/PR | 引用 commit SHA/哈希 |
| 文本 diff | ✅ | 跨版本对齐/解释映射 |
| 结构化知识查询/约束 | ❌ | ✅ |
| 变更申请/审批/回滚 | PR 可参考 | ✅ ChangeRequest/ChangeSet |
| AI 接口（稳定 ID/游标） | ❌ | ✅ |

## 7. 校验点（实现前必须确定）

1. Active Version 的选择规则（按 Document 还是按 Work）；
2. 跨 Work（左传/史记）用 Collection + Interpretation，是否建独立比较对象；
3. 解释性 claim 的审核权限；
4. 变更集与抽取 run 的关联（哪次 run 产生的知识，经哪个 ChangeSet 变更）。

**状态：** DRAFT；未实现。
