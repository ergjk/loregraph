# docs/operations/ — 代理操作规范索引

| 项 | 值 |
|---|---|
| 用途 | 代理协作、交接、协议变更、门禁等**操作类**文档 |
| 权威 | 行为约束权威 = 根 `AGENTS.md`（自动注入）；本目录为其执行细则，不得冲突 |
| 状态 | 索引 + 交接模板 + 协议变更记录已建（S2）；门禁/权限矩阵待 Phase D/F |

## 1. 现有文档

| 文档 | 用途 | 状态 |
|---|---|---|
| [CONTEXT_HANDOFF.md](CONTEXT_HANDOFF.md) | 任务交接与上下文连续性模板（协议 §11 十二字段） | **已建** |
| [PROTOCOL_CHANGELOG.md](PROTOCOL_CHANGELOG.md) | `AGENTS.md` 版本与变更记录 | **已建** |

## 2. 计划文档

| 文档 | 用途 | 前置 |
|---|---|---|
| `QUALITY_GATES.md` | 门禁 A–E 与负向测试 | Phase F（AP-08/AP-09） |
| `PERMISSION_MATRIX.md` | 角色 × 操作权限矩阵 | Phase D（AP-05） |
| `TECHNICAL_RISK_REGISTER.md` | 活风险登记册（迁移 `N0_TECHNICAL_RISK_REGISTER.md`） | 首次提交 + AP-12 |
| `harness/` | Harness 证据/方案索引（审计、清点、协议对照；迁移计划） | 迁移冻结 |

## 3. 规则

- 不在本目录重复 `AGENTS.md` 全文；引用其章节号（A-xx/C-x）。
- 操作规范变更若影响行为/权限边界，须用户批准并同步 `PROTOCOL_CHANGELOG.md`。
- 证据仍落 `artifacts/evidence/`，不放本目录。
