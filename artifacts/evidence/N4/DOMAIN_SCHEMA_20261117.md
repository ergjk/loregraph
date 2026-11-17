# N4 证据 — 核心数据域迁移（真实 PostgreSQL，2026-11-17）

| 项 | 值 |
|---|---|
| 结论 | **迁移 005_domain.sql 应用成功；N4-01 校验 PASS（exit 0）** |
| 环境 | 原生 PostgreSQL 18.6（无 Docker）；隔离集群 `127.0.0.1:55432`，工作区外数据目录；结束清理 |
| 命令 | `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\harness\pg_local_acceptance.ps1 -Action n4` |
| 结果 | APPLY_OK（001…005）→ `N4-01 schemas/tables OK (24)` → `N4-01 functional smoke OK` → `N4-01 PASS` → `N4_OK` |
| 覆盖 | `source`（novel/chapter/source_version/span）、`evidence`（evidence/version_span_map/invalidation）、`knowledge`（entity/alias/event/assertion/revision/evidence-link）、`narrative`（NU/nu_event/reveal/reading_position/RKS）、`blueprint`（version/predicate）、`governance`（candidate/decision/canonical/rollback） |
| 功能冒烟 | 原文版本→span→证据→实体/事件→Assertion→证据链接→候选→决策→权威 revision→阅读位置→RKS 快照完整链路插入通过 |
| 系统服务 | `postgresql-x64-18` 保持 Stopped/Disabled；数据目录/密码已清理；端口 RELEASED |
| 边界 | 无依赖安装、无 Docker、无外部模型、不连外部/生产库；**不含 Legacy 数据迁移（D-06 未决）**；未写入任何小说原文 |

## 已知限制

- 迁移为**首版结构**（对应 DATA_ARCHITECTURE 逻辑模型）；索引/分区/大字段冷热分层、迁移台账、回填脚本待后续 N4 迭代。
- `audit_event` 暂复用 `runtime.audit_event`；独立 `audit` schema 与访问审计待细化。
- 未执行性能/规模测试；未执行并发/崩溃注入于业务域（runtime 域已由 PG-01…12 覆盖）。
- N4 后续：约束/触发器/迁移台账、查询与视图、数据质量校验、与 runtime 的联动集成测试。
