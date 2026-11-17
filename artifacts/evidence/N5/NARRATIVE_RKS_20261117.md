# N5 证据 — 增量知识与叙事理解（RKS/冲突，2026-11-17）

| 项 | 值 |
|---|---|
| 结论 | **N5 验收 PASS**：RKS 投影、增量失效、重算幂等、冲突治理均通过；`-Action n5` exit 0 |
| 环境 | 原生 PostgreSQL 18.6（无 Docker）；隔离集群 `127.0.0.1:55432`；每轮独立库 `lg_n5_test`；结束清理；系统服务保持 Stopped/Disabled |
| 命令 | `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\harness\pg_local_acceptance.ps1 -Action n5` |
| 结果 | `N5-01 PASS`（RKS 位置/揭示边界/增量）→ `N5-02 PASS`（冲突治理）→ `N5_OK`，exit 0 |
| 迁移 | `migrations/006_narrative.sql`：`proposition` / `reveal_event` / RKS `is_stale`+`recomputed_at` / `lg_project_rks` / `lg_invalidate_from` |
| 测试 | `tests/pg/N5-01_rks.sql`、`tests/pg/N5-02_conflict.sql` |

## N5-01 覆盖（RKS/增量）

1. 位置 P 之前无知识（P1 无快照）；
2. clue→`SUSPECTED`（P2）；reveal→`KNOWN_TRUE`（P4）；misdirection→`MISLED` 且 `derived_misled=true`（P5）；
3. 重算幂等：重复投影同位置状态不变；
4. 增量：新 reveal 在 order 6 → `lg_invalidate_from(6)` 只影响 ≥6；P1 不被失效；重投影后 P6 正确。

## N5-02 覆盖（增量知识/冲突）

1. 冲突候选到达后**不自动改权威**（旧 active 保持）；
2. 显式审核后可 supersede：恰好 1 个 active，旧 revision 保留为 superseded（历史不丢）；
3. 证据失效记录（invalidation_record）可写入并 resolved。

## 限制（如实）

- 叙事理解目前覆盖 proposition/reveal/RKS 最小闭环；视角/可靠性/时间轴细化（N2-04 全量）留待 N6/N7 迭代；
- `reveal_event` 为规则/手工标注数据，尚未由真实模型自动生成 reveal；
- 未做规模/性能测试；未执行 RKS 泄漏率指标（归 N7）；
- 冲突处理为数据库层最小语义，自动通过策略仍待 D-04 细化。

## 结论

N5 的增量与叙事/读者认知最小闭环可用，可作为 N6 Wiki/产品化的数据基础。
