# N2-11 评审 P1 关闭 Delta 复核（fresh 独立）

| 项 | 值 |
|---|---|
| 复核者 | fresh 独立架构复核子代理（未参与 N2 设计/M15b 修订；只读；唯一写入本文件） |
| 日期 | 2026-11-17（Asia/Shanghai） |
| 复核对象 | `agents/reports/N2-11/arch-review.md`（2026-11-17 00:13）之后的 M15b 修订 |
| 关键文件（自算 SHA256） | SYSTEM `1B73D70CDF15AD799AFA04F36C39A3BE4F36CE451B39276067A4973BE7D883A2`（216 行）；DOMAIN `C9E6BD6A70A33CCE170057EB203F6A52534B19024C791681CCB82F00B048C117`（259 行）；另 NARRATIVE `FC9DE8EE…`、DATA_FLOW `560CB6F7…`、DATA_ARCH `5F206132…` |
| 基线变化 | 前次 SYSTEM `D13E55F5…`/DOMAIN `589A0887…` 已变，确认按修订后文件复核 |
| 结论 | **`PASS WITH ISSUES`**；P0=0，P1=2（P1-01/P1-06 未关闭），P2=12；G1/G2 **未满足**；N2-12 **可条件进入**，不得请求 `Accepted` |

## 1. P1 逐项核验（当前文件）
| P1 | 判定 | 证据与说明 |
|---|---|---|
| P1-01 Event↔NU | **未关闭** | 主线已 N:M：`DOMAIN:58,80,150`、`NARRATIVE:30,44,55`；但 `NARRATIVE:130` 与 `ADR-001:17` 仍写“Event 1:N NU”且未加方向限定，ADR-001 未随 P1 同步 → 跨文档基数仍不一致（最小修：统一 N:M，或注明“呈现关系整体 N:M，Event→NU 方向 1:N”） |
| P1-02 NU 双产出/绕过治理 | **关闭** | `DOMAIN:98`（P2 产候选→P3/P4 治理；P5 只读权威投影）；`DATA_FLOW:54`（P2 输出含 NU/reveal 候选）、`DATA_FLOW:57`（P5 只读、不产权威）；`NARRATIVE:63`；残留 P2-09（模块级候选写入路径未明示） |
| P1-03 ORPHANED/CANCEL_REQUESTED | **关闭** | `SYSTEM:63-64` 状态图、`SYSTEM:76-77` 状态表含状态/迁移/终态；`SYSTEM:103` 恢复扫描置 ORPHANED；PG-01/02 未显式断言两状态（P2 级） |
| P1-04 lease fencing | **关闭** | `SYSTEM:93,95`（fencing_token 单调 epoch、写时校验）；`DATA_ARCH:109` lease 含 fencing_token；`SYSTEM:162` PG-02 判据 |
| P1-05 D8 预算预留 | **关闭** | `DATA_ARCH:110` `budget_reservation`（reserved_tokens/status/expires_at）；`SYSTEM:118` 绑定/释放规则；`SYSTEM:172` PG-12；`SYSTEM:131-136` §7 未交叉引用该实体（P2 级） |
| P1-06 D1/D9 回应与 PG | **未关闭（部分达成）** | PG-09…12 已加（`SYSTEM:169-172`），D1/D9 文字已改（`:142,150`）；但 D1 缺“终局前置校验=所有应审项已审”不变量，`threshold_stage` 仅见 SYSTEM、N2-07/DATA_ARCH 无状态载体 → PG-09 无可实现/验证的持久状态；D9 仅每 run `revision_pin`（pin 内引用 registry/决策 revision，但无项目级 revision 定义/载体），DATA_ARCH runtime 无 revision_pin 字段 → PG-11 无法落模 |

## 2. 关键 P2 抽查
| 项 | 判定 | 证据/残留 |
|---|---|---|
| 权威状态单一来源 | **部分** | `DOMAIN:240`、`DATA_ARCH:100` 已声明 canonical_revision 单一来源；但 `DATA_ARCH:69` assertion 仍含 `state`，未标“派生只读投影/缓存”，与 §3.6 注释不一致（P2-01） |
| RKS 只读边界 | **部分** | `NARRATIVE:96-98`、`DATA_FLOW:57` 明确只读投影；`DATA_ARCH:82` rks_snapshot 未标 stale/可重建；`NARRATIVE:143` “信贷”错字未改（P2-02） |
| D-04 措辞 | **未关闭** | `DATA_FLOW:128`、`INCREMENTAL:120` 仍写“待 D-04”，但 `DECISIONS:35` D-04 已裁定（应改为“D-04 已裁定，U-D01 细化待定”）（P2-05） |
| TC-3/TC-5 | **部分** | TC-5 条款已补（`DATA_FLOW:88`）；TC-3 仍无数值预算（§4.2 仅定性），`DATA_FLOW:71` 输出约束仍误引 C-T04/C-G06（C-T03 见 `CONSTRAINTS:89`）（P2-06） |
| ADR-009 | **部分** | 文件存在且 `Proposed`（`ADR-009:5`），覆盖 D-01；但 `ADR/README:5` 仍写“8 份”，`SYSTEM:8,26` 仍列 ADR-001…008，根 `DECISIONS.md` 无 ADR-009（违反 ADR README §3 同批登记）（P2-08） |
| 版本标签 | **未关闭** | 标题 vs 状态：DOMAIN v1.0/v1.2、NARRATIVE v1.0/v1.1、DATA_FLOW v1.0/v1.1、DATA_ARCH v1.0/v1.1、SYSTEM v1.1/v1.2；根 `README:100-107` 仍旧版本；`ADR-001:39` 引 DOMAIN v1.1、`ADR-005:39` 引 SYSTEM v1.0（P2-07） |
| 其余 P2 | **未关闭** | P2-03 断言身份仍不含 modality（`DOMAIN:59`）；P2-04 未承接“UNKNOWN 仅 UNDECIDED”组合矩阵；P2-09 候选经 M-05 写入未明示（`MODULE:88-89`）；P2-10 C-P14 标 8 条仅列 6 组、U-07/U-08 缺号（`CONSTRAINTS:30,125-131`） |

## 3. 状态、计数与越界
- **状态真实：** ADR-001…009 全 `Proposed`；SYSTEM 仍 `Proposed`；未发现 `Accepted`/已实现/已验证声明；PG-01…12 仍 `NOT_RUN`（`SYSTEM:174,191`）。**但** `SYSTEM:190` 的“v1.2 关闭评审 P1”属过度声称（与 P1-01/P1-06 未关闭及状态行“待 M15b delta 复核”矛盾）→ P2-12。
- **N1 未变：** `N1_PRODUCT_REQUIREMENTS.md`（v0.3）SHA256 `229CB4F7E7A3CE10…`，与前次一致；v0.2 `81557E8B…` 保留。
- **计数（实测）：** 登记 **98**（`FILE_MAP` #1–#98，ADR-009 已登记为 #98）；磁盘 **106**（不含 `.bak`；含未登记 `arch-review.md`）；本报告落盘后 **107**。题述按 97/104→105/106 估算低 1，以实测为准。`PROJECT_STATE:35` 仍记 97/104 → 状态文件滞后（P2-11，Chief 同步）。
- **并发写入观察：** 复核期间 `FILE_MAP`/根 `README`/`docs/architecture/README` 于 00:15:47–00:16:17 由作者更新（补登 ADR-009/#98、部分版本标签）；被评架构文档（SYSTEM/DOMAIN/NARRATIVE/DATA_FLOW/DATA_ARCH）最后修改均 ≤00:14:56，本次引用哈希稳定。
- **越界：** `src/`、`node_modules`、`.venv` 不存在；无 SQL/DDL/Docker/compose/依赖清单；Git 无提交（`git log` → no commits），`git status` 全部 `??`；本次未安装/未连库/未启 Docker/未调用外部模型/无 Git 写；未修改被评文件，唯一写入本报告。

## 4. 门禁与 N2-12
- **G1：未满足**（R-01 因 P1-01 残留；R-02/R-03 成立但有 P2-01 残留）。
- **G2：未满足**（R-06 因 P1-06 残留；R-08 已关闭；R-10 的 PG-09…12 已列但缺状态载体，不能判定可执行）。
- **N2-12：可条件进入**用户评审包，须在包内列明 P1-01/P1-06 未关闭与 P2 残留；**不得请求 `Accepted`**，不得宣称 G1/G2 满足；P1 关闭后需 fresh 复审。
- **N3：** 基线未 `Accepted`、PG `NOT_RUN`，不得作为 N3 实现依据。

## 5. 未执行
- 未运行 PG-01…12、未连库、未启 Docker、未安装依赖、未跑测试、未调用外部模型、无 Git 写。
- 未复核全部 P2-03/04/09/10 关联段落（按上次证据抽查）；未重做 R-01…R-12 全量评审（仅 delta）。
- 未修改 `PROJECT_STATE.md`/`TASKS.md`/`FILE_MAP.md`/N1/ADR/DECISIONS；未请求批准基线。
