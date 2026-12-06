# P2 只读契约 API（本地）

`src/loregraph/contract_api.py` 是 P2 的最小只读 HTTP 切片：把 P1 已导入的 Work / Document / SourceVersion / Chapter / Span / Evidence / Alignment / Interpretation / ExtractionRun / ChangeRequest / ChangeSet 以契约 v1.0.0 envelope 暴露给本机调用方。它复用 `contract_export.py` 的查询与 `loregraph.contract` 校验，不写库、不新增依赖。

## 启动

```powershell
$env:PGPASSWORD = '<local-password>'
python src\loregraph\contract_api.py --database lg_p1_align
# http://127.0.0.1:8791
```

参数：`--host` 仅允许 `127.0.0.1/localhost/::1`；`--port` 默认 8791；`--db-host/--db-port/--user/--database/--psql` 同导出器。

## 端点

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/` | 端点列表 |
| GET | `/health` | 数据库、已应用迁移版本 `schema_version`、契约版本、`read_only=true`、`token_required` |
| GET | `/coverage` | 导出覆盖清单：supported / unsupported（含原因） |
| GET | `/schema` | 返回冻结的 `KB_CONTRACT_SCHEMA.json`（v1.0.0 JSON Schema） |
| GET | `/review/entities` | 只读实体复核队列；`?limit=1..500`、`?offset=0..1000000`、`?all=1`（含已解析）、`?reason=<reason>`（按 blocked reason 过滤）、`?work_id=wrk_...`（按契约 Work 过滤）；响应含 `queued`/`returned`/`offset`/`has_more`，按 `assertion_id` 稳定排序；不创建实体 |
| GET | `/review/entity-candidates` | 只读候选实体列表（`status=candidate` 且已绑定 Work）；`?limit=1..500`、`?offset=0..1000000`、`?work_id=wrk_...`；返回 `total`/`returned`/`has_more` 与 `subject_mentions`/`object_mentions`；不修改状态 |
| GET | `/review/assertions` | 只读 Assertion 绑定队列；`?limit=1..500`、`?reason=<reason>`（按 blocked reason 过滤）、`?work_id=wrk_...`（按契约 Work 过滤）；当前只返回 blocked rows/reasons |
| GET | `/quality` | 只读结构质量扫描：metrics、work_summary、critical、warnings、ok；支持 `?max_warnings=N`、`?strict=1`，返回 `gate_ok`/`gate_exit` |
| GET | `/metrics` | 进程内请求计数（状态/路径/uptime；重启清零）；`/objects/<id>` 归并为 `/objects/:id`，未知路径归为 `/other` |
| GET | `/readiness`（含 `with_evidence` 与 `with_valid_evidence`） | Assertion 导出 readiness：total/exportable/blocked/reasons（只读诊断，不导出） |
| GET | `/objects?type=Work&limit=50&cursor=...` | 稳定排序的分页对象；`type` 可选、支持逗号分隔多类型（如 `Evidence,Span`），`limit` 1–200；未导出的 type 返回 501 |
| GET | `/objects/<id>` | 按稳定 ID 取单个 envelope；未知 404 |
| GET | `/changes?since=0&limit=50` | 复用 `contract.read_changes` 的提交可见变更页 |

`cursor` 是 base64url 的 `(object_type, object_id)`；排序键为 `(object_type, object_id)`，跨类型翻页不会重复或跳过。响应：

```json
{"ok":true,"contract_version":"1.0.0","object_type":"Evidence",
 "items":[{"contract_version":"1.0.0","object_type":"Evidence","object":{}}],
 "next_cursor":"..."}
```

## 验证

```powershell
python -m unittest tests.unit.test_contract_api -v
powershell -NoProfile -ExecutionPolicy Bypass -File tests\pg\P2-02_api.ps1
# P2_API_OK objects=8 pages=3 changes=2 contract=1.0.0
python tests\pg\P2-03_api_concurrency.py lg_p1_align
# P2_API_CONCURRENCY_OK requests=32 status=200
```

## 边界（明确未做）

- 仅本机；可选 `--token`/`--token-file` Bearer 鉴权（`/health` 公开），仍无限流/TLS，不是公网服务。
- 每次请求重新查询并校验全部对象；数据量大时性能不足，需分页下推/SQL 过滤。
- 未导出 3 类：Collection / Event / ChangeCursor；`/coverage` 列出完整清单。Assertion 自 021 起可导出（仅 accepted 实体可解析 + valid 证据的行）；`/readiness` 仍给出 Assertion 的 exportable/blocked 诊断。Entity 自 020 起可导出；Span / ExtractionRun / ChangeRequest / Interpretation 自 2026-12-04 起可导出。
- 无写接口、无 CORS、无压缩；`/changes` 只返回 seq/kind/id/revision，不返回对象快照。
- 不连接生产/staging；不构成生产接口验收。

## 错误语义

- 未知 `type`（不在 supported/unsupported 清单）→ 400；已知但未导出（Event/Collection/ChangeCursor）→ 501 并附原因。
- `/changes?since=` 仅接受 `0..2^63-1`；超大/非整数 → 400。
- 非 ASCII `Authorization` 头 → 401（不抛 500）。
- `--token`/`--token-file` 解析结果为空/纯空白 → 启动参数错误 exit 2，不启用“无鉴权”模式；token 必须为 ASCII，否则 exit 2。

## 鉴权（可选）

默认无鉴权（仅 loopback）。加 `--token <TOKEN>` 后，除 `/health` 外所有端点要求 `Authorization: Bearer <TOKEN>`，否则 401。

```powershell
python src/loregraph/contract_api.py --database lg_p1_align --token $env:LOREGRAPH_API_TOKEN
Invoke-RestMethod http://127.0.0.1:8791/coverage -Headers @{ Authorization = "Bearer $env:LOREGRAPH_API_TOKEN" }
```

仍无限流/TLS；不要用于公网。

