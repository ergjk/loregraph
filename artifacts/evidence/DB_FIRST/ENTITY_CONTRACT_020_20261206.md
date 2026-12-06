# Entity 契约导出（迁移 020）— 2026-12-06

**授权：** 用户 m03151「需要授权的，你研究后可以直接执行」；仅本机隔离 PostgreSQL，不连生产/staging。
**范围：** 最小 Entity slice：`contract_id`/`work_id` + P1 导入绑定 + 只读导出；不做 Assertion 映射、实体消歧、自动接受。

## 1. 变更

- `migrations/020_entity_contract_work.sql`：
  - `knowledge.entity` 增 `contract_id`（`ent_`，唯一）与 `work_id`（FK → `source.novel.contract_id`）；
  - 迁移内为旧行生成稳定 `contract_id`；`BEFORE INSERT` 触发器补 ID；
  - 不自动回填 Work；无 Work 的旧实体保持 `work_id=NULL`，不导出。
- `src/loregraph/p1_import.py`：实体 INSERT 带 `work_id=:'work_contract'`，重复导入按 `(work,type,name)` 跳过。
- `src/loregraph/contract_export.py`：新增 `Entity` 查询；导出 12 类 / 未导出 4 类（Collection/Assertion/Event/ChangeCursor）；`status` 映射 candidate→candidate、accepted→approved、rejected/superseded→deprecated（rejected 过滤）。

## 2. 验证环境

- PostgreSQL 18.6，`127.0.0.1:55432`，隔离集群 `D:\loregraph-pg-acceptance\data`。
- 新库 `lg_p1_entity2`：001–020 `MIGRATIONS_OK`；fixture `tests/fixtures/p1_mini`（2 章 4 断言）。

## 3. 命令与结果

```text
# v1 import
{"status":"imported","entities":5,...,"work_id":"wrk_p1_mini_1be1dbe4",...}
IMP=0

# entity rows
ent_...|wrk_p1_mini_1be1dbe4|person|林舟|candidate
... 5 rows all candidate, work-bound

# v2 import (parent=v1)
{"status":"imported","version_no":2,...,"entities":5}
V2=0
psql -f tests/pg/P1-01_correction_alignment.sql
P1_ACCEPTANCE_OK ... alignment=... change=... rollback=...
P101=0

# export
python src/loregraph/contract_export.py export --database lg_p1_entity2 --out %TEMP%\entity_export2.jsonl
{"ok":true,"objects":30,"by_type":{"Work":1,"Document":1,"SourceVersion":2,"Chapter":4,"Span":8,"Evidence":8,"Entity":5,"Alignment":1},"unsupported":["Assertion","ChangeCursor","Collection","Event"]}
EXPORT=0
python src/loregraph/contract.py validate --jsonl ... 
{"ok":true,"checked":30,"errors":[]}
VALID=0

# P2-01 on lg_p1_align (no entities)
P2_EXPORT_OK objects=26 ...
P201=0
```

## 4. 测试

- `python -m unittest discover -s tests\unit -q` → **133 tests OK**（新增 `test_entity_is_exported`；`test_contract_export` 12 项）。
- P2-01 仍 26 对象（`lg_p1_align` 无 Entity，覆盖顺序校验）。
- P1-01 在带实体/020 的库上通过。

## 5. 限制

- 只做 Entity；Assertion 仍缺 `contract_id/work_id`，不导出。
- 未做实体接受/拒绝工作流；导出 candidate 仅表示候选知识，不是权威。
- 旧实体 `work_id` 不回填，无法证明归属就保持不导出。
- 未重跑完整 P2/P3 运行器/冷启动；未独立 QA；未生产/staging。
- 020 属 schema 变更；本证据仅覆盖隔离批准范围。

## 6. 回归（P2-02/P2-04）

- 在 `lg_p1_align` 上运行 `P2-02_api.ps1`：`P2_API_OK objects=8 pages=3 changes=2 contract=1.0.0`，exit 0；覆盖清单支持 `Entity`，未导出 4 类。
- `lg_final_e2e`/`lg_p1_20261203` 先应用 020（否则导出查询缺 `entity.contract_id`），再跑 `P2-04`：
  - `P2_04_CHANGESET_EXPORT_OK id=chg_bca9f9cb-c464-4229-8651-_0631fef0 seq=61 request=crq_58c123d6-b340-49f1-afdc-_5399bebf`
  - `P2_04_CLEANUP_OK requests=0 changesets=0`，exit 0。
- `python -m loregraph.acceptance_runner --suite p2p3` → **12/12 exit 0**。
- 注意：验收运行器不会自动应用 020；使用旧测试库前必须手工应用，否则 P2-04 会因缺少 `entity.contract_id` 失败。

## 7. 结论

`IMPLEMENTED + DB_ACCEPTED`（Entity slice，仅隔离库）；Assertion 导出仍 `BLOCKED`。
