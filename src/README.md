# src/ — LoreGraph Next 工程骨架（N3）

> **AI 生成声明 / AI-Generated Notice：** 本文件由 AI 代理（DeepSeek Harness）在用户授权、评审与登记流程下生成或维护；可能存在未经人工逐字复核的内容。状态事实以 `PROJECT_STATE.md` 为准，决策效力以用户批准与 `DECISIONS.md` 为准；未经用户验收，不构成生产承诺。Content is AI-generated/assisted under user authorization; verify before production use.

| 项 | 值 |
|---|---|
| 状态 | **N3 工程骨架（DRAFT/IMPLEMENTED 骨架层）**；不含产品业务代码；技术栈选型 D-10 未最终裁决 |
| 约束 | 不安装依赖（N3 优先仅用本机已装工具）；无 Docker；真实 PostgreSQL 验收（D-05） |
| 当前实现方式 | **运行时状态机与验收以 SQL/PLpgSQL（迁移）+ PowerShell harness 实现**，不依赖 Python 第三方包；应用层代码在 D-10 与依赖安装获批后补充 |

## 1. 目录规划

```text
src/
├─ README.md                  # 本文件
├─ loregrap/                  # （待 D-10/依赖批准后创建）应用层包
├─ migrations/                # 逻辑→物理 schema 迁移（随 N3 落地）
└─ tests/                     # 验收/回归测试（当前在仓库根 migrations/、tests/）
```

> 本仓库当前将迁移与测试放在**根级** `migrations/`、`tests/`（与 `src/` 平级），便于 harness 直接调用；`src/` 仅保留应用层占位说明。

## 2. 与 N2 架构的对应

| N2 设计 | N3 落地（当前） |
|---|---|
| `SYSTEM_ARCHITECTURE.md` §3 状态机 | `migrations/001_runtime.sql` + `002_runtime_functions.sql`（run/job/lease/checkpoint/预算/未知结果） |
| `DATA_ARCHITECTURE.md` runtime schema（逻辑） | `migrations/001_runtime.sql`（真实 PG DDL，仅 runtime 域；不涉及产品知识表） |
| PG-01…PG-12 验收 | `scripts/harness/pg_local_acceptance.ps1` + 后续场景脚本；证据落 `artifacts/evidence/N3-PG/` |

## 3. 状态与边界

- 当前**只建运行时骨架**（run/job/lease/checkpoint/budget/unknown_result/token_usage），不建产品知识表（N3 早期阶段；N4 起按数据架构逐步迁移）。
- 不安装任何包/服务；不连外部/生产库；仅本机原生 PostgreSQL 18.6 隔离实例（工作区外数据目录、localhost、非默认端口）。
- 未执行 PG-01…12 前不得声称 `DB_ACCEPTED`。
