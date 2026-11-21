# P-01 全书分析技术积累报告（非 demo / 非版本）

> AI 生成声明 / AI-Generated Notice：本报告为 AI 代理在用户授权下执行的技术积累实验证据；**不是 demo、测试版、完整版或发布版**，不构成质量结论或产品承诺。

## 1. 实验概况

| 项 | 值 |
|---|---|
| 节点 | P-01（probe / 技术积累；`EXPLORATORY`） |
| 输入 | 《魔女学院》第 1–400 章（用户自用样本；工作区外，未入库/未入 Git） |
| 环境 | 本机隔离 PostgreSQL 18.6（localhost:55432，库 `lg_probe`），迁移 001–012 |
| 模型 | `model.env` 配置的 OpenAI-compatible 端点（`deepseek-chat`，实际返回模型 `deepseek-flash`）；温度 0 |
| 方式 | 每章 1 次结构化抽取（JSON：实体/事件/断言，受控谓词/模态），4 并发、每批 8 章；逐章 checkpoint |
| 预算 | 硬上限 1,200,000 tokens；实际 **535,800**（prompt 342,006 / completion 193,794），**未触发预算停止** |
| 运行时间 | **2,784.9 秒（≈46.4 分钟）**，397 次模型调用，平均 ≈7.0 秒/章（4 并发） |
| 结果规模 | 实体 **868**、事件 **1,757**、断言 **2,998**、证据/span **397**；DB 大小 **15.9 MB** |
| 覆盖率 | **397/400 = 99.25%** 章节产出（3 个空章节见 §4） |
| 断言证据 | **2998/2998** 断言均带 evidence link（`assertions_without_evidence=0`） |
| 抽查 | `PROBE-01` → **PASS**（状态 DONE、预算记录、span/evidence 一致、无重复权威、无孤儿 active canonical） |
| run 状态 | `DONE`（`runtime.processing_run` kind=`model-probe`），可续跑（`checkpoint.json`） |

## 2. 技术结论（可行性级）

1. **全书分析在当前架构下可行**：400 章、约 110 万字符，单机隔离 PG + 现有 schema，46 分钟跑完；无需新 schema/依赖。
2. **成本可估算、可控**：约 **536k tokens / 400 章 ≈ 1,340 tokens/章**（含重试），硬预算 1.2M 有约 55% 余量；每章 1 次调用是主要成本/时延来源。
3. **断点/预算机制有效**：checkpoint 逐章落盘（含 tokens/失败），支持中断续跑；预算检查按批生效。
4. **抽取链路稳定**：397 次调用无 JSON 解析失败、无模型调用异常；抽取结果全部证据链接；去重后无重复 accepted 断言。
5. **性能**：`wiki.current_assertion`（2,998 行）查询 **≈6.3 ms**；DB 15.9 MB，规模无压力。
6. **失败模式集中在输入格式**，不是模型/流水线（见 §4）。

## 3. 抽取分布（描述性，非质量评测）

- 谓词：`possesses` 747、`is_a` 685、`located_at` 551、`mentioned_with` 517、`knows` 498；
- 模态：`world_fact` 2353、`character_belief` 588、`hypothesis` 48、`reader_claim` 9；
- 实体类型：`item` 433、`place` 194、`person` 149、`org` 92；
- 每章断言数：min 2 / max 17 / avg **7.55**（按 evidence 分组）；
- 说明：以上只说明"跑通且产出结构化数据"，**不代表抽取准确率**；未做人工金标准评测。

## 4. 失败与异常（如实记录）

| 章 | 现象 | 根因 | 处理 |
|---|---|---|---|
| 123 | empty-body（记录 2 次，源文件同号重复） | 源 TXT 章节格式异常：章节头后无正文/下一章头紧邻，解析为空 | 标记失败并跳过，不中断全书 |
| 124 | empty-body | 同上（源文件章节头与正文分离异常） | 同上 |

- 失败次数：3 条记录（对应 2 个唯一章号，其中 123 在源中重复出现）；**无模型调用失败/JSON 解析失败**。
- 因此全覆盖分母为 400，实际产出 397；若未来需要 100% 覆盖，应先清洗源 TXT（不改主方案，仅做输入预处理）。

## 5. 成本口径与未测量项

- **未测**：货币成本（依赖你的服务商账单与计价，不应由我虚构）；人工质量评测；RKS/防剧透（全书无 reveal 标注，未构造读者问题集）；并发上限/限流行为；更便宜的模型对照。
- **已测**：tokens、调用数、耗时、DB 大小、查询时延、证据链接完整性、重复/孤儿检查。
- 模型非确定性：同章多次抽取结果可能不同；本次为单次运行。

## 6. 对后续的建议（均未执行，需批准）

1. **输入预处理**：全书的章节清洗/空章修复（不影响主流水线，只影响输入质量）；
2. **质量评测**：用正式金标准/问题集（issue #1/#2）抽样评估实体/断言准确率，而非只看产出量；
3. **成本优化实验**：长章多段抽取 vs 单段截断、便宜模型 first-pass + 强模型复核（需批准依赖/预算）；
4. **RKS 全量实验**：补 reveal 标注或在抽样章节构造读者位置问题集；
5. **实体归一**：对 868 实体做别名/同名合并评估（当前依赖确定性去重，未做完整消歧）。

## 7. 可复现命令（摘要）

```powershell
# 隔离集群初始化并启动后
powershell -File scripts\harness\apply_migrations.ps1 -Database lg_probe
python src\loregraph\fullbook_probe.py --database lg_probe --workers 4 --batch-size 8 `
  --budget-tokens 1200000 --checkpoint artifacts\evidence\PROBE\checkpoint.json `
  --out artifacts\evidence\PROBE `
  --text "D:\loregraph-data\samples\魔女学院_第1-200章.txt" `
  --text "D:\loregraph-data\samples\魔女学院_第201-400章.txt"
psql ... -f tests\pg\PROBE-01.sql   # -> PROBE-01 PASS
```

> 附带修复：`scripts/harness/apply_migrations.ps1` 在**全新库**上会在 008_ledger 应用前尝试写台账而失败；已改为每步重新探测 ledger 存在后再记录（本实验必要修复，不改迁移语义）。
