# DB-first 长期计划深度研究（v1.0，2026-12-02）

> AI 生成声明 / AI-Generated Notice：本文由 AI 辅助研究起草，是**决策输入**，不是已批准的产品/架构基线；不改变 `N1_PRODUCT_REQUIREMENTS.md`、ADR-001…009 或任何已批准范围。状态事实以 `PROJECT_STATE.md` 为准。外部资料为公开网页/论文摘要，证据等级有限，引用处已标注，不把外部项目当作可直接复制的实现。

## 0. 执行摘要

1. **方向成立，但顺序要改**：DB-first（PostgreSQL 唯一权威 + 契约 + 四层版本 + 变更闭环）能支撑“可长期维护、可供 AI 使用”的目标；但当前最大风险不是缺表，而是**证据/版本语义未冻结、抽取质量不足**。因此路线应为：**契约与版本（P0）→ 单书垂直切片 + 质量闸门（P1）→ 纠错闭环 → AI 只读接口 → 多书/多作品扩展**，规模扩张放在质量闸门之后。
2. **不要做“全库事件溯源”**：原文版本、抽取运行、知识变更集、schema 迁移四层已经足够；把每个字段都事件化会带来查询复杂度和存储爆炸。变更集只记录**权威写入**，读取走当前表 + 快照。
3. **证据必须“双锚定”**：字符区间 + 逐字引文 + 哈希，三者同时存；只存 offset 会在规范化/换版后漂移，只存 quote 无法定位。写入时拒绝不一致证据，不做“先入库后清洗”。
4. **双时态只做最小集**：P0 先保留 `valid_from/valid_to`（可选）与 `ChangeSet.applied_at`（事务时间）；P1 再为断言/解释增加“世界有效时间 × 系统相信时间”的查询。不要在 P0 实现完整 SQL:2011 系统版本化。
5. **契约用 JSON Schema 2020-12 + envelope + fixtures**：Schema 是跨边界形状，PG 是权威；所有导出必须带 `contract_version/object_type/object`，禁止裸对象。契约变更走版本与兼容规则。
6. **增量用全局单调 `seq` + outbox，不用时间戳**：时间戳会重复、回拨、丢失；`since_cursor` 的语义必须是“已确认的最大 seq”，服务端在保留窗口内保证不重不丢。
7. **质量是长期瓶颈**：现有自建金标准下实体 P≈0.30、断言 P≈0.08、R≈0.6；在独立金标准与阈值达成前，不应把“知识库可用”作为对外结论。质量闸门应成为 P1 的 go/no-go，而不是 P3 的尾巴。
8. **架构保持模块化单体**：Python 标准库应用 + 单一 PostgreSQL；在出现 3 个以上独立消费者/团队前，不拆微服务、不引入图数据库、不引入 RDF 三元组库。外部标准只借语义（PROV/Annotation/JSON Schema），不借重型运行时。
9. **长期容量要按“书数 × 章节 × 版本数”估算**：当前 400 章约 53.6 万模型 token、46 分钟、15.9 MB；100 本书约 5,360 万 token、单线程约 77 小时、原始库约 1.6 GB；1,000 本书约 5.36 亿 token、原始库约 16 GB。成本/质量/复核人力会先于存储成为瓶颈。
10. **本次已启动 P0.1**：契约决策工作假设、JSON Schema、标准库校验器、正反 fixtures 与单元测试；未做 DDL/迁移、未装依赖、未连生产。下一步是契约冻结 + 迁移设计（需 AP-07）与单章垂直切片。

## 1. 研究问题与方法

**问题：**

- Q1 长期可维护的知识库，版本/证据/变更的最小充分模型是什么？
- Q2 哪些业界标准可借用，哪些是过度设计？
- Q3 从当前 400 章实验到 100/1,000 本书，容量、成本、质量、组织的瓶颈在哪里？
- Q4 P0 应该先做什么，才能避免“建了表却不可维护”？
- Q5 AI 接口应在什么阶段、以什么形状出现，才不会反向污染数据模型？
- Q6 哪些决策必须由用户批准，哪些可以工程默认？

**方法：**

- 内部：`PROBE_FULLBOOK_ACCUMULATION` 实测、`TECH_REPORT`、`DB_FIRST_KB_ROADMAP`、`KNOWLEDGE_CONTRACT`、`VERSIONING_AND_CHANGESET_MODEL`、`DB_FIRST_GATES`、`PRIOR_ART_KB_WORKFLOWS`。
- 外部：W3C PROV/Web Annotation、JSON Schema 2020-12、Open Manuscript Initiative 版本模型、Quipu（双时态治理图存储）、donto/BTSK（双时态知识库主张）、document.ai（版本/时效感知 RAG）、Nanopublications、PostgreSQL 范围类型、Dolt（数据版本控制）等公开资料。
- 证据等级：内部实测=`VERIFIED`（有命令/输出）；内部文档=`DOCUMENTED`；外部标准=`DOCUMENTED`（按公开规范概括，未逐条复核）；外部案例/论文=`UNVERIFIED/LOW`（研究工具明确给出 low evidence，不能当结论）。本文所有“建议”均为工程判断，不是外部事实。

## 2. 当前起点（事实基线）

| 维度 | 现状 | 含义 |
|---|---|---|
| 语料 | 《魔女学院》1–400 章，397 章有产出 | 单书、中文、章节结构稳定 |
| 模型消耗 | 535,800 tokens；约 2,785 秒（46.4 分钟）；4 并发 | 约 1,340 tokens/章；单线程约 3 小时/400 章 |
| 知识量 | 868 实体、1,757 事件、2,998 断言 | 断言/章≈7.5；实体/章≈2.2 |
| 证据 | 397 章有 evidence/span；覆盖率 1.0（实验口径） | 但“有证据”不等于“证据支持结论” |
| 存储 | 15.9 MB（400 章） | 约 40 KB/章（含索引/证据） |
| 查询 | `wiki.current_assertion` ≈6.3 ms | 单机、小库；不代表大规模 |
| 质量 | 实体 P≈0.2963/R=1.0；断言 P≈0.08/R≈0.6；RKS 合成泄漏 0；`pass=false` | 自建金标准（3 实体/1 关系），不能外推 |
| 版本 | SourceVersion/canonical_revision/迁移台账/审计触发器已有；无统一 ChangeSet | 四层版本只完成一半 |
| 契约 | v0.1.1 DRAFT + JSON Schema 2020-12 + 标准库校验器（13 项测试 PASS） | P0.1 工具层已补齐，仍待 G-04 冻结 |
| 接口 | CLI/只读浏览；书库 JSON | 无稳定契约/游标；JSON 可能被误当第二权威 |

## 3. 外部证据：可借鉴与不可照搬

| 来源 | 关键做法 | 可借鉴 | 不照搬 |
|---|---|---|---|
| [W3C PROV-O](https://www.w3.org/TR/prov-o/) | Entity/Activity/Agent；`wasGeneratedBy`、`wasDerivedFrom`、`wasRevisionOf`、`wasAttributedTo` | 证据/抽取运行/审核者的来源关系；导出可映射 PROV | 不引入 RDF/OWL 运行时；不在 P0 做全套本体 |
| [W3C Web Annotation Data Model](https://www.w3.org/TR/annotation-model/) | Annotation 有 body/target；TextQuoteSelector + TextPositionSelector + FragmentSelector | 证据同时存 quote + 位置；锚定原文版本 | 不做通用标注产品；不把 Annotation 当知识对象 |
| [JSON Schema 2020-12](https://json-schema.org/draft/2020-12) | `$defs`、`$ref`、`oneOf`、`const`、条件校验 | 契约形状、版本化 `$id`、fixtures 契约测试 | 不把 Schema 当数据库约束；不依赖第三方校验库（当前 stdlib-only） |
| [OMI-SPEC-160 版本与变更模型](https://openmanuscript.org/mt/docs/specifications/versioning-change-model/) | 不可变 revision；原子 ChangeSet；branch/merge/revert/checkpoint；tombstone；历史交换 | CR→ChangeSet→revision；回滚=新变更；删除用 tombstone | 不实现分支/合并/离线协作（P4 再评估） |
| [Quipu（arXiv:2608.16813）](https://arxiv.org/html/2608.16813) | 四个反转：写入即拒绝、全双时态、分区信任、治理内建 | 证据不合法即拒绝；知识写入有治理；双时态查询 | 不采用其图存储/研究原型；不把“分区信任”做成 P0 权限系统 |
| [donto 证据操作系统](https://donto.org/reports/donto-paper-2026-05-28) | `valid_time` + `tx_time`；撤回关闭 tx_time 不删行 | 断言“世界为真”与“系统曾相信”分离；撤回可追溯 | 来源页 502、证据低；不据此定实现 |
| [BTSK 双时态知识库](https://zhaoxinghua09-cell.github.io/lgd-theory/theories/BTSK-Bitemporal-Knowledge-Base-v1.0.md) | 修改即过闸；历史可查不可抹；回放某时刻快照 | 变更审批、快照回放、责任链 | 民间治理框架，非标准；不引入其门禁体系 |
| [document.ai](https://github.com/ganymedenil/document.ai) | 版本/有效期/权限进入问答；证据不足拒答；确定性校验 + 模型判断 | P2 的“证据包 + 拒答”模式；权限/时效是查询的一部分 | 不做其 RAG/多租户产品；不引入其依赖栈 |
| [Nanopublications](https://nanopub.net/) | assertion/provenance/pubinfo 三层；可引用、可校验 | 把“主张”和“来源/发布信息”分开；导出可映射 | 不采用 RDF/去中心化发布；P0 不做 |
| [PostgreSQL 18 范围类型](https://www.postgresql.org/docs/18/rangetypes.html) | `daterange/tstzrange`、排他约束、GiST | P1 双时态可用范围类型 + 排他约束 | 不假设 PG 有 SQL:2011 系统版本化；需自建 |
| [Dolt](https://docs.dolthub.com/) | 数据表级 commit/diff/merge/branch | 变更集/diff 的产品类比；备份/审计 | 不把知识库迁到 Dolt；PG 仍是权威 |
| [Open Manuscript Initiative](https://openmanuscript.org/) | 手稿/学术对象的版本、锚点、校勘、来源 | 章/span 锚点、校勘记录、快照/发布标签 | 不实现其完整学术出版模型 |

> 外部研究工具的扫描结论为 **low evidence**（来源 12、部分页面 502/泛化），因此上表只取“可验证的规范要点/项目自述”，不把任何外部项目的能力当作我们的实现保证。

## 4. 关键设计裁决（建议）

### A-01 契约优先，PG 唯一权威

- JSON/JSONL 是导入/导出/缓存，不是第二事实源；所有跨边界对象必须带 envelope。
- 任何消费者（CLI、HTTP、MCP、脚本）读同一契约；不得在接口层重定义语义。

### A-02 四层版本 + 全局变更序列

- L1 SourceVersion 不可变；L2 ExtractionRun 不可变；L3 知识对象稳定 ID + `revision`；L4 schema/migration 追加。
- 全局 `seq` 只由权威写入分配；`ChangeSet`、`SourceVersion` 激活、`ExtractionRun` 完成都进入同一变更流（或至少同一 outbox），供 `since_cursor` 消费。
- 不采用“每个字段都事件溯源”；当前表 + ChangeSet 历史 + 月度快照足够。

### A-03 证据双锚定，写入即拒绝

- `Evidence = {version_id, span{start,end}, quote, quote_hash}`；`span_id` 可选但若存在必须一致。
- 校验：`quote == version_text[start:end]` 且 `sha256(quote) == quote_hash`；失败拒绝写入/标 `invalid_evidence`，不做静默修正。
- 规范化文本是新 SourceVersion；证据坐标只在该版本内有效；换版必须经 Alignment 或重新锚定。

### A-04 知识对象不随原文版本重建

- 实体/断言/事件 ID 跨版本稳定；版本差异通过 evidence、`edition_scope`、`revision` 表达。
- 新 SourceVersion 导入不自动删除/重建知识；需要重抽取时生成新 ExtractionRun，差异进入审核队列。

### A-05 变更必须经 CR→Review→ChangeSet

- 禁止旁路写入；DB 触发器/角色权限在 P1 落地。
- `ChangeSet` 记录 before/after、revision、actor、reason；回滚=新 ChangeSet(`rollback_of`)，不删历史。
- 并发用 `revision` 乐观锁；冲突返回明确错误，不自动合并。

### A-06 双时态最小集

- P0：断言/解释可选 `valid_from/valid_to`（世界时间），`ChangeSet.applied_at` 即事务时间；查询“当前版”即可。
- P1：增加 `known_as_of(tx_time)` 与 `valid_at(valid_time)` 查询；用 `tstzrange` + GiST/排他约束，不引入额外数据库。
- P0 不实现完整 SQL:2011 系统版本化（PG 无原生支持），避免过度设计。

### A-07 游标：全局 seq + outbox + 保留窗口

- `ChangeCursor {cursor, changes[], next_cursor}`；`next_cursor = max(seq)+1`（无变更时等于 cursor）。
- 服务端保证保留窗口内不重不丢；超出窗口要求客户端做快照重建（`stale_cursor` 错误）。
- 禁止用 `created_at` 做游标；禁止每对象独立游标。

### A-08 Schema/契约治理

- 每个 Schema 有 `$id`、`contract_version`；minor 加可选字段，major 改语义/删字段/改 ID/证据规则。
- 契约测试 = 正例 + 反例 + envelope + 版本握手；契约未评审不得进入迁移实现。
- 当前用标准库校验器覆盖契约子集；未来可评估 `jsonschema`，但引入依赖需批准。

### A-09 模块化单体，单一 PG

- 应用层：Python 标准库；模块边界（ingest/evidence/knowledge/changes/query/export）先在包内分层，不拆服务。
- 数据库：单集群、多 schema（runtime/domain/narrative/wiki/kb）；JSONB 只放扩展属性，不把核心字段塞 JSON。
- 拆分触发条件：>3 个独立部署消费者、单库写入瓶颈、团队 >5 人；当前不满足。

### A-10 AI 接口：只读优先，写入走提案

- P2 先做三类只读：`search`（候选+证据）、`evidence_bundle`（对象→原文切片）、`changes_since`（增量）。
- AI 不得直接写权威表；需要修改时生成 ChangeRequest，由人审核。
- 接口返回必须带 `contract_version`、`revision/seq`、证据引用；证据不足明确返回 `insufficient_evidence`，不编造。

### A-11 质量闸门先于规模

建议 P1 末的 go/no-go（需用户确认阈值）：

- 独立金标准（非自建、双人标注/仲裁）覆盖 ≥3 本书、≥300 条断言；
- 实体 precision ≥0.80、recall ≥0.75；断言 precision ≥0.70、recall ≥0.60；证据支持率 ≥0.95；无证据 accepted 断言 = 0；
- 同一章重复导入不重复计费/不重复写；纠正→回滚演示通过。
- 未达阈值：不扩到 100 本书，只做质量/归一/评测，不对外宣称“知识库可用”。

### A-12 多作品/合集：先章级对齐

- Collection + Alignment（chapter 级）P0/P1 足够；span/token 级 P2/P3 再评估。
- 跨作品不自动合并实体；比较通过 Interpretation/Collection 表达，保留来源差异。
- 实体归一只产生“候选”，人工审核后才合并；合并可回滚。

### A-13 删除、撤回、隐私

- 默认不硬删；用 tombstone/redaction ChangeSet；保留审计。
- 若用户要求彻底删除，需单独审批与 purge 流程（备份/日志/导出都要处理），不混入普通纠错。

### A-14 不引入的技术（当前）

- 图数据库/RDF 三元组库（PG 关系 + JSONB 足够；PROV 只做导出映射）；
- 全库 CRDT/区块链；
- 微服务/消息队列（outbox 先用 PG 表）；
- 向量数据库（P2 搜索可先用 PG 全文/trigram；引入 pgvector 需评估/批准）。

## 5. 失败模式（Top 10）

| ID | 失败模式 | 早期信号 | 缓解 |
|---|---|---|---|
| F-01 | 版本爆炸：每次重跑都新建全部对象 | 表行数随 run 线性膨胀；查询变慢 | content_hash 去重；run diff；对象稳定 ID；旧 run 归档 |
| F-02 | 证据漂移：规范化/换版后 quote 对不上 | invalid_evidence 比例上升；审计失败 | 不可变 SourceVersion；双锚定；换版重锚定 |
| F-03 | 游标丢事件/重复 | 客户端看到重复/缺口；seq 不连续 | outbox + 保留窗口 + 监控；快照重建 |
| F-04 | 旁路写入 | 审计触发器告警；revision 不连续 | 权限/触发器；写入 API 唯一入口 |
| F-05 | 质量幻觉：自建金标准/小样本 | 指标好但人工抽检差 | 独立金标准；双人标注；盲测；拒答 |
| F-06 | 契约churn：Schema 频繁破坏 | 客户端解析失败；版本握手失败 | minor/major 规则；契约测试；冻结窗口 |
| F-07 | 存储/成本失控 | 100 本书 >5 GB；token 预算超 | 分区/压缩/保留策略；批量预算；采样 |
| F-08 | 权限/隐私缺失 | 导出含未授权原文；删除不彻底 | P2 前只本地；RBAC/redaction 设计；不公网 |
| F-09 | 模型成本/非确定性 | 同章结果差异大；账单超 | 固定 prompt/model 版本；缓存；评测；预算闸门 |
| F-10 | 单点依赖/文档腐烂 | 只有一人能跑；Runbook 过期 | Runbook/证据模板；交接检查；自动检查 |

## 6. 长期路线图 v2（建议，待用户批准）

> 时间从 2026-12 起算；工作量按 1–1.5 FTE + 兼职领域审核估算，不是承诺。

| 阶段 | 时间 | 目标 | 主要交付 | 退出标准 | 人周 |
|---|---|---|---|---|---|
| P0 契约/版本 | 2026-12–2027-02 | 冻结最小契约与迁移设计 | Schema/校验器/fixtures；迁移设计；单章垂直切片（隔离 PG） | 契约评审通过；单章 import→evidence→assertion→export；回滚演示 | 8–10 |
| P1 更新/纠错/质量闸门 | 2027-03–2027-07 | 单书可维护 + 质量基线 | 增量导入/重抽取；CR/ChangeSet；审计/回滚；3 本书/1,200 章试点；独立金标准 v1 | 重复导入不重复计费；纠正→回滚；质量阈值 go/no-go | 18–22 |
| P2 AI 只读接口 | 2027-06–2027-10 | 可供 AI 理解/使用 | JSONL/CLI/本地 HTTP；search/evidence_bundle/changes_since；契约测试 | 外部脚本可读；证据可追溯；p95 达标；无写接口 | 14–18 |
| P3 质量/归一/规模 | 2027-10–2028-04 | 10–100 本书可用 | 实体消歧/别名审核；正式评测；分区/性能；成本控制 | 100 本书导入；质量达标；成本/时延达标 | 20–24 |
| P4 多作品/协作 | 2028-04–2028-10 | 合集/跨作品/审核队列 | Collection/Alignment；审核 UI；协作/权限（本地） | 左传/史记类合集演示；冲突可审核 | 20–24 |
| P5 可选读者视图/产品化 | 2028-10–2029-12 | 可选体验/部署/治理 | RKS 可选视图；打包/升级；备份/PITR；治理 | 用户验收；可选视图不污染主模型 | 16–20 |

**关键顺序调整：** 质量闸门放在 P1 末，不等到 P3；P2 接口只读，避免 AI 写入污染；P4 才做多作品/协作，防止 P0 过度设计。

## 7. 容量、成本与时延模型

| 规模 | 章节 | 模型 token | 单线程时长 | 4 并发 | 原始库 | 含 3 版/证据 |
|---|---:|---:|---:|---:|---:|---:|
| 1 本书 | 400 | 0.54M | 0.8 h | 0.2 h | 16 MB | ~50 MB |
| 10 本书 | 4,000 | 5.4M | 7.7 h | 1.9 h | 160 MB | ~0.5 GB |
| 100 本书 | 40,000 | 53.6M | 77 h | 19 h | 1.6 GB | ~5 GB |
| 1,000 本书 | 400,000 | 536M | 770 h | 193 h | 16 GB | ~50 GB |

- 以上为线性外推，未计重跑/失败重试/审核；实际 token 可能 ×1.5–2。
- 单机 PG 在 100 本书/5 GB 量级可承受；1,000 本书需要分区、索引治理、冷热分层。
- 时延目标（建议）：实体查询 p95 <100 ms；证据包 p95 <500 ms；`changes_since` p95 <200 ms（本地、单用户）。
- 成本控制：按书预算、run 级 token 上限、失败重试上限、缓存同章同 prompt 结果；模型价格变化不影响架构。

## 8. 质量与评测

- 现有指标来自自建小样本，**不能作为产品结论**；P1 必须建立独立金标准（双人标注+仲裁、盲测、固定抽样）。
- 评测维度：实体 P/R、断言 P/R、证据支持率、无证据 accepted 比例、重复率、别名错误合并率、跨版本稳定性、拒答正确率。
- 非确定性：固定 model/prompt/schema 版本，记录 `prompt_hash`；同章多次运行做方差报告；不把单次结果当稳定事实。
- 质量门禁与发布门禁分离：数据质量不达标可以继续做契约/接口，但不得宣称“知识库可用”。

## 9. 组织与治理

- 角色：产品负责人（用户）、Lead/架构、工程、数据/DB、QA（独立）、领域审核（兼职）。当前 QA 未建立，不能称“独立验证”。
- 决策：N1/ADR 变更需用户批准；schema/迁移需 AP-07；依赖安装需批准；Git 提交/推送需批准。
- 文档：PROJECT_STATE 唯一状态；路线图/契约/ADR 分层；研究索引 `docs/research/README.md` 维护。
- 交接：每阶段结束 5 行摘要 + 证据路径；Runbook/恢复演练；避免单点。

## 10. 指标体系（建议）

**Leading：** 契约测试通过率、证据校验失败率、重复导入率、CR 平均处理时长、每章 token、抽取失败率、审核队列积压。
**Lagging：** 独立金标准 P/R、证据支持率、可回滚变更比例、查询 p95、100 本书导入时长、用户验收通过率。
**Guardrail：** 无证据 accepted=0、旁路写入=0、删除/撤回可追溯、契约破坏性变更=0（未经 major）。

## 11. 本次启动的 P0.1（2026-12-02）

已完成（不涉及 DDL/依赖/生产）：

1. 契约决策工作假设：D-C01 C 混合、D-C02 Interpretation 一等、D-C03 P0 章级、D-C04 单调 seq、D-C05 JSONL 先行；最终冻结仍需用户确认。
2. `docs/contracts/KB_CONTRACT_SCHEMA.json`：JSON Schema 2020-12，覆盖 Work/Document/SourceVersion/Chapter/Span/Evidence/Entity/Assertion/Event/Interpretation/Alignment/ChangeRequest/ChangeSet/ExtractionRun/ChangeCursor/Envelope。
3. `src/loregraph/contract.py`：标准库校验器（Schema 子集 + 领域不变量 + 可选原文切片校验）。
4. `tests/unit/test_contract.py` + `tests/fixtures/contracts/`：13 项正反例测试，2026-12-02 全部 PASS。
5. 本报告与门禁/TASKS/BACKLOG 更新；证据见 `artifacts/evidence/DB_FIRST/P0_CONTRACT_SCHEMA_20261202.md`。

未做：迁移 SQL/DDL、AP-07 申请、依赖安装、真实库连接、Git 提交/推送。

## 12. 参考来源（访问日期 2026-12-02）

1. W3C, PROV-O: The PROV Ontology — https://www.w3.org/TR/prov-o/
2. W3C, Web Annotation Data Model — https://www.w3.org/TR/annotation-model/
3. JSON Schema 2020-12 — https://json-schema.org/draft/2020-12
4. Open Manuscript Initiative, OMI-SPEC-160 Versioning and Change Model — https://openmanuscript.org/mt/docs/specifications/versioning-change-model/
5. Quipu: A Governed Bitemporal Knowledge Graph Store — https://arxiv.org/html/2608.16813
6. donto: An Evidence Operating System for Contested Knowledge — https://donto.org/reports/donto-paper-2026-05-28（抓取时 502，仅摘要）
7. BTSK 双时态知识库 v1.0 — https://zhaoxinghua09-cell.github.io/lgd-theory/theories/BTSK-Bitemporal-Knowledge-Base-v1.0.md
8. document.ai — https://github.com/ganymedenil/document.ai
9. Nanopublications — https://nanopub.net/
10. PostgreSQL 18 Range Types — https://www.postgresql.org/docs/18/rangetypes.html
11. Dolt — https://docs.dolthub.com/
12. 内部：`docs/plans/DB_FIRST_KB_ROADMAP.md`、`docs/contracts/KNOWLEDGE_CONTRACT.md`、`docs/architecture/VERSIONING_AND_CHANGESET_MODEL.md`、`docs/research/PRIOR_ART_KB_WORKFLOWS.md`

**状态：** DRAFT；P0.1 契约 Schema/校验器已实现（13 项测试 PASS）；建议用户对 §4 裁决、§6 路线图、§10 指标与 A-11 阈值给出批准/修改。未批准前不得据此做 DDL。
