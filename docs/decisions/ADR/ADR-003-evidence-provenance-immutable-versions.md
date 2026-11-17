# ADR-003 — 双层证据追溯与不可变原文版本

| 项 | 值 |
|---|---|
| 状态 | **`Accepted`**（用户 N2-12 架构批准，2026-11-17；`DECISIONS.md` §1.6） |
| 日期 | 2026-11-16 |
| 决策者 | 首席工程代理（N2 设计）；最终批准权=用户 |
| 关联 | N2-03；D-03；N1 §6-4/§6-5；`EVIDENCE_AND_PROVENANCE.md` |
| 审批 | 待 N2-12 用户架构批准 |

## 1. 背景与问题

Legacy 证据无坐标、无原文版本（D10）；原文修订会静默改变旧证据含义。D-03 已裁定双层来源追溯+不可变版本。N2 需定义坐标、指纹、失效检测与证据链。

## 2. 决策

1. **版本不可变**：原文修订产生新 SourceDocument(Version)；旧版永久保留；Evidence 永久指向 `(version, span)`。
2. **坐标+指纹**：规范化管线 N-1…N-5 记录映射；span 坐标 + 内容指纹；20/20 稳定性要求（N1 S1）。
3. **证据链**：SourceVersion→Span→Evidence→Assertion→ReviewDecision→Canonical→DerivedView 单向可追溯；证据绑定陈述不绑 Event。
4. **失效检测**：修订后按 UNCHANGED/MOVED/CHANGED/MISSING/UNKNOWN 分类，生成 InvalidationRecord；不静默改旧权威，重评估经治理产生新 revision。

## 3. 备选方案与取舍

| 方案 | 优点 | 缺点/代价 | 结论 |
|---|---|---|---|
| A 双层追溯+不可变版本 | 可审计/可回滚/修订安全 | 存储成本高、映射复杂 | **采纳**（D-03 已裁定） |
| B 允许覆盖旧证据 | 简单 | 违反可追溯、不可静默改 | 拒绝 |
| C 仅 chunk 引用（通用 RAG） | 实现便宜 | 无法定位/失效检测 | 拒绝（不满足产品需求） |

## 4. 影响与后果

- 正面：证据可复核、修订可检测、审计可追溯。
- 成本：存储与映射表、失效重评估任务。
- 调整：N2-08 evidence/version_span_map/invalidation_record；N2-07 受影响范围。
- 回滚：ADR Superseded；已有证据需重建（N3 前不涉及）。

## 5. 证据与依据

- `DECISIONS.md` §1.1 D-03；N1 v0.3 §6-4/§6-5、S1/S4/S11；
- `EVIDENCE_AND_PROVENANCE.md` v1.0 §2–§6；`N2-00` C-P04/C-P11/C-P12。

## 6. 后续行动

- [x] 设计文档产出（N2-03）
- [ ] G1 评审；用户批准后 `Accepted`
- [ ] N3 真实 PG 验收（坐标稳定性/失效检测）
