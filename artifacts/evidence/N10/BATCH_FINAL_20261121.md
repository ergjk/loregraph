# N10 最终证据 — 抽取方差与收口（2026-11-21）

| 项 | 结果 |
|---|---|
| B3 多轮方差 | 两次独立 `-Action n7` 均 **exit 0**；RKS 夹具 100 checks / 0 leaks / 0 misses（两次一致）；entity P=0.2963/R=1.0 两次一致；assertion_triple P **0.075 vs 0.0682（Δ=-0.0068）**、R 0.6 两次一致；evidence_coverage 两次均为 null（eval 收集缺陷，未改写） |
| 流程 | 每批：实现→本地验证→证据→登记→commit；Git 标签 `n10-a/n10-b/n10-c/n10-d/n10-efh`（本地+推送） |

## N10 backlog 完成情况

| 项 | 状态 | 证据/产物 |
|---|---|---|
| A1 run_all | DONE | `scripts/harness/run_all_checks.ps1` |
| A2 单元测试 | DONE | `tests/unit/test_unit.py`（9 tests OK） |
| A3/C1 约束 | DONE | `migrations/009_constraints.sql`；N9-01 |
| C2 审计触发器 | DONE | `010_audit_triggers.sql`；N9-02 |
| C3 数据质量 | DONE | `data_quality.py`；DQ_OK |
| D1/D2 Wiki 详情 | DONE | `011_wiki_detail.sql`；N10-01 |
| D3 CLI 查询 | DONE | `cli.py` entity/assertion；CLI_TEST_PASS |
| B1 去重 / B2 JSON 重试 | DONE | `model_extract.py` |
| B3 多轮方差 | DONE | `variance.json`（本文件） |
| E1/E2 性能与索引 | DONE | `N8-03_bench50k.sql`（seed 1897ms；7ms/0ms）；`012_perf_indexes.sql` |
| F1 安全自检 | DONE（precommit/prepush/SECURITY 覆盖） | `SECURITY.md`；`precommit_check.ps1` |
| F2/F3 文档 | DONE | `CHANGELOG.md`；`IMPLEMENTATION_STATUS.md`；`PERFORMANCE_BASELINE.md` |
| G1 发布 v0.3.0 | DONE（本地 zip+SHA） | `artifacts/releases/loregraph-v0.3.0-20261121-181639.zip` |
| H1 标签 / H2 prepush | DONE | tags `n10-*`；`prepush_check.ps1` |

## 限制
- 合成/本地隔离环境，**非生产验收**；未安装依赖、未连生产/staging。
- GitHub 网络间歇不可达；提交已本地完成并分批重试推送（以 remote head 核验为准）。
- evidence_coverage null 未改写为 1.0；正式评测集仍缺（issue #1/#2）。
