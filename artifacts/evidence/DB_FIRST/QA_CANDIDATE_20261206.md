# DB_FIRST QA 独立评审：GET /review/entity-candidates（HEAD b032e0b）

- 日期：2026-12-06（北京时间）；评审人：独立 QA（fresh 启动，非作者自测）
- 评审对象：HEAD `b032e0bb35fdc9daeec21225efe45ee6b49132a7`（fix(api): scope candidate mentions to work and assertion state）
- 环境：本地验收库 `lg_p1_align`（127.0.0.1:55432，schema_version 021）；**未连接**生产/预发；未执行迁移/DDL；未 commit/push；未修改源码/测试/文档
- 本报告是本次唯一创建的文件（结束时 `git status --short` 另见 `M PROJECT_STATE.md`：评审期间由其他成员并发修改，非本次评审所为）；评审过程中仅对验收库做过临时夹具 INSERT/DELETE（非 DDL），已清理并核对基线
- 范围：`src/loregraph/entity_review.py`、`src/loregraph/contract_api.py`、`tests/unit/test_entity_review.py`、`tests/pg/P2-02_api.ps1`、`docs/operations/ENTITY_REVIEW.md`、`docs/operations/CONTRACT_API.md`、`artifacts/evidence/DB_FIRST/P2_API_20261203.md` §21

## 结论：PASS WITH ISSUES

核心语义（同 Work、candidate/accepted、alias、object_kind、work 过滤、无状态变更、无 SQL 注入）实测成立，无 C/H 级缺陷；发现 2 个 M、4 个 L。M 级均为健壮性/测试覆盖问题，未复现功能性错误，故不判 FAIL。建议至少修复 QA-CAND-01 后进入下一阶段；QA-CAND-02 建议同批补齐。

严重度：C=致命（数据错误/安全绕过）；H=高（功能性错误/敏感路径缺陷）；M=中（特定条件下可致错误结果或明显回归风险）；L=低（文档/健壮性，不影响当前行为）。

## 已验证命令与结果

| 检查 | 命令 | 结果 |
|---|---|---|
| Git | `git rev-parse --short HEAD`；`git status --short` | `b032e0b`；评审开始时无输出（clean） |
| 单元测试 | `$env:PYTHONPATH='D:\loregraph-next\src'; python -m unittest discover -s tests\unit -q` | exit 0；`Ran 135 tests ... OK`（与证据一致） |
| P2-02 | `$env:PGPASSWORD=(Get-Content 'D:\loregraph-pg-acceptance\pw.txt' -Raw).Trim(); $env:PGCLIENTENCODING='UTF8'; $env:PYTHONPATH='D:\loregraph-next\src'; powershell -NoProfile -ExecutionPolicy Bypass -File tests\pg\P2-02_api.ps1` | exit 0；`P2_API_OK objects=8 pages=3 changes=2 contract=1.0.0`；运行后无 8791 监听；库恢复基线（entity 0、alias 0、assertion 4、novel 1） |
| 接口探针 | `python src\loregraph\contract_api.py --database lg_p1_align`（127.0.0.1:8791） | 见下；结束后已停服务，库无变化 |

接口探针结果（CONFIRMED）：
- 空态：`/review/entity-candidates` → `total=0, returned=0, has_more=false`。
- 边界：`limit=0/501/abc/-1` → 400；`offset=-1/1000001/abc` → 400；`limit=500`、`offset=999999` → 200。
- work 过滤：`work_id=wrk_p1_mini_1be1dbe4` → `total=4`；未知 `work_id` → `total=0`；空 `work_id` 参数按无过滤处理（响应 `work_id=null`）。
- 注入：`work_id="' OR '1'='1"` 与 `work_id="wrk_...'; DROP TABLE knowledge.entity;--"` 均 200 且 `total=0`，参数按字符串原样回显，库结构完好（无注入）。
- 鉴权：配置 `--token` 后无/错误 token → 401，正确 Bearer → 200；`/health` 免鉴权；`POST` → 405；尾斜杠路径 → 404；非 ASCII Authorization 头 → 401（非 500）。
- 分页/排序：4 行夹具上 `offset` 0..3 共 12 轮，排序结果一致（QA-TaYing、林舟、北塔 place、北塔 item），无重复/漏行；单候选态 `limit=1` → `returned=1, has_more=false`，`offset=1` → 空。
- 语义夹具（临时创建后删除；清理后 0 entity/0 alias/4 assertion/1 novel）：
  - 仅统计同 Work 且 `state in (candidate, accepted)`：跨 Work accepted、superseded、rejected 断言均未计入（候选 E1 mentions 不变）。
  - alias 生效：别名为 `林舟` 的候选获得 `subject_mentions=3`。
  - `object_mentions` 仅 `object_kind='entity'`：`object_kind='literal'` 的 `北塔` 不计入候选 `北塔`。
  - `work_id` 过滤在分页前生效；GET 前后所有实体 `status` 不变（无写入）。
  - `candidate_rows(database='lg_p1_align')` 输出与 API 的计数/顺序一致（共享 SQL 成立）。
- 指标：`/metrics` 中 `/review/entity-candidates` 的 200/400 请求均计入 `by_path`。

## 问题列表

| ID | 严重度 | 证据（文件:行） | 影响 | 建议 |
|---|---|---|---|---|
| QA-CAND-01 | M | `src/loregraph/entity_review.py:124-125`；`migrations/009_constraints.sql:5-6` | 排序仅 `mentions DESC, canonical_name`，无唯一 tiebreak；实体唯一索引为 `(type, lower(canonical_name))`，允许跨类型同名。mention 相同且同名时 offset 分页无稳定顺序保证，可能重复/漏行（12 轮实测稳定，未复现）。 | `ORDER BY ... DESC, canonical_name, entity_id`（或 `type, entity_id`）；补同名并列分页断言。 |
| QA-CAND-02 | M | `tests/pg/P2-02_api.ps1:61-66`；`tests/unit/test_entity_review.py:86-95` | P2-02 只断言 total/returned/has_more/work_id 前缀/limit=0=400；单测只做 SQL 字符串包含断言（可发现条件整段删除，但 `AND`→`OR`、额外 `OR`、注释掉条件等仍包含原字符串的改法不会被发现），不校验 mentions 数值、跨 Work/状态过滤、alias、work 过滤。b032e0b 的修复缺少行为级回归保护。 | P2-02 增加断言：跨 Work 与 superseded 断言不计入、alias 计数、literal 不计、未知 work=0；或补候选值级集成断言。 |
| QA-CAND-03 | L | `tests/pg/P2-02_api.ps1:60,67` 对比 `:160-163` | 夹具 INSERT 后若断言失败，清理语句（:67）不执行；`finally` 只停进程/删日志，验收库不恢复基线。下次 P2-02 会先按名删除（:60，可自愈），但失败时刻的库状态不干净，可能影响依赖 0-entity 基线的人工检查/后续证据；DELETE 无类型/状态过滤，若存在同名真实实体会被误删（隔离库风险低）。 | 用 try/finally 清理，或按 entity_id/唯一夹具名清理，并在末尾断言 candidates total 回到基线。 |
| QA-CAND-04 | L | `artifacts/evidence/DB_FIRST/P2_API_20261203.md:319` | 证据写"按 canonical/alias 降序"，与实际排序（mentions 降序、canonical_name 升序）不符；`ENTITY_REVIEW.md:45`、`CONTRACT_API.md:24` 描述正确。仅文档措辞，不影响行为。 | 改为"按 subject+object mentions 降序、canonical_name 升序"。 |
| QA-CAND-05 | L | `src/loregraph/entity_review.py:130-131` | `candidate_rows()` 默认 `database="postgres"`；API/CLI 均显式传参，但独立调用省略 database 时会静默查错库并返回空。 | 移除默认值，或与 CLI 一样要求显式 database。 |
| QA-CAND-06 | L | `src/loregraph/entity_review.py:104-118`；`migrations/021_assertion_contract_work.sql:29-47` | `assertion.work_id` 为 NULL（多 Work 证据，`n>1`）的断言被排除，可能低估 mentions；同 canonical_name 跨类型候选共享同一断言的提及计数（实测 place/item 各 +1）。属"精确匹配"之外的未文档化边界。 | 在 `ENTITY_REVIEW.md` 与 P2_API 证据"限制"段补充上述两条。 |

## 语义核对摘要（对照要求 4）

- mentions 两个子查询均带 `a.work_id = e.work_id` 与 `a.state IN ('candidate','accepted')`；`object_mentions` 另有 `a.object_kind='entity'`。`CANDIDATE_SQL` 为纯 SELECT，`candidate_rows()` 只走 `_psql_json` 查询。
- alias 通过 `entity_alias.entity_id = e.entity_id` 关联，测试中 effective；literal 对象不计入。
- `work_id` 过滤在 Python 内按等值过滤，分页在过滤后执行；`total` 为过滤后总数、`returned` 为当前页。
- 端点不做任何状态变更：GET 前后夹具实体 status 均保持原值。
- 鉴权在路由前执行，仅 `/health` 例外；写方法统一 405。

## 明确未验证项

- 未连接生产/预发；未做迁移或 DDL；仅本地 `lg_p1_align` 验收库。
- 性能未测：每次请求先取全量候选并做相关子查询，候选/断言规模大时的延迟未测量；未做并发/多客户端一致性测试。
- QA-CAND-01 的乱序未复现（12 轮稳定）；不同 PostgreSQL 版本、并行计划下的排序稳定性未验证。
- 未测数据库不可用、psql 缺失、错误 SQL 时的 503/错误详情路径。
- 未测 HTTP keep-alive、反向代理、TLS 等部署层；本地 `--token` 机制不是生产认证方案。
- `assertion.work_id IS NULL` 在真实数据中的占比及其对 mentions 的实际影响未测量（仅构造 1 条）。
- 未验证该端点与 `/review/assertions`、contract export 的端到端一致性（超出本端点范围）。

STATUS: DONE
