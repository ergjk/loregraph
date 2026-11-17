# N4 证据 — 核心知识构建流水线端到端验收（合成样本，2026-11-17）

| 项 | 值 |
|---|---|
| 结论 | **N4 端到端流水线 PASS（exit 0）**：合成样本 → 章节/段落/span → 证据 → 实体/事件 → Assertion 候选 → 规则审核 → 权威 revision → 派生快照 |
| 性质 | N4 里程碑（**确定性 stub 抽取**；**非 LLM**；样本为项目自撰合成文本，非小说原文） |
| 环境 | 原生 PostgreSQL 18.6（无 Docker）；隔离集群；每轮独立库 `lg_n4_e2e`；结束清理 |
| 命令 | `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\harness\pg_local_acceptance.ps1 -Action n4-e2e` |
| 输出摘要 | `chapters=2 paragraphs=11 spans=11 evidence=11 events=11 characters=3 entities=3 assertions=10 candidates=10 decisions=10`；派生快照 current=1，items=3 |
| SQL 断言 | `N4-02 E2E OK`（章节/span/证据/事件/实体/断言/候选/决策/权威/证据链接/派生清单一致；无无证据断言） |
| 边界 | 无依赖安装、无 Docker、无外部模型、无网络；未处理任何未授权小说原文；系统服务保持 Stopped/Disabled |

## 实现说明

- `src/loregraph/pipeline.py`：仅标准库 + 本机 `psql`；确定性规则（句中出现角色名 → `mentioned_with` 断言；谓词来自已批准 Blueprint `bp-core:1`；证据链接必须存在）。
- 审核：规则引擎 `rule:stub-v1` 仅对"已批准谓词 + 证据链接"自动 accept，写 ReviewDecision + canonical revision（可解释/可审计/可回滚）；这是 D-04 的**确定性规则占位**，真实自动通过策略仍待 D-04 细化。
- 派生：调用 `derived.lg_publish_snapshot` 生成 current 快照（3 个实体条目），单快照原子发布。
- `tests/data/sample_story.txt`：项目自撰合成样本（2 章 11 段，3 角色）。

## 已知限制 / 未完成

1. **非真实抽取**：stub 规则只做"角色名出现"级抽取；真实 LLM 抽取/实体解析需 **D-10 + 外部模型处理批准**（当前禁止），不属于 N4 本轮可验收范围。
2. 未实现切分算法（按段落切分）与 Blueprint 驱动的谓词校验矩阵；真实切分/章节结构需样本与模型。
3. 未做去重/实体消歧、冲突检测、增量更新联动（N4 后续迭代 + N2-07 设计）。
4. Token 预算未产生实际调用（无模型调用），TC 条款由设计文档覆盖，实测待模型接入。
5. 未做性能/规模测试；10 断言仅验证链路正确性。

## 结论

- **N4 核心流水线骨架与端到端验收（合成样本）通过**；为"真实抽取"保留了明确的批准门槛（D-10/外部模型），不越权。
