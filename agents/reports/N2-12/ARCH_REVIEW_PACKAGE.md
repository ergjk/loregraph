# N2-12 — 用户架构评审包（N2 架构基线草案 · 待用户批准）

| 项 | 值 |
|---|---|
| 性质 | **N2-12 用户架构评审包**；提交 N2 架构设计成果与独立评审结论，**请求用户架构评审与决策**；**不代表基线已批准** |
| 日期 | 2026-11-16（M16 提交，含 M15/M15b/M15c 评审修订） |
| 提交者 | 首席工程代理（Lead） |
| 架构基线状态 | `docs/architecture/SYSTEM_ARCHITECTURE.md` v1.2 = **`Proposed`**；**不得当作已批准基线** |
| ADR 状态 | ADR-001…ADR-009 全部 **`Proposed`**（待用户批准转 `Accepted`） |
| 边界 | 仅设计与文档；无代码/DDL/DB/依赖/Docker/外部模型处理原文/Git 写；PG 验收 `NOT_RUN` |

---

## 1. 提交清单（文档 + 哈希）

| 文档 | 版本/状态 | SHA256（前 24） | 说明 |
|---|---|---|---|
| `docs/architecture/SYSTEM_ARCHITECTURE.md` | **v1.2 `Proposed`** | `5BC7F4E7BDA4E4D0297D91A9…` | 架构基线草案（合并 + 运行/恢复 + 自评） |
| `docs/architecture/DOMAIN_MODEL.md` | v1.2（待 G1） | `D54F0CC52BCA98E881C0E67C…` | 领域模型/知识基座 |
| `docs/architecture/EVIDENCE_AND_PROVENANCE.md` | v1.0（待 G1） | `1439768E73F33E59E8B58CE3…` | 证据与溯源 |
| `docs/architecture/NARRATIVE_MODEL.md` | v1.1（待 G1/G2） | `544B0F1D2CE907FD6DBC3D3D…` | 叙事/RKS/防剧透 |
| `docs/architecture/MODULE_BOUNDARIES.md` | v1.0（待 G2） | `C276F4B103EEEB364F3A8C41…` | 模块边界 |
| `docs/architecture/DATA_FLOW.md` | v1.1（待 G2） | `1281860C6E169543650FDC3A…` | 数据流/预算 |
| `docs/architecture/INCREMENTAL_UPDATE.md` | v1.0（待 G2） | `DCDA3B40157A4CC4D7B07E10…` | 增量更新 |
| `docs/architecture/DATA_ARCHITECTURE.md` | v1.1（待 G2） | `AAD4ED5B7B8A020BAF0EC3ED…` | 逻辑数据架构（无 DDL） |
| `docs/decisions/ADR/ADR-001…009` | 全部 `Proposed` | 见 ADR 索引 | P0 决策落地 ADR |
| `agents/reports/N2-00/CONSTRAINTS_CHECKLIST.md` | 已落地 | `3C9C644D…` | N2-00 约束清单 |
| `agents/reports/N2-11/arch-review.md` | 独立评审 1 | `F5DEC1B8…` | P0=0/P1=6/P2=10 |
| `agents/reports/N2-11/arch-review-delta.md` | delta 1 | `9DFAE4AB…` | P0=0/P1=2/P2=12 |
| `agents/reports/N2-11/arch-review-delta2.md` | delta 2 | `28EDE301…` | **P0=0/P1=0/P2=10** |

## 2. 独立评审结论（N2-11，fresh 只读）

| 轮次 | 结论 | P0 | P1 | P2 | 说明 |
|---|---|---|---|---|---|
| arch-review | PASS WITH ISSUES | 0 | 6 | 10 | 六项 P1（基数/NU 治理/状态机/fencing/预留/D1-D9 & PG） |
| delta | PASS WITH ISSUES | 0 | 2 | 12 | P1-02…05 关闭；P1-01/P1-06 未闭 |
| **delta2（最终）** | **PASS WITH ISSUES** | **0** | **0** | **10** | **P1-01/P1-06 关闭；G1/G2 评审层面满足（用户门未代通过）** |

**G1/G2：** 评审层面认为满足（R-01…R-12 复核通过/部分通过）；**用户架构评审门（N2-12）尚未通过**；不得请求将基线/ADR 转 `Accepted`。

## 3. 关键设计摘要（供评审）

1. **领域模型**：三概念（Event/NU/RKS）分离 + 候选/权威写入契约 + 知识基座（统一 Assertion/受控谓词/三轴正交）；Event↔NU 呈现统一 **N:M**。
2. **证据与溯源**：不可变原文版本 + 坐标/指纹 + 修订失效检测（UNCHANGED/MOVED/CHANGED/MISSING/UNKNOWN）+ 证据链。
3. **叙事与防剧透**：三时间轴正交；RKS 两轴快照（MISLED 推导）；揭示边界；**章节围栏≠RKS**。
4. **模块与数据流**：模块化单体（M-01…M-10，依赖 DAG）；P0–P7 单向流；候选→校验→审核→权威→派生；幂等/恢复/预算出口。
5. **运行与恢复**：状态机（含 ORPHANED/CANCEL_REQUESTED）、租约+fencing、未知结果对账、失败不降级、预算预留；D1–D14 逐项回应；PG-01…PG-12 验收场景（**未执行=NOT_RUN**）。
6. **数据架构**：逻辑实体/schema 归属/迁移/成本字段；权威态单一来源（canonical_revision）；**无 DDL**。
7. **ADR**：ADR-001…009 覆盖 D-01…D-05/D-A/D-B（全部 `Proposed`）。

## 4. 残留 P2（不阻断；建议接受或后续同批处理）

| ID | 残留 | 建议 |
|---|---|---|
| P2-a | N2-07 未显式引用 `threshold_stage`（D1 触发源） | 接受为 N3 实现细化，或 N2 收口补一行 |
| P2-b | 跨文档版本引用/README/TASKS 条目滞后 | 本轮已部分修正；剩余在同批收口 |
| P2-c | `rks_snapshot` 无 stale 字段（NARRATIVE 已声明可 stale） | 接受：N2-08 逻辑补字段即可，不阻断基线 |
| P2-d | DATA_FLOW 一处误引 C-T04（应为 C-T03/T04 组合） | 接受，文字级 |
| P2-e | "待 D-04"措辞在个别 ADR/文档中不统一 | 接受；D-04 细化时统一 |
| P2-f | 文档计数/哈希条目滞后（登记 vs 磁盘） | 由 M16 收口更新；仍有未登记材料说明 |
| P2-g | 其余 4 项轻微（详见 delta2 报告） | 接受为 N3 前清理 |

> 全部 P2 不阻断本次用户评审；N2-11 结论为"可条件进入 N2-12"。

## 5. 需要用户决定的事项

| # | 决策 | 选项 | 影响 |
|---|---|---|---|
| **N2-12-D1** | 是否批准 N2 架构基线草案（`SYSTEM_ARCHITECTURE.md` v1.2） | 批准 / 带条件批准 / 退回修改 | 批准后基线转 `Accepted`，N3 可启动 |
| **N2-12-D2** | 是否批准 ADR-001…009 | 全部 / 部分 / 退回 | 仅 `Accepted` ADR 生效；决定架构决策记录 |
| **N2-12-D3** | D-04 细化（自动通过条件/审核粒度） | 现在定 / N3 前定 / 保守默认 | 影响 M-05 治理与 P4 门 |
| **N2-12-D4** | D-10 技术栈与 PG 扩展（如 pgvector） | 现在定 / N3 前定 / 验证后定 | 影响 N3 技术验证（G3） |
| **N2-12-D5** | 是否批准真实 PG 验收环境（测试库） | 批准 / 暂缓 | PG-01…12 执行前提（D-05 硬要求） |
| **N2-12-D6** | 是否批准进入 N3（实现前） | 批准 / 暂缓 | N3 需 D1/D2 + PG 环境 |
| **N2-12-D7** | 残留 P2 处理 | 接受 / 同批修正 | 不阻断批准 |

## 6. 风险与限制（如实）

- **PG-01…PG-12 未执行（`NOT_RUN`）**：本阶段禁止连库/Docker；D-05 要求在 N3 首轮真实 PG 验收。
- **N1.5 未执行**（用户已书面接受验证力风险，`DECISIONS.md` §1.3）；RKS/揭示边界需 N5 场景/指标补强。
- **ADR 与基线均为 `Proposed`**：未经用户批准不得作为实现依据。
- **剩余 P2** 见 §4；不阻断。
- 未安装依赖、未写代码/DDL、未调用外部模型处理原文。

## 7. 建议流程（不自动执行）

1. 用户评审本包 → 对 §5 决策给出结论；
2. 若批准：更新 `DECISIONS.md`（N2 架构批准记录）、ADR 转 `Accepted`、`SYSTEM_ARCHITECTURE.md` 状态更新、`PROJECT_STATE.md`/`TASKS.md`/`FILE_MAP.md` 同步；
3. 处理残留 P2（若选择同批修正）；
4. 另行批准 N3 与真实 PG 验收环境后，进入 N3（不在本阶段）。
5. **本包不自动启动 N3、不修改 N1、不将任何 ADR 标为 Accepted。**

## 8. 边界声明

- 本包为提交材料，不是批准记录；未修改任何权威文件之外的状态（本轮更新 `PROJECT_STATE`/`TASKS`/`FILE_MAP`/`README` 仅为登记，不改变批准状态）；
- 未安装依赖、未连接数据库、未启动 Docker、未调用外部模型处理原文、无 Git 写；
- 未执行 PG 验收、未进入 N3。

## 9. 补充记录：无 Docker 的 PostgreSQL 验收可行性（2026-11-17，P1 实测）

- 详见 [`PG_NO_DOCKER_ADDENDUM.md`](PG_NO_DOCKER_ADDENDUM.md)。
- 结论：**D-05 的真实 PG 要求可无 Docker 满足**（原生 PostgreSQL 18.6 隔离集群；独立数据目录/端口/localhost；系统服务未动）；P1 冒烟 `SELECT 1` 等全部 exit 0；PG-01…PG-12 仍 `NOT_RUN`。
- 建议：将"原生 PG 隔离实例"作为 N3 验收环境候选（**N3-PG-ENV-01**），Docker 保持可选；**N2-12-D5 待用户决定**，N3 启动仍需 N2-12-D6 批准。
