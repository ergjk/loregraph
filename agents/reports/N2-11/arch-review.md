# N2-11 独立架构评审（G1/G2）

| 项 | 值 |
|---|---|
| 评审者 | fresh 只读子代理（非 N2 设计作者；未参与 N2-00…N2-10；只读） |
| 日期 | 2026-11-17（Asia/Shanghai） |
| 被评基线 | `docs/architecture/SYSTEM_ARCHITECTURE.md` v1.1 `Proposed`，208 行，SHA256 `D13E55F54229FA02661B70B66F0110A3F1C04513B1D4D882ADA4DB2F5A23DBCC`（自行复算） |
| 被评文档 | `DOMAIN_MODEL.md` v1.1，256 行，SHA256 `589A0887E3CC0600C1BF7874AF31255C615CB80ACE65E1C7FDEFBE536AC56BEF`；`EVIDENCE_AND_PROVENANCE.md` v1.0、`NARRATIVE_MODEL.md` v1.0、`MODULE_BOUNDARIES.md` v1.0、`DATA_FLOW.md` v1.0、`INCREMENTAL_UPDATE.md` v1.0、`DATA_ARCHITECTURE.md` v1.0；ADR-001…008（全部 `Proposed`） |
| 依据 | N1 v0.3 §5.1/§6；`DECISIONS.md` §1.1–§1.4；`architecture-reviewer-qa.md` R-01…R-12；N2 计划 §5/§6；N0 D1–D14 |
| 结论 | **`PASS WITH ISSUES`**；P0=0，P1=6，P2=10；G1/G2 **未完全满足**；可条件进入 N2-12 评审包 |

## 1. R-01…R-12
| # | 判定 | 证据与结论 |
|---|---|---|
| R-01 三概念分离 | **ISSUE** | Event/NU/RKS 分列 `DOMAIN_MODEL.md:58-62`、`NARRATIVE_MODEL.md:34-80`；但 Event↔NU 基数自相矛盾（P1-01） |
| R-02 候选/权威 | **ISSUE** | 写入契约 `DOMAIN_MODEL.md:91-97`、`DATA_FLOW.md:54-56`、ADR-004；NU/reveal 绕过治理门（P1-02）；断言身份不含 modality（P2-03） |
| R-03 证据溯源 | **PASS** | `EVIDENCE_AND_PROVENANCE.md:28-117`；版本/坐标/指纹/失效分类齐备；20/20 有 N1 S1 锚点（`N1:67`） |
| R-04 版本审核 | **PASS** | `EVIDENCE…:102-117`、`DOMAIN…:228-241`、`DATA_ARCHITECTURE.md:131-138`；ReviewDecision/回滚/审计明确 |
| R-05 增量 | **PASS** | `INCREMENTAL_UPDATE.md:24-100`；种子/传播/分类/幂等键/恢复/冲突齐备 |
| R-06 运行可靠性 | **ISSUE** | `SYSTEM_ARCHITECTURE.md:84-166`；ORPHANED/CANCEL_REQUESTED 无状态定义、fencing/预留无存储、D1/D9 回应不切题（P1-03…06） |
| R-07 模块边界 | **PASS** | `MODULE_BOUNDARIES.md:43-78` 依赖表可拓扑排序、无环；候选生产者/属主待澄清（P2-09） |
| R-08 单向数据流 | **ISSUE** | `DATA_FLOW.md:26-59` 总体单向；P2 候选 NU 与 P5 投影 NU 双产出（P1-02） |
| R-09 派生只读 | **PASS** | `DOMAIN…:66` O-17、`DATA_FLOW.md:58` P6、`MODULE…:51` M-07；RKS 物化边界待标注（P2-02） |
| R-10 可测性 | **ISSUE** | PG-01…08 未覆盖 D1/D6/D7/D9（`SYSTEM…:157-164`）；RKS 泄漏率仅 N5（P1-06） |
| R-11 与已批准文档一致 | **PASS** | N1 §5.1/§6、DECISIONS §1.1–§1.4 无实质冲突；D-04 措辞/版本标签为 P2（P2-04/05/07） |
| R-12 未知/假设标注 | **PASS** | 各文档 U-*/UNKNOWN/NOT_RUN 显式；`SYSTEM…:166,189` 明确 PG 未执行 |

## 2. 跨文档一致性
| 检查 | 判定 | 证据/问题 |
|---|---|---|
| Event↔NU、Assertion↔Evidence 基数 | **ISSUE** | Assertion↔Evidence N:M 三处一致（`DOMAIN:77`、`EVIDENCE:64`、`DATA:58`）；Event↔NU 却 1:N vs N:M（P1-01） |
| RKS 定义 vs N1 §5.1.2 | **PASS（P2）** | 单读者/首次阅读/两轴/MISLED 推导一致（`DOMAIN:62`、`NARR:78-80` vs `N1:169-187`）；合法组合矩阵未承接（P2-04） |
| 模块归属 | **PASS（P2）** | O-11→M-03、O-14/15/16→M-05（`MODULE:88-89`）；P2 由 M-02/M-03 产 Candidate 未说明经 M-05（P2-09） |
| schema 归属 | **PASS（P2）** | 逻辑域清晰（`DATA:29-38`）；assertion.state/revision 与 canonical_revision 双存（P2-01） |
| 状态机/租约/未知结果 | **ISSUE** | UnknownResultItem 有实体（`SYSTEM:52`、`DATA:108`）；ORPHANED/CANCEL_REQUESTED、fencing token、budget reservation 缺存储/状态（P1-03…05） |
| Token 预算 TC-1…TC-4 | **PASS（P2）** | 上下文/预算/成本条款在 `DATA_FLOW:61-87`、`DATA:140-150`；TC-3 无数值、§4 标题含 TC-5 无对应条款（P2-06） |
| 受影响范围 | **PASS** | `INCREMENTAL:24-58` 与 `EVIDENCE:102-117`、`DATA_FLOW:59` P7 对齐；无矛盾 |
| D1–D14 回应 | **ISSUE** | D2/3/5/8/10/12 有回应；D1 回应非失效模式、D9 仍 per-run、D6/D7 无验收（P1-06） |

## 3. ADR 覆盖
| 项 | 判定 | 证据 |
|---|---|---|
| 状态真实性 | **PASS** | ADR-001…008 全 `Proposed`；`docs/decisions/ADR/README.md:13-20` 一致；无冒充 `Accepted` |
| P0 决策覆盖 | **PASS（P2-08）** | D-02→002、D-03→003、D-04→004、D-05→005、D-A→007、D-B→008；D-01 仅 ADR-002 隐含、U-11 开放 |
| 与设计一致 | **PASS（P1-01/P2-07）** | ADR-004/005/008 与设计一致；ADR-001 写 Event 1:N NU（`ADR-001:17`）需随 P1-01 统一；ADR-005 引 SYSTEM v1.0 已过时 |
| 缺关键 ADR | **否（P0 级）** | 无 P0 缺失；D-01 分层/TC 约束建议补 ADR 或明确不设 |

## 4. G1/G2 门禁
| 门 | 判定 | 说明 |
|---|---|---|
| G1（N2-01/02/03/04） | **未完全满足** | R-01/R-02/R-03 总体成立，R-03 PASS；P1-01（基数）、P1-02（NU 治理）未关闭；RKS/三时间轴/防剧透语义已覆盖（`NARR:20-132`） |
| G2（N2-05…09） | **未完全满足** | R-04/R-05/R-07/R-09 PASS；R-06/R-08/R-10 因 P1-03…06 未关闭；TC-1…TC-4 有条款（P2-06） |
| N2-12 用户评审包 | **可条件进入** | 以“PASS WITH ISSUES + P1 清单”提交；**不得**请求将基线转 `Accepted`；P1 关闭并复审后方可 |
| N3 | **无 P0 阻断** | 但基线未 `Accepted`、PG `NOT_RUN`；P1 未关闭前不得作为 N3 实现依据，不得宣称 DB 验收 |

## 5. 过度声称/越界
| 检查 | 判定 | 证据 |
|---|---|---|
| 草案 vs 基线 | **PASS** | 全篇 `Proposed`/非基线（`SYSTEM:5,29,187`）；ADR 均 `Proposed`；无“已实现/已验证”；未批准 ADR/基线 |
| 运行边界 | **PASS** | `src/` 不存在；无 `node_modules`/`.venv`/Docker/SQL；Git 无 HEAD、无提交；未安装/连库/调外部模型/批准依赖/DB/N3；未改 N1/证据/其他文档 |
| N1 未变 | **PASS** | `N1_PRODUCT_REQUIREMENTS_v0.2.md` `81557E8B…` 与 `N1_PRODUCT_REQUIREMENTS.md` `229CB4F7…` 均合 FILE_MAP；注：题述哈希实为 v0.2 历史文件 |
| 文件计数 | **PASS** | 实测登记 97、磁盘 104（不含 `.bak`）；本报告落盘后 105；与 `FILE_MAP:215`/`PROJECT_STATE:35` 一致；本报告未登记 FILE_MAP（只读边界） |

## 6. 可执行性与缺口
- 关键不变量多数有验收方法（PG-01…08、EVIDENCE §8、INCREMENTAL §8），但 D1/D6/D7/D9 缺可执行场景，D10 证据失效未进 PG（P1-06）。
- U-* 已显式（DOMAIN §9、MODULE §8、DATA_FLOW §8、INCREMENTAL §9、SYSTEM §11），无静默固化；仅 D-04 措辞易误读（P2-05）。
- 未发现阻止 N3 的 P0；P1 属基线批准前必须关闭的设计缺口，不属“无法继续设计”。

## 7. P1 / P2 清单
| ID | 位置 | 证据/问题与最小修订 |
|---|---|---|
| P1-01 | `DOMAIN:80`、`NARR:44,55`、`DATA:78`、`ADR-001:17` | Event↔NU 标 1:N 又允许 NU 多 Event/N:M；统一为 N:M 呈现关联或限定 NU 单 Event，并同步四文档 |
| P1-02 | `DATA_FLOW:106,109,57`、`MODULE:88-89`、`NARR:64` | O-11 在 P2 为候选、P5 为投影，均未经 P4；明确“候选→治理”或“派生→M-07”，统一归属/schema |
| P1-03 | `SYSTEM:99,93,68-76` | ORPHANED/CANCEL_REQUESTED 未入 run 状态机；补状态/迁移/终态/PG-01/02 判据 |
| P1-04 | `SYSTEM:91`、`DATA:107`、`PG-02` | lease 无 fencing token/epoch，PG-02 不可执行；补字段与写校验 |
| P1-05 | `SYSTEM:114`、`DATA:100-110,140-150` | D8 预算预留/TTL/释放无实体；补 budget_reservation 与 PG-03 断言 |
| P1-06 | `SYSTEM:138,143-146,157-164` | D1 回应非失效模式、D9 仍 per-run、D6/D7/D9 无 PG；补审核覆盖不变量、项目级 revision、PG-09…12 |
| P2-01 | `DATA:69-70,97` | knowledge.assertion 与 governance.canonical_revision 双存 state/revision；定唯一权威、另一侧只读投影 |
| P2-02 | `NARR:143,78-80`、`DATA:32,82` | RKS 为派生却落 narrative schema；标可重建/stale；修“信贷”→“证据” |
| P2-03 | `DOMAIN:59,196-200` | 断言身份不含 modality；world_fact 与 character_belief 可能同身份；纳入身份或禁止跨模态演进 |
| P2-04 | `NARR:78-79`、`N1:184` | 未承接 N1 合法组合矩阵（UNKNOWN 仅 UNDECIDED）；补为不变量 |
| P2-05 | `DATA_FLOW:127`、`INC:120` | “待 D-04”易读成未裁定；改为“D-04 已裁定，U-D01 细化待定” |
| P2-06 | `DATA_FLOW:61,71,75-81`、`DATA:140-150` | TC-5 标题无条款、TC-3 无数值、输出约束误引 C-T04/C-G06；修正 |
| P2-07 | `DOMAIN:1,5`、`ADR-005:39` | 标题 v1.0 vs 状态 v1.1；ADR-005 引 SYSTEM v1.0；统一版本/引用 |
| P2-08 | `ADR-002:8,19`、`CONSTRAINTS:133` | D-01 分层 Blueprint 无独立 ADR，U-11 开放；补 ADR-009 或在 ADR-002 明示 |
| P2-09 | `MODULE:89`、`DATA_FLOW:30,54,106` | O-14 属主 M-05，但 P2 由 M-02/M-03 产 Candidate；明确候选提案经 M-05 写入 |
| P2-10 | `CONSTRAINTS:30,57,70,131-133` | C-P14 标 8 条仅列 6 组；U-07/U-08 缺号；C-A06/C-R07 仍有新增断言；按 N1 逐条对齐 |

## 8. 结论与未执行
- **结论：`PASS WITH ISSUES`**（P0=0，P1=6，P2=10）。**G1/G2 未完全满足**；R-03/R-04/R-05/R-07/R-09/R-12 可判 PASS，R-01/R-02/R-06/R-08/R-10 需修订复审。
- **N2-12：可条件进入**（提交带 P1 清单的评审包；不得请求 `Accepted`）；P1 全关闭并 fresh 复审后方可请用户批准基线。最小修订：统一 Event↔NU 基数；给 NU 定治理/派生归属；补 ORPHANED/CANCEL_REQUESTED、fencing、reservation；补 D1/D9 不变量与 PG-09…12；再清 P2。
- **未执行：** 未安装依赖、未连数据库、未启动 Docker、未调用外部模型处理原文、无 Git 写；PG-01…08 均 `NOT_RUN`；`src/` 不存在；仅评审文档，未重跑设计/动态测试；未修改被评文档。
