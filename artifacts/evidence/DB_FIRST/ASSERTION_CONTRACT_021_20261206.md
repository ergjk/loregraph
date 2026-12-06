# Assertion 契约导出（迁移 021）— 2026-12-06

**授权：** 用户 m03151「需要授权的，你研究后可以直接执行」；仅本机隔离 PostgreSQL。
**范围：** 最小 Assertion slice：`contract_id/work_id` + P1 绑定 + 只读导出；仅导出“主语/宾语均唯一 resolved、证据 valid、单 Work”的行；不伪造绑定。Entity 必须为 accepted。

## 1. 变更

- `migrations/021_assertion_contract_work.sql`：
  - `knowledge.assertion` 增 `contract_id`（`asr_`，唯一）与 `work_id`（FK → `source.novel.contract_id`）；
  - 迁移内为旧行生成 `asr_`；按证据链回填 Work（仅恰好 1 个 Work）；
  - `BEFORE INSERT` 触发器补 ID。
- `src/loregraph/p1_import.py`：断言 INSERT 带 `work_id=:'work_contract'`。
- `src/loregraph/contract_export.py`：新增 Assertion 查询；导出 13 类 / 未导出 3 类（Collection/Event/ChangeCursor）。
  - 主语：`knowledge.entity` accepted 且名称/别名唯一；
  - 宾语：literal 非空，或 entity accepted 且唯一；
  - 证据：至少 1 条 valid 契约证据；只带 valid evidence；
  - status：candidate/accepted/superseded；rejected/invalidated 不导出。

## 2. 环境/命令

```text
新库 lg_assertion_export：001–021 MIGRATIONS_OK。
导入 tests/fixtures/p1_mini（v1）：4 assertions / 5 entities / 4 evidence / 4 spans。
UPDATE knowledge.entity SET status='accepted';  -- 5 accepted
export --database lg_assertion_export
{"ok":true,"objects":22,"by_type":{"Work":1,"Document":1,"SourceVersion":1,"Chapter":2,"Span":4,"Evidence":4,"Entity":5,"Assertion":4},"unsupported":["ChangeCursor","Collection","Event"]}
contract validate --jsonl → {"ok":true,"checked":22,"errors":[]}
```

- `lg_p1_align`（4 assertions / 0 entities）：Assertion 导出 0 行，P2-01 仍 **26 对象**，未回退。
- P2-02（020/021 后）：`P2_API_OK objects=8 pages=3 changes=2 contract=1.0.0`；`/coverage` 支持 13 类、未导出 3 类；`/objects?type=Assertion` 200，`Event` 501。
- P2/P3 运行器：**12/12 exit 0**。

## 3. 测试

- 全量单元测试 **134 tests OK**（新增 `test_assertion_is_exported`；`test_contract_export` 13 项）。
- P2-01 26 对象；P2-02 通过；P2/P3 12/12。

## 4. 限制

- 只导出 accepted 实体可解析的断言；candidate/rejected/歧义/跨 Work/无 valid 证据一律不导出。
- 实体接受是写操作，本切片仅用 SQL 在临时库演示，未做实体接受工作流/API。
- 旧断言若无单一 Work 或无可解析实体，保持不导出。
- 未重跑完整冷启动、M1–M6 down、独立 QA、生产/staging。
- 021 属 schema 变更，仅覆盖隔离库授权范围。

## 5. 结论

`IMPLEMENTED + DB_ACCEPTED`（Assertion slice，仅隔离库）；Event 仍 `BLOCKED`。
