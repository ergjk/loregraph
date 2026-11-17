# docs/decisions/ — 决策记录（ADR）索引

| 项 | 值 |
|---|---|
| 双层结构 | 根 `DECISIONS.md` = 决策/审批索引；本目录 `ADR/` = ADR 正文（DS-D-03） |
| 状态 | 索引已建（S2）；**尚无 ADR 正文**（N2 起产生） |
| 维护 | 首席工程代理落笔；Architect 提案；改动需用户批准（架构类） |

## 1. 目录约定

```text
docs/decisions/
├─ README.md          # 本索引
└─ ADR/
   ├─ README.md       # ADR 列表与命名规则
   └─ ADR-000-template.md
```

## 2. 何时写 ADR

- 关键架构/技术选型/数据模型/不可逆取舍（尤其 N2 阶段）。
- 一般操作授权（AP-xx）与临时工作决定**不写** ADR，登记在 `DECISIONS.md` §2。
- 被拒绝的方案也应记录（含理由），避免重复讨论。

## 3. 编号与命名

- 格式：`ADR-NNN-<kebab-case-title>.md`，NNN 三位递增（001 起）。
- 编号发布后不复用、不改号；被取代的 ADR 标记 `Superseded by ADR-NNN` 但保留原文。

## 4. 索引登记

新增 ADR 后必须同批更新：`docs/decisions/ADR/README.md`、根 `DECISIONS.md` §1/§4、根 `FILE_MAP.md`。

## 5. 待裁决决策单（N1 阶段）

- [D01-D05_DECISION_SHEET.md](D01-D05_DECISION_SHEET.md)：D-01…D-05 的推荐/影响/取舍/**待用户裁决问题**；**未裁决**，不构成批准。裁决后按本文 §4 与 `DECISIONS.md` 登记。
