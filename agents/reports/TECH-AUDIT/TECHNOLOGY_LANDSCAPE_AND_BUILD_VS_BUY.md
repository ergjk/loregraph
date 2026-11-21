# LoreGraph Next — Technology Landscape & Build-vs-Buy Audit（v1.2 草案：含 2026-11-21 外部代码补充审计）

| 项 | 值 |
|---|---|
| 任务 | N1.5 / Technology Route Review（Research + Read-only Audit） |
| 状态 | **DRAFT v1.2 — 审计完成、经独立复核（`PASS WITH ISSUES`，P0=0/P1=1）修订后待用户裁定；2026-11-21 追加 §17 外部可学习代码补充审计**；未修改任何权威文件（N1 v0.2、D-01…D-05、N2 计划、PROJECT_STATE、DECISIONS） |
| 版本 | v1.0（2026-11-16 初稿）→ **v1.1**（按独立复核意见修订：补测试计划、修正证据等级/引用/许可证表述、补 O-8…O-12）→ **v1.2**（2026-11-21：追加 §17 NovelCanon/StoryWeave/lore-weave 代码级补充审计与勘误，不改原结论） |
| 日期 | 2026-11-16（初稿）｜2026-11-21（v1.2 补充） |
| 执行 | 首席工程代理（Lead）+ 5 路只读专项调研（Graphiti/LightRAG/GraphRAG 源码审计、RKS 专项、基础设施选型）；v1.2 补充由 Lead 经 GitHub API 只读审计 |
| 边界 | 未安装依赖/服务、未连接数据库、未执行 Git、未处理未授权小说全文；**未部署任何候选项目**（测试全部 `NOT_RUN`）；v1.2 补充仅通过 `gh api` 读取公开仓库文件/元数据，**未 clone、未运行、未复制代码** |
| 证据等级 | 本报告沿用任务书词汇：`IMPLEMENTED`（源码/官方文档确认≈`DOCUMENTED`）｜`TESTED`（测试确认）｜`VERIFIED`（**本次实跑**——本报告内无任何 VERIFIED 级能力结论）｜`PARTIAL`｜`PLANNED`｜`UNKNOWN`｜`NOT_SUPPORTED`｜`NOT_FOUND`（在审计的源码/检索范围内 0 命中，**不等于**生态中不存在）。 |
| 环境限制 | 本机 GitHub 直连不可用；源码证据来自 **PyPI sdist 解包**（Graphiti 0.31.2 / LightRAG 1.5.7 / GraphRAG 3.3.0）、官方文档、公开检索索引；社区指标与小项目许可多标 `UNKNOWN`。**未执行 Git 写操作**（仅只读 `git status`/哈希）。**v1.2 补充（2026-11-21）：GitHub API（`gh api`）只读可用**，补充审计的仓库事实以 API 返回的 commit SHA + 文件内容为准（`DOCUMENTED`，未运行）。 |

---

## 1. Executive Summary

**核心判断（基于三份源码审计 + RKS 专项；`DOCUMENTED` 级，非 `VERIFIED`）：**

1. **在三家主流开源项目（Graphiti/LightRAG/GraphRAG）中，未发现 LoreGraph 产品核心的对应实现**——"按阅读位置的读者知识状态（RKS）+ 叙事揭示顺序 + 原文坐标级证据 + 候选/权威治理"这一组合**在这三家源码中 0 命中（`NOT_FOUND`）**；**这不等于全生态不存在**（检索范围内亦未发现带数据模型+API+评测的成熟实现）。
2. **基础设施层不应全栈自研**：LightRAG 已证明"增量图索引 + chunk 级证据链 + 文档状态机"可复用（IMPLEMENTED）；Graphiti 已证明"边级双时态 + 自动失效 + 混合实体消歧"可借鉴（PARTIAL/IMPLEMENTED）；文件解析/切分/embedding/存储/检索/可视化均有成熟替代。
3. **领域层必须自研**：Evidence 字符坐标与版本失效、Assertion/Event/Narrative Unit/RKS 的边界、候选→权威治理、阅读位置投影与剧透过滤——这是产品差异化，通用 RAG 无法替代。
4. **各候选定位**：LightRAG=检索/增量参考（MIT，活跃）；Graphiti=时态事实/实体消歧参考（Apache-2.0，活跃）；**GraphRAG=淘汰**（batch-first、无断点续跑、uuid 非幂等、**maintenance mode**）；小说阅读类项目=仅章节围栏，可作 RKS 泄漏评测基线；现成产品（路线 C）不满足证据/治理/RKS。
5. **推荐路线 B（混合）**：保留 LoreGraph 领域层自研；基础设施"能买则买/能复用则复用"；借鉴 Graphiti（时态失效/episode 溯源）与 LightRAG（增量/证据链/状态机）机制，**不整体 Fork 任一项目做骨架**。路线 A（全栈自研）成本高但可达成；路线 C 不满足产品目标。
6. 对 N1/D-01…D-05 的复审：**方向保留，局部需修改/延后**（详见 §9），并新增两项产品级裁决：读者优先的表述与 RKS 验证方式。
7. **v1.2 补充（2026-11-21）**：代码级最相关的外部参考是 **NovelCanon**（同题中文长篇可追溯知识库；许可 `NOASSERTION`，只可学思想、不可复制代码）与 **StoryWeave**（MIT；`revealed_chapter` 围栏 + 泄漏评测 CSV，可直接借鉴 RKS 评测方法）；**lore-weave 为 AGPL-3.0，仅可读调研文档、代码不得并入**。详见 §17；原 §1–§16 结论未变。

---

## 2. 候选项目清单与真实性审计

> 证据等级：`DOCUMENTED`（官方文档/仓库元数据）｜`UNKNOWN`（无法确认）｜`NOT_RUN`（未部署实测）。GitHub 在本环境不可直连，仓库事实来自检索索引/元数据代理（ungh.cc）、PyPI 元数据；**Star/活跃度为快照，非本次实测；license 多数只能确认 LICENSE 文件存在，类型 UNKNOWN**。

### 2.1 用户指定第一组（核对结论）

| 候选 | 检索到的事实 | 判定 |
|---|---|---|
| PageAndNode | 未检索到可验证的仓库/产品；同名结果无关（PagePanda 等） | **`UNKNOWN` / 疑似不存在或私有**（检索未命中，非证明不存在） |
| StoryWeave | 检索索引显示 GitHub `Shashank-ssls/StoryWeave` 存在（含 SPEC.md/SETUP_NOTES）；官网 story-weave.online 自述 "Author-Controlled AI Novel Writing Workspace"；RKS 专项调研报告其含**按已读章节围栏**机制（`query/fence.py`、`tools/eval_fence.py`、`evidence/fence_leaks.csv`；**文件路径来自检索快照，未逐行审计**） | **真实存在（检索级）；定位=写作工作台；含章节围栏可作 RKS 基线对照（`UNKNOWN` 细节）** |
| Storymark | 检索到 iOS 应用 "Quick story writer – Storymark"（MWM）；单一同名索引，未发现其他同名项目 | **疑似不匹配（同名写作 App）；因仅单一检索来源，标 `UNKNOWN` 而非确定结论** |
| Novel Reading Assistant | 无精确同名项目；相近：HF "Omniscient Novel Reader"（hackathon Space，含 novel_reader 目录）、`AscendJK/ai-novel-reader-v2` | **无精确匹配；相近项目见 2.2** |
| novel_reader | 同上 HF Space 子目录；另有 `newbiechen1024/novelreader`（Android 阅读器，无 AI） | **无独立项目；仅组件/阅读器** |

### 2.2 自主发现的相关项目（RKS/叙事/防剧透方向，详见 §5）

| 项目 | 类型 | 机制 | 证据等级 |
|---|---|---|---|
| `fuxiaoji/novel-graph-lab`（论文 2609.22939） | 开源/论文 | 长篇→证据接地 KG + 本地 LLM 问答；参考架构 | DOCUMENTED/UNKNOWN |
| `M-YiXi/writeGOD` | 开源 | KG+向量；伏笔追踪、逻辑漏洞；纯本地 | UNKNOWN |
| `mouseart2025/AI-Reader-V2` | 开源 | 中文小说角色图谱/地理/时间线/百科 | UNKNOWN |
| `derekmpeterson/paige` | 开源 | EPUB + 手动进度 + 不剧透对话 | UNKNOWN |
| `xling001/dsh-reading-companion` | 开源 | 中文 TXT；"AI 只看得见读过的部分" | UNKNOWN |
| `haoyunh415-create/novel-copilot-backend`（鉴来助手） | 产品+仓库 | 渐进式摘要 + 伏笔雷达 + 人物图谱 | UNKNOWN |
| `AscendJK/ai-novel-reader-v2` | 开源 | 章节总结/人物图谱/时间线/问答 | UNKNOWN |
| `zeeyado/koassistant.koplugin` | KOReader 插件 | 含 Spoiler Protection（机制细节 UNKNOWN） | UNKNOWN |
| `booknlp/booknlp` | 开源库 | 英文角色聚类/别名/共指/引语归属（MIT，PyPI 1.0.8，2024-07 后停更） | DOCUMENTED |
| `shtoshni92/fastcoref`、`richardpauldev/coreferee` | 开源库 | 英文/多语共指（MIT） | DOCUMENTED |
| MeReader（arXiv 2611.18513，ICCCI 2026） | 论文+系统 | 进度感知边界：检索与生成都限制在读者位置；**论文报告**称不泄漏未来内容（未复现，`NOT_RUN`） | 论文 DOCUMENTED；代码 UNKNOWN |
| NarraBench（EACL 2026） | 论文/基准 | 综述 78 个基准：仅 27% 叙事任务被覆盖，"revelation" 类几乎缺席 | DOCUMENTED |
| Shadow-Loom（arXiv 2605.02475） | 论文 | 叙事世界模型图 + 悬疑/戏剧反讽评分；代码 UNKNOWN | DOCUMENTED |
| `Starscream-11813/LLM-nonlinear-storytelling`（论文 2610.21468） | 语料+代码 | 83 部作品"双序事件表+故事图" | UNKNOWN |

---

## 3. 项目真实性与许可证审计

| 项目 | 版本/日期（PyPI） | 许可证 | 证据 | 说明 |
|---|---|---|---|---|
| **LightRAG**（HKUDS/LightRAG，`lightrag-hku`） | **1.5.7 / 2026-09-02**（预发布 1.5.8rc1 2026-11-15） | **MIT**（sdist `LICENSE:1`，PyPI 分类器一致） | sdist 源码审计（SHA256 `4D2CBB3F…BE0A`，4,921,093 B） | 可商用/修改/再分发；Python ≥3.10；GitHub star/release 指标 `UNKNOWN`（本环境不可达） |
| **Graphiti**（getzep/graphiti，`graphiti-core`） | **0.31.2 / 2026-10-20** | **Apache-2.0**（sdist LICENSE 全文，`license_expression`） | sdist 源码审计（SHA256 `CEE47010…F451`，7,142,697 B） | 可商用/修改/再分发；Python ≥3.10；图库依赖 Neo4j 5.26/FalkorDB/Neptune；PyPI `info.license` 为空但 `license_expression` 明确 |
| **GraphRAG**（microsoft/graphrag，`graphrag`） | **3.3.0 / 2026-10-08** | **MIT** | sdist 源码审计（266 个 .py） | ⚠️ **README 声明 maintenance mode**（维护模式）；Python ≥3.11,<3.14；3.x 拆 7 个子包 |
| StoryWeave / ai-novel-reader 等 | 检索快照 | UNKNOWN（多数仅确认 LICENSE 存在） | 检索索引 | GitHub 直连不可达，**未做 license 全文核验** |
| PageAndNode | — | — | — | **无法验证存在性** |

**共性限制：** 本机无法访问 GitHub，因此 Star/Fork/Issue/Release 活跃度与仓库 LICENSE 类型均标 `UNKNOWN`；只有 PyPI 发布物（sdist）可作为"版本+许可证+源码"的可靠证据。**建议后续在网络允许侧补一次 GitHub 元数据核验。**

---

## 4. 源码实现能力矩阵

> 证据：**Graphiti / LightRAG / GraphRAG 三列均由本次 PyPI sdist 源码审计确认**（源码路径引用见下）；小说阅读类项目列来自检索证据（未逐行审计）。`IMPLEMENTED`=源码确认，`PARTIAL`=部分实现，`NOT_SUPPORTED`=明确不支持，`UNKNOWN`=证据不足。

| 能力 | LightRAG 1.5.7 | Graphiti | GraphRAG 3.3.0 | 小说阅读类项目 | LoreGraph 需求 |
|---|---|---|---|---|---|
| 时态/有效期 | **NOT_SUPPORTED**（全仓无 valid_time/as_of，仅 created_at 写入时间） | **PARTIAL**：边级双时态 `valid_at/invalid_at/expired_at/reference_time`（`edges.py:271-287`），新事实自动失效旧边（`edge_operations.py:715-745`）；**实体节点无有效期**；无 `as_of` 一等 API（需手工组合过滤器） | **NOT_SUPPORTED**（仅可选 claim start/end；无 as-of） | 无 | 需要（故事时间另需自研） |
| 证据溯源到原文 | **IMPLEMENTED（chunk 级）**：节点/边 `source_id`+`file_path`，查询返回 `chunks/references`；限制：默认 200 条 source_id 截断（KEEP 旧） | **IMPLEMENTED（Episode 粒度）**：`EntityEdge.episodes` 保存 episode uuid，`(:Episodic)-[:MENTIONS]->(:Entity)`，可反查、可回读整段 `content`；**无字符偏移/quote** | **PARTIAL**：TextUnit=chunk+document_id，实体/关系/社区有 `text_unit_ids`；**CommunityReport 无 text_unit_ids**（仅正文间接引用）；local/basic 返回 sources，global 只回 reports | 按章节/摘要 | **必须（字符坐标级，仍需自研）** |
| 增量更新 | **IMPLEMENTED**：insert 合并 upsert（`operate.py:2456/2759`），删除文档按贡献分类 rebuild（`lightrag.py:5681`），无全量重建 | **IMPLEMENTED**：`add_episode()` 只抽取当前 episode，只 MERGE 本批；社区默认增量更新；不重建全图（`graphiti.py:1434-1445`） | **PARTIAL**：`update` 按 title 差分合并（delta），实体按 title 精确映射拼接；**同名改文不重索引、删除仅"未消费"、社区不全局重算**；标准 `index` 仍全量 | 无/未知 | **必须** |
| 实体消歧 | **PARTIAL**：仅规范化+精确同名合并（`utils.py:5391`），无别名表/模糊/跨语言；人工 `amerge_entities` | **IMPLEMENTED**：候选=identity+精确名+语义检索（cosine≥0.6），MinHash/LSH Jaccard≥0.9，余下 LLM dedupe；命中复用 canonical uuid（`node_operations.py:456-484`） | **PARTIAL**：实体名 upper-case 后 title 精确匹配；同 title 异类型只留 first；无 alias/fuzzy/embedding ER | 无 | 需要（人物别名/身份是领域重点） |
| 冲突/失效 | **PARTIAL**：同名描述 LLM 摘要合并（`operate.py:2622`），**无矛盾检测、无 supersede/版本**；`created_at` 每次重写 | **PARTIAL**：LLM 判定 duplicate/contradicted；矛盾时旧边写 `invalid_at/expired_at` 保留、两代事实时间共存；**无 status 字段、不持久化失效因果；candidate/canonical 只在 prompt/内存** | **NOT_SUPPORTED**：无候选/权威/失效/版本；claim 有 TRUE/FALSE/SUSPECTED 但默认关闭 | 无 | 需要（候选/权威治理自研） |
| 运行状态/恢复 | **IMPLEMENTED**：doc_status 状态机（pending→parsing→analyzing→processing→processed/failed）、孤儿状态重取、content_hash 幂等、chunk 级续跑、缓存缺失降级 | **PARTIAL**：无任务状态机/断点/幂等键（`resume|checkpoint` grep=0）；同步跑完 LLM 后一次事务写库；仅 LLM tenacity 重试；MCP 队列为进程内 `asyncio.Queue` 不持久；需外部队列 | **PARTIAL**：线性 workflow 列表，**无状态机/断点/续跑**，异常即停、重跑从头；context.json 仅跨 workflow 状态包；LLM 重试 7 次；默认 JSON cache 只省调用；**实体/关系 id 每次 uuid4 → 输出非幂等** | 无 | **必须（可借鉴，但领域恢复语义自研）** |
| Event 独立建模 | **NOT_SUPPORTED**（实体/关系二类，无事件对象） | **NOT_SUPPORTED**（Entity/Episodic/Community/Saga；**Episodic 是摄入 episode，不是故事事件**） | **NOT_SUPPORTED**（实体/关系/社区；无 Event） | 部分有事件页 | **必须** |
| Narrative Unit / 叙述顺序 | **NOT_FOUND**（全仓 narrative/chronolog 0 命中） | **NOT_FOUND**（全文 spoiler/reader/reading position=0；Saga 的 episode 链属摄入顺序，非叙事顺序） | **NOT_FOUND**（0 命中） | 部分有"时间线"展示 | **必须** |
| RKS / 阅读位置 | **NOT_FOUND**（仅 chunk_order_index，文内段序） | **NOT_FOUND**（无读者/阅读位置/剧透模型） | **NOT_FOUND**（0 命中） | 章节围栏（PARTIAL） | **核心差异化** |
| 防剧透过滤 | **NOT_FOUND** | **NOT_FOUND** | **NOT_FOUND** | 章节围栏（PARTIAL） | **核心差异化** |
| 中文长篇适配 | **DOCUMENTED**：支持中文（pypinyin 依赖、中文 README、中文 provider 建议）；大库能力有官方声明，未实测 | **UNKNOWN**：LLM 可用 OpenAI-compatible（含 DeepSeek）但抽取提示词为英文、无中文专项证据；图库规模能力 DOCUMENTED | **UNKNOWN**：无中文专项证据；chunk 默认 1200/100 | 中文项目存在 | **必须** |
| 成本可控 | **DOCUMENTED**：支持本地 embedding/存储与 API 混合；索引成本主要在抽取 LLM | **DOCUMENTED**：LLM 可换 OpenAI-compatible/本地；图库自托管；无成本预算机制 | **PARTIAL**：每 chunk 1 次抽取+默认 1 次 gleaning=2 次；每实体/关系多描述摘要；每社区每层 1 次报告；有 JSON cache/并发/重试；**无 provider prompt-cache、无硬预算** | 未知 | 需要 |
| 维护状态 | 活跃（1.5.7 2026-09；预发布 1.5.8rc1 2026-11） | 活跃（0.31.2 2026-10-20） | ⚠️ **maintenance mode**（README 声明） | 小仓库/UNKNOWN | 风险项 |

**LightRAG 关键证据（源码级，sdist 1.5.7）：** `operate.py:2456,2511,2759`（增量 upsert/源 id 合并）、`operate.py:2727-2735`（节点字段含 source_id/file_path/created_at）、`operate.py:2622`（描述 LLM 摘要合并）、`lightrag.py:5681`（删除重建）、`lightrag.py:1495`/`operate.py:5813-5829`（references/chunks 输出）、`base.py:1028-1084`（doc_status 状态机）、`constants.py:71-72`（200 source_id 截断）。**无时态、无冲突/失效、无 RKS/叙事。**

**GraphRAG 关键证据（源码级，sdist 3.3.0）：** `index/update/incremental_index.py:29-58`（delta 差分）、`update/entities.py:33-66`（title 精确映射拼接）、`data_model/schemas.py:70-105`（text_unit_ids）、`schemas.py:107-123`（CommunityReport 无 text_unit_ids）、`graph_extractor.py:145-154`（upper-case 精确匹配）、`finalize_entities.py:42-50`（同 title 留 first）、`run_pipeline.py:131-146`（线性 pipeline，无断点）、`finalize_entities.py:49`（uuid4 非幂等）、`defaults.py:76-85`（社区报告 8k in/2k out）、README maintenance mode。**无时态/冲突/RKS/叙事。**

> **v1.2 补充（2026-11-21，§17）**：新增两个代码级参考——**NovelCanon** 在证据验证（LiteralVerifier 硬锚）、实体消歧（确定性层+LLM 三值判定）、checkpoint 复合键与 usage 账本上有明确实现；**StoryWeave**（MIT）已实现 `revealed_chapter` 围栏与泄漏评测 CSV。二者均**未运行、未复制代码**，只作机制参考；详见 §17。原能力矩阵结论不变。

### 4.1 快速筛选结论（候选淘汰）

| 项目 | 作为 LoreGraph 底座？ | 理由 |
|---|---|---|
| **LightRAG** | **有条件参考/可选集成（检索层）** | 增量、chunk 级证据链、恢复状态机可借鉴；无时态/冲突/RKS；可作"派生检索层"而非权威库 |
| **GraphRAG** | **淘汰（不可做底座）** | batch-first、无断点续跑、uuid 非幂等、维护模式、成本高；仅作"社区摘要/全局问答"参考 |
| **Graphiti** | **有条件参考（时态事实/实体消歧机制）** | 边级双时态+自动失效、Episode 溯源、混合 ER 是强参考；但无任务恢复/无 Event/无叙事/RKS；依赖图库，不适合做权威库底座 |
| 小说阅读类小项目 | **淘汰（无数据模型/许可不明）** | 仅章节围栏/阅读辅助；可作 RKS 泄漏评测基线参考 |
| **现成产品（路线 C）** | **淘汰（证据不足）** | 已检索到的阅读类产品（BookPal、鉴来助手、KOAssistant、ai-novel-reader 等）均未见坐标级证据/治理/RKS 能力（多数 `UNKNOWN`、未实测）；闭源/锁定/版权外发风险 |

---

## 5. RKS 与防剧透专项分析

**关键区分（本审计采用）：**
- **按章节/位置过滤（chapter fence）**：用"阅读位置 ≤ 当前章节"过滤检索结果或提示词；
- **揭示边界（reveal boundary）**：某命题**首次以可信方式被读者获得**的位置（≠首次提及）；
- **完整 RKS**：对每条命题维护"在阅读位置 P 的认知状态"（未知/猜测/相信/确证/被误导），并驱动问答证据过滤与派生视图。

### 5.1 证据汇总（专项调研，未运行实现 → `NOT_RUN`）

| 结论 | 证据 |
|---|---|
| **不存在成熟、可复用的"RKS/防剧透"开源实现**（无数据模型 + API + 评测的库） | 专项检索（arXiv/ACL/PyPI/仓库元数据）；结论 `DOCUMENTED`，非 `VERIFIED` |
| 现存替代物三类：**(a) 位置门控**（MeReader 进度感知检索、StoryWeave `query/fence.py` + `fence_leaks.csv`、paige、dsh-reading-companion、鉴来助手、KOAssistant）；**(b) 角色/共指层**（BookNLP MIT 但仅英文且 2024-07 后停更、fastcoref、coreferee）；**(c) 叙事 KG**（2026 年论文 + ≤20★ 小仓库，无稳定 API、许可不明） | 见 §2.2 与 §14 URL |
| **真正 RKS 学术侧只有间接件**：戏剧反讽/悬疑评分（Shadow-Loom）、ToM 评测（PNAS 2024：LLM 信念推理有限，**不宜把 RKS 直接托付给 LLM**）、叙事基准（NarraBench：revelation 类任务几乎无基准） | 论文题录 `DOCUMENTED` |
| **倒叙/时间线**：有语料与"生成"工作（LLM-nonlinear-storytelling、Go Back in Time），**无可复用的 anachrony/flashback 检测器**（检索无结果，`UNKNOWN`≠证明不存在） | 检索证据 |
| **最重要的一项正向证据**：StoryWeave 的 chapter-fence + `evidence/fence_leaks.csv` 可作为"泄漏评测"基线设计参考；但其"围栏"只是文本位置门控，**未建模读者认知状态**（`PARTIAL`） | 仓库文件路径为检索快照，`UNKNOWN` 未逐行审计 |

### 5.2 对 10 个 RKS 关键问题的回答（现有方案能力）

1. 信息首次出现位置：章节/块级可做（通用 RAG 的 chunk 位置）；**字符级坐标**需自建（D-03）。
2. 首次出现 vs 首次被可靠理解：**无实现**；需 Narrative Unit + 揭示事件建模。
3. 人物提前知道、读者尚不知道：**无实现**；需"角色信念"与"读者信念"分离（N1 §5.1.2 已区分）。
4. 人物撒谎/误导/错误认知：**无实现**；需 modality + misleading 标记（N1 已备）。
5. 倒叙/插叙/预叙：**无成熟检测器**；需 Narrative Unit 的叙述顺序/揭示顺序字段。
6. 故事时间 vs 阅读顺序：Graphitic 类时态 KG 只有"事实有效期"，**不能替代**故事时间/叙述顺序（需领域建模）。
7. 问答时阻止接触未来章节证据：现有方案可做"位置门控"（PARTIAL）；完整做法需按 RKS 过滤"读者未知命题"。
8. 实体消歧提前暴露真实身份：现有 ER 方案**无阅读位置感知**，会泄漏。
9. 审计回答实际使用的证据：LightRAG/GraphRAG 可返回到 chunk 引用（PARTIAL）；**到字符坐标+版本**需自建。
10. 原文修订后重判揭示边界：**无实现**；需版本化 Evidence + 揭示边界重算。

**结论：** RKS 与"揭示边界"是 LoreGraph 真实差异化空间，**无现成轮子**；但"位置门控"已有可参考实现（StoryWeave/MeReader），可作为 v0 最小可用版（先做"章节围栏 + 证据过滤"，再演进到完整 RKS）。

---

## 6. Build vs Buy 矩阵

> 判定依据：本次源码审计（LightRAG/GraphRAG）+ 官方文档 + RKS 专项。`REUSE`=直接用；`INTEGRATE`=外部组件；`FORK`=需改造；`BUILD`=自研；`DEFER`=暂缓。

| 模块 | 建议 | 理由 |
|---|---|---|
| 文件导入（TXT/EPUB） | **REUSE（charset-normalizer/epub.js）+ 章节识别薄层** | EbookLib 为 AGPL，仅内部工具可用、**不列产品默认依赖**；章节/卷识别自研 |
| 文本切分/章节识别 | **REUSE + 薄封装** | LangChain splitters/中文句切；章节标题规则领域化 |
| LLM 适配/路由 | **REUSE** | LiteLLM/OpenAI SDK；DeepSeek/本地 OpenAI-compatible（Graphiti 明确支持） |
| Embedding | **REUSE** | BGE-M3 本地；中文强、零 API 费 |
| Entity Extraction | **REUSE（组件）+ 领域约束** | LLM 结构化输出 + Blueprint 受控谓词（差异化在约束与治理） |
| Entity Resolution | **REUSE/参考 + 领域策略自研** | Graphiti 混合 ER（确定性+MinHash/LSH+LLM，canonical uuid 复用）IMPLEMENTED（`node_operations.py:456-484`）可参考；人物同名/别名/身份/跨章节合并是领域 |
| Coreference | **REUSE** | BookNLP/fastcoref（英文强，中文需验证）；不阻塞 N2 |
| Event Extraction | **BUILD** | 通用 RAG 无 Event 对象（LightRAG/GraphRAG 均 NOT_SUPPORTED） |
| Assertion 管理 | **BUILD** | 统一陈述+谓词+模态+真值+版本=产品骨架（D-02） |
| Evidence Provenance | **BUILD** | LightRAG/GraphRAG 均止步 chunk 级；字符坐标+版本+失效=硬差异（D-03） |
| Narrative Model | **BUILD** | 无任何候选包含叙事顺序/揭示顺序（0 命中） |
| Reader Knowledge State | **BUILD** | 核心差异化；无现成实现 |
| Spoiler Filtering | **BUILD**（v0 可用"章节围栏"过渡） | 依赖 RKS；章节围栏仅 PARTIAL |
| Temporal Knowledge | **INTEGRATE/借鉴（Graphiti 边级双时态）+ BUILD（故事时间/叙述顺序）** | Graphiti：`valid_at/invalid_at/expired_at` + 自动失效旧边（`edges.py:271-287`）可借鉴；但那是"事实有效期"，**故事时间与叙述顺序仍需领域建模**；节点级无有效期 |
| Incremental Processing | **INTEGRATE（LightRAG 增量机制）+ BUILD（受影响范围判定）** | LightRAG 增量 IMPLEMENTED 可借鉴；"哪些知识受影响"是领域规则 |
| Human Review | **REUSE（先轻量队列）或 DEFER** | Label Studio/Argilla 可集成；首版可自建简单队列 |
| Conflict Resolution | **BUILD** | 无候选实现矛盾/候选/权威（GraphRAG NOT_SUPPORTED、LightRAG PARTIAL） |
| Job State Machine | **BUILD（轻量）** | 首版自研小状态机（D-05）；**Graphiti/LightRAG/GraphRAG 均无 durable job 状态机**（Graphiti 明确建议外部队列），引入 Temporal 过重 |
| Recovery | **BUILD（借鉴 LightRAG doc_status）** | LightRAG 的 doc_status/孤儿状态重取/幂等键可作设计参考；Graphiti 无断点、GraphRAG 无断点 |
| Hybrid Search | **REUSE/INTEGRATE** | pgvector+BM25 或后续 LightRAG 检索层 |
| Wiki | **BUILD（薄）** 或 REUSE 渲染 | 内容由权威库派生；渲染用通用框架 |
| Timeline | **BUILD** | 依赖 Event/时间模型 |
| Graph Visualization | **REUSE** | Cytoscape.js/Sigma.js |
| Reader UI | **BUILD** | 产品界面，RKS/防剧透是核心交互 |

**不必要自研（TOP6）**：文件解析、切分、LLM 适配、embedding、向量/图存储、可视化/标注/工作流引擎。
**必须自研（TOP5）**：证据坐标与失效、Assertion/谓词治理、Event/Narrative Unit/RKS、候选→权威治理、受影响范围与恢复语义。

> **v1.2 补充（2026-11-21）**：§17 的外部代码审计**不改变本矩阵结论**。可借鉴的仅是实现模式（证据硬锚规则、复合 checkpoint 键、证据 run/version 成员关系、泄漏评测 CSV），不是引入组件；`BUILD` 项保持自研，`REUSE` 项仍受 D-10/依赖批准约束。

### 6.1 基础设施候选清单（专项调研，2026-11-16 查询；版本/许可为查询时点）

| 类别 | 推荐候选（许可） | 定位 | 关键注意 |
|---|---|---|---|
| 编码/导入 | `charset-normalizer`（MIT，3.5.2）；`epub.js`（BSD-2，仅浏览器预览） | REUSE | **EbookLib 为 AGPL-3.0+**：内部工具可用，**对外分发/SaaS 有传染风险**，不列入产品默认依赖 |
| 章节识别 | **无维护中专用库** → BUILD（卷/章/节正则 + 目录页交叉校验 + 编码兜底） | BUILD | UNKNOWN=未找到维护项目，非证明不存在 |
| 切分/断句 | `langchain-text-splitters`（MIT 1.1.3）、`semantic-text-splitter`（MIT 0.33.2） | REUSE | 默认分隔符无中文标点，须自定义 `。！？`；`pysbd` 规则型易误切（观察） |
| LLM 适配 | `litellm`（MIT 1.109.1）或 `openai` SDK（Apache-2.0） | REUSE | DeepSeek 原生；通义/Moonshot 走 OpenAI 兼容；litellm 升级常破坏兼容 |
| Embedding | **BGE-M3**（MIT）+ `FlagEmbedding`（MIT）/`sentence-transformers`（Apache-2.0） | REUSE | 中文强、8192 ctx；显存/吞吐成本需实测 |
| 抽取 | `instructor`（MIT）/`outlines`（Apache-2.0）；`GLiNER`（Apache-2.0，观察）；`spaCy`（MIT） | REUSE/INTEGRATE | 中文人物/称谓 NER 弱；结构化输出需国内模型实测 |
| 消歧 | `splink`（MIT 5.0.0） | REUSE | 只给相似分数，人物译名/字号/同名规则仍需自研 |
| 共指/说话人 | BookNLP（MIT，仅英文、2024-07 停更）、coreferee（MIT，无中文）、fastcoref（停更/仓库不可达） | **BUILD（中文）** | **没有可用的中文共指/说话人归属库** |
| 向量 | `pgvector`（0.8.7，与业务同事务最省运维）或 `Qdrant`（Apache-2.0） | REUSE | pgvector 无中文全文/BM25，需 zhparser/pg_bigm 或外部分词 |
| 全文/混合检索 | `Meilisearch`（MIT，charabia 支持中文，需实测） | INTEGRATE | EE 部分功能 BSL-1.1 |
| 图存储 | **优先 PG 递归/邻接表**；可选 `Apache AGE`（Apache-2.0，仍 RC）；Neo4j（**GPL-3.0**，分发风险） | REUSE/INTEGRATE | FalkorDB SSPL、Kuzu 已 archived、ES 三许可——均需法务评估 |
| 时态 KG | `Graphiti`（Apache-2.0 0.31.2）作**机制参考/可选组件** | INTEGRATE（可选） | 无恢复/无叙事；不得作权威库 |
| 工作流/恢复 | 首版 BUILD 轻量状态机（D-05）；后续可评估 `Temporal`（MIT）或 `DBOS`（MIT，PG 原生幂等） | BUILD（首版） | Temporal 运维重；Prefect/Celery 无恢复语义 |
| 标注 | 首版轻量自建审核队列；可评估 `Label Studio`（Apache-2.0） | BUILD（首版）/REUSE | 部署重；Argilla/Doccano 低活跃 |
| 可视化 | `Cytoscape.js`/`Sigma.js`/`AntV G6`（MIT）；`vis-timeline` | REUSE | 大图需聚合/WebGL |
| Wiki 渲染 | `VitePress`（MIT）/`mdBook`（MPL-2.0） | REUSE | 只读静态站足够，内容由权威库派生 |
| 中文 NLP | `HanLP`（Apache-2.0 2.1.7）为主、`jieba`（MIT 但 2020 停更）为辅 | REUSE | LTP 许可未识别（观察）、m3e 许可 UNKNOWN、pkuseg 标注矛盾 |

**推荐最小技术栈（路线 B 的默认实现载体，待用户批准）**：PostgreSQL + pgvector（权威库/坐标/候选/治理/状态机同库）＋ 自研领域层（Python/FastAPI）＋ BGE-M3 本地 embedding ＋ LiteLLM 路由 DeepSeek/本地模型 ＋ 前端 Cytoscape.js/vis-timeline ＋ VitePress 派生 Wiki。Graphiti/LightRAG 作为**机制参考与可选派生层**，不进入权威路径。

**许可证红线（产品化前必须处理）**：AGPL（EbookLib）、GPL（Neo4j 社区版）、SSPL（FalkorDB）、BSL（Meilisearch EE 部分）、专有（Senzing）、许可不明（LTP/m3e/pkuseg）——**未获法务/用户确认前不得进入产品依赖**。

---

## 7. 横向测试与部署（本轮未实测；附可执行测试计划）

### 7.1 本轮阻碍（如实记录）

- **任务约束**：禁止安装插件/依赖或服务；无授权小说样本（Q-10 未定）；**本机 GitHub 直连受限**。
- **结果**：**未部署任何候选项目，未运行任何索引/查询** → 所有能力指标（Precision/Recall/泄漏率等）一律 `UNKNOWN`，**无任何实测数字**；本报告不编造百分比。

### 7.2 待批准后执行的测试计划（A–E 测试集 + 指标）

**前置条件（D-D 批准后）**：隔离环境（Docker 命名网络，仅本机）；3 段授权文本（用户自有/公有领域/项目合成，≤4,000 字/段，登记来源与许可）；候选：LightRAG、Graphiti（+基线 GraphRAG 可选）；每次运行记录 session/token/耗时；不连接生产库、不写入工作区 `src/`。

| 测试集 | 内容 | 目的 |
|---|---|---|
| A 线性叙事 | 2,000–4,000 字，人物/地点/关系/事件清晰 | Entity/Relation/Event 抽取基线 |
| B 对话密集 | 说话人省略、代词、称谓、人物信念/误导 | 共指、说话人归属、信任/模态 |
| C 倒叙与伏笔 | 提前揭示/误导/时间跳跃 | 故事时间 vs 文本顺序、揭示边界 |
| D 增量更新 | 先前半再后半；改一章重跑 | 增量一致性、重复/丢失/覆盖 |
| E 故障恢复 | 处理中断（kill 进程/断网/DB 重启） | 状态恢复、幂等、未知结果处理 |

**指标定义：** Entity P/R/F1（按人工标注金标准）；Relation P/R/F1；Event 抽取质量（人工 5 级）；Evidence Support Rate（答案引用能否落回原文位置）；Alias Resolution Accuracy；Coreference Accuracy；**Spoiler Leakage Rate**（在阅读位置 P 提问，回答引用位置 > P 的证据比例）；Incremental Consistency（D 后与一次性全量处理的知识差异）；Recovery Correctness（E 后状态与数据完整性）；处理耗时；Token 用量；总成本。
**本轮预算（ESTIMATE）**：3 候选 × 5 测试集 × 每集重跑 ≤3 次；以 3 万字测试文本估算，总 token 量级 2–5M；显式上限待用户批准，不在本轮申请。
**Owner/门禁**：Lead 组织，独立 Reviewer 复核结果；证据落 `artifacts/evidence/TECH-TEST/`（当前未创建）。
**可复现命令（证据底稿）**：`curl https://pypi.org/pypi/<pkg>/json` 取 `urls[].url` → 下载 sdist → `Get-FileHash -Algorithm SHA256`（哈希已记录于 §15）→ 解压 → `Select-String` 定位；子代理临时目录 `%TEMP%\audit-*` 仅本地保留、未持久化为项目证据（见 O-8）。

---

## 8. 成本与部署比较（ESTIMATE，非 VERIFIED）

> 假设：中文长篇 300 万字（≈ 2.1M tokens，按 0.7 token/汉字粗估）；分块 1,500 字/块 ≈ 2,000 块；抽取 1–2 遍 LLM；QA 每问 2–5k tokens；本地 embedding（BGE-M3）零 API 费。**以下为数量级估算，非报价。**

| 方案 | 索引期 LLM 输入/输出（估算） | 增量成本 | 部署 | 主要风险 |
|---|---|---|---|---|
| 全自研（A） | 抽取 2,000 块 × 2 遍 × (1k in + 0.4k out) ≈ 5.6M tok | 新章按比例 | PG+pgvector 单机 | 工期/维护 |
| B（领域层+复用基础设施；Graphiti 时态边仅可选） | 同上 + 时态失效判断（**仅若启用 Graphiti** 约 +20–40%） | 仅新章 episode | **默认 PG+pgvector**；Neo4j/FalkorDB 仅内部评估/可选（见 §6.1 许可证红线） | 组件集成复杂度 |
| GraphRAG 全量 | 抽取 + 社区摘要（额外 1–3 遍）≈ 8–15M tok | **需重建**（批处理） | 文件输出 + 向量 | 成本高、非增量 |
| LightRAG 底座 | 抽取 ≈ 5–7M tok（有缓存） | 增量合并 | PG/Neo4j/Milvus 等 | 领域语义缺失 |
| 现成产品（C） | 不透明/订阅制 | — | 不可控 | 无证据坐标/治理/RKS 证据（`UNKNOWN`），版权与锁定风险 |

**结论（方向性）：** 索引期成本主要在"逐块 LLM 抽取"，与选型强相关的是**是否重复全量索引**（GraphRAG 最差）与**抽取遍数**（可优化：单遍多任务、缓存、非 thinking 小模型）。RKS/叙事分析会增加 1 遍"场景级叙事解析"（仅新章增量），是产品必需成本。

**推荐栈的成本影响（ESTIMATE）：** 路线 B 默认用 PG+pgvector（无额外图库运维）+ 本地 BGE-M3（embedding 近零边际成本）+ DeepSeek/本地模型抽取；一次性索引成本≈全自研方案，增量成本仅新章。若引入 Graphiti（Neo4j/FalkorDB）则增加图库运维与一次额外 LLM 失效判断（约 +20–40% 索引 LLM 调用），**非首版必需**。

---

## 9. N1 / D-01…D-05 / N2 计划复审（保留/修改/延后建议）

> 说明：本节为审计建议；**未修改** N1 v0.2、D-01…D-05 与 N2 计划。读者优先方向由本任务给定，属**用户方向输入**，需用户确认后才可写入 N1（N1 §2 当前以"作者/设定管理者→研究/编辑→平台维护者"列表呈现用户，未显式排序，但与"读者优先"方向不一致，见 D-B）。
> **当前 N1 状态提醒：** N1 出口验收 T-037 仍 **`BLOCKED`**（8 项出口条件满足 3 项；剩余：Q-01 目标用户、S1–S11 用户审阅、N1.5 二选一、验收阈值确认；见 `PROJECT_STATE.md` §9.1 与 `agents/reports/N1-01/N1_EXIT_ACCEPTANCE*.md`）。本审计不改变该状态。

| 对象 | 判定 | 理由 |
|---|---|---|
| N1 v0.2 总体 | **保留（局部修改）** | 三概念/证据/候选权威的定义正确且是差异化；但需要把"读者优先"写入用户与场景优先级；Q-01 尚未裁决 |
| N1 §2 用户列表 | **修改建议** | 当前用户表以作者/研究者/平台列出，与本次任务给定的"读者优先"方向不一致；建议改为读者优先、作者/研究者为扩展（需用户裁定，不擅自改） |
| D-01 Blueprint 分层 | **保留** | 与通用框架的"自定义实体类型/本体"可对齐（Graphiti custom types 佐证）；D-01 原文是"核心分类体系+受控扩展"的分层，不是"分层审批"（裁定未写审批强度） |
| D-02 统一 Assertion | **保留** | 与 Graphiti 边+时效、LightRAG 实体关系相比，Assertion 多出模态/真值/谓词受控，属领域必需 |
| D-03 双层证据+不可变版本 | **保留（强化）** | 通用项目只到 chunk 引用，未到字符坐标+版本+失效；这是硬差异，N2-03 需先于数据模型 |
| D-04 候选/权威治理 | **保留** | Graphiti/LightRAG 无 candidate/canonical 概念；治理必须自研 |
| D-05 重实现状态机+真实 PG | **保留** | 通用 RAG 无小说级任务恢复语义；不建议引入 Temporal 等重型依赖（首版） |
| N2 计划 | **保留（局部调整）** | 需提前 N2-00/N2-01a；增加"技术选型对比（§8）与集成边界"输入；不改变 12 任务结构。**注意：** N2 计划文首仍写 "AD-07 未批准 / D-01…D-05 未裁决"（与其后实际状态不一致，属陈旧状态文字，需在 N2 启动前修订；本审计不修改该文件） |

---

## 10. 新技术路线方案（三/四选一）

**附件（架构草图，初稿）：**

```text
[导入/解析: REUSE charset-normalizer/epub.js + 章节识别薄层（EbookLib 仅内部工具）]
        │  (原文版本不可变 + 字符坐标)
        ▼
[Evidence/Coordinate Store: PG] ──▶ [抽取: LLM(结构化输出) + BookNLP/共指组件]
        │                                     │ candidate
        ▼                                     ▼
[叙事解析: 场景/Narrative Unit/时间线]   [Candidate Store + 冲突/分级]
        │                                     │ 人工审核(REUSE Label Studio 或轻队列)
        ▼                                     ▼
[RKS 投影: 每阅读位置认知状态] ◀──── [Canonical Knowledge: Assertion/Event/NU]
        │                                     │
        ▼                                     ▼
[Reader QA/派生视图: 证据过滤=位置≤P] ◀── [Hybrid Search: pgvector+BM25 或 LightRAG 类]
```

| 路线 | 内容 | 成本（相对） | 风险 | 对产品目标 |
|---|---|---|---|---|
| **A 全栈自研** | 全部自建（现状计划，含基础设施） | 最高（工期/维护） | 基础设施 bug、重复造轮子 | 可达成，但浪费 |
| **B 混合（推荐）** | 领域层自研（Evidence/Assertion/Event/NU/RKS/治理/恢复）+ 基础设施复用（导入/切分/LLM/embedding/存储/检索/可视化）+ 借鉴 Graphiti 时态失效与 LightRAG 增量/状态机机制 | 中 | 集成边界、版本漂移、组件许可证/维护；需额外集成测试 | **最匹配** |
| **C 现成产品** | 直接用阅读 AI 产品/闭源服务 | 最低（订阅） | 无坐标级证据、无治理/RKS、版权文本外发、锁定 | **不满足** |
| **D 其他组合** | B 的变体：①LightRAG 作为**派生检索层**（权威库仍 PG）；②Graphiti 作为**时态事实边引擎**（可选，非必须）；③不引入两者，仅借鉴设计 | 中低 | 组件维护/一致性；"第二权威"风险 | 可选（B 的子选项，推荐按阶段引入） |

**推荐：B（首选）+ D-①/② 作为后续可选增强**；**不做** GraphRAG 式全量索引、**不把** 任何外部图库/索引当权威来源。置信度：领域判断 **高**；组件集成 **中**（未实测，需 N2/N3 前做小规模验证）。

---

## 11. 迁移与替换风险

- 当前无代码（`src/` 不存在）、无数据库，**无迁移成本**——这是最佳重构窗口；越晚定路线成本越高。
- D-01…D-05 为正式裁定，路线 B 不推翻它们；仅调整实现载体（基础设施复用）。
- 若后续选择引入 LightRAG/Graphiti/GraphRAG，需评估：
  - **许可证**：LightRAG MIT、GraphRAG MIT、Graphiti Apache-2.0（均已从 sdist LICENSE/PKG-INFO 确认）；
  - **维护状态**：⚠️ **GraphRAG 3.3.0 README 声明 maintenance mode**——不适合作为长期底座；
  - **幂等性**：GraphRAG 实体/关系 id 每次 uuid4，输出非幂等；LightRAG 有 content_hash 幂等；
  - **版本漂移**：LightRAG 1.5.7→1.5.8rc1 迭代快，API 有 breaking risk；
  - **数据外发**：LLM provider 选择涉及版权文本外发，需用户批准；
  - **第二权威风险**：任何外部图库/索引只能作派生层，权威库仍是自建 PG 库。

---

## 12. 推荐方案与置信度

**推荐路线 B（混合）+ 默认技术栈**：

- **领域层自研**：Evidence 坐标/版本/失效、Assertion+受控谓词、Event/Narrative Unit/RKS、候选→权威治理、任务状态机与恢复、受影响范围判定。
- **基础设施复用**：PostgreSQL+pgvector（权威库/坐标/治理/状态机同库）＋ BGE-M3 本地 embedding ＋ LiteLLM 路由（DeepSeek/本地模型）＋ Cytoscape.js/vis-timeline（视图）＋ VitePress（派生 Wiki 渲染）。
- **参考/可选组件**：Graphiti（边级双时态+自动失效机制，Apache-2.0）、LightRAG（增量/证据链/状态机机制，MIT）；**只作参考/派生层，不作权威库**。
- **明确不做**：GraphRAG 式全量索引（batch-first、非幂等、maintenance mode）；不整体 Fork 任一项目做骨架；不引入 GPL/AGPL/SSPL 组件进入产品依赖。
- **N1 需要补的产品方向**：读者优先原则、RKS 验证方式（含 N1.5 是否执行）、Q-01 用户优先级。
- **置信度**：领域结论 **高**（三家源码审计均无 RKS/叙事；无成熟竞品）；组件选型 **中**（未实测，需隔离环境验证）；成本 **低**（仅有数量级估算，见 §8）。

---

## 13. 未解决问题（技术/证据面）

| ID | 问题 | 现状 | 影响 |
|---|---|---|---|
| O-1 | 候选项目**未实测**（无部署、无指标） | 本次禁止安装/部署；无授权样本 | Precision/Recall/泄漏率等全部 `UNKNOWN`，不影响"无 RKS 实现"的结构性结论但影响组件选型细节 |
| O-2 | GitHub 直连受限，star/issue/release/license 未全核 | 仅 PyPI sdist + 检索索引 | 小项目（小说阅读类）的维护状态与许可仍 `UNKNOWN` |
| O-3 | 中文共指/说话人无现成库 | BookNLP/coreferee/fastcoref 均无中文 | 必须自研或接受 v0 不做 |
| O-4 | "揭示边界"是否可工程化 | 无实现、无基准（NarraBench 指出 revelation 类几乎无基准） | RKS 的验证方法需 N1.5 手工建模先证伪 |
| O-5 | 组件许可证（AGPL/GPL/SSPL/BSL/不明） | EbookLib AGPL、Neo4j GPL、FalkorDB SSPL 等 | 产品化前必须法务确认；本轮不引入 |
| O-6 | 成本仅数量级估算（ESTIMATE） | 未实测 token/耗时 | 选型成本对比需实测补充 |
| O-7 | 小说样本版权/授权（Q-10）未定 | 无授权文本 | 所有实测与 RKS 验证均受阻 |
| O-8 | 审计证据底稿未持久化 | sdist 仅存 `%TEMP%\audit-*`（Graphiti 29MB / LightRAG 20MB / GraphRAG 3.6MB），未落 `artifacts/evidence/` | 无法长期复核；建议批准后归档（含命令/退出码/哈希/摘录） |
| O-9 | **字符坐标稳定性**未定义 | 编码转换、全半角、标点/换行规范化都会影响 span；D-03 只定"不可变版本+坐标" | 必须在 N2-03 前定义规范化管线与"坐标稳定性"验收（如规范化前后 span 映射表） |
| O-10 | PG 递归/邻接表图查询的**规模边界**未验证 | 未实测；百万字级图节点/边量级未知 | 若 PG 图查询性能不足，需评估 Apache AGE/图库（涉许可证）；N3 前需基准 |
| O-11 | **备份/容灾（DR）**未评估 | M0 无运维方案 | 权威库+证据+审核历史需备份/恢复演练；N3 需定义 RPO/RTO |
| O-12 | **N1 出口仍 `BLOCKED`** | 8 项出口条件满足 3 项；剩余 Q-01/S1–S11 审阅/N1.5/阈值 | 本审计不能替代 N1 验收；路线 B 若采纳需先关闭 N1 或明确并行方式（需用户裁定） |
| O-13 | **新发现代码项目的许可红线** | NovelCanon `NOASSERTION`（无可确认许可）；lore-weave `AGPL-3.0`（copyleft）；StoryWeave `MIT`（可参考） | NovelCanon/lore-weave **不得复制代码/并入产品**；只能学思想/读调研；若未来要复用须先解决许可 |
| O-14 | **新参考项目未运行、指标不可迁移** | 只读代码与文档，未部署；StoryWeave 的 0/28,869 泄漏、entity F1 0.5682 等是**其**数据/项目上的数值 | 不能当作 LoreGraph 的质量证据；需自有夹具复测（N7-01 已有合成夹具） |

---

## 14. 需要用户裁定的问题（不代替决定）

| ID | 需裁定事项 | 选项 | 建议 |
|---|---|---|---|
| **D-A** | **技术路线** | A 全栈自研 / **B 混合** / C 现成产品 / D 其他组合 | **B**（置信度高） |
| **D-B** | **产品方向确认**：读者优先、作者/研究者为扩展 | 确认 / 修改 | 确认（与本次任务给定方向一致；将影响 N1 §2 与 Q-01；**不擅自改 N1**） |
| **D-C** | **N1.5 是否执行**（D-09/Q-10） | 执行（需授权 3 段样本）/ 不执行+接受风险 | 建议执行（RKS 是本路线核心，人工建模成本低） |
| **D-D** | 是否批准**隔离实测环境**（Docker、3 段授权样本、小 API 预算） | 批准 / 暂缓 | 建议 N2 前批准，用于组件验证 |
| **D-E** | 是否接受"**首版轻量自研状态机**、暂不引入 Temporal" | 接受 / 要求持久化工作流引擎 | 接受（D-05 一致） |
| **D-F** | 许可证红线：是否将 GPL/AGPL/SSPL 组件排除出产品依赖 | 确认 / 另议 | 确认（仅内部工具可用） |
| **D-G** | 首次提交/版本基线（AD-08） | 批准 / 继续延后 | 建议路线变更前先提交基线 |
| **D-H** | 组件引入与 LLM provider 选择（含版权文本外发） | 逐项批准 | 按 C2 清单单独审批 |

> **注意：** 本审计只提建议，**未修改** N1 v0.2、D-01…D-05、N2 计划、`PROJECT_STATE.md`、`DECISIONS.md`。若采纳路线 B，需在用户批准后按变更控制更新这些权威文件。

---

## 15. 引用来源与证据索引

**源码审计（本次实际下载 PyPI sdist 解包；未安装）**
- PyPI `graphiti-core` 0.31.2 / Apache-2.0：https://pypi.org/pypi/graphiti-core/json （sdist SHA256 `CEE47010…F451`，7,142,697 B）
- PyPI `lightrag-hku` 1.5.7 / MIT：https://pypi.org/pypi/lightrag-hku/json （sdist SHA256 `4D2CBB3F…BE0A`，4,921,093 B）
- PyPI `graphrag` 3.3.0 / MIT：https://pypi.org/pypi/graphrag/json （sdist SHA256 `A6A08724…AADC9`，162,189 B）
- 关键源码位置：Graphiti `edges.py:271-287`、`edge_operations.py:715-745`、`node_operations.py:456-484`、`graphiti.py:186-193`；LightRAG `operate.py:2456/2622/2727-2735`、`lightrag.py:5681`、`base.py:1028-1084`；GraphRAG `index/update/incremental_index.py:29-58`、`data_model/schemas.py:70-123`、`run_pipeline.py:131-146`

**官方文档/论文**
- Graphiti 文档：https://help.getzep.com/graphiti/getting-started/overview
- LightRAG 项目页/论文：https://lightrag.github.io/ 、https://arxiv.org/abs/2410.05779
- GraphRAG 文档：https://microsoft.github.io/graphrag/
- MeReader（进度感知防剧透）：https://arxiv.org/abs/2611.18513
- NarraBench（叙事基准综述）：https://aclanthology.org/2026.eacl-long.176/
- Shadow-Loom（叙事世界模型/悬疑评分）：https://arxiv.org/abs/2605.02475
- ToM 评测（PNAS 2024）：https://doi.org/10.1073/pnas.2405460121
- novel-graph-lab 论文：https://arxiv.org/abs/2609.22939
- LLM 非线性叙事语料/代码：https://github.com/Starscream-11813/LLM-nonlinear-storytelling

**候选/仓库（检索索引；GitHub 直连受限，未逐行核实）**
- StoryWeave：https://github.com/Shashank-ssls/StoryWeave
- AI-Reader-V2：https://github.com/mouseart2025/AI-Reader-V2
- writeGOD：https://github.com/M-YiXi/writeGOD
- paige：https://github.com/derekmpeterson/paige
- dsh-reading-companion：https://github.com/xling001/dsh-reading-companion
- 鉴来助手后端：https://github.com/haoyunh415-create/novel-copilot-backend
- ai-novel-reader-v2：https://github.com/AscendJK/ai-novel-reader-v2
- KOAssistant：https://github.com/zeeyado/koassistant.koplugin
- BookNLP：https://pypi.org/project/booknlp/ 、https://github.com/booknlp/booknlp
- fastcoref：https://pypi.org/project/fastcoref/
- coreferee：https://pypi.org/project/coreferee/
- BookPal（阅读伴侣 App）：https://apps.apple.com/cn/app/bookpal-your-reading-buddy/id6759203667

**外部可学习代码补充（v1.2，2026-11-21，`gh api` 只读；commit SHA 为审计时点）**
- NovelCanon：https://github.com/doebkblcya/NovelCanon （`596d47a587c3a5a2f3bc0be0535941ef887cd381`；license `NOASSERTION`；2★；2026-11-02 更新）
- StoryWeave：https://github.com/Shashank-ssls/storyweave （`fa3a170f71a32e81442d2d49665d34b89ae55717`；MIT；`retrofit-v1.0-final`）
- lore-weave：https://github.com/letuhao/lore-weave （`0d5684010655121fb5d0ac978d1a37b3e7be30a6`；AGPL-3.0；40★；仅读调研文档）
- 关键文件/位置见 §17.2–§17.4；访问方式=GitHub API 只读，未 clone/未安装/未运行。

**基础设施选型（专项调研，版本/许可为 2026-11-16 查询值）**
- PyPI：`charset-normalizer` 3.5.2、`langchain-text-splitters` 1.1.3、`semantic-text-splitter` 0.33.2、`litellm` 1.109.1、`openai` 3.51.0、`splink` 5.0.0、`instructor` 1.17.0、`outlines` 1.3.3、`FlagEmbedding` 1.4.2、`sentence-transformers` 6.3.0、`HanLP` 2.1.7、`jieba` 0.42.1、`ebooklib` 0.21（AGPL-3.0+，慎用）
- npm：`epubjs` 0.3.93（BSD-2）、`cytoscape` 3.35.0、`sigma` 4.0.6（MIT）、`@antv/g6` 5.1.1、`vis-timeline` 8.5.6
- 基础设施：pgvector 0.8.7、Qdrant 1.20.2、Meilisearch 1.57.0、Neo4j 社区版（GPL-3.0）、Apache AGE v1.8.0-rc0、Temporal 1.36.1、Prefect 3.9.3、DBOS 3.5.0、Label Studio 1.23.2、VitePress 1.6.4、mdBook 0.5.4
- HuggingFace：bge-m3（MIT，30.5M 下载/30 天，模型卡 2024-07-03）

---

## 16. 下一步建议（供你决定后执行）

1. **先裁定 D-A（路线）与 D-B（读者优先方向）**——这两项决定后续全部工作；
2. 若采纳 B：**N1 增补"读者优先"与 RKS 最小验证（N1.5）** → 完成 N1 出口验收 → 启动 N2，并把 §6.1 技术栈写入 N2-00/N2-08 输入；
3. 在 N2 阶段执行**隔离实测**（Docker + 授权样本）：至少验证 LightRAG 增量/证据链与 Graphiti 时态失效在本项目数据上的可用性，产出实测对比（当前所有指标 `UNKNOWN`）；
4. **不要**在 N2 前安装/绑定任何候选项目；保持 `src/` 为空、无数据库（与现状一致）；
5. 本报告为**未登记草案**（`agents/reports/TECH-AUDIT/`）；若你决定采纳并归档到根目录/治理索引，需另批（会改变受管文件计数与 `FILE_MAP`）。
6. **v1.2 补充审计（§17）仅为研究输入**：NovelCanon/StoryWeave/lore-weave 的机制参考**不构成依赖批准、代码引入或路线变更**；后续实验见 `BACKLOG.md` BL-EXP-01…04，需按 C2 审批（依赖安装/数据外发另批）。

---

## 17. 外部可学习代码补充审计（v1.2，2026-11-21）

### 17.1 方法与证据等级

- **方式：** GitHub API（`gh api`）只读获取仓库元数据、目录树与文件内容；**未 clone、未安装依赖、未运行任何外部项目、未复制源码进入本仓库**。
- **证据等级：** 文件内容已读 → `DOCUMENTED`（源码/文档确认）；涉及行为结论但未运行 → `PARTIAL`/`UNVERIFIED`；未实测的指标一律 `NOT_RUN`。
- **审计时点/commit：** NovelCanon `596d47a587c3a5a2f3bc0be0535941ef887cd381`；StoryWeave `fa3a170f71a32e81442d2d49665d34b89ae55717`；lore-weave `0d5684010655121fb5d0ac978d1a37b3e7be30a6`（2026-11-21）。
- **对象数量：** 3 个仓库；lore-weave 有 17,393 个路径，本轮**只读 README 与指定调研文档**，未做全仓代码审计。

### 17.2 NovelCanon（同题中文长篇可追溯知识库；**只学思想，不复制代码**）

**元数据：** 中文长篇→可按章节查询的结构化知识库（人物/关系/事件/因果、逐字证据、披露与故事时间、run 指纹）；`license=NOASSERTION`（仓库元数据无确认许可，仅有 `THIRD_PARTY_LICENSES`）；2★；2026-11-02 更新；Python `>=3.13,<3.15`；依赖 SQLAlchemy/Alembic/Pydantic/Typer/structlog/httpx/tenacity/jieba（**与本项目 stdlib-only 冲突，不引入**）。

| # | 可学习机制 | 源码位置（commit `596d47a…`） | 对我们的价值 | 决策 |
|---|---|---|---|---|
| N-1 | **字面证据硬锚验证**：硬锚（实体 surface/关系/值/摘要等）必须 100% 命中才判 `supports+direct`；部分命中返回 `None`，不产生"弱支持"伪装；`stance ∈ supports/refutes/unclear`、`type ∈ direct/contextual/inferred` | `src/novelcanon/evidence/verifiers.py`（`LiteralVerifier`、`Verification`） | 我们的 evidence 目前主要验证"链接存在"；可加**硬锚命中率**与 stance 判定 | `ADAPT（思想）` |
| N-2 | **实体消歧确定性层先行**：canonical_id 由「book + 稳定首提及锚点」派生（不依赖名称/ordinal/run）；泛称过滤；同章/跨章连续性规则；无法判断→`unresolved` 不盲目合并 | `src/novelcanon/resolution/resolver.py` | 我们的别名表弱；可把"确定性优先 + unresolved"作为归一策略 | `ADAPT（思想）` |
| N-3 | **LLM 身份三值判定**：`same/different/uncertain` 批量判定，严格 JSON、id 必须为 0..n-1 排列、失败整批 uncertain（fail-closed）；缓存 + token 账本 | `src/novelcanon/resolution/judge.py` | 我们已有 JSON 重试；可补"不确定不合并/失败关闭"语义 | `ADAPT（思想）` |
| N-4 | **章节 checkpoint 复合键**：`book_id, chapter_id, content_hash, pipeline_version, prompt_version, compression_version, schema_version`；任一变化即失效；复用记录来源 run | `src/novelcanon/pipeline/checkpoint.py` | 我们 N10 的幂等仅 content_hash；**版本维度不足**，可扩展 run 幂等键 | `ADAPT（思想）` |
| N-5 | **证据 run/version 成员关系**：同 claim/span 多验证并存（v1/v2/跨 run），`evidence_id` 含 verification_version/run；消费端统一 `exact-current-first`（当前 run 优先，才回退 legacy NULL） | `migrations/versions/0017_evidence_run_version.py`；`src/novelcanon/evidence/selector.py` | 我们的 evidence 无 verification-run 维度；可避免"升级覆盖历史证据" | `ADAPT（思想）` |
| N-6 | **token 账本**：每次调用记 input/cached/reasoning/output/retry/discarded + provider/model/book/run/chapter/stage，可汇总章/阶段/run/书 | `src/novelcanon/pipeline/ledger.py` | 我们的 `runtime.token_usage` 只有 prompt/completion；可扩展字段 | `ADAPT（思想）` |
| N-7 | **查询路由 + RRF**：结构化可答问题不落生成式兜底；9 类确定性关键词路由 + explain；FTS/向量 RRF（k=60 版本化），融合前做 book/cutoff 过滤 | `src/novelcanon/query/router.py`；`src/novelcanon/retrieval/rrf.py` | 输出层/检索层参考；我们当前是 SQL 模板 | `REFERENCE` |
| N-8 | **双时间轴**：事实带"披露章节"与"世界状态"两个时间轴；回答带结论+逐字证据+章节定位+run 指纹；无模型时降级为结构化事实/摘录回答 | `README.zh-CN.md`（"四层构成"、mermaid 流程） | 与我们的 RKS（读者知识）方向一致但不同轴；可校验我们的轴定义 | `REFERENCE` |
| N-9 | **黄金集冻结**：评测集在查看正式结果前冻结；QA 带期望引用章节、实体合并对、事实/因果边；校验书 hash 防误用 | `src/novelcanon/eval/golden.py` | 我们缺正式问题集；可用其"冻结+引用期望"方法 | `ADAPT（方法）` |

**许可结论：** `NOASSERTION` → **禁止复制任何代码/并入产品**；上述仅为可独立实现的机制思想，不构成依赖。**不采用其栈**（SQLAlchemy/Alembic/jieba 等与 stdlib-only/无依赖约束冲突）。

### 17.3 StoryWeave（MIT；**可参考/可改写实现，但本轮不引入**）

**元数据：** MIT；GitHub `Shashank-ssls/storyweave` `fa3a170…`；状态"academic project, retrofit-v1.0-final, not maintained as a product"；英文写作（The Ninth House 40 章评测）。

| # | 可学习机制 | 源码/证据位置 | 我们的价值 | 决策 |
|---|---|---|---|---|
| S-1 | **`revealed_chapter` 围栏**：每个节点/边/显著属性带 `revealed_chapter`；过滤在**数据层**执行（README：`storyweave/query/fence.py`，由 `storyweave/db/repository.py` 执行），浏览器永不收到未来章节内容 | `storyweave/query/fence.py`；`storyweave/db/repository.py`；README | 我们的 RKS 已在 SQL 层做位置投影；可对照其"单点过滤/不靠视图层"原则 | `ADAPT（原则）` |
| S-2 | **泄漏评测 CSV 格式**：列 `run,slug,chapter,endpoint,element_kind,element_id,element_revealed_chapter,detail`；含 `negative_injected` 金丝雀（如 "SYNTHETIC LEAK CANARY"），验证检测器能抓到注入泄漏 | `evidence/fence_leaks.csv` | 我们 N7-01 只有计数；可扩展为"记录每条泄漏 + 负向注入"格式 | `ADAPT（格式）` |
| S-3 | **围栏评测规模与报告**：0 违规 / 28,869 elements（12,660 queries；R8），并如实报告关系 F1=0.0、entity F1=0.5682、alias F1=0.75 | `README.md`（结果表）；`evidence/retrofit/logs/`；`eval/*.py` | 提供"泄漏率+抽取质量同时如实报告"的范例 | `REFERENCE` |
| S-4 | **抽取策略四原则**：实体必须"earn a node"、边必须"earn a line"；**citation or nothing**；模型提议、代码处置（schema 不合规即丢弃）；数据层执行而非视图层 | `docs/retrofit/design/ONTOLOGY.md` | 与我们的证据锚定/受控谓词一致；可强化"无引用即不落库" | `ADAPT（原则）` |
| S-5 | **GLiNER floor + LLM 仅增强、本地优先** | README；`storyweave/extract/`；`storyweave/nlp/`；`eval/` | 低成本/离线路线参考；但需依赖与模型，**本轮不引入** | `REFERENCE` |

**勘误（A-09）：** 本报告 §2/§5 曾写 StoryWeave 含 `query/fence.py`、`tools/eval_fence.py`（来源为检索快照）。**当前树实测：`storyweave/query/fence.py` 存在（确认）**；`tools/eval_fence.py` **未在当前树检出**（评测日志位于 `evidence/retrofit/logs/`，脚本为 `eval/*.py`）。原声明部分成立、部分未核实，特此更正；不影响"其围栏仅为位置门控、未建模读者认知状态"的原结论。

### 17.4 lore-weave（AGPL-3.0；**只读调研，不碰代码**）

**元数据：** `letuhao/lore-weave` @ `0d568401…`；AGPL-3.0；40★；面向小说作者/世界观创作者的 AI 协作平台（JSON 元数据描述）。**许可风险：AGPL 传染性**——不得将任何代码并入本项目产品依赖（与 §14 D-F 红线一致）。

| # | 可学习内容 | 位置 | 决策 |
|---|---|---|---|
| L-1 | **质量导向的市场调研方法**：按"本体治理/实体消歧/类型控制/是否公布准确率"评估，而非吞吐量；指出 2026 市场综述结论"无工具公布准确率基准/语言支持/长文档处理规格" | `docs/03_planning/BOOK_TO_GAME/12_market_survey.md` | `REFERENCE（方法）` |
| L-2 | **候选框架质量轴**：Cognee（自动本体+跨文档 dedup）、GraphRAG（社区摘要/索引贵）、LightRAG（成本/双层检索）、Graphiti（双时态，但非批量文档）、LlamaIndex PropertyGraphIndex、LangChain LLMGraphTransformer、neo4j-graphrag（RDF 本体） | 同上 | `REFERENCE` |
| L-3 | **抽取模型质量轴**：GLiNER（零样本 NER，encoder 非 LLM）、GLiNER2（schema 多任务）、GLiREL（零样本关系）、GLiNER-Relex | 同上 | `REFERENCE`（未来实验，需许可/依赖批准） |

**不做：** 全仓 17k 文件代码审计、不引用其代码、不以其架构为依据改变本项目路线。

### 17.5 许可矩阵（可学习 vs 可复制）

| 来源 | 许可 | 可读代码学习 | 可复制/改写进产品 | 可作依赖 | 本轮允许动作 |
|---|---|---|---|---|---|
| NovelCanon | `NOASSERTION` | ✅ | ❌ | ❌ | 只记录机制思想；不复制 |
| StoryWeave | MIT | ✅ | ⚠️ 需署名/许可合规，且本轮不引入 | ❌（本轮） | 记录机制/评测格式；自研实现 |
| lore-weave | AGPL-3.0 | ✅（仅文档） | ❌（copyleft 风险） | ❌ | 只读调研文档 |
| Graphiti / LightRAG / GraphRAG | Apache-2.0 / MIT / MIT | ✅ | 参考（原审计已定） | 仅经 D-10 批准 | 机制参考 |
| GLiNER | Apache-2.0（原审计 §6.1） | ✅ | 未来可评估 | 需批准 | 列入后续实验候选 |
| BookNLP | MIT（原审计） | ✅（英文） | 参考 | 需批准 | 中文不支持，仅参考 |

### 17.6 与 LoreGraph 分层（L0–L5）的映射

| 我们的层 | 可借鉴的机制（来源） | 决策 | 说明 |
|---|---|---|---|
| L0 导入/切分/证据坐标 | NovelCanon ingestion/chapter_split（REFERENCE） | 不变 | 我们已有 span/evidence 坐标；不复制 |
| L1 抽取（理解） | StoryWeave "citation or nothing / model proposes, code disposes"；ONNX 本体策略 | `ADAPT（原则）` | 强化"无引用不落库"；抽取仍用现有强模型 |
| L2 治理（候选/权威/审计） | NovelCanon checkpoint 复合键、usage 账本、evidence run/version、exact-current-first | `ADAPT（思想）` | 自研实现；不引入 SQLAlchemy 栈 |
| L3 RKS/防剧透 | StoryWeave revealed_chapter 围栏 + fence_leaks CSV（含负向金丝雀） | `ADAPT（原则/格式）` | 扩展我们 N7-01 夹具为"记录+负向注入" |
| L4 输出/检索 | NovelCanon query router + RRF；StoryWeave 数据层过滤 | `REFERENCE` | 后续输出层实验，不改现有 SQL 模板 |
| L5 评测 | NovelCanon golden 冻结/期望引用；StoryWeave 泄漏评测报告 | `ADAPT（方法）` | 正式问题集仍缺（issue #1/#2） |

### 17.7 结论、限制与后续实验

**结论：**
1. **不存在可直接复制的 LoreGraph 核心实现**（RKS/叙事/坐标级证据/治理组合仍 0 命中）；但 NovelCanon 与 StoryWeave 提供了**机制级**参考，可让我们的证据验证、实体归一、断点/账本、RKS 评测少走弯路。
2. **许可红线明确**：NovelCanon `NOASSERTION`、lore-weave `AGPL-3.0` 不可复制/不可依赖；StoryWeave MIT 也只在本轮作参考（不引入依赖）。
3. 所有外部指标（StoryWeave 0/28,869 泄漏、F1 等）都是其项目/数据上的数值，**不能当作 LoreGraph 证据**；我们已有 N7-01 合成夹具，需自有数据复测。

**限制（如实）：**
- 未运行任何外部项目；未做全仓审计（仅指定文件）；未验证中文/长篇表现。
- NovelCanon 代码质量/测试状态未评估；其 `NOASSERTION` 意味着法律状态不明。
- 本补充不改变原 §1–§16 结论与 D-A/D-B 建议。

**后续实验（见 BACKLOG BL-EXP-01…04）：**
1. 证据字面验证器：在现有 evidence/assertion 上实现"硬锚命中率/stance"最小原型（无依赖），用 N7 数据评估误报；
2. checkpoint 复合键：把 `pipeline/prompt/schema` 版本加入我们的幂等键，验证重跑不重复；
3. RKS 泄漏评测：N7-01 输出改为 fence CSV 格式 + 负向注入金丝雀；
4. 抽取质量对照：强模型 vs GLiNER/GLiREL floor（需用户批准依赖/模型下载，暂不执行）。
