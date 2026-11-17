# LoreGraph Next — 叙事模型（N2-04 定稿 v1.1，待 G1/G2）

| 项 | 值 |
|---|---|
| 状态 | **N2-04 定稿 v1.1 — Accepted（2026-11-17 并入 N2-10 架构基线）** |
| 任务 | N2-04（N2 计划 §2.2）：Event / Narrative Unit / Reader Knowledge State / 时间与视角 |
| 依据 | `docs/architecture/DOMAIN_MODEL.md` v1.1（O-09/O-11/O-12/O-13）；`EVIDENCE_AND_PROVENANCE.md` v1.0；N1 v0.3 §3 S8、§5.1.1/§5.1.2；`DECISIONS.md` §1.2 D-B；`agents/reports/N2-00/CONSTRAINTS_CHECKLIST.md` |
| 验收目标 | R-01（三概念分离可关联）；故事时间/叙述顺序/揭示顺序可区分；RKS 按阅读位置可表达；防剧透语义为领域能力而非 UI 过滤 |
| 边界 | 仅叙事模型设计；不写代码/DDL/API；不实现剧透过滤 UI；无安装/DB/Docker/外部模型/Git 写 |

---

## 1. 目标与范围

**目标：** 定义"故事里发生了什么（Event）—作者如何讲（NarrativeUnit/阅读位置）—读者在某一阅读位置知道什么（RKS）"三者的分离与关联，以及**揭示边界**与**防剧透过滤**的语义规则。

**范围：** Event/NU/RKS 模型、三时间轴、视角与可靠性、揭示边界、RKS 投影与转移、防剧透查询语义。
**范围外：** 具体 UI 阅读器、检索排序算法、抽取/检测算法实现（N4/N5）；存储与 API（N2-08）。

## 2. 三时间轴模型（正交）

| 轴 | 承载对象 | 定义 | 示例 |
|---|---|---|---|
| **StoryTime（故事时间）** | Event（O-09） | 故事世界内事件发生的先后/时刻/时长 | "三年前灭门夜" |
| **NarrativeOrder（叙述顺序）** | ReadingPosition（O-12）/ NarrativeUnit（O-11） | 文本呈现的先后（章/节/段/句的稳定顺序） | "第 3 章第 2 节" |
| **RevealOrder（揭示顺序）** | NarrativeUnit 的揭示属性 + RKS | 信息向读者**首次可信地**揭示的先后 | "第 12 章才揭示某人是凶手" |

**规则：**
1. 三轴**不得合并**：Event.story_time ≠ ReadingPosition.order_index ≠ reveal boundary（C-P03/C-P05）。
2. 倒叙/预叙：Event 的 story_time 可早于/晚于其呈现的 narrative_order；同一 Event 可被多个 NU 呈现，且 NU 可呈现多个 Event（**呈现关系 N:M**；N1 §5.1.1 规则 3 的 Event→NU 方向 1:N 为其中一部分）。
3. 揭示顺序不等于叙述顺序：信息可在提及后很久才"可信揭示"；也可先误导后揭示。
4. 所有时间值须带精度/日历/开闭区间语义（N2-02 §13.1 valid_time；N2-03 证据坐标）。

## 3. Event（故事世界事件）

| 组成 | 说明 | 约束 |
|---|---|---|
| `event_id` | 事件身份（稳定） | 不是 Entity；不承载叙述属性（C-P01/C-P02） |
| participants | 参与者（Entity 引用 + 角色/身份） | 身份/别名泄漏须受 RKS 控制（见 §6） |
| location | 地点（Entity 引用） | 可缺省/未知；未知标 UNKNOWN |
| story_time | 故事时间区间/时刻 + 精度 | 与叙述顺序正交 |
| causality | 因果/先后关系（被其他 Event 或 Assertion 引用） | 因果声明需证据；不得自动推断为事实 |
| description via Assertions | 由 **1:N Assertion** 共同描述（参与者/地点/时间/性质） | 不得用单条 Assertion 等价替代 Event |
| presentations | 被 **N:M** NarrativeUnit 呈现（见 DOMAIN §4 显式基数） | 呈现 ≠ 发生；呈现顺序不影响 story_time |

**边界：** Event 是"发生了什么"的独立身份；**不**记录"第几章出现""谁先知道""读者是否被误导"。

## 4. NarrativeUnit（呈现单元）

| 属性 | 说明 |
|---|---|
| `nu_id` | 呈现单元身份 |
| `type` | 候选枚举（N2-04 收敛）：scene / flashback / flash_forward / interlude / viewpoint_shift / document_insert（书信/档案）/ dream / narration |
| `order_range` | 覆盖的呈现顺序区间（与 ReadingPosition/span 关联；粒度随 Q-09） |
| `presented_events` | 呈现的 Event 列表（**呈现关系 N:M**；见 DOMAIN §4） |
| `viewpoint` | 视角主体（Entity 引用）；可为空（全知） |
| `reliability` | narrator/视角可靠性标记（`reliable` / `unreliable` / `unknown`）；影响 RKS 转移，不改变世界真值 |
| `reveal_claims` | 该 NU 向读者揭示的命题/线索（claim 引用；含 `clue` / `reveal` / `misdirection` 类型） |
| `misleading` | 是否含误导（与 RKS MISLED 推导联动；仅加强标记，不替代推导） |
| `temporal_relation` | 与前后 NU 的时间关系（顺叙/倒叙/插叙；用于 story_time vs order 映射） |

**规则：**
1. NU 不合并 Event；一个 NU 可呈现多个 Event，一个 Event 可被多个 NU 呈现（N:M）；NU/reveal 在治理前属候选，不得绕过 P3/P4 直接成为权威。
2. NU 的揭示/线索声明必须可追溯到证据（N2-03）；无证据的揭示声明只能是候选。
3. 视角不可靠时，其叙述内容不得直接提升为 world_fact（见 §5）。

## 5. ReadingPosition 与 RKS（两轴模型）

### 5.1 ReadingPosition

- 定义：`(document_version, order_index)`（O-12）；order_index 为呈现顺序上的稳定锚点。
- 与原文坐标映射：order_index ↔ span/coordinate（N2-03）；不可映射位置不得赋予 RKS。
- 阅读位置 ≠ 故事时间；位置推进 ≠ 读者知道更多（可能被误导或尚无信息）。

### 5.2 RKS 快照与键

- RKS 键：`(reading_position, proposition_key)`（O-13）；proposition_key 由 Assertion 语义身份派生（N2-01 §3 O-10；U-D05 已收敛）。
- 两轴：`epistemic_status`（UNKNOWN/SUSPECTED/BELIEVED/CONFIRMED）× `believed_value`（TRUE/FALSE/UNDECIDED）。
- **MISLED 推导**（非基础状态）：`epistemic_status ∈ {BELIEVED, CONFIRMED} ∧ believed_value=FALSE ∧ truth_status=TRUE`；NU.misleading 仅加强标记。
- **RKS 不记录**：世界真值、角色信念、作者意图、系统时间戳（N1 §5.1.2）。

### 5.3 转移驱动（从证据/NU 到 RKS）

| 输入 | 对 RKS 的影响 |
|---|---|
| 读者可见 Evidence（位置 ≤ P） | 可提升 epistemic_status / 改变 believed_value |
| NU.reveal（可信揭示） | → BELIEVED/CONFIRMED（按证据强度与视角可靠性） |
| NU.clue（线索） | → SUSPECTED（可保持或累积） |
| NU.misdirection / unreliable viewpoint | 可使 believed_value 为 FALSE（形成 MISLED 推导） |
| 无信息 | 保持 UNKNOWN/UNDECIDED，不推断 |

**规则：** 转移只由"读者在该位置可见的证据+NU"驱动；不得使用位置 P 之后的信息（防剧透核心）；历史快照保留、展示值覆盖（N1 §5.1.2 累积/覆盖语义，投影规则见 §5.4）。

### 5.4 投影/累积语义（N2-04 收敛，U-D05 承接）

- RKS 为**某位置快照**；"截至 P 的认知"由投影函数计算：按 order_index 遍历 P 之前的事件/NU/可见证据，应用转移规则。
- 投影函数须确定性、可复现、可重算；输入只含 `位置 ≤ P` 的证据/NU（剧透安全）。
- 同命题后续状态覆盖先前展示值，但历史快照保留（不做物理删除）。
- **RKS 快照为可重建投影**：权威/证据/叙事模型变化时按受影响位置重算；生成失败或规则变更时旧快照标 `stale`，保留可查询旧值但不作为当前结论；不得反向写权威（M15 delta P2）。

## 6. 揭示边界与防剧透（D-B 核心）

### 6.1 揭示边界（Reveal Boundary）

- **定义**：某命题对目标读者**首次以可信方式可获得**的阅读位置 P_reveal（≠首次提及位置）。
- 记录：命题 → `P_reveal` + 依据（NU.reveal/证据/视角）；首次提及 ≠ 揭示（可能是伏笔/误导/角色猜测）。
- 同一命题可有多次揭示/加强（首次可信揭示为主边界；加强记录保留）。

### 6.2 防剧透查询语义（非 UI 过滤）

在阅读位置 P 提问/生成内容时：
1. **证据过滤**：只允许使用 `位置 ≤ P` 的 Evidence/NU（坐标与 order 映射）；
2. **知识过滤**：只允许使用 RKS(P) 中非 UNKNOWN 的命题，或明确标注"读者尚不知道"；
3. **身份/别名保护**：实体消歧结果可能暴露真实身份 → 按 RKS(P) 的认知状态决定是否可显示真名/关系；
4. **回答证据审计**：回答必须返回实际使用的证据坐标与位置，便于验证未越界（N2-03 §5）。

### 6.3 章节围栏 ≠ RKS（边界）

- 章节围栏 = 按"章节序号"过滤文本位置，只解决"粗粒度不读后文"。
- RKS = 对每条命题维护读者认知状态，可处理：人物提前知道、角色说谎、倒叙/预叙、揭示晚于提及、别名身份、原文修订后重判揭示边界。
- **结论：** 章节围栏是 RKS 的**局部退化机制**，不等同、不能替代 RKS；N2/N5 验收须以 RKS 泄漏率等指标检验（N5 执行）。

## 7. 边界情形与规则（反例驱动）

| 情形 | 规则 |
|---|---|
| 倒叙：事件发生在过去，但后文才呈现 | Event.story_time 过去；narrative_order 后；RKS 只从呈现位置起可获知 |
| 预叙/预言 | 呈现为"预言/猜测"→ epistemic_status=SUSPECTED；不等于 CONFIRMED（除非可信揭示） |
| 角色说谎/不可靠叙述 | 叙述内容可作为 candidate（modality=character_belief 或 reader_claim）；不得直接 world_fact |
| 别名/身份 | Entity 身份关系需证据；显示真名受 RKS(P) 控制（§6.2-3） |
| 同一事件多次呈现 | **N:M 呈现**（Event 可被多个 NU 呈现、NU 可呈现多个 Event）；不同 NU 可有不同视角/可靠性；RKS 按呈现顺序累积 |
| 原文修订 | 揭示边界可因修订变化 → 重算（N2-03 失效检测）；旧快照保留 |
| 读者误信 | MISLED 由推导式判定；不得把 MISLED 当独立基础状态（N1 §5.1.2） |

## 8. 不变量与约束映射

| 要求 | 本文承接 |
|---|---|
| Event ≠ NU ≠ RKS | §3/§4/§5 分离；§7 反例 |
| 故事时间/叙述顺序/揭示顺序正交 | §2 |
| RKS 单一读者、两轴、MISLED 推导 | §5.2 |
| 读者优先/防剧透为领域语义 | §6（D-B；C-P07） |
| 证据可追溯 | §4/§5.3 引用 N2-03 |
| 无第二套权威 | §5.4 投影只读；RKS 派生自权威/证据；RKS 快照可重算，失效时标 stale |
| RKS 验证力风险 | U-D04：N1.5 未执行；N2/N3 用场景/基准补强 |

## 9. 未决与接受项

| ID | 项 | 处置 |
|---|---|---|
| U-D05 | RKS 命题身份/投影细节 | 本文 §5.4 收敛投影规则；proposition_key 细化交 N2-06/08 |
| U-D01 | D-04 自动通过/审核粒度 | 不影响叙事模型；治理在 N2-06 |
| Q-09 | 切分/坐标粒度（句/段/场景） | order_index 粒度随 Q-09；N2-03 坐标联动 |
| NU.type 枚举 | 场景/倒叙/预叙/书信等 | 本文给候选；N2-04 定稿保留可扩展，具体枚举随 N5 实现验证 |
| 揭示边界检测方法 | 如何自动/半自动判定 P_reveal | **不在 N2 设计内**；N5 实现与评测；N1.5 未执行风险（U-D04） |
| 视角/可靠性标注 | 自动 vs 人工 | N2 设计为可人工修正的候选；N5 验证 |

## 10. 与其它 N2 文档的接口

- **N2-02（DOMAIN_MODEL §13）：** Event/NU/RKS 与 Assertion/模态/真值/有效时间的映射。
- **N2-03：** 揭示/NU 声明必须可追溯证据；坐标与位置映射。
- **N2-05：** 叙事分析模块与领域/证据/治理模块的边界（本文定义语义，模块边界在 N2-05）。
- **N2-06/07：** RKS 投影与增量重算（受影响范围：修订/新证据/新位置）。
- **N2-08：** 逻辑数据模型（事件/呈现/位置/RKS 快照）承接。

## 11. R-01/R-10 自评（供 G1/G2 检验）

| 项 | 证据 | 检验方式 |
|---|---|---|
| R-01 三概念分离且可关联 | §3/§4/§5 分离；§2 三时间轴；§7 反例表 | 用含倒叙+不可靠叙述+误信的片段检验三对象可分别落地且不合并 |
| R-10 可测性 | §6.2 防剧透查询规则；§6.3 围栏≠RKS；§5.2 两轴/MISLED 推导式 | 构造"P 之后才有证据"的查询，检验泄漏率为 0（N5 实测） |

## 12. 边界声明

- 本文为 **N2-04 定稿（待 G1/G2）**，不是架构基线；未修改 N1 v0.3、DECISIONS、PROJECT_STATE、TASKS、N2 计划；
- 未安装依赖、未连接数据库、未写代码、未调用外部模型处理原文、无 Git 写；
- 揭示边界自动检测、抽取算法与 UI 不在本文范围；未决项已显式标注。
