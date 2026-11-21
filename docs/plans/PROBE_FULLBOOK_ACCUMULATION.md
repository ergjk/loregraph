# 全书分析技术积累节点（P-01，非 demo / 非版本）

> AI 生成声明 / AI-Generated Notice：本文件由 AI 代理在用户授权下生成，需人工复核；节点性质为**技术积累**，不是 demo、测试版、完整版或发布版。

## 1. 定位

| 项 | 值 |
|---|---|
| 节点 ID | `P-01`（probe / 技术积累节点；非 N 阶段、非版本） |
| 状态词 | `EXPLORATORY`（不进入 DESIGNED/IMPLEMENTED/ACCEPTED 版本体系） |
| 目的 | 验证「全书分析」在当前架构下的可行性：覆盖率、成本、失败模式、数据质量、可复用性；产出技术结论供未来产品决策 |
| 明确非目标 | 不是 demo、不是产品、不是发布、不宣称质量达标、不替换正式评测、**不修改 N1/N2/ADR/主计划/任何基线** |
| 输入 | 《魔女学院》第 1–400 章（用户自用样本，工作区外 `D:\loregraph-data\samples\`） |
| 输出 | 本地隔离 PG 的 probe 库 + `artifacts/evidence/PROBE/`（summary/checkpoint/tech report）；不含原文全文 |

## 2. 范围与约束

- 复用现有 schema 与抽取逻辑（`model_extract` 的 SYSTEM/schema/受控谓词）；不改 schema、不改迁移。
- **不装依赖、无 Docker、不连生产/staging**；只在本地隔离 PG。
- 原文只用于模型调用与 span 指纹/坐标，不落库全文、不进仓库。
- 硬预算：**1,200,000 tokens**（默认）；超限停止并保留 checkpoint，可续跑。
- 分批/断点：每章写 checkpoint（章节号、token、失败清单）；崩溃/断网后可续。
- 不称 demo/版本/发布；所有对外表述为"技术积累实验"。

## 3. 实现

| 文件 | 作用 |
|---|---|
| `src/loregraph/fullbook_probe.py` | 运行器：解析全书章节→逐章模型抽取→证据/实体/断言/候选/权威→派生快照；checkpoint/预算/失败记录 |
| `tests/pg/PROBE-01.sql` | 抽查不变量（run 状态、证据链接、无重复权威、无孤儿、预算记录） |
| `artifacts/evidence/PROBE/summary.json` | 运行汇总（覆盖率、tokens、失败、耗时） |
| `artifacts/evidence/PROBE/checkpoint.json` | 断点（章节完成、tokens、失败） |
| `artifacts/evidence/PROBE/checkpoint.json` 之外的产物仅为小结，不含原文 |

运行示例（本地隔离库）：

```powershell
python src\loregraph\fullbook_probe.py --database lg_probe `
  --text "D:\loregraph-data\samples\魔女学院_第1-200章.txt" `
  --text "D:\loregraph-data\samples\魔女学院_第201-400章.txt" `
  --budget-tokens 1200000 --checkpoint artifacts\evidence\PROBE\checkpoint.json `
  --out artifacts\evidence\PROBE
```

## 4. 展示页（离线单文件）

实验证据有只读展示页：`artifacts/evidence/PROBE/index.html`（由 `src/loregraph/probe_dashboard.py` 生成；单文件、无 CDN/外部请求、双击可开）。页面标注 **NOT A DEMO / NOT A RELEASE**，仅呈现汇总指标、分布、失败与限制；**明细未持久化**，页面明确提示需抽样重跑 + `--save-json`。

## 5. 验收（技术积累级，非产品验收）

1. 全书 ≥95% 章节成功处理（失败章节清单落盘，不隐藏）；
2. run 状态为 `DONE`（或预算停止时明确 `BLOCKED` + 保留进度）；
3. `PROBE-01` 抽查通过（证据链接/无重复权威/无孤儿/预算记录）；
4. 产出 summary + 技术结论（覆盖率、tokens、失败模式、耗时、限制）；
5. 可清理/重建；不改变任何基线/版本/发布状态；Git 不提交原文/密钥/DB 数据。

## 5. 限制

- 模型非确定性；单次运行不复现；
- 每章 1 次调用（1200 字上限）为成本折中，长章可能截断；
- 未做人工质量评测（无正式金标准）；指标仅描述性；
- 不改造主流水线；仅作可行性/成本/失败模式积累。
