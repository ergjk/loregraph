# LoreGraph Next — 领域模型（N2-01/02 定稿 v1.2，待 G1）

| 项 | 值 |
|---|---|
| 状态 | **N2-01/02 定稿 v1.2 — Accepted（2026-11-17 并入 N2-10 架构基线，用户 N2-12 批准；G1/G2 评审层面通过）** |
| 任务 | N2-01（N2 计划 §2.2）：领域模型定稿：核心对象、边界、关系、不变量 |
| 依据 | `docs/architecture/DOMAIN_MODEL.md` N2-01a 草案（v0.1.1）；`agents/reports/N2-00/CONSTRAINTS_CHECKLIST.md`；N1 v0.3 §5.1/§6；`DECISIONS.md` §1.1–§1.4；`agents/reports/N2-11/N2-00_01a_PRECHECK.md`（P1 已修订） |
| 验收目标 | R-01（三概念分离且可关联）、R-02（候选/权威分离且可写入契约）可被 G1 反例检验；每个对象有边界与反例 |
| 边界 | 仅领域模型设计与文档；不写代码/DDL/API；未安装依赖、未连数据库、未调用外部模型处理原文、无 Git 写 |

> **本文为 N2-01 输出，而非架构基线。** 与 N2-01a 草案的差异见 §11；U-D* 待决项处置见 §10；G1 评审重点见 §12。

---

## 1. 目的与范围

- 为 N2-02…N2-10 提供**统一对象清单、边界、关系与不变量承接**；消除"实体中心"偏差（N0 差距 §4/§5）。
- 范围：概念对象、身份/键、关系与基数、不变量映射、候选/权威写入契约、待决/接受项。
- 非范围：字段级 schema、存储表/索引、API、算法、UI（分别属 N2-08/N3+）。

## 2. 概念总图

```text
[Novel] ── [Chapter] ── [SourceDocument(Version)] ── [Span/Coordinate]
                                                   │
                                                   ▼
                                              [Evidence]（坐标+版本+指纹，不可变）
                                                   │ 支撑
                                                   ▼
[Blueprint(Core/Extension)+Predicate] ─ 约束 ─▶ [Assertion]
                                             │  ├─ subject/object ─▶ [Entity]
                                             │  ├─ event_ref ─────▶ [Event]
                                             │  └─ 描述 1:N ──────▶ [Event]（参与者/地点/故事时间/因果）
                                             │
                                             ▼
                                      [NarrativeUnit]（场景/视角/顺序/揭示/线索）
                                             │
                                             ▼
                                      [ReadingPosition] ──▶ [ReaderKnowledgeState]
                                             
[Candidate] ──显式治理(ReviewDecision)──▶ [Canonical] ──单快照──▶ [DerivedView]
      ▲                                        │
      └────────── ProcessingRun/Job ◀──────────┘（运行态；失败不降级）
```

## 3. 对象清单（定稿；含身份/键、边界、反例）

| # | 对象 | 身份/键 | 是什么 | 不是什么 / 反例 | 关键关系 | 约束 |
|---|---|---|---|---|---|---|
| O-01 | **Novel** | novel_id | 一部作品（项目级容器） | 不是章节；不是知识库 | 1:N Chapter；1:N SourceDocument | C-P11 |
| O-02 | **Chapter** | chapter_id（novel_id+结构序） | 作者/出版结构的章/卷单元 | 不是 NarrativeUnit（场景）；不是阅读位置 | N:1 Novel；承载章节顺序 | C-P11；C-A03 |
| O-03 | **SourceDocument(Version)** | `(novel_id, version_no)`，不可变 | 原文某版本下的不可变载体 | 不是可覆盖文本文件；修订必须新版本 | 1:N Span；Evidence 指向 `(version, span)` | C-D03；C-P12 |
| O-04 | **Span / Coordinate** | `(version_id, start, end, fingerprint)` | 原文版本内连续区间 + 稳定坐标/指纹 | 不是模糊段落引用；坐标规范化策略须显式（N2-03） | N:1 SourceDocument | C-D03；C-P11；U-D03 |
| O-05 | **Evidence** | evidence_id；引用 `(span, version)` | 支持陈述的原文片段 + 坐标 + 版本 + 指纹 | 不是模型解释；不直接绑定 Event | N:M Assertion（至少一条；主归属可标） | C-P04；C-D03；R-03 |
| O-06 | **Blueprint(Core/Extension)** | `(blueprint_id, version_no)`；已批准版本不可变 | 小说知识分类/谓词/策略的版本化配置 | 不是数据表/运行配置；不得静默修改 | 1:N Predicate；约束 Assertion | C-D01；C-P08；C-P09 |
| O-07 | **Predicate** | `(blueprint_version, predicate_id)` | 受控谓词（核心词表+扩展词表） | 不是自由文本关系名 | N:1 Blueprint 版本 | C-D01；C-D02；U-11（谓词是否入核心层待 G1 对齐） |
| O-08 | **Entity** | entity_id（跨版本稳定；别名分开） | 可识别对象（人物/地点/组织/物品/概念） | **不是事件**；不承载"发生了什么" | 被 Assertion 引用为主/宾 | C-P01；C-P02；C-D06 |
| O-09 | **Event** | event_id | 故事世界发生的一件事（参与者/地点/故事时间/因果/先后） | **不是 Entity 子类型**；不承载叙述顺序/视角/揭示；不直接携带真值 | 1:N Assertion 描述；**N:M 呈现**（Event 可被多个 NU 呈现、NU 可呈现多个 Event；N1 §5.1.1 规则 3） | C-P01；C-P02；C-P03；U-D06 |
| O-10 | **Assertion** | assertion_id；`(subject, predicate, object, valid_time)` 为语义身份（可多版本） | 最小可追溯知识陈述：subject/predicate/object + modality/truth_status/valid_time + 证据 | 不是"事实本身"；不是 Event 替代；谓词必须来自受控词表 | N:M Evidence；引用 Entity/Event/literal | C-D02；C-P04；C-P11 |
| O-11 | **NarrativeUnit** | nu_id | 作者呈现单元：场景/视角/叙述顺序/揭示/线索；与 Event 关联但不合并 | 不是 Event；不是 RKS | **呈现关系 N:M**（见 §4）；N:1 Chapter；驱动 RKS | C-P01；C-P03；C-P05；U-D09 |
| O-12 | **ReadingPosition** | `(document_version, order_index)` | 呈现顺序上的稳定锚点 | 不是故事时间；不是 UI 阅读进度 | N:1 SourceDocument；RKS 键 | C-P05；C-P06 |
| O-13 | **ReaderKnowledgeState (RKS)** | `(reading_position, proposition_key)` | 目标读者（隐含读者）**首次阅读**在位置 P 对命题的认知快照：`epistemic_status`（UNKNOWN/SUSPECTED/BELIEVED/CONFIRMED）× `believed_value`（TRUE/FALSE/UNDECIDED）；MISLED 为推导标签 | **不是**世界真值、角色信念、作者意图、系统时间戳；不是多读者画像 | 引用 Evidence/NU；覆盖语义见 N1 §5.1.2 | C-P06；C-P07；C-D08；U-D05 |
| O-14 | **Candidate** | candidate_id | 模型/规则产出的候选知识（未获权威） | 不是权威；派生视图不得直接当事实 | 可被 ReviewDecision 推进为 Canonical | C-P08；C-P15；C-D04 |
| O-15 | **Canonical（权威知识）** | 复用 Assertion/Entity 等 identity + revision | 经显式治理后的权威陈述/对象（含版本历史） | 不是"最终真理"；可被新证据修订但保留历史 | 由 Candidate+ReviewDecision 产生；派生来源 | C-P08；C-P15；C-R01 |
| O-16 | **ReviewDecision** | decision_id | 审核/治理决策（通过/驳回/合并/拆分/回滚；理由+证据+审计） | 不是 UI 操作日志；必须可在无人工解释下复现判定依据 | N:1 Candidate；影响 Canonical；可回滚 | C-P15；C-G05；R-04 |
| O-17 | **DerivedView** | `(view_id, snapshot_id)` | 从权威库单快照生成的视图（Wiki/时间线/关系图/叙事视图/检索索引） | **不是第二套权威事实库**；不可反向写权威 | N:1 Canonical 快照；只读 | C-P10；C-A04；C-A06；R-09；U-D11 |
| O-18 | **ProcessingRun / Job** | run_id / job_id | 一次处理运行（导入/抽取/审核/派生/增量）的运行态与状态机 | 不是业务知识；失败不得降级已成功 slice | 1:N 任务切片；引用 Blueprint/模型版本 | C-R01–C-R06；C-D05；U-D08 |
| O-19 | **InvalidationRecord** | invalidation_id | 证据/原文版本/知识失效与替代记录 | 不是删除记录；历史必须可追溯 | 关联 Evidence/Canonical/版本 | C-P12；C-D03；R-04；U-D08 |
| O-20 | **ReviewQueue（查询视图）** | 由 Candidate 状态派生 | 待审候选的查询/排序视图 | **不是独立事实源**；不持久化独立业务状态 | 基于 Candidate（+ReviewDecision） | C-D04；U-D07（已收敛） |

## 4. 关系与基数（定稿）

| 关系 | 基数 | 说明 | 约束 |
|---|---|---|---|
| Novel → Chapter | 1:N | 结构层级 | C-P11 |
| SourceDocument(Version) → Span | 1:N | 坐标/指纹绑定版本 | C-D03 |
| **Assertion ↔ Evidence** | **N:M**（至少 1 条证据；可标主要归属） | 证据可复用；不绑 Event | C-P04；U-D10（已收敛） |
| Entity ↔ Assertion | 1:N | 主体/客体引用 | C-P02 |
| **Event ↔ Assertion** | **1:N** | 一个事件由多条陈述共同描述 | C-P02 |
| **Event ↔ NarrativeUnit** | **N:M 呈现**（一个 Event 可被多个 NU 呈现；一个 NU 可呈现多个 Event；N1 §5.1.1 规则 3 的"Event 可被多个 NU 呈现"是 N:M 在 Event→NU 方向的多重性） | 呈现关系；NU 不合并 Event | C-P03；U-D09（已收敛） |
| NarrativeUnit → ReadingPosition | N:1（或区间） | NU 覆盖的呈现区间 | C-P05 |
| RKS ↔ ReadingPosition × Proposition | 1:1（按位置×命题） | 历史快照保留、展示值覆盖 | C-P06；U-D05（已收敛） |
| Candidate → Canonical | N:1（经 ReviewDecision） | 显式治理；自动通过条件待 D-04 细化（U-D01） | C-P08；C-P15 |
| Canonical → DerivedView | 1:N（按 snapshot_id） | 派生不反向 | C-P10；R-09；U-D11 |
| Blueprint 版本 → Predicate | 1:N | 核心+扩展；已批准版本不可静默改 | C-D01；C-P09 |
| ProcessingRun → Job | 1:N | 运行/任务层级 | C-R01–C-R06 |
| ProcessingRun/Canonical → InvalidationRecord | 1:N | 失效与替代 | C-P12；U-D08 |

**禁止的合并（硬约束）：** Event+NarrativeUnit+RKS 合并为同一对象；事实退化为实体属性自由文本；关系退化为"指向+摘要"（C-P01/C-P02/C-P03；N1 §5.1）。

## 5. 候选→权威写入契约（R-02 承接）

1. **唯一写入入口**：候选只能由 ProcessingRun 产出并写入 Candidate；权威只能由 Canonical 写入路径（经 ReviewDecision）产生。
2. **不可原地升级**：Candidate 不得被直接改写为 Canonical；必须产生 ReviewDecision（通过/驳回/合并/拆分/回滚），保留证据与理由快照。
3. **自动通过**：条件与审核粒度按 D-04 细化（U-D01）；任何自动通过必须可解释、可审计、可回滚并绑定证据（6a）。
4. **回滚**：以新 ReviewDecision + InvalidationRecord 表达，不删除历史（C-R01/C-P12）。
5. **派生隔离**：DerivedView 只读单快照；不得写权威（C-A04/R-09）。
6. **NU/reveal 候选归属**：NarrativeUnit 与揭示声明只能作为 Candidate 由 P2 产出，经 P3 校验 + P4 治理后才成为权威；P5 只读取权威 NU 做 RKS 投影，**不得在投影阶段产出权威知识**（M15 P1-②修正）。

## 6. 不变量映射（N1 §6 → 承接对象）

| N1 不变量 | 承接对象/机制 | N2 细化点 |
|---|---|---|
| 1 原文=证据、模型输出=候选 | O-03/O-05/O-14/O-15 | 写入契约 §5 |
| 2 单一权威库、派生非权威 | O-15/O-17 | 快照与一致性（N2-06/08） |
| 3 Blueprint 已批准不可静默改 | O-06/O-07 | 版本审批与影响分析（N2-03/06） |
| 4 全链路可追溯 | O-03…O-16 | 追溯查询路径（N2-03/08） |
| 5 原文修订不静默改旧证据 | O-03/O-04/O-19 | 失效检测与重判（N2-03/07） |
| 6a 显式治理 | O-14/O-15/O-16 | 自动通过条件 U-D01 |
| 6b 条件配置（D-04） | O-14→O-15 规则 | 待 D-04 细化；不得固化 |
| 7 失败不覆盖成功、未知不盲重试、执行权唯一 | O-18/O-19 | 状态机与租约（N2-09） |
| 8 增量幂等、可恢复、不丢 | O-18/O-19 + 受影响范围 | 受影响范围判定（N2-07） |

## 7. 与 N1 术语表映射

| N1 术语 | 本文对象 |
|---|---|
| SourceDocument / DocumentVersion | O-03 |
| Span | O-04 |
| Chapter / ReadingPosition | O-02 / O-12 |
| StoryTime / NarrativeOrder / RevealOrder | O-09 / O-11（三者正交，C-P05） |
| Entity / Event | O-08 / O-09 |
| Assertion | O-10 |
| NarrativeUnit | O-11 |
| ReaderKnowledgeState | O-13 |
| Evidence | O-05 |
| Blueprint | O-06/O-07 |
| Candidate / Canonical | O-14 / O-15 |
| DerivedView | O-17 |

## 8. R-01 / R-02 自评对照（供 G1 检验，不代替评审）

| 评审项 | 本文证据 | 反例检验方式（建议 G1） |
|---|---|---|
| **R-01 三概念分离且可关联** | O-08 Entity / O-09 Event / O-11 NU / O-13 RKS 四对象分离；§4 关系表给出关联路径；§3 每对象含"不是什么"反例 | 用一段含倒叙+人物误信的文本，检验能否分别落到 Event/NU/RKS 且不合并 |
| **R-02 候选/权威分离** | O-14 Candidate / O-15 Canonical / O-16 ReviewDecision / §5 写入契约 | 构造"模型输出直接当权威"与"无证据升级"两个反例，检验被拒路径 |

## 9. 待决与接受项（U-D* 处置，N2-01 定稿）

| ID | 待决项 | N2-01 处置 | 影响/后续 |
|---|---|---|---|
| U-D01 | D-04 自动通过条件与审核粒度 | **保留待 D-04 细化**（N2-06/N2-04 前给出接口边界） | 不阻塞领域模型；6b 不固化 |
| U-D02 | Q-01 扩展用户顺序 | **不影响对象边界**；产品层待细化 | 无领域模型影响 |
| U-D03 | D-06…D-08/D-10 | **保留待裁决**（N2-08/N3 前） | 影响存储/派生/预算/技术栈，不影响对象清单 |
| U-D04 | N1.5 未执行风险 | **用户已接受**；N2/N3 用场景/基准补强 | 跟踪项 |
| U-D05 | RKS 命题身份与覆盖语义 | **收敛为** `(reading_position, proposition_key)`；projection/覆盖语义交 N2-04 细化 | O-13 键定稿；N2-04 承接 |
| U-D06 | Candidate→EVENT 直连 vs 陈述链 | **采纳陈述链**：Event 由 Assertion 1:N 描述；不使用"Candidate 直接连 Event"作为语义关系 | O-09/O-10 定稿；写入 N2-02 |
| U-D07 | ReviewQueue 是否独立对象 | **收敛为查询视图**（O-20），不独立持久事实源 | N2-05 模块边界承接 |
| U-D08 | O-18/O-19 边界 | **收敛**：ProcessingRun 管运行态；InvalidationRecord 管知识失效；两者通过引用关联、不合并 | N2-09/N2-07 承接 |
| U-D09 | NU 呈现多 Event | **收敛**：呈现关系统一为 **N:M**（Event 可被多个 NU 呈现；NU 可呈现多个 Event；N1 规则 3 的 1:N 指 Event→NU 方向多重性） | N2-04 承接 |
| U-D10 | Evidence 复用基数 | **收敛**：Assertion↔Evidence N:M，至少一条；可标主归属 | N2-03 证据链承接 |
| U-D11 | DerivedView 快照语义 | **收敛**：`snapshot_id` 标识权威快照；只读、不反向 | N2-06/08 承接 |

## 10. 输入约束对照（N2-00 → 本文）

| N2-00 约束 | 本文位置 |
|---|---|
| C-P01–C-P15 | §3 对象、§4 禁止合并、§6 不变量映射 |
| C-D01–C-D10 | §3 对象、§5 写入契约、§9 U-D 处置 |
| C-A01–C-A07 | O-17、§4 单向关系 |
| C-R01–C-R07 | O-18/O-19、§5 回滚、§6 映射 |
| C-G01–C-G06 | O-16、§5 治理；§8 R-02 自评 |
| C-T01–C-T05 | 本文不展开；N2-06/N2-08 承接（N2-01 已标注） |
| C-S01–C-S06 | §11 边界声明 |
| R-01–R-12 | §8 自评 + G1/N2-11 评审 |

## 11. 与 N2-01a 草案的差异 / 边界声明

| 变更 | N2-01a（v0.1.1） | N2-01 定稿（v1.0） |
|---|---|---|
| 状态 | **N2-01/02 定稿 v1.2 — Accepted（2026-11-17 并入 N2-10 架构基线，用户 N2-12 批准；G1/G2 评审层面通过）** |
| U 编号 | U-D01…U-D11 待决 | 逐项处置见 §9（多数收敛，少数保留） |
| 关系基数 | 部分待定（NU/Evidence/DerivedView） | 已收敛为确定基数 |
| 写入契约 | 未展开 | §5 显式化（R-02） |
| 自评对照 | 无 | §8 R-01/R-02 自评 + 反例检验建议 |

- 本文为 **N2-01 定稿**，不是架构基线；G1 通过并经 N2-10 合并后才进入基线。
- 未修改 N1 v0.3、DECISIONS、PROJECT_STATE、TASKS、N2 计划；未安装依赖、未连库、未写代码、未调用外部模型处理原文、无 Git 写。
- 未决项已显式列出；不得以本文作为实现或验收依据。

## 12. G1 评审重点（供 N2-11/G1）

1. O-09/O-11/O-13 边界是否可被反例击破（倒叙、人物误信、别名身份）；
2. O-14→O-15 写入契约与 D-04 细化接口是否自洽；
3. O-18/O-19 运行态/失效边界是否足以支撑 N2-09 状态机；
4. §9 中"保留待细化"项是否被静默固化（U-D01/U-D03）；
5. 与 N1 v0.3 §5.1/§6、DECISIONS §1.1–§1.4 是否存在未标注冲突。

## 13. 知识基座（N2-02 定稿：Assertion / 谓词 / 模态-真值-时间 / 版本）

> 状态：**N2-02 定稿并入本文**（v1.1，2026-11-16；待 G1）。承接 N2-01 §3 O-10、§5 写入契约；遵守 D-02（统一 Assertion + 受控谓词）、D-01（Blueprint 分层）、D-03（版本不可变）、D-04（候选/权威治理）。

### 13.1 Assertion 结构（逻辑结构，非 DDL）

| 组成 | 定义 | 约束 |
|---|---|---|
| `assertion_id` | 陈述身份（稳定） | 同一语义陈述的修订共享逻辑身份，历史版本可追溯（D-03） |
| `subject_ref` | 主语引用（Entity / Event / literal 的引用形式） | 必须可解析；不可解析不得成为权威 |
| `predicate_id` | 受控谓词引用 | 必须来自**已批准 Blueprint 版本**的受控词表（D-01/D-02） |
| `object` | 客体：`entity_ref` / `event_ref` / `literal` | 由谓词语义约束允许的客体类型（arity/类型检查） |
| `modality` | 陈述模态：`world_fact` / `character_belief` / `hypothesis` / `reader_claim`（枚举待 N2-04 收敛细化；当前仅列候选） | 与 truth_status、valid_time **正交**，不得合并 |
| `truth_status` | 世界真值：`TRUE` / `FALSE` / `UNDECIDED`（可含 UNKNOWN 证据态） | 记录的是**世界真值**，不是读者认知（RKS 另见 O-13） |
| `valid_time` | 故事时间有效区间（start/end/精度/日历；开区间语义显式） | 与系统时间（created_at 等）分离；与叙述顺序正交 |
| `evidence_refs` | 证据引用（≥1 条；N:M 见 §4） | 无证据不得进入权威（C-P15） |
| `state` | 候选/权威状态：`candidate` / `accepted` / `rejected` / `superseded` / `invalidated` | **只读投影**：权威当前态以 governance.canonical_revision.state 为唯一来源；不得单独更新此字段为权威态；迁移必须由 ReviewDecision 驱动（D-04） |
| `blueprint_version` | 生成/校验时使用的 Blueprint 版本 | 已批准版本不可静默改（C-P09） |
| `provenance` | 抽取任务/模型/参数/运行 run_id/时间 | 全链路可追溯（C-P11） |
| `revision` | 修订号与 supersede 链 | 历史不可覆盖（D-03；C-P12） |

### 13.2 三轴正交规则（模态 × 真值 × 时间）

| 规则 | 说明 | 反例（禁止） |
|---|---|---|
| 模态 ≠ 真值 | "角色相信 X"不等于"X 在世界为真"；模态与 truth_status 各自独立 | 把 `character_belief` 直接当 `world_fact` |
| 真值 ≠ 读者认知 | `truth_status` 是世界真值；RKS 是读者在阅读位置的认知（O-13） | 用 RKS 状态覆盖 truth_status |
| 故事时间 ≠ 叙述/揭示顺序 | `valid_time` 是故事时间；叙述/揭示在 NU/RKS 侧 | 把"第 3 章出现"当 valid_time |
| 未知 ≠ 假 | 无证据/未知结果不得写成 FALSE；保留 UNKNOWN/未定 | 把"未找到反证"当 FALSE |
| 角色信念可互相矛盾 | 不同角色的 `character_belief` 可冲突、可与 world_fact 不同 | 强行合并为单一真值 |
| 并列陈述可并存 | 同一 subject/predicate/object 可有不同有效区间/证据的多个陈述 | 用"最后写入"覆盖历史 |

### 13.3 谓词治理（受控词表）

1. **来源**：核心词表（Blueprint 核心层）+ 扩展词表（扩展层）；谓词必须注册后才可用于 Assertion（D-01/D-02）。
2. **定义要素**：谓词 ID、名称、语义说明、允许主语类型、允许客体类型/字面量类型、基数/方向、是否可逆、有效时间语义（事件时/状态时）、示例与反例、版本。
3. **已批准不可静默改**：谓词语义变更 → 新 Blueprint 版本 + 影响分析 + 审批（C-P09）；旧断言保留其 `blueprint_version`。
4. **扩展边界待 G1**：谓词是否入核心层（U-11）由 G1/N2-01 对齐；未定前扩展层不得绕过核心一致性约束。
5. **禁止自由文本谓词**：关系不得退化为"指向+摘要"（C-P02/禁止合并）。

### 13.4 候选/权威状态与版本语义

| 状态 | **N2-01/02 定稿 v1.2 — Accepted（2026-11-17 并入 N2-10 架构基线，用户 N2-12 批准；G1/G2 评审层面通过）** |
|---|---|---|---|
| `candidate` | 模型/规则产出，未治理 | ProcessingRun 产出 + 证据 | 可编辑/驳回（保留历史） |
| `accepted`（canonical） | 经治理成为权威 | ReviewDecision 通过（自动通过条件待 D-04，U-D01） | 可被 supersede/回滚，不删除 |
| `rejected` | 明确驳回 | ReviewDecision 驳回（理由+证据） | 保留审计；可重开为新 candidate |
| `superseded` | 被新陈述替代 | 新版本/新证据 + 治理 | 历史保留；as-of 可查 |
| `invalidated` | 证据/原文失效导致失效 | InvalidationRecord + 治理 | 保留失效原因与时间 |

- **版本**：修订形成 `revision+1`，旧版保留；`supersede_chain` 记录替代关系（D-03）。
- **权威当前态单一来源**：权威当前状态以 `governance.canonical_revision.state` 为唯一来源；knowledge/narrative 侧只存结构与 revision 引用，**不双存独立权威状态**（M15 P2 修正）。
- **as-of 查询**：按"系统时间"（当时已知）与"故事时间/有效时间"分别可查；不得混用（N2-06/08 承接）。
- **回滚**：以新 ReviewDecision + 新 revision 表达回滚，禁止物理删除（C-R01/C-P12）。
- **失败不降级**：运行失败不得把已 accepted 的陈述置为 rejected/删除（C-R01）。

### 13.5 边界与未决项

- 本文只定**逻辑结构与规则**，不定义表/索引/存储（N2-08）。
- **保留待决**：U-D01（D-04 自动通过条件/审核粒度）、U-D03（D-06…D-10）；`modality` 枚举与 `reader_claim` 是否保留由 N2-04 收敛；UNKNOWN 与 UNDECIDED 的区分在 N2-06 数据流中细化。
- **不改变 N1 §5.1.2 RKS 定义**：RKS 仍按 O-13 两轴模型，本文不重定义。

## 14. 变更记录

| 日期 | 版本 | 变更 | 状态 |
|---|---|---|---|
| 2026-11-16 | v0.1.0 | N2-01a 草案框架（20 对象、U-D01…U-D08） | 已被 v0.1.1 取代 |
| 2026-11-16 | v0.1.1 | M8 预评审 P1 修订（U 编号空间、Event↔NU/Evidence 基数、DerivedView） | 已被 v1.0 取代 |
| 2026-11-16 | **v1.0** | **N2-01 定稿**：对象身份/键、关系基数收敛、候选→权威写入契约、U-D01…U-D11 处置、R-01/R-02 自评、G1 重点 | 待 G1 评审 |
| 2026-11-16 | **v1.1** | **N2-02 知识基座**并入（§13）：Assertion 逻辑结构、三轴正交规则、谓词治理、候选/权威状态与版本语义、边界与未决项 | 待 G1 评审（N2-01+N2-02） |
| 2026-11-16 | **v1.2** | **M15b（N2-11 评审 P1/P2 修订）**：Event↔NU 呈现关系统一为 N:M（消除 1:N 冲突）；新增 §5-6 NU/reveal 候选归属（不得绕过治理）；§13.4 权威当前态单一来源（canonical_revision），消除双存 | 待 G1 评审（N2-01/02） |
