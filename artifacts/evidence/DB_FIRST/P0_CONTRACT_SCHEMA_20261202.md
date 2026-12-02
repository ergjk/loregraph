# P0.1 契约 Schema 与校验器 — 证据

- **日期：** 2026-12-02
- **阶段：** DB-first P0.1（文档/本地工具；无 DDL、无迁移、无依赖、无真实库连接）
- **状态：** DONE（P0.1 工具层）；契约仍 DRAFT，待 G-04 用户确认与独立复核

## 1. 目标

把 v0.1.1 契约从文字变成可执行约束：JSON Schema 2020-12 + 标准库校验器 + 正反例测试，为后续 AP-07 迁移与 DB 约束提供可评审基线。不申请 AP-07、不建表、不安装依赖。

## 2. 产出

| 文件 | 说明 |
|---|---|
| `docs/contracts/KB_CONTRACT_SCHEMA.json` | 16 类对象 + Envelope；ID 前缀、时间戳、sha256、半开 span、枚举、引用、ChangeRequest 操作集 |
| `src/loregraph/contract.py` | 标准库校验器：Schema 子集（$ref/oneOf/required/pattern/enum/items 等）+ 领域规则（ID 前缀、span、quote_hash、accepted 证据、ChangeCursor seq/next_cursor） |
| `tests/fixtures/contracts/` | 3 个 envelope 样例（valid assertion/evidence、invalid accepted+pending） |
| `tests/unit/test_contract.py` | 13 项正向/负向测试 |
| `docs/contracts/KNOWLEDGE_CONTRACT.md` §5.2 | 运行方式与限制 |
| `docs/contracts/CONTRACT_V0_REVIEW.md` §5.1/§6 | 落地状态与冻结清单 |

## 3. 验证

环境：Windows，Python 3.14.0，工作目录 `D:\loregraph-next`；未连 PostgreSQL、未调用模型、未安装依赖。

```powershell
python -m unittest tests.unit.test_contract -v
python src/loregraph/contract.py validate tests/fixtures/contracts/valid_assertion.json
```

结果：`Ran 13 tests ... OK`，exit code 0（2026-12-02，VERIFIED）。覆盖：

- Schema 可加载；合法 Assertion/Evidence 通过；
- accepted Assertion + `evidence_status=pending` 被拒；
- 缺 quote、错 ID 前缀、倒序 span、quote_hash 不匹配、原文切片不匹配被拒；
- ChangeCursor 递增/next_cursor、空游标、accepted Interpretation 无证据被拒；
- CLI `validate` 正例 exit 0。

首轮 2 项失败：ChangeCursor 是值对象、无 `id`，领域检查误要求 `cur_` 前缀（错误：`[domain] ChangeCursor id must start with 'cur_', got None`）。修复：新增 `NO_ID_TYPES = {"ChangeCursor"}` 并在 `_check_envelope` 跳过 ID 检查；复跑全部通过。

## 4. 限制与未做

- 校验器只覆盖 schema 用到的 JSON Schema 子集，未用官方 meta-schema 校验 schema 自身；
- Unicode 列按 Python 码点（非 grapheme/字节），与部分前端/DB 函数可能不同；需在 T1 契约测试中固定；
- 未做 DB 约束、并发写入、引用完整性、迁移回滚；
- 未做独立复核（QA 未建立，G-09 未满足）；
- D-C01…D-C05 仍是 P0 工作假设，最终冻结需用户确认；
- 未提交 Git（需用户批准）。

## 5. 下一步

1. 用户确认 D-C01…D-C05 与 P0 路线图；
2. G-07 数据许可审计（首本书）；
3. 补 `KB_ACCEPTANCE_PLAN.md` T1–T8 的契约测试映射；
4. 评审 `DB_FIRST_MIGRATION_PLAN.md` M1 的 DDL 草案（仅文档，不执行）；
5. AP-07 批准后，在隔离 PG 集群建立 M1 并跑契约测试。
