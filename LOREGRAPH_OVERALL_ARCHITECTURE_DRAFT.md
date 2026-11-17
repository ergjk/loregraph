# LoreGraph 整体架构草案

**版本：** 0.1.0  
**状态：** 方向性架构草案，待仓库审计、代表性小说样本验证和架构评审  
**用途：** 作为 LoreGraph 总体工程路线图与 Harness 后续架构工作的起点

---

## 1. 产品定位与边界

LoreGraph 是一个面向长篇小说的知识构建与叙事理解平台。

它将小说原文逐步转化为有证据、有来源、有时间关系、可追溯、可持续更新的结构化知识体系，并通过 Wiki、人物关系、事件时间线、剧情线和叙事结构视图提供访问能力。

### 当前产品范围

- 小说导入、章节管理和文本处理。
- 小说专属 Blueprint：定义类型体系、抽取策略、知识组织方式和扩展规则。
- 基础知识抽取：人物、地点、组织、物品、事实、事件、关系等。
- 证据定位、实体消歧、冲突识别、审核和版本管理。
- 跨章节检索、知识增量更新和历史追溯。
- 叙事结构理解：时间顺序、视角、伏笔、揭示、误导、反转等。
- 以统一知识库生成 Wiki 和其他查询视图。

### 当前不作为主线的范围

- 小说续写、自动创作、剧情规划。
- 无约束的全书多智能体反复分析。
- 在尚无实测需求前引入独立图数据库、向量数据库或消息队列。
- 让模型输出直接成为未经证据验证的权威事实。

### 核心原则

1. 原文是证据来源，模型输出是知识候选。
2. 一个权威知识库，多个派生视图。
3. Blueprint 版本控制小说专属的知识分类和处理策略。
4. 故事事实、叙事呈现、读者认知是相关但不同的领域对象。
5. 知识更新必须可追溯、可审核、可恢复。
6. 长篇处理采用分层、增量、检索式处理，避免每个文本块都重复分析全书。

---

## 2. 总体系统架构图

```mermaid
flowchart TB
    U[用户 / 小说项目] --> IN[输入与项目管理]
    IN --> BP[Novel Blueprint 管理]
    IN --> TX[原文与章节库]

    BP --> ORCH[处理编排与任务控制]
    TX --> CH[文本结构化与自适应切分]
    CH --> ORCH

    ORCH --> EX[基础知识抽取]
    ORCH --> NS[叙事结构分析]
    ORCH --> RET[历史知识检索]

    EX --> VAL[证据校验与实体消歧]
    NS --> VAL
    RET --> EX
    RET --> NS

    VAL --> REV[审核、冲突处理与版本管理]
    REV --> KB[(统一知识库)]

    KB --> WIKI[Wiki 页面与专题视图]
    KB --> TL[事件时间线]
    KB --> GRAPH[人物与关系视图]
    KB --> NAR[叙事结构视图]
    KB --> SEARCH[搜索与问答检索]

    OPS[成本控制 / 可观测性 / 审计 / 恢复] -.-> ORCH
    OPS -.-> EX
    OPS -.-> NS
    OPS -.-> REV
```

**解释：**

- 输入层管理小说项目、原文和 Blueprint。
- 处理层完成切分、抽取、检索、叙事分析和校验。
- 知识层是唯一权威知识存储。
- 展示层是从知识库生成的多个视图，不应各自维护互相冲突的事实副本。
- 横向工程能力覆盖编排、预算、审计、恢复和可观测性。

---

## 3. 系统上下文图

```mermaid
flowchart LR
    USER[用户] -->|导入小说 / 配置 Blueprint| LG[ LoreGraph ]
    LG -->|处理进度 / 审核任务 / 知识视图| USER

    LLM[外部模型服务] <-->|受控请求 / 结构化候选结果| LG
    DB[(PostgreSQL)] <-->|项目数据 / 知识 / 状态 / 证据| LG
    FS[(文件存储)] <-->|原文文件 / 导出文件| LG
    OBS[日志与监控设施] <-->|运行日志 / 指标 / 审计事件| LG
```

外部模型服务只提供推理能力，不拥有知识权威性。模型返回结果必须经过结构校验、证据核对和必要审核，才能进入权威知识库。

---

## 4. 分层逻辑架构图

```mermaid
flowchart TB
    subgraph P[产品交互层]
      UI1[小说项目管理]
      UI2[Blueprint 编辑与版本]
      UI3[审核工作台]
      UI4[Wiki / 时间线 / 图谱 / 搜索]
    end

    subgraph A[应用与用例层]
      UC1[导入与切分用例]
      UC2[运行与恢复用例]
      UC3[知识审核用例]
      UC4[增量更新用例]
      UC5[查询与视图生成用例]
    end

    subgraph D[领域层]
      D1[Novel / Chapter / Text Span]
      D2[Blueprint / Policy]
      D3[Entity / Fact / Relation]
      D4[Event / Narrative Unit]
      D5[Reader Knowledge State]
      D6[Evidence / Review / Version]
    end

    subgraph I[基础设施与适配层]
      I1[PostgreSQL Repository]
      I2[LLM Adapter]
      I3[文本解析与切分器]
      I4[任务编排 / 锁 / 预算]
      I5[日志 / 指标 / 导出]
    end

    P --> A
    A --> D
    A --> I
    I --> D
```

**依赖原则：**

- 领域概念不应依赖具体模型供应商或数据库实现。
- 应用层组织用例和事务边界。
- 基础设施层实现数据库、模型 API、文件存储等适配。
- UI 不直接绕过应用层修改知识核心状态。

---

## 5. 核心领域模型

### 5.1 概念关系图

```mermaid
flowchart TB
    NOVEL[Novel Project] --> CHAPTER[Chapter]
    NOVEL --> BLUEPRINT[Blueprint Version]
    CHAPTER --> SPAN[Source Span]

    SPAN --> EVIDENCE[Evidence]
    EVIDENCE --> CANDIDATE[Extraction Candidate]

    CANDIDATE --> ENTITY[Entity]
    CANDIDATE --> FACT[Fact]
    CANDIDATE --> EVENT[Event]
    CANDIDATE --> REL[Relation]

    EVENT --> NUNIT[Narrative Unit]
    NUNIT --> READER[Reader Knowledge State]
    NUNIT --> EVIDENCE

    ENTITY --> VERSION[Knowledge Version]
    FACT --> VERSION
    EVENT --> VERSION
    REL --> VERSION

    VERSION --> REVIEW[Review / Decision]
    REVIEW --> KB[(Canonical Knowledge)]
```

这张图表达的是概念关系，不等于最终数据库 ERD。是否拆表、如何建立关联表、哪些内容采用 JSONB，必须在领域模型稳定后结合查询模式和事务需求验证。

### 5.2 必须区分的三个核心概念

| 概念 | 回答的问题 | 示例 |
|---|---|---|
| Event（故事事件） | 故事世界中发生了什么？ | 主角在冬夜离开故乡 |
| Narrative Unit（叙事单元） | 作者如何呈现这段内容？ | 倒叙、回忆、插叙、视角切换、伏笔揭示 |
| Reader Knowledge State（读者知识状态） | 读者读到某个位置时知道什么？ | 尚未知晓、看到线索、形成猜测、得到证实 |

三者可以关联，但不能合并为一个“事件”对象。一个事件可能被多次提及、从不同视角呈现，或在后续章节被重新解释。

### 5.3 知识对象的证据与状态

每项重要知识至少应能追溯：

- 来源小说、章节和原文位置；
- 原文片段或稳定的文本坐标；
- 抽取任务、模型和 Blueprint 版本；
- 当前知识状态与审核决定；
- 历史版本及变更原因。

建议的知识状态语义：

- `candidate`：模型或规则提出的候选。
- `needs_review`：证据或语义存在待确认事项。
- `accepted`：通过规则或人工审核，进入权威知识。
- `rejected`：被明确否决。
- `superseded`：被新版本替代。
- `retracted`：因证据变化而撤回。

以上是建议的领域语义，不应直接照搬为数据库枚举；具体状态机需通过状态转换表和测试确定。

---

## 6. 小说处理主流程

```mermaid
sequenceDiagram
    actor User as 用户
    participant App as LoreGraph 应用层
    participant BP as Blueprint
    participant Split as 文本切分
    participant Ret as 历史检索
    participant LLM as 模型服务
    participant Val as 校验与审核
    participant KB as 统一知识库

    User->>App: 创建小说项目并导入原文
    App->>BP: 读取已批准 Blueprint 版本
    App->>Split: 解析章节并生成文本块
    loop 按序处理文本块
        App->>Ret: 检索相关实体、事实、事件与历史证据
        Ret-->>App: 返回受限上下文
        App->>LLM: 提交文本块、Blueprint 与上下文
        LLM-->>App: 返回结构化候选知识
        App->>Val: 校验格式、证据、实体与冲突
        Val->>KB: 写入候选或已批准知识
        Val-->>App: 返回处理结果与待审核事项
    end
    App-->>User: 处理摘要、审核队列与知识视图
```

### 主流程约束

1. 默认按序处理，避免未经设计的并发写入和锁竞争。
2. 每个文本块的抽取请求有明确预算和上下文上限。
3. 检索上下文应按任务相关性选择，而不是把全书历史全部塞入提示词。
4. 模型输出先作为候选，经过验证后才进入知识库。
5. 一个文本块的提交、阈值检查、审核触发和恢复协议必须有清晰事务边界。
6. 处理失败不得把已成功提交的知识或文本块状态错误覆盖为失败。

---

## 7. 增量更新与知识生命周期

```mermaid
flowchart TD
    NEW[新增章节 / 修订原文] --> DIFF[检测新增与变更范围]
    DIFF --> PLAN[制定增量处理计划]
    PLAN --> RETRIEVE[检索受影响的已有知识]
    RETRIEVE --> EXTRACT[抽取新增候选]
    EXTRACT --> COMPARE[与现有知识比较]
    COMPARE -->|新增| ADD[建立新知识版本]
    COMPARE -->|补充| ENRICH[补充证据或属性]
    COMPARE -->|冲突| CONFLICT[进入冲突审核]
    COMPARE -->|无变化| NOOP[记录无变化]
    ADD --> REVIEW[审核与版本决策]
    ENRICH --> REVIEW
    CONFLICT --> REVIEW
    NOOP --> AUDIT[记录处理审计]
    REVIEW --> AUDIT
    AUDIT --> VIEW[刷新受影响的派生视图]
```

增量更新不能简单理解为“只处理新章节”。新内容可能改变旧知识的解释、实体归属、事件时间或读者知识状态。因此需要建立“受影响知识范围”的识别和追踪机制。

---

## 8. 运行控制与故障恢复架构

```mermaid
stateDiagram-v2
    [*] --> queued
    queued --> running: 获得执行权
    running --> running: 成功提交并继续
    running --> blocked: 触发审核 / 等待决策
    running --> paused: 用户暂停或策略暂停
    running --> completed: 全部工作完成
    running --> failed: 不可恢复错误
    blocked --> running: 审核完成且允许继续
    paused --> running: 用户恢复
    blocked --> cancelled: 用户取消
    paused --> cancelled: 用户取消
    running --> cancelled: 用户取消
    completed --> [*]
    failed --> [*]
    cancelled --> [*]
```

这是 run 级别的概念状态图。Slice、Attempt、Review Stage 应各自拥有独立状态机，并通过明确的事务和不变量协调，不能把它们混为一个状态字段。

### 运行可靠性必须验证的场景

- 两个执行者同时尝试处理同一个 run。
- 文本块成功提交后、阈值处理前进程崩溃。
- 阈值事务提交成功，但客户端没有收到响应。
- 模型请求已经发出，但客户端无法确认模型是否完成。
- 数据库写入失败时，失败记录本身也失败。
- 审核暂停、恢复、拒绝和重新审核。
- 重复执行恢复任务时不会重复写入或破坏状态。

### 关键不变量

- 已成功提交的 slice 不得被普通失败处理覆盖为 exception。
- 未知模型调用结果不得被当成确定失败后盲目重试。
- 同一个 run 的执行权必须有唯一、可验证的所有者。
- 阈值后处理必须可幂等、可恢复。
- run 状态与 review 状态必须遵循明确的转换规则。

---

## 9. 模块边界建议

| 模块 | 主要职责 | 不应承担的职责 |
|---|---|---|
| Project & Novel | 小说项目、原文、章节和导入 | 知识推理 |
| Blueprint | 分类体系、抽取策略、版本 | 直接写入知识事实 |
| Text Processing | 解析、结构识别、切分 | 决定知识是否权威 |
| Extraction | 生成结构化候选 | 绕过校验直接写权威数据 |
| Retrieval | 提供相关历史上下文 | 自行修改知识 |
| Knowledge Core | 实体、事实、事件、关系及版本 | UI 展示逻辑 |
| Evidence & Review | 证据、审核、冲突和决策 | 无证据地补全事实 |
| Narrative Understanding | 叙事单元、顺序、视角、读者知识状态 | 替代基础知识库 |
| Run Orchestration | 任务、锁、预算、恢复和状态 | 领域规则的随意复制 |
| Wiki & Query | 页面、搜索、图谱和时间线 | 维护第二套权威知识 |

模块边界是逻辑职责边界，未必对应独立服务或独立部署单元。初期优先采用边界清晰的模块化单体，是否拆分服务由实测的扩展性、部署和团队需求决定。

---

## 10. 技术架构原则与待确认事项

### 当前建议

- 先以 PostgreSQL 作为权威持久化存储。
- 先采用模块化单体，不急于微服务化。
- 模型服务通过统一 Adapter 接入，隔离供应商差异。
- 任务编排、状态管理、预算和锁机制作为核心基础设施。
- Wiki、图谱和时间线优先作为知识库派生视图。
- 向量检索、图数据库、消息队列等技术按真实查询和吞吐需求进行原型验证后再决定。

### 需要 ADR 确认的决策

| 优先级 | 决策主题 | 需要回答的问题 |
|---|---|---|
| P0 | Blueprint 版本策略 | 版本冻结、升级、回填和兼容规则是什么？ |
| P0 | 领域知识模型 | Entity、Fact、Event、Relation 的边界是什么？ |
| P0 | Narrative Unit | 如何与事件、原文片段和阅读位置关联？ |
| P0 | Evidence 坐标 | 如何稳定定位原文，原文修订后如何追踪？ |
| P0 | 增量更新 | 新章节如何影响已有知识，如何判定重处理范围？ |
| P0 | Run 恢复协议 | 锁、提交、阈值后处理和未知模型结果如何恢复？ |
| P1 | 历史检索 | 关键词、关系检索、向量检索分别解决什么问题？ |
| P1 | Wiki 生成 | 页面如何追溯到知识版本和原文证据？ |
| P1 | 剧透控制 | 如何按读者阅读位置过滤知识和视图？ |
| P1 | 部署方式 | 单机、本地部署或服务化的目标环境是什么？ |

---

## 11. 架构验证路线

不要仅靠讨论确定架构。用代表性小说片段和原型验证关键假设。

### 建议的验证样本

选择至少三种差异明显的文本：
1. 普通线性叙事；
2. 对话密集、说话人省略或视角切换较多的文本；
3. 存在倒叙、伏笔、误导或多线剧情的文本。

### 重点验证

- 人物和实体识别是否稳定；
- 证据是否能准确定位；
- 同一实体跨章节是否能消歧；
- 新章节是否能正确补充或修订旧知识；
- Event 与 Narrative Unit 是否需要独立表达；
- 读者知识状态是否能按阅读位置变化；
- Wiki 页面是否能追溯来源并控制剧透；
- 处理成本和运行时间是否可控。

### 架构评审门

- **G0 工程基线：** 仓库、数据库、测试和历史实现已审计。
- **G1 领域模型：** 核心概念、边界和证据模型通过评审。
- **G2 逻辑架构：** 模块职责、依赖和流程通过评审。
- **G3 技术设计：** 数据库、接口、运行控制和部署方案有验证依据。
- **G4 核心实现：** 可靠处理、恢复和增量更新通过集成验收。
- **G5 产品能力：** 叙事理解与 Wiki 能力通过代表性样本验收。

---

## 12. 给 Harness 的执行指引

第一轮先审计，不要直接重写：

1. 读取当前仓库和 Git 状态。
2. 对照现有代码和数据库 Schema，标注本草案中哪些能力已经存在、部分存在或完全不存在。
3. 对 Phase 1–6 的历史测试记录重新核验，不把历史记录当作当前测试结果。
4. 复核 run 锁、slice commit、threshold post-processing、失败覆盖和未知模型结果等风险。
5. 输出“现状—目标架构差距矩阵”。
6. 将本草案中未经验证的设计转成 ADR 或原型任务。
7. 提交第一批低风险、可独立验收的实现任务。

每项报告都要标记：
- 已从代码或测试证实；
- 由现有证据推断；
- 尚未验证；
- 建议方案。

不得在未获批准时执行破坏性数据库迁移或大规模重构。

---

## 13. 关键术语

- **Blueprint：** 针对单部小说的知识分类、抽取策略和组织规则的受版本控制配置。
- **Evidence：** 支持某项知识判断的原文证据及其稳定来源坐标。
- **Entity：** 人物、地点、组织、物品等可识别对象。
- **Fact：** 关于实体或世界状态的可追溯陈述。
- **Event：** 故事世界中发生的事情。
- **Narrative Unit：** 作者呈现故事的叙事单元，例如场景、倒叙、回忆、视角切换或揭示。
- **Reader Knowledge State：** 读者在某个阅读位置对信息的认知状态。
- **Canonical Knowledge Base：** 唯一权威知识库。
- **Derived View：** 从权威知识库生成的 Wiki、时间线、图谱等展示视图。

---

**结论：** 本文是总体方向和架构讨论底稿，不是已经批准的详细实现规格。具体表结构、接口、状态转换、技术选型和迁移策略，应由 Harness 在现状审计和原型验证后提出，并通过架构评审确定。
