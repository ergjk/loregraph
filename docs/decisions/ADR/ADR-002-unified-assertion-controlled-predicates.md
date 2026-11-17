# ADR-002 — 统一 Assertion 模型与受控谓词

| 项 | 值 |
|---|---|
| 状态 | **`Accepted`**（用户 N2-12 架构批准，2026-11-17；`DECISIONS.md` §1.6） |
| 日期 | 2026-11-16 |
| 决策者 | 首席工程代理（N2 设计）；最终批准权=用户 |
| 关联 | N2-02；D-02/D-01；N1 §5.1；`DOMAIN_MODEL.md` §13 |
| 审批 | 待 N2-12 用户架构批准 |

## 1. 背景与问题

Legacy 中事实无独立表、谓词自由文本，导致不可追溯、不可校验、不可治理。D-02 已裁定采用统一 Assertion + 谓词受控。N2 需确定 Assertion 逻辑结构、三轴语义与谓词治理。

## 2. 决策

1. **统一 Assertion**：`subject_ref + predicate_id + object(entity_ref/event_ref/literal) + modality + truth_status + valid_time + evidence_refs + blueprint_version + revision/state`。
2. **三轴正交**：模态（world_fact/character_belief/hypothesis/reader_claim，候选枚举）× 真值（TRUE/FALSE/UNDECIDED）× 时间（故事有效时间）；不得互相替代。
3. **谓词受控**：谓词来自已批准 Blueprint 版本（核心+扩展）；变更需新版本+影响分析；禁止自由文本谓词。
4. **Event 由 1:N Assertion 描述**；不使用 Candidate→EVENT 直连语义。

## 3. 备选方案与取舍

| 方案 | 优点 | 缺点/代价 | 结论 |
|---|---|---|---|
| A 统一 Assertion + 受控谓词 | 可校验/可治理/可追溯 | 需词表治理与迁移成本 | **采纳**（D-02 已裁定） |
| B 按类型分表 | 类型直观 | 模型割裂、跨类型查询难 | 拒绝（D-02 已裁定） |
| C 自由文本谓词 | 抽取自由 | 不可治理、不可校验 | 拒绝 |

## 4. 影响与后果

- 正面：知识可校验、可审计、可治理；N2-03 证据绑定有明确对象。
- 成本：Blueprint 词表需维护；抽取模型需遵循 schema。
- 调整：N2-08 assertion/assertion_revision/blueprint/predicate 实体。
- 回滚：ADR Superseded；数据迁移需重映射（N3 前不涉及）。

## 5. 证据与依据

- `DECISIONS.md` §1.1 D-02（统一 Assertion + 谓词受控）、D-01（分层）；
- `DOMAIN_MODEL.md` v1.1 §13（Assertion 结构/三轴/谓词治理）；`N2-00` C-D01/C-D02。

## 6. 后续行动

- [x] 设计文档产出（N2-02）
- [ ] G1 评审；用户批准后 `Accepted`
- [ ] N3 建库与词表初始化任务
