# 正式评测数据接入准备（T-105，WAITING：需用户数据）

> AI 生成声明 / AI-Generated Notice：AI 代理清单，需用户提供数据后执行。

## 目录与格式（工作区外 `D:\loregraph-data\eval\`）
1. `gold.json`：`{"entities":[...],"assertions":[{"subject","predicate","object"}],"reveals":[...]}`
2. `questions.csv`：`question,position,expected_answer,forbidden_info`（20–50 行）
3. `thresholds.json`：`{"entity_precision":0.8,"entity_recall":0.7,"assertion_precision":0.7,"assertion_recall":0.6,"evidence_coverage":1.0,"rks_leakage_max":0.01}`

## 接入验证（我方执行）
- JSON 可解析、字段齐全、位置为整数、阈值范围合法；
- 与当前数据域（proposition/reveal/assertion）对齐检查；
- 用 `eval.py` 跑基线；RKS 问题集用 `wiki.lg_search` 逐条计算泄漏率；
- 产出 `artifacts/evidence/PREPROD/` 报告，更新 issue #1/#2。

## 状态
**WAITING**：正式金标准/问题集/阈值未提供；当前仅有自建 4 章小金标准与合成 RKS 夹具。
