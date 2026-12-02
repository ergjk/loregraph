# 知识契约 v0 评审包（G-04，2026-12-02）

> AI 生成声明 / AI-Generated Notice：本文件由 AI 代理（DeepSeek Harness）自审生成，**不是独立评审**；G-09 独立 QA 角色仍缺失。评审对象为 `docs/contracts/KNOWLEDGE_CONTRACT.md` v0.1.0（DRAFT）；2026-12-02 已由 Lead 依据用户授权完成决策并冻结 v1.0.0（独立复核仍待 G-09）。

| 项 | 值 |
|---|---|
| 门禁 | G-04 契约 v0 评审（`docs/plans/DB_FIRST_GATES.md`） |
| 评审对象 | `docs/contracts/KNOWLEDGE_CONTRACT.md` v0.1.0（138 行，SHA256 `5E964B12…`） |
| 评审方式 | Lead 逐条自审；无独立 QA（G-09 缺失，不得称“独立验证”） |
| 结论 | **PASS WITH ISSUES**（P0=0；P1=7；P2=5）；P1 已在 v0.1.1 修正；D-C01…D-C05 已由 Lead 裁定，契约于 2026-12-02 冻结 v1.0.0 |
| 状态 | **FROZEN v1.0.0**（用户授权决策；G-09 独立复核仍缺）；DDL 仅 M1/013 本机隔离范围获批 |
| 关联 | `docs/architecture/VERSIONING_AND_CHANGESET_MODEL.md`；`docs/plans/DB_FIRST_MIGRATION_PLAN.md`；`docs/plans/KB_ACCEPTANCE_PLAN.md` |

---

## 1. 评审范围与方法

**范围：**

1. 对象、稳定 ID、证据引用、四层版本、ChangeRequest/ChangeSet、增量游标；
2. 外部可校验性（能否据此写 JSON Schema / 契约测试）；
3. 与现有 schema、版本模型、迁移计划的衔接；
4. 向后兼容与版本演进规则。

**不在范围：** 传输形态（HTTP/CLI/MCP）、权限模型、性能、数据库物理设计、原文版权策略（另见 G-08）。

**方法：** 逐节读 v0.1.0；对照 `VERSIONING_AND_CHANGESET_MODEL.md` 与现有 `source/runtime/governance/wiki` schema；列出不一致、不可校验点、缺失决策；给出修订建议并直接落到 v0.1.1 DRAFT。

---

## 2. 评审结论

- 契约方向正确：对象覆盖 Work/Document/SourceVersion/Evidence/Entity/Assertion/Event/ChangeRequest/ChangeSet/ExtractionRun/Cursor，四层版本与“原文逐字证据”原则清晰。
- **不能直接冻结**：证据引用存在两套不一致表达；若照此实现，写入校验与读取路径会分叉。
- 存在若干“占位枚举/未类型化字段”，会让 JSON Schema 无法生成、契约测试无法判定。
- 未决问题集中在 5 项（§4），其中原文全文是否入库、游标语义、Alignment 粒度直接影响 P0/P1 实现。

**判定：** `PASS WITH ISSUES`；关闭 §3 的 P1 项、用户回答 §4 的 D-C01…D-C05 后，可冻结 v1.0.0。

---

## 3. 问题清单

> 行号指 v0.1.0（2026-11-30）版本；状态：`FIXED`（已在 v0.1.1 DRAFT 修正）/`OPEN`（待决策）/`DEFERRED`。

| ID | 级别 | 位置 | 问题 | 建议修正 | 状态 |
|---|---|---|---|---|---|
| C-01 | P1 | `KNOWLEDGE_CONTRACT.md:22` 与 `:50-55` | §2 规定证据引用为 `{version_id, span{start,end}, quote, quote_hash}`，但 `Evidence` 对象只有 `span_id` 没有 span 区间；两套表达不一致 | `Evidence` 同时保留 `span_id` 与 `span{start,end}`（冗余但可校验）；规定 `span` 必须等于 `Span` 区间；证据引用统一为 `{evidence_id, version_id, span, quote, quote_hash}` | FIXED |
| C-02 | P1 | `KNOWLEDGE_CONTRACT.md:84` | 规则提到候选可 `evidence_status: pending`，但 `Assertion` 对象没有该字段，Schema 无法表达 | 增加 `evidence_status: enum(valid|pending|invalid)`；`accepted` 必须 `valid`；`pending` 只允许 `candidate` | FIXED |
| C-03 | P1 | `KNOWLEDGE_CONTRACT.md:70-72` | `Event.status: enum(...)` 是占位，未定义枚举值 | 定义为 `candidate|accepted|superseded`，与知识对象状态一致 | FIXED |
| C-04 | P1 | `KNOWLEDGE_CONTRACT.md:17` | ID 前缀表缺 `int_`（`Interpretation` 用 `int_x`），外部 ID 规则不完整 | 前缀表补 `int_`；并补充“所有对外对象必须有前缀，未知前缀拒绝” | FIXED |
| C-05 | P1 | `KNOWLEDGE_CONTRACT.md:90-96` | `ChangeRequest.target_refs` 与 `proposed` 未类型化；无法校验、无法生成 Schema，也无法判断变更是否合法 | 增加 `target_kind` 枚举；`proposed` 按 `kind` 使用 discriminated schema；P0 最小操作集限定 `replace_field/add/remove`，复杂合并留 P1 | FIXED（P0 最小集） |
| C-06 | P1 | `KNOWLEDGE_CONTRACT.md:108` | `ChangeCursor.changes` 无排序键、无类型判别；时间戳方案无法保证不重/不丢 | cursor 改为单调 `seq:int64`；`changes:[{seq, kind:"changeset"|"source_version", id, revision}]`；`next_cursor` 为下一个 seq；禁止仅用时间戳做游标 | FIXED |
| C-07 | P1 | `KNOWLEDGE_CONTRACT.md:22,56` | `quote_hash` 的哈希输入未定义（编码、换行、归一化） | 规定 `quote_hash = sha256(UTF-8, 原文版本精确切片，不做归一化)`；`normalization_version` 记录归一化规则；不匹配拒绝写入 | FIXED |
| C-08 | P2 | `KNOWLEDGE_CONTRACT.md:37-40` | `Chapter.start/end` 边界未说明开闭；`Span` 同样未说明 | 统一 `[start,end)` 半开区间；`char_count = end-start`；文档写明 | FIXED |
| C-09 | P2 | `KNOWLEDGE_CONTRACT.md:123-128` | 缺少导出 envelope（`contract_version/object_type/object`），JSONL 消费方无法判别版本/类型 | §5 增加 envelope 规则；所有契约导出必须带 `contract_version` 与 `object_type` | FIXED |
| C-10 | P2 | `KNOWLEDGE_CONTRACT.md:76-79` | `Interpretation` 是否一等对象仍未决；当前对象与 `Assertion` 边界需明确 | 建议保留为一等对象（解释层），必须有证据且不得与原文事实混存；用户确认 | OPEN（D-C02） |
| C-11 | P2 | `KNOWLEDGE_CONTRACT.md:90-108` | `ChangeSet` 只覆盖知识对象，原文版本变更走 `SourceVersion`；两者在游标中的顺序/一致性未定义 | 在 cursor 中统一为两类事件（C-06）；`SourceVersion` 变更也必须有 `seq` 与审计 | FIXED（规则）/OPEN（排序语义见 D-C04） |
| C-12 | P2 | `KNOWLEDGE_CONTRACT.md:87-99` | `ChangeSet.before/after` 为整对象快照；大对象会产生膨胀与敏感字段复制 | P0 允许整对象快照；P1 评估 JSON Patch 与字段级 before/after；记录大小上限 | DEFERRED（P1） |
| C-13 | P2 | `KNOWLEDGE_CONTRACT.md:85,134` | 多 Work 对齐粒度（章/段/字）未定；`Alignment.kind` 已有三值但未给最低要求 | P0 要求章级；P1 支持 span 级；token 级不做；用户确认 | OPEN（D-C03） |
| C-14 | P2 | `KNOWLEDGE_CONTRACT.md:29-40` | `Work.created_at` 的业务语义不明（作品创作时间 vs 入库时间） | 改为 `recorded_at`（入库）并新增可选 `work_date`（作品时间，字符串）；避免混用 | FIXED |
| C-15 | P2 | `KNOWLEDGE_CONTRACT.md:111-121` | 受控词表是示例，扩展流程与版本化未落到字段 | 规定词表有 `vocabulary_version`；扩展需 ChangeRequest；JSON Schema 用 enum 生成 | FIXED（规则） |

**统计：** P0=0；P1=7（C-01…C-07）；P2=8（C-08…C-15，其中 C-10/C-13 为开放决策）。P1 已在 v0.1.1 DRAFT 修正；冻结前需复核。

---

## 4. 已裁定决策（2026-12-02）

| ID | 问题 | 选项 | 裁定 | 影响 |
|---|---|---|---|---|
| D-C01 | 原文全文是否入库 | A 只存 `raw_ref` + 哈希；B 全文入库；C 混合 | **C**：默认 A，授权文本 `stored_authorized` 可入库 | 版权/备份/证据可校验性 |
| D-C02 | `Interpretation` 是否一等对象 | A 一等；B Assertion 元数据 | **A** | 解释与事实分离 |
| D-C03 | 多 Work 对齐最低粒度 | A 章级；B span；C token | **A**：P0 章级、P1 span、token 不做 | M4 复杂度 |
| D-C04 | 增量游标语义 | A `seq`；B 时间戳；C id 集合 | **A + 提交可见序**：`governance.change_sequence` 行锁分配，禁止裸 identity | 不重/不丢/可重放 |
| D-C05 | 传输形态优先 | A JSONL；B HTTP；C CLI；D 暂不定 | **A**：JSONL 先行，P2 再映射 HTTP/MCP | P2 接口范围 |

> 决策依据：W3C Web Annotation 引文+位置双选择器、PostgreSQL sequence 提交乱序风险、现有证据/版本模型与最小迁移成本。完整记录见 `docs/decisions/DB_KB_DECISIONS_20261202.md`。**这些决策由用户 2026-12-02 授权 Lead 作出，不是 Lead 自授权。**

---

## 5. v0.1.1 DRAFT 已应用的修订（对应 C-01…C-15）

1. §2 证据引用统一、`quote_hash` 归一化规则、ID 前缀补 `int_`；
2. §3.1 `Chapter/Span` 半开区间；`Work.recorded_at` + `work_date`；
3. §3.2 `Evidence` 增加 `span` 冗余并规定一致性校验；
4. §3.3 `Assertion.evidence_status`、`Event.status` 完整枚举；
5. §3.4 `ChangeRequest` 增加 `target_kind`、最小操作集；`ChangeSet` 增加 `target_kind/seq`；
6. §3.5 `ChangeCursor` 改为单调 seq 事件；
7. §5 增加 envelope、词表版本、错误码；
8. §6 未决项改为引用 D-C01…D-C05。

**注意：** v0.1.1 仍是 DRAFT，未冻结；修订不构成实现授权。

### 5.1 P0.1 实现落地（2026-12-02）

- `docs/contracts/KB_CONTRACT_SCHEMA.json`：16 类对象 + `Envelope`，覆盖 C-01…C-15 的字段/枚举/引用/区间约束；
- `src/loregraph/contract.py`：标准库最小校验器，覆盖 Schema 关键字 + 领域规则（ID 前缀、证据逐字、accepted 证据、`seq`/`next_cursor`）；
- `tests/fixtures/contracts/` 与 `tests/unit/test_contract.py`：21 项正向/负向测试，`python -m unittest tests.unit.test_contract -v` 全部 PASS；
- 限制：未做 JSON Schema 元 schema 校验；Unicode 列按 Python 码点而非 grapheme；无 DB 约束/并发写入；独立复核（G-09）仍未完成。

---

## 6. 冻结（v1.0.0）验收条件

- [x] C-01…C-15 已在 v0.1.1/Schema 落地（Lead 自审；独立复核仍待 G-09，不称“独立验证”）；
- [x] D-C01…D-C05 已裁定并写入契约 §6（用户 2026-12-02 授权）；
- [x] 生成 JSON Schema（对象必填/枚举/引用）并通过样例校验（`src/loregraph/contract.py`，2026-12-02）；
- [x] 契约测试用例 ≥10 个（21 项，`tests/unit/test_contract.py`，2026-12-02 PASS）；
- [x] 与 `VERSIONING_AND_CHANGESET_MODEL.md`、`DB_FIRST_MIGRATION_PLAN.md` 交叉引用一致（2026-12-02 同步）；
- [ ] 独立 Reviewer 复核（G-09 建立后）；**这是冻结后遗留项，不阻塞 P0 工具，但阻塞“产品级”宣称**。

---

## 7. 明确不做

- 不修改数据库、不写迁移、不安装依赖；
- 不把本评审包当作契约已批准；
- 不在 G-04 通过前启动 M1；
- 不引入外部 Schema 校验库（仍 stdlib-only）。

---

## 8. 下一步

1. ~~用户确认 §4 的 5 项决策~~（已完成，2026-12-02）；
2. 在 G-09 建立后安排独立复核；在此之前所有结论标注 Lead 自审；
3. 以 v1.0.0 为输入实现 M1/013（仅本机隔离 PG，AP-07-M1 已批准）；
4. M1 验证通过后更新 G-04/G-05 状态；M2–M6 已于 2026-12-02 在隔离范围实现并验证（见 `artifacts/evidence/DB_FIRST/M2_M6_ACCEPTANCE_20261202.md`）。
