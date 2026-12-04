# QA_API_BINDING_20261204 — Assertion/Entity 绑定与只读 API 独立 QA

- **角色：** 独立只读 QA（本会话 fresh 启动，未参与实现）
- **工作目录：** `D:\loregraph-next`
- **任务日期：** 2026-12-04（实测跨至 2026-12-05 00:06 +08:00）
- **授权写入：** 仅本文件 `artifacts/evidence/DB_FIRST/QA_API_BINDING_20261204.md`
- **禁止项（已遵守）：** 未修改代码/文档/状态；未 `git commit/push`；未连接生产/staging；未打印数据库密码
- **环境：** Windows / PowerShell 5.1；Python 3.14.4；PostgreSQL 18（psql 18.4，服务器 127.0.0.1:55432）；API 仅绑定 loopback
- **数据库：** `lg_p1_align`（隔离验收库）；对照 `lg_p1_20261203`

## 0. 快照与裁决

**实测快照：**

| 时点 | HEAD | 说明 |
|---|---|---|
| QA 开工 | `ad56bd9` | 用户指定基线；`git status` clean |
| 测试/harness 最终复测 | `3694d57` | clean；110 tests、391/398 |
| 文档/API 最终取样 | `1e8703d`（2026-12-05 00:05:02） | clean；`origin/main` 同 `1e8703d`；之后未再复核 |

QA 期间 parent 并行提交，HEAD 从 `ad56bd9` 前进到 `1e8703d`（10 个提交：`0d5a74c`、`ee35d84`、`21e7a99`、`1408e50`、`6d011f7`、`1e2fb33`、`3694d57`、`9c9bc5c`、`1e8703d` 等）。`git diff ad56bd9..1e8703d` 显示：`src/loregraph/assertion_binding.py` 与 `docs/plans/ASSERTION_ENTITY_BINDING_PLAN.md` 均未改；`contract_api.py` 仅新增 `/health` 的 `token_required` 一行。因此下文对这两个文件的审查结论对初始基线仍有效。

**裁决：`PASS WITH ISSUES`**

- **0 Critical / 0 High / 1 Medium / 9 Low / 4 Info**
- 只读 SQL、API 只读语义、`/metrics` 锁、未知 type 400 / 已知未导出 501、`/changes` 正常游标、109→110 单测均实测通过。
- 无阻塞性缺陷；Medium 为状态文档自相矛盾/陈旧，Low 为边界输入、token 健壮性、reasons 语义与文档计数问题。建议在下次状态提交前修复 Medium/Low 中可低成本项。

---

## 1. 任务 1–2：单测与 harness 结果

| 检查 | 命令 | 快照 | 实际结果 | 退出码 |
|---|---|---|---|---|
| 单元测试（初始） | `python -m unittest discover -s tests\unit -q` | `ad56bd9` | `Ran 109 tests in 1.188s`，`OK` | `0` |
| 单元测试（最终） | 同上 | `3694d57`（clean） | `Ran 110 tests in 1.194s`，`OK` | `0` |
| 文件哈希（初始） | `python scripts\harness\check_file_hashes.py --check` | `ad56bd9` | `rows=319 mismatches=0 missing=0` | `0` |
| 文件哈希（最终） | 同上 | `3694d57` | `rows=320 mismatches=0 missing=0 unhashed=71` | `0` |
| 预提交门禁（初始） | `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\harness\precommit_check.ps1` | `ad56bd9` | `registered=390 disk=397`（expected diff 7）；`ai-declaration` OK；`release_check` exit 0；`compileall` exit 0；`git dirty entries: 0`；`PRECOMMIT_OK` | `0` |
| 预提交门禁（最终） | 同上 | `3694d57` | `registered=391 disk=398`（expected diff 7）；其余同上；`PRECOMMIT_OK` | `0` |

**工作区影响：** 上述命令均未弄脏工作区；最终 `git status --porcelain` 计数为 0。`check_file_hashes` 从 `319` 到 `320`、precommit 从 `390/397` 到 `391/398`，对应 QA 期间 parent 新增的 `COLD_CLONE_110_20261205.md` 等受管文件，以及脚本在 `21e7a99` 增加的 `unhashed` 可见性；两次快照不是同一脚本版本的完全同口径对比。

**补充：**
- 初始单测 stderr 出现 `ResourceWarning: unclosed file`，定位 `tests/unit/test_probe_browser.py:57`（`page = open(out, encoding="utf-8").read()`）；非测试失败，未阻断 `OK`。
- 最终单测的 `110` 是权威本次计数；**不是**背景所述的 109。初始基线 `ad56bd9` 确为 109。
- `check_file_hashes.py` 的语义（读 `scripts/harness/check_file_hashes.py:63-70`）：`rows=320` 表示有完整 64-hex SHA 的行，`unhashed=71` 表示有路径但无哈希的行；`320 + 71 = 391`。默认 `--check` 在无 `--require-all` 时不因 `unhashed` 失败；本次**未运行** `--require-all`。

---

## 2. 任务 4：API 实测矩阵

**启动方式：** 隔离库 `lg_p1_align`；`PGPASSWORD` 从 `D:\loregraph-pg-acceptance\pw.txt` 读取（未打印）；`python -m loregraph.contract_api --database lg_p1_align --host 127.0.0.1 --port 8795`。另用 8792 测 token-file、8794 测并发。所有服务已停止。

| 请求 | 状态 | 实际关键 JSON / 结果 | 判定 |
|---|---:|---|---|
| `GET /health` | 200 | `{"ok":true,"contract_version":"1.0.0","database":"lg_p1_align","schema_version":"019","read_only":true,"token_required":false}` | 通过 |
| `GET /coverage` | 200 | `supported` 11 类；`unsupported` 5 类：`Collection`、`Entity`、`Assertion`、`Event`、`ChangeCursor` | 通过 |
| `GET /readiness` | 200 | `{"ok":false,...,"assertions_total":4,"subject_resolved":0,"literal_objects":2,"entity_objects_resolved":0,"with_evidence":4,"exportable":0,"blocked":4,"reasons":["subject not in knowledge.entity","object entity not in knowledge.entity"]}` | 通过；blocked 符合数据 |
| `GET /objects?type=Work&limit=2` | 200 | 1 项 `wrk_p1_mini_1be1dbe4`；`next_cursor:null` | 通过 |
| `GET /objects?type=Work&limit=1` | 200 | 1 项；`next_cursor:null` | 通过 |
| `GET /objects?type=Assertion` | 501 | `knowledge.assertion has no contract_id/work_id and text subject/object cannot be mapped` | 通过（已知未导出） |
| `GET /objects?type=Entity` | 501 | `knowledge.entity is empty and entity resolution is not implemented` | 通过（已知未导出） |
| `GET /objects?type=Bogus` | 400 | `unknown object type` | 通过（未知 type） |
| `GET /objects?type=Work&limit=0` | 400 | `limit must be between 1 and 200` | 通过 |
| `GET /objects?type=Work&cursor=!!!` | 400 | `invalid cursor` | 通过 |
| `GET /objects/wrk_p1_mini_1be1dbe4` | 200 | 单对象 | 通过 |
| `GET /objects/nope` | 404 | `object not found` | 通过 |
| `POST /objects` | 405 | `read-only API` | 通过 |
| `GET /review/assertions?limit=1` | 200 | `total:4, queued:4, rows:1`；`counts.total:4`、`with_evidence:4`、`work_bound:4`、`subject_missing:4`、`object_literal:2`、`object_missing:2`、`fully_bound:0`；`blockers:{subject_missing:4,object_missing:2}` | 通过；计数与 `assertion_binding` 一致 |
| `GET /review/assertions?limit=0` | 400 | `limit must be between 1 and 500` | 通过 |
| `GET /review/entities?limit=2` | 200 | `total:4, queued:4` | 通过；注意 `knowledge.entity` 实际 0 行，这是按名称的复核队列 |
| `GET /changes?since=0&limit=2` | 200 | `cursor:0`；`changes` 为 `seq:1`、`seq:2` 两条 `source_version`；`next_cursor:2` | 通过 |
| `GET /changes?since=1&limit=1` | 200 | `seq:2`；`next_cursor:2` | 通过（游标稳定） |
| `GET /changes?since=-1` | 400 | `since must be >= 0` | 通过 |
| `GET /changes?limit=1001` | 400 | `limit must be between 1 and 1000` | 通过 |
| `GET /changes?since=99999999999999999999` | **503** | `psql failed (1): ERROR: function contract.read_changes(numeric, integer) does not exist` | **失败**：应为 400；见 L-1 |
| `GET /metrics` | 200 | `requests_total:9`；`by_status:{"200":6,"501":2,"400":1}`；`by_path` 合计 9；`uptime_seconds:5.151` | 通过 |
| `GET /quality`（ad56bd9 采样） | 200 | `ok:true`、`gate_exit:0`、`warnings:3`、`critical:0` | 通过 |
| `GET /schema`（ad56bd9 采样） | 200 | `$id:kb-contract-1.0.0.json` | 通过 |

**分页：** `GET /objects?limit=5` 连续 5 页，共 25 项，全部唯一且按 `(type,id)` 有序；`Evidence` 每页 3 条，`next_cursor` 可用。全量分布：`Span 8 / Evidence 8 / Chapter 4 / SourceVersion 2 / Work 1 / Document 1 / Alignment 1`。与 `contract.export_all` 一致。

**并发与 `/metrics`：** 20 线程并发 60 个 `/health`，60 个均 200；并发前后 `/metrics` 的 `requests_total` 为 13→74，增量 61（60 个 `/health` + 前一次 `/metrics` 自身），无丢失计数。`ThreadingHTTPServer`（`contract_api.py:378`）下 `Metrics` 的 `Lock`（`:126-150`）实测有效。

**Token-file 实测（8792）：**

| 场景 | 结果 |
|---|---|
| `/health` 无 Authorization | 200（公开） |
| `/coverage` 无 Authorization | 401 |
| `/coverage` 错误 token | 401 |
| `/coverage` 正确 token | 200 |
| `/review/assertions?limit=1`、`/metrics`、`/changes` 正确 token | 200 |
| `/objects?type=Assertion` 正确 token | 501（鉴权通过后仍为已知未导出） |
| token 是否出现在 stderr | 否 |
| 缺失 token 文件 | 退出 2，`token file not found` |
| 首行为空、第二行有 token | 退出 2，`token file is empty`（只读第一行，不是第一个非空行） |
| 非 ASCII token 文件 | 服务启动成功；无 auth 与带 auth 请求均 **500** `{"ok":false,"error":"internal error: TypeError"}` |

**关键 JSON 摘录：**

```json
// /review/assertions?limit=1
{"ok":true,"total":4,"queued":4,"rows":[{"assertion_id":"20041db9-...","state":"candidate","subject_ref":"林舟","object_kind":"entity","object_ref":"旧书店","evidence_count":2,"work_ids":["p1_mini"],"reasons":["subject_missing","object_missing"]}],"counts":{"total":4,"with_evidence":4,"work_bound":4,"multi_work":0,"no_work":0,"subject_resolved":0,"subject_ambiguous":0,"subject_missing":4,"object_literal":2,"object_resolved":0,"object_ambiguous":0,"object_missing":2,"fully_bound":0},"accepted":{"total":0,"fully_bound":0},"blockers":{"subject_missing":4,"object_missing":2}}
```

```json
// /changes?since=0&limit=2
{"ok":true,"cursor":0,"changes":[{"seq":1,"kind":"source_version","id":"ver_p1_minisha25683357202a53_8966bf2d"},{"seq":2,"kind":"source_version","id":"ver_p1_minisha2564384b60eedd_f76452f9"}],"next_cursor":2}
```

```json
// /metrics
{"ok":true,"requests_total":9,"by_status":{"200":6,"501":2,"400":1},"by_path":{"/health":1,"/coverage":1,"/readiness":1,"/objects":3,"/review/assertions":1,"/changes":1,"/metrics":1},"uptime_seconds":5.151}
```

**边界一致性：** `/objects?type=Assertion&limit=abc` 返回 501（先判 type，再解析 limit）；未知 `type=work` 返回 400（大小写敏感）；`/changes?since=abc` 返回 400；`/changes?limit=0` 返回 400。未知 type 400 / 已知未导出 501 的规则一致；仅“已知未导出”在非法 limit 下仍优先 501，符合当前“type 先行”实现，但与“参数校验优先”的直觉不同，属可接受策略，不是错误。

---

## 3. 任务 3：代码只读审查

### 3.1 `src/loregraph/assertion_binding.py`

- **只读性：通过。** `_SQL`（`assertion_binding.py:27-76`）全部为 `SELECT`/CTE，无 `INSERT/UPDATE/DELETE/DDL`；通过 `psql` 执行查询，不写库。CLI `--details` 只打印，不落盘。
- **reasons 逻辑：** `_reasons`（`:79-111`）按 `work_ok`、`subject_n`、`object_kind/object_match`、`evidence_count` 生成；`fully_bound` 仅在 reasons 为空时为真。逻辑与“所有条件满足才 bound”一致。
- **问题 L-3：** DB 约束允许 `object_kind='event'`，但 `_reasons` 仅把 `literal`、`entity` 视为可解析；`event` 落入 `else` 的 `object_missing`（`:98-108`）。计划 §2 明确不覆盖 event，因此事件宾语应报 `object_kind_unsupported` 或类似原因，而不是“对象缺失”。当前两库 event 宾语均为 0，未造成实际计数错误。
- **问题 L-4：** `kind == "literal"` 时无条件 `object_ok = True`（`:99-100`），不检查 `object_ref` 是否为空；若存在 `object_kind='literal' AND object_ref IS NULL/''`，会被误判为可绑定。当前两库该类行数为 0；契约 `LiteralRef.value` 有 `minLength:1`。
- **L-5 相关：** `work_ids` 来自 `d.work_id`（`:141-146`），是内部 `novel_id`（如 `p1_mini`），不是契约 `wrk_...`；且 subject/object 的 entity 匹配只按 `canonical_name`/alias，无 work 过滤。计划 §4 要求“实体已 bound 且同 work”，当前分析是名称级诊断，不应直接当作绑定通过。`knowledge.entity` 为 0，故未在数据上暴露。
- `details` 仅在 `with_details and not fully_bound` 时填充（`:172-182`），因此 `/review/assertions` 的 `queued` 是 blocked 行数，不是 `state='candidate'` 计数。

### 3.2 `src/loregraph/contract_api.py`

- **只读 API：通过。** 仅暴露 GET 读路径；`POST /objects` 实测 405；无写 SQL。
- **`/objects` 400/501：通过。** `_objects`（`:309-332`）先校验 type：未知 → `ValueError` → 400；`UNSUPPORTED_TYPES` → 501；随后才解析 `limit`/`cursor`。因此已知未导出类型即使 `limit` 非法也返回 501，属“type 先行”策略。
- **`/review/assertions`：通过（无错误计数/无契约 ID 泄露）。** `:296-307` 调 `assertion_binding_report(with_details=True)`，`total=counts.total`、`queued=len(details)`、`rows=details[:limit]`；`limit` 只截断 rows，不影响 total/queued。返回的 `assertion_id` 是 legacy UUID，`subject_ref`/`object_ref` 是原文/名称，`work_ids` 是内部 novel_id；这是复核队列设计所需，且 API 默认仅 loopback、文档声明不公开。未发现 token、entity/contract ID 或跨库数据泄漏。`queued` 命名易被误解为 candidate 数，但文档已写“blocked rows”。
- **`/metrics` 线程安全：通过。** `Metrics` 的 `record`/`snapshot` 均持 `threading.Lock`（`:126-150`）；60 并发请求计数无丢失。`_send` 在发送前记录（`:161-173`），`/metrics` 计数包含自身，已实测 61 增量与之一致。
- **`/changes` 游标：正常路径通过。** `since=0→next=1`、`since=1→next=2`；按 `seq` 升序；`since`/`limit` 校验 400。`since` 用 `int()` 后以 f-string 嵌入 SQL（`:344-354`），已校验非负，正常输入无注入。**L-1：** 超大 `since` 未被范围限制，PostgreSQL 将其解析为 `numeric`，与 `bigint` 函数签名不匹配，抛 `ExportError` → 503，且响应体带 psql 错误文本；应为 400。
- **token-file：L-2/L-6。** `read_token_file`（`:357-365`）只读第一行并 `strip`；首行空即 `ValueError`；不是“第一个非空行”。`_authorized`（`:178-183`）用 `hmac.compare_digest`；token 非 ASCII 时 Python 抛 `TypeError`，`do_GET` 未捕获，所有非 `/health` 请求 500。`--token ""` 会让 `if not token: return True` 静默关闭鉴权（代码级 Info）。token 不出现在日志/响应中。
- **绑定关系：** `assertion_binding` 仅被 CLI/QA 调用，API 的 `/review/assertions` 也调用它；未发现 API 触发写库或迁移。

---

## 4. 任务 5：计划文档一致性

**结论：计划整体诚实，未发现“已执行/已验收”的夸大；但存在“迁移后目标”与“当前实现”的边界，以及 work_id/同 work 语义未定义。**

| 计划声明 | 实测/代码 | 结论 |
|---|---|---|
| `ASSERTION_ENTITY_BINDING_PLAN.md` 为 DESIGN ONLY，迁移 020 未执行 | `migrations/` 无 `020*` 文件；`information_schema` 中 `knowledge.assertion/entity` 无 `contract_id/work_id/binding_status/subject_entity_id/object_entity_id` 列 | 一致（未执行、未改 schema） |
| §1 表：`lg_p1_align` total4/with_evidence4/work_bound4/subject_resolved0/fully_bound0 | `assertion_binding.py --json` 实测完全一致 | 一致 |
| §1 表：`lg_p1_20261203` total81/with_evidence4/work_bound4/subject_resolved0/fully_bound0 | 实测完全一致；另有 `no_work77`、`object_missing40` | 一致 |
| line 12：entity 表当前为空 | `knowledge.entity` 0 行、`entity_alias` 0 行 | 一致 |
| line 23：当前不能导出 Entity/Assertion | `/objects?type=Entity/Assertion` 均 501；`/coverage` unsupported 含两者 | 一致 |
| §3.2 line 67：给 assertion 加 `work_id`，`work_id → source.novel(novel_id)` | 无该列；`source.novel.novel_id=p1_mini`，契约 Work ID 为 `wrk_p1_mini_1be1dbe4`；计划未定义导出时如何转契约 ID | **无法验证/有缺口**（L-5） |
| §4 line 89-94：按 evidence→version→document 唯一 work；实体必须已 bound 且同 work | 分析 SQL 的 entity 名称匹配无 work 过滤；实体表为空，未在数据上触发 | **实现仅名称级，不能等同于绑定**（L-5） |
| §5 line 100-105：迁移后 `/coverage` 支持 13 类（Collection/Event/ChangeCursor 仍未导出） | 当前 supported 11、unsupported 5；11+Entity+Assertion=13，符合未来目标 | 未来目标，非当前声明；当前无法验证 |
| §5 line 104：`/readiness` 增加 entity/assertion bound/unbound 计数 | 当前 `/readiness` 只有 assertion 级 `exportable/blocked`，无 entity counts | 未来目标；当前无法验证 |
| §5 line 105：`/review/assertions` reasons 与迁移一致 | 当前 reasons 来自绑定分析（`subject_missing`/`object_missing` 等），尚无迁移后 reason 码 | 未来目标；当前无法验证 |
| §7 风险：无实体金标准、同名/跨类型/跨作品、迁移不可逆、需 AP-07 | 与当前“entities=0、无迁移、无生产连接”一致 | 一致 |

**无法验证/需补充的声明：**
1. 迁移 020 的 SQL、回填算法、回滚与幂等性——文件不存在，无法审。
2. `/readiness` 的 entity/assertion bound/unbound 字段——当前 API 无此字段。
3. 13 类覆盖——依赖 Entity/Assertion 契约导出，当前 blocked。
4. “实体必须同 work”在分析中的实现——SQL 无 work 过滤，实体为空无法行为验证。
5. `work_id` 从 `p1_mini` 到 `wrk_...` 的导出映射——计划未定义。

---

## 5. 任务 6：PROJECT_STATE / FILE_MAP / README 一致性

**实测基线（截至 2026-12-05 00:05:58，HEAD `1e8703d`，clean）：**
- 单测 **110**（`3694d57` 实测）；受管登记 **391**、磁盘 **398**（precommit）。
- `git rev-parse --short HEAD` = `1e8703d`；`origin/main` = `1e8703d`。
- `PROJECT_STATE.md` 实测 SHA256 `1E8559241EBFE39E5A81CB16509A706A475BEF94A13DDFC33E3DF581E06DF0BD`，67,183 B / 421 行。

| 文档/位置 | 声明 | 实测 | 结论 |
|---|---|---|---|
| `PROJECT_STATE.md:7` | 全量 110 tests；登记 391/398；HEAD 见 §2 | 110、391/398 正确；HEAD 动态 | 基本正确 |
| `PROJECT_STATE.md:24` | 登记 391/398；origin 以 `git ls-remote` 为准 | 391/398、origin 动态均正确 | 正确 |
| `PROJECT_STATE.md:25` | 110 tests | 110 | 正确 |
| `PROJECT_STATE.md:36` | HEAD 以 `git rev-parse` 为准（不固化） | 与实测方法一致 | 正确 |
| `PROJECT_STATE.md:37` | 登记 **390**、磁盘 **397**；origin 已同步至 `21e7a99` | 391/398；origin=`1e8703d` | **陈旧/矛盾**（M-1） |
| `PROJECT_STATE.md:282-283` | 109 tests | 110 | **陈旧**（M-1） |
| `FILE_MAP.md:455` | 登记 391；磁盘 398 = 登记 **385** + 7 | 385+7=392；391+7=398 | **算术错误/自相矛盾**（L-7） |
| `README.md:47` | 实测 391 个受管文件、磁盘 398 | 391/398 | 正确 |
| `README.md:286` | PROJECT_STATE SHA256=`133339...`（64,809 B / 407 行） | `1E855...` / 67,183 B / 421 行 | **陈旧**（L-8） |
| `README.md` 测试数 | 无具体数字 | 110 | 无冲突 |
| `docs/operations/CONTRACT_API.md:24,54,60` | `/review/assertions` 只返回 blocked rows；未导出 5 类；未知 400/已知未导出 501 | 实测一致 | 正确 |

**HEAD 说明：** 用户指定 HEAD 应为 `ad56bd9`；QA 开工时确实如此，但 parent 在 QA 期间提交到 `1e8703d`。`assertion_binding.py` 与计划未变，`contract_api.py` 仅 `/health` 加 `token_required` 一行，故审查结论仍适用。报告不把 `1e8703d` 冒充为 `ad56bd9`；若后续提交修复了 M-1/L-7/L-8，以最新提交为准。

---

## 6. 发现表

| 严重级别 | 位置 | 问题 | 证据（命令/输出） | 建议 |
|---|---|---|---|---|
| **Medium** | `PROJECT_STATE.md:37`、`:282-283`（对照 `:7/:24/:25`） | 权威状态文档自相矛盾且陈旧：同文写 110 tests 与 109 tests；写 391/398 与 390/397；§2 写 origin `21e7a99`，实际 `1e8703d` | `python -m unittest ...` → `Ran 110`；`precommit_check.ps1` → `registered=391 disk=398`；`git rev-parse --short HEAD`=`1e8703d`；`git rev-parse --short origin/main`=`1e8703d`；文档行原文见 §5 | 一次性校正 §2/§9.1；HEAD 一律写“以 `git rev-parse` 为准”，不固化 origin 哈希；提交前跑 `precommit` 对齐计数 |
| **Low** | `src/loregraph/contract_api.py:344-354` | `/changes?since` 仅校验 `>=0`，超大整数触发 PostgreSQL 函数重载不匹配 → **503**，且响应体含 psql 错误；应为 400 | `GET /changes?since=99999999999999999999` → 503，`ERROR: function contract.read_changes(numeric, integer) does not exist` | 解析后加 `since <= 2**63-1` 校验并返回 400；错误体不回传 SQL/psql 细节 |
| **Low** | `src/loregraph/contract_api.py:178-183`、`:357-365` | 非 ASCII token 使 `hmac.compare_digest` 抛 `TypeError`，所有非 `/health` 请求 500 | 非 ASCII token 文件启动成功；`/coverage` 无 auth/带 auth 均 500 `internal error: TypeError` | 加载时校验 `token.isascii()`，非 ASCII 直接 `parser.error` 退出 2；补充单测 |
| **Low** | `src/loregraph/assertion_binding.py:98-108` | DB 允许 `object_kind='event'`，但 reasons 把 event 归为 `object_missing`；计划明确不覆盖 event | 两个库 event 宾语均为 0；`_reasons` 的 `else` 分支对 event 生成 `object_missing`；DB CHECK 含 `event` | 增加 `object_unsupported`/`event_unsupported` reason（或迁移前显式拒绝 event），并加 event 行测试 |
| **Low** | `src/loregraph/assertion_binding.py:99-100` | `literal` 宾语无条件 `object_ok=True`，`object_ref` 为 NULL/空时仍可能判可绑定 | 当前两库 literal 行 object_ref 非空（2 行）；契约 `LiteralRef.value` `minLength:1`；代码不检查空 | literal 要求 `object_ref` 非空且长度>0，否则 `object_missing`/`invalid_literal`；加 NULL/空串测试 |
| **Low** | `src/loregraph/assertion_binding.py:141-146`；`docs/plans/ASSERTION_ENTITY_BINDING_PLAN.md:67,89-94` | `work_ids` 存内部 `novel_id`（`p1_mini`），契约要求 `wrk_...`；计划未定义导出映射；分析按名称全局匹配、无 same-work 过滤，不能等同于计划 §4 的绑定 | `/review/assertions` 返回 `work_ids:["p1_mini"]`；`source.novel` 的 `contract_id=wrk_p1_mini_1be1dbe4`；SQL subj/obj CTE 无 work 条件 | 在计划中明确 `novel_id→wrk_` 映射与同 work 过滤；在实体非空前不要把 `subject_resolved/object_resolved` 当作绑定通过 |
| **Low** | `tests/unit/test_contract_api.py:82` | 测试名 `test_reads_first_nonempty_line` 与实现“只读第一行”不符；首行空会拒绝 | 测试内容仅 `"secret-token\nignored\n"`；首行空文件实测退出 2 `token file is empty`；实现 `:357-365` 用 `splitlines()[0]` | 改名为 `test_reads_first_line_and_rejects_empty`，或实现“跳过空行”并补首行空/全空测试，二者取一并文档化 |
| **Low** | `FILE_MAP.md:455` | 算术错误：`385 + 7 = 392`，非 398；且同行“登记 391”与“登记 385”矛盾 | 行原文见 §5；precommit 实际 `registered=391 disk=398`（diff 7） | 改为 `391 + 7 = 398`，并说明 7 份未登记 TECH-AUDIT 材料 |
| **Low** | `README.md:286` | PROJECT_STATE 的 SHA256/大小/行数陈旧（64,809 B/407 行 vs 67,183 B/421 行） | `Get-FileHash PROJECT_STATE.md -Algorithm SHA256` = `1E855...`；`(Get-Content).Count=421`；`Length=67183` | 更新哈希/大小/行数，或改为“见文件”/脚本生成，避免手工登记漂移 |
| **Low** | `scripts/harness/check_file_hashes.py` 默认 `--check` | 默认只审 320/391 行；`unhashed=71` 时仍退出 0；`--require-all` 未纳入 precommit | 最终 `rows=320 mismatches=0 missing=0 unhashed=71`，exit 0；precommit 未跑 `--require-all` | 明确策略：要么把 71 行登记/豁免并记录原因，要么在门禁跑 `--require-all`；保留 `unhashed` 可见性 |
| **Info** | 全仓/QA 过程 | QA 期间 HEAD 从 `ad56bd9` 前进到 `1e8703d`（10 个提交），单测 109→110；报告为移动快照 | `git log --oneline ad56bd9..1e8703d`；`assertion_binding.py`/计划 diff 为空；`contract_api.py` 仅 `/health` 一行 | 将本报告绑定到快照（start `ad56bd9`、final `1e8703d`）；后续以最新提交复跑差异项 |
| **Info** | `src/loregraph/contract_api.py:296-307` | `/review/assertions` 暴露 legacy UUID、`subject_ref`/`object_ref` 原文与内部 `novel_id`；默认无 token 时仅 loopback 保护；`queued` 是 blocked 行数而非 candidate 数 | 实测 rows 字段；`/health token_required:false`；docs 写 blocked rows；未出现契约/实体 ID 或 token | 保持 loopback/文档声明；若未来对外，需鉴权+脱敏；将 `queued` 文档化为“blocked queue size” |
| **Info** | `docs/plans/ASSERTION_ENTITY_BINDING_PLAN.md:100-105` | 计划 §5 的 13 类、`/readiness` entity/assertion counts、迁移后 reasons 是未来目标；当前 11 类/readiness 无 entity counts，不是当前缺陷 | 当前 `/coverage` 11+5；`/readiness` 仅 assertion 级；计划标题 DESIGN ONLY | 在计划中把“目标态”与“当前态”列成两列，避免读者把 §5 当作已实现 |
| **Info** | `src/loregraph/contract_api.py:282-294` | `/review/entities` 在 `knowledge.entity=0` 时返回 `total=4`，是按断言名称生成的复核队列，不是实体行 | 实测 `total:4 queued:4`；`entity` 表 0 行 | 文档/字段名注明“name-based entity review queue”；未来实体回填后复核语义 |

---

## 7. 未验证范围

1. **迁移 020 未执行**：无迁移文件、无 schema 变更、无回填/回滚/幂等测试；计划中的列、约束、索引均未落地。
2. **生产/staging 未连接**：所有 API/DB 验证仅在 `lg_p1_align` 与 `lg_p1_20261203` 隔离库；未验证生产数据、权限、网络暴露。
3. **实体非空场景未测**：两库 `knowledge.entity=0`、`entity_alias=0`；`subject_resolved/object_resolved`、同名/跨类型/跨作品、same-work 过滤均无数据行为验证。
4. **event / literal-NULL 场景未测**：两库 event 宾语 0、literal 空值 0；L-3/L-4 为代码级判断，未在数据上触发。
5. **token 边界有限**：仅测缺失/空/ASCII/非 ASCII；未测超长 token、空白/CRLF、权限、轮换、TLS、限流、CORS；未做网络层鉴权测试。
6. **并发有限**：仅 20 线程 60 个 `/health`；未做长时间/高并发/`/objects` 大分页/metrics 竞争压力测试；`/changes` 跨请求快照隔离未验证（库只读，无并发写入）。
7. **`--require-all` 未跑**：71 个 unhashed 行未逐行审计；`check_file_hashes` 在 QA 期间由 parent 修改，初始/最终口径不完全一致。
8. **未跑 PG 集成套件**：M1–M6、P1–P3、`tests/pg` 全套未跑；仅单元测试 110。
9. **未审全仓**：只读审查了 `assertion_binding.py`、`contract_api.py`、绑定计划及指定文档；未审全部 API/导出/迁移代码；`contract_api.py` 的 `/health` 新增一行仅做冒烟。
10. **HEAD 移动**：QA 期间 HEAD 变化 10 次；本报告是 `ad56bd9`（审查起点）→`1e8703d`（文档/API 终点）的移动快照；后续提交未复核。
11. **未验证远端推送**：仅本地 `origin/main` 指向 `1e8703d`；未执行网络 `git ls-remote`/push 验证。
12. **未验证报告写后工作区**：本文件是唯一授权写入；写后 `git status` 会显示该未跟踪文件，属预期产物。

---

## 8. 结论与建议

- **核心结论：** Assertion/Entity 导出仍正确 blocked（501）；`/objects` 的 400/501 分流、`/review/assertions` 的计数、`/metrics` 的线程安全、`/changes` 正常游标均实测通过；绑定分析只读、reasons 与两库数据一致；计划是诚实的 DESIGN ONLY，未发现“已执行/已验收”的夸大。
- **裁决：`PASS WITH ISSUES`**（0 Critical / 0 High / 1 Medium / 9 Low / 4 Info）。
- **建议顺序：**
  1. 修 M-1：校正 `PROJECT_STATE.md:37`/`:282-283` 的计数与 origin，统一 110/391/398。
  2. 修 L-7/L-8：`FILE_MAP.md:455` 算术与 `README.md:286` 哈希。
  3. 修 L-1/L-2：`/changes` 范围校验 400；token 非 ASCII 启动即拒绝。
  4. 在迁移 020 前明确 L-5 的 `novel_id→wrk_` 映射与 same-work 过滤；补 L-3/L-4 的 reason/空值测试。
  5. 明确 L-9 的哈希门禁策略（登记/豁免 71 行或启用 `--require-all`）。
- **复验建议：** 修复后重跑 110 tests、`check_file_hashes --check`、`precommit_check.ps1`，并复测 `/changes?since=99999999999999999999`、非 ASCII token、`/review/assertions?limit=1`；迁移 020 执行后追加 Entity/Assertion 501→200 与 readiness counts 验证。

---

**报告状态：** 已写入唯一授权路径；未修改其他文件。**QA 快照：** `ad56bd9` → `1e8703d`（2026-12-05 00:05:02 +08:00）；最终文档/API 取样后未再复跑。
