# N8 发布准备与安全加固计划（ACTIVE）

> **AI 生成声明 / AI-Generated Notice：** 本文件由 AI 代理（DeepSeek Harness）在用户授权、评审与登记流程下生成或维护；可能存在未经人工逐字复核的内容。状态事实以 `PROJECT_STATE.md` 为准，决策效力以用户批准与 `DECISIONS.md` 为准；未经用户验收，不构成生产承诺。Content is AI-generated/assisted under user authorization; verify before production use.

| 项 | 值 |
|---|---|
| 目标 | 在不依赖网络/依赖安装的前提下，形成可离线复现、可安全检查、可备份恢复的发布基线 |
| 范围 | 离线运行包（脚本/迁移/文档）；密钥与原文隔离；备份/恢复演练；回滚步骤；验收证据 |
| 非范围 | 生产部署、远程发布、Docker、依赖安装、真实用户数据 |

## 1. 发布内容

- 运行所需：`migrations/001…007`、`scripts/harness/*.ps1`、`src/loregraph/*.py`、`src/README.md`；
- 文档：`README.md`、`docs/plans/*`、`docs/architecture/*`、`docs/decisions/ADR/*`；
- 数据/密钥：**不进入仓库**（`D:\loregraph-data`、`D:\loregraph-secrets` 保持工作区外）。

## 2. 安全检查

1. 密钥扫描：仓库内不得出现 `sk-...`、私钥、真实 DB 密码（`release_check.py`）；
2. 无 Git 远程、无 push；本地 tag 标识阶段（`n5-done`…`n9-done`）；
3. 外部数据存在性检查：`model.env`/`staging.env` 在工作区外；
4. Python 语法检查（仅标准库）。

## 3. 备份/恢复演练（隔离库）

`-Action n8`：初始化集群 → 建测试库 → 写入标记 → `pg_dump` → 新库恢复 → 校验标记 → 清理。

## 4. 回滚

- 数据：删除隔离数据目录（工作区外）即可；仓库内容由 Git 本地提交回退；
- 代码/文档：`git checkout <previous-tag>`（仅本地；不 push）；
- 密钥：轮换由用户负责，仓库不含密钥。

## 5. 验收标准

`-Action n8` exit 0（备份恢复校验 + release_check.ok=true）；证据 `artifacts/evidence/N8/`；Git 提交 + 标签 `n8-done`。
