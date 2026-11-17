# N9 验收报告 — N4→N8 阶段矩阵（2026-11-17）

> **AI 生成声明 / AI-Generated Notice：** 本文件由 AI 代理（DeepSeek Harness）在用户授权、评审与登记流程下生成或维护；可能存在未经人工逐字复核的内容。状态事实以 `PROJECT_STATE.md` 为准，决策效力以用户批准与 `DECISIONS.md` 为准；未经用户验收，不构成生产承诺。Content is AI-generated/assisted under user authorization; verify before production use.

| 项 | 值 |
|---|---|
| 结论 | **N4–N8 全部完成并各有本地 Git 提交/标签**；N9 验收材料已汇总；**N9 门禁通过（以本地/staging 级为准）** |
| 边界 | 无生产部署、无远程推送、无依赖安装、无 Docker；真实模型调用仅用融合/授权样本 |

## 阶段矩阵

| 阶段 | 结果 | 证据 | Git |
|---|---|---|---|
| N4 核心知识流水线 | 真实模型 4 章端到端 PASS（tokens=2595/实体 11/断言 19/快照 11） | `artifacts/evidence/PREPROD/MODEL_RUN_20261117.md` | `2785993` + N4 收口 |
| N5 增量/叙事/RKS | N5-01/02 PASS（RKS 边界/增量失效/冲突治理） | `artifacts/evidence/N5/NARRATIVE_RKS_20261117.md` | `74c3f49` + tag `n5-done` |
| N6 Wiki/产品化 | Wiki/时间线/图谱/搜索生成；防剧透位置 3=0、4=1；exit 0 | `artifacts/evidence/N6/WIKI_20261117.md`、`artifacts/wiki/` | `79ef535` + tag `n6-done` |
| N7 质量评测 | entity P=0.2727/R=1.0；assertion P=0.05/R=1.0；证据覆盖 1.0；RKS 泄漏率 `NOT_RUN`（含限制） | `artifacts/evidence/N7/` | `9111c69` + tag `n7-done` |
| N8 发布/安全 | 备份恢复通过；release_check `ok=true`；无远程/无密钥命中 | `artifacts/evidence/N8/` | N8 提交 + tag `n8-done` |
| N9 验收交付 | 本报告 + 运行/回滚手册（N8 计划 §4） | 本文件 | 最终提交 + tag `n9-done` |

## 未执行 / 限制（必须保留）

1. **生产环境测试未执行**；全部为本地隔离 PG + 融合/授权样本；
2. 质量指标基于**自建 3 实体/1 关系金标准**，不代表总体准确率；正式金标准/问题集/阈值需用户提供后重测（T-070）；
3. **RKS 泄漏率未评测**（缺问题集/揭示标注）；
4. staging 数据库未接入（凭据未提供）；真实模型仅发送融合/重命名样本；
5. 无依赖安装、无 Docker、无远程推送；密钥/原文均在工作区外、未入库。

## 复现入口

```text
powershell ... pg_local_acceptance.ps1 -Action n5   # N5
powershell ... pg_local_acceptance.ps1 -Action n6   # N6
powershell ... pg_local_acceptance.ps1 -Action n7   # N7（真实模型；需 model.env）
powershell ... pg_local_acceptance.ps1 -Action n8   # N8（备份恢复 + 安全扫描）
```
