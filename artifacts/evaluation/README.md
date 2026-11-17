# artifacts/evaluation/ — 评估工件（索引）

| 项 | 值 |
|---|---|
| 用途 | 存放评估集、样本结果、指标与对比结果（N4/N5 阶段为主） |
| 状态 | 索引已建（S2）；**当前无内容**（需先有 N1/N2 定义与样本授权） |
| 前置 | 样本授权与脱敏规则（BL-006）；评估指标需在 N1/N2 定义 |

## 1. 计划结构

```text
artifacts/evaluation/
└─ <evaluation-id>/
   ├─ README.md      # 目的、样本集、指标、方法
   ├─ results/       # 原始结果
   └─ summary.md     # 结论（标注 VERIFIED/UNVERIFIED）
```

## 2. 规则

- 评估结论不得表述为产品验收；验收以 `PROJECT_STATE.md` §7 为准。
- 样本文本版权与体积门槛待定（`data/samples/` 规则未建）。
- 不在此存放真实数据库导出或秘密值。
