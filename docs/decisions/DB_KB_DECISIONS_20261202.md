# DB-first 决策记录（D-C01…D-C05、G-01…G-04、AP-07 M1，2026-12-02）

> AI 生成声明 / AI-Generated Notice：本文件由首席工程代理根据用户 2026-12-02 指令起草并落笔，记录**已作出的决策**。用户原话："需要决定的，在你全面研究后进行决定；完成所有任务"。本记录不替代生产批准；执行范围严格限定于本机隔离 PostgreSQL 与仓库内文件。

| 项 | 值 |
|---|---|
| 决策日期 | 2026-12-02（Asia/Shanghai） |
| 决策者 | 首席工程代理（Lead），依据用户 2026-12-02 授权 |
| 依据 | `docs/contracts/CONTRACT_V0_REVIEW.md`；`docs/plans/LONG_TERM_PLAN_DEEP_RESEARCH.md`；W3C Web Annotation Data Model；Transactional Outbox/CDC 资料；现有 schema 与测试证据 |
| 范围 | P0 契约冻结、N1/ADR 基线修订、M1（013）本机隔离迁移；**不含**生产/staging、M2–M6、依赖安装、外部数据接入 |
| 状态 | **ACCEPTED / APPLIED**（本记录落笔后生效） |

---

## 1. 决策总表

| ID | 决策 | 结论 | 影响 |
|---|---|---|---|
| D-C01 | 原文全文是否入库 | **C 混合**：默认 `raw_ref` + 哈希；授权/白名单文本可选入库 | M1 增 `content`/`content_policy`；证据仍强制 quote+hash |
| D-C02 | Interpretation 是否一等对象 | **A 是**：独立对象/表/ID/证据/状态 | 解释与事实分离，可审核、可回滚 |
| D-C03 | 多 Work 对齐最低粒度 | **A 章级（P0）；P1 支持 span；token 级不做** | M1 只做 ChapterVersion；M2 做 Alignment |
| D-C04 | 增量游标语义 | **A 单调 `seq` + revision；seq 必须在提交可见序上分配** | M1 用序列表+行锁分配，避免 identity/`nextval` 的提交乱序漏读 |
| D-C05 | 传输形态优先 | **A JSONL 导出先行；P2 再评估只读 HTTP** | P0/P1 只冻结数据形状与导出，不做服务 |
| G-01 | N1 基线修订 | **批准 v0.4.0**（目标改为长文本知识库+AI 接口；读者/RKS 可选） | 改写 N1 正文并保留 v0.3 |
| G-02 | ADR-008 处置 | **由 ADR-010 替代**；旧文保留 | 方向合法化，不删除历史 |
| G-03 | ADR-007 处置 | **由 ADR-010 修订**：PG 唯一权威 | 数据权威表述统一 |
| G-04 | 契约评审 | **通过并冻结 v1.0.0**（Lead 复核；独立 QA 仍缺） | 进入 M1 实现 |
| AP-07 | M1 迁移批准 | **仅批准 M1/013 在本机隔离集群执行**；不含 M2–M6/生产 | 可执行 DDL、回填、回滚演练 |

---

## 2. D-C01 原文全文

**决定：C 混合。**

- 默认每个 `SourceVersion` 只保存 `raw_ref`（工作区外路径/对象引用）、`content_hash`、`char_count`；数据库不默认保存全文。
- 仅当满足以下任一条件时，允许把规范化全文写入 `SourceVersion.content`，并置 `content_policy='stored_authorized'`：
  1. 作品已进入公有领域或用户明确持有授权；
  2. 文本由用户明确加入白名单；
  3. 为不可变证据校验所必需，且已记录许可/来源。
- 其余情况 `content_policy='ref_only'`；不得以“方便”为由静默入库。
- **无论是否入库全文**，`Evidence` 必须携带 `quote`、`quote_hash` 与 span；位置可漂移，引文+哈希是耐久锚点（W3C Web Annotation 的 TextQuoteSelector + TextPositionSelector 组合）。
- M1 增列：`source.source_version.content text NULL`、`content_policy text NOT NULL DEFAULT 'ref_only' CHECK (...)`。

**理由：** 同时满足证据可校验、版权/存储控制、离线可移植；避免把“全文入库”变成默认合规风险。**代价：** 无全文时只能校验 quote/hash，不能重放全文；需在导出中明确 `content_policy`。

---

## 3. D-C02 Interpretation

**决定：A 一等对象。**

- `Interpretation` 拥有独立 `int_` ID、work 归属、claim、about_refs、evidence_ids、confidence、provenance、status、revision。
- `candidate → accepted/rejected/superseded` 必须经治理；`accepted` 必须有证据；不得把解释写成 `Assertion` 的隐藏字段。
- 解释与事实分开：`Assertion` 表事实/信念/模态；`Interpretation` 表对文本的解读、主题判断、叙事解释。

**理由：** 长文本知识库的核心风险之一是“模型解释污染事实”。独立对象使审核、回滚、读者视图过滤和 AI 消费都能区分事实与解释。

---

## 4. D-C03 对齐粒度

**决定：A。**

- P0 只要求章级 `Alignment`；M1 建 `source.chapter_version` 作为章级锚点。
- P1 支持 span 级；`Alignment.kind` 保留 `chapter|span`，`tokens` 不实现。
- 跨 Work 对齐的最低验收：章序/章题/字符范围可映射；无法映射标 `unmapped`，不得伪造。

**理由：** 章级足以支撑多版本/多作品比较，复杂度可控；span 级需要更成熟的规范化与对齐算法，放到 P1。

---

## 5. D-C04 游标

**决定：A，但修正实现语义。**

- 对外 `ChangeCursor` 仍是 `{cursor, changes[], next_cursor}`；`seq` 单调递增，`revision` 表示对象修订。
- **关键修正：** PostgreSQL `identity`/`nextval()` 在事务提交前分配，不能保证提交顺序；直接按 `max(seq)+1` 轮询可能漏掉“先取号、后提交”的变更（见 §8 证据）。
- M1 改为 `governance.change_sequence` 单行计数表 + `governance.lg_next_change_seq()`：
  - 函数在事务内 `UPDATE ... SET value=value+1 RETURNING value`，行锁持有到事务结束；
  - 下一个分配者必须等待前一个事务提交/回滚，因此**分配序=提交可见序**；
  - 回滚不消耗序号（表更新回滚），避免空洞；
  - `ChangeSet.seq` 用该函数默认值，不用 identity。
- 消费端约束：只导出已提交 `change_set`；允许重复投递（at-least-once），不承诺 exactly-once；`next_cursor` 只在连续可见区间推进。
- 该实现是单库单写者序；未来多写者/逻辑复制需重新评估，不得静默沿用。

**理由：** 满足“不重/不丢/可重放”，同时不把数据库 sequence 的语义误当提交顺序。**代价：** 写变更串行化在序列表上，吞吐受限；P0 可接受。

---

## 6. D-C05 传输

**决定：A。**

- P0/P1 只定义契约对象、稳定 ID、JSONL 导出与 `changes_since` 数据形状；不启动 HTTP 服务。
- P2 再评估本地只读 HTTP（127.0.0.1）与 MCP；任何网络暴露都需单独批准。
- JSONL 采用一行一个 envelope、UTF-8、空行忽略；导出必须带 `contract_version`。

**理由：** 先锁定数据契约，避免传输层倒逼 schema；JSONL 可用标准库验证、易做回归与离线交换。

---

## 7. G-01 / G-02 / G-03 / G-04

### 7.1 G-01：N1 v0.4.0

批准 `DB_KB_BASELINE_REVISION_PROPOSAL.md` §2.2 的 N1-1…N1-11，并落笔为 v0.4.0：

- 目标：可维护更新（长期可记录版本）的长文本知识库 + 基于知识库的 AI 接口；
- 首要用户：知识库维护者；AI 应用/代理为契约消费者；读者为可选视图用户；
- 产品原则：版本与契约优先；
- 读者优先/RKS/防剧透：保留实现、测试、数据，冻结为 P4 可选，不作为 v0.4.0 基线验收；
- T-103（v0.3.1 草案）并入 v0.4.0，关闭 issue #5 的重复修订路径；
- 保留当前 v0.3 应用版为 `docs/product/N1_PRODUCT_REQUIREMENTS_v0.3_applied.md`（SHA256 `229CB4F7…3A03`）。

### 7.2 G-02 / G-03：ADR-010

- 新建 `docs/decisions/ADR/ADR-010-db-first-authoritative-kb.md`，状态 `Accepted`；
- ADR-008 标记 `Superseded by ADR-010`，正文保留；
- ADR-007 标记 `Amended by ADR-010`（PG 唯一权威），其余决策继续有效；
- 不删除 RKS/防剧透代码、测试、数据或历史文档。

### 7.3 G-04：契约冻结

- 关闭 C-01…C-15 的开放项；D-C01…D-C05 按本记录定稿；
- `KNOWLEDGE_CONTRACT.md` 升 **v1.0.0 FROZEN**；`KB_CONTRACT_SCHEMA.json` 的 `contract_version` 同步 1.0.0；
- 保留“Lead 复核、非独立 QA”的限制声明；G-09 仍缺，不得称独立验证。

---

## 8. 研究依据（摘要）

| 主题 | 结论 | 来源 |
|---|---|---|
| 证据锚定 | 位置选择器会因编辑漂移；引文选择器（exact/prefix/suffix）+ 位置+哈希组合更耐久 | W3C Web Annotation Data Model, https://www.w3.org/TR/annotation-model/；https://reliablecontext.com/articles/anchoring-claims-to-passages-web-annotation-selectors |
| 游标 | PostgreSQL sequence 在 `nextval()` 时分配，不是提交顺序；A 取 101 未提交、B 取 102 先提交会漏 101；需 outbox/提交可见序 | https://blog.oneenv.io/articles/transactional-outbox-pattern-on-postgres-relay-order-clean-up；https://streamkap.com/resources-and-guides/event-sourcing-cdc |
| 版本/变更 | 版本不可变 + CR→Review→ChangeSet；旧版保留；变更 before/after 可回滚 | `docs/architecture/VERSIONING_AND_CHANGESET_MODEL.md`；`docs/plans/LONG_TERM_PLAN_DEEP_RESEARCH.md` A-02/A-05/A-07 |
| 全文/许可 | 默认外置引用，授权文本可选入库；不把全文入库作为默认 | 本记录 §2；W3C 证据模型；项目 D-C01 评审包 |

> 外部资料证据等级为 low/一般参考，不把单篇博客当规范事实；W3C 规范用于选择器设计，outbox 文章用于识别 sequence 语义风险。

---

## 9. AP-07 / M1 执行授权与边界

**批准范围：** 仅 `migrations/013_work_document_version.sql` 及其回滚/测试 SQL，在本机隔离集群 `D:\loregraph-pg-acceptance`（127.0.0.1:55432，用户 `loregraph`）执行。

**不做：**

- 不连接生产/staging/Legacy；
- 不执行 M2–M6（原 M1 批准范围；后续 §9.1 已按新授权扩展）；
- 不安装依赖、不引入扩展；
- 不删除既有表/历史数据；
- 不在未备份/未演练回滚的情况下执行。

**执行前：** 初始化/确认隔离集群；记录 PostgreSQL 版本；迁移前后行数/对象清单；回滚脚本同批就绪。
**执行后：** 运行 M1 SQL 验收、契约单测、precommit；证据写入 `artifacts/evidence/DB_FIRST/M1_013_ACCEPTANCE_20261202.md`。

### 9.1 后续授权（2026-12-02）

用户指令："需要授权的，你研究后可以直接执行"（m03151）。据此，Lead 在同一隔离集群继续执行 M2–M6（014–018）并完成 SQL 验收；边界仍为：

- 仅本机隔离集群，不连接生产/staging/Legacy；
- 不安装依赖、不改迁移 001–012、不删除历史数据；
- 回滚演练、跨 Document 父链 DB 约束、独立 QA 仍为未完成项（见 `BACKLOG.md` BL-027）；变更序号并发已有两事务探针（`BL027_CONCURRENCY_OK`）；
- 任何生产/新批次变更仍需用户单独批准。

---

## 10. 外部阻塞（不伪造完成）

| 项 | 状态 | 原因/解除条件 |
|---|---|---|
| staging 凭据（issues #3/#4） | `BLOCKED` | 无凭据；不连接 |
| 正式金标准/问题集/阈值（issues #1/#2） | `WAITING` | 需用户提供数据与授权 |
| CI workflow scope（issue #10） | `BLOCKED` | GitHub token 缺 `workflow`；不在本轮改 token |
| G-09 独立 QA | `BLOCKED` | 无独立 QA 角色；本轮仅 Lead 复核 |
| P1 端到端闭环 | `PARTIAL` | 2026-12-03：v1→v2 导入、幂等、逐字证据、CR→回滚、自动章级对齐已验；真实重跑/真实错误/UI/API 未做 |
| M1–M6 回滚/并发/QA | `PARTIAL` | 并发序号两事务探针 PASS；回滚演练、跨 Document DB 约束、G-09 独立 QA 未完成 |
| P2–P5 路线图执行 | `NOT_STARTED` | 需 P1 端到端验收与阶段预算批准 |

---

## 11. 审批记录

- 用户 2026-12-02 指令："需要决定的，在你全面研究后进行决定；完成所有任务"。
- 本记录据此作出 D-C01…D-C05、G-01…G-04 决策，并批准 M1–M6/AP-07 的**本机隔离**执行范围。
- 任何超出本记录 §9/§9.1 范围的操作，仍需用户单独批准。
