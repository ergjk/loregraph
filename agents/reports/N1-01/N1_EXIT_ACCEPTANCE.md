# T-037 N1 出口验收报告（BLOCKED）

> 版本：v1.1（复核后修订，2026-10-31；v1.0 经独立复核 `PASS WITH ISSUES`，P2/P3 已按复核意见修正）

| 项 | 值 |
|---|---|
| 任务 | **T-037 N1 出口验收**（2026-10-31） |
| 验收对象 | `docs/product/N1_PRODUCT_REQUIREMENTS.md` **v0.2** — 26,620 B / 293 行 / SHA256 `81557E8B23BF6C642F6AF2FF53DE3236F3CA9696C312ECE454CC0ADA2BA9B2E1` |
| 验收依据 | N1 v0.2 **§8 出口验收条件**（8 条）；`PROJECT_STATE.md`；`DECISIONS.md`；`TASKS.md` |
| 结论 | **BLOCKED**（未验收通过；阻塞项见 §4/§5） |
| 独立复核 | `agents/reports/N1-01/N1_EXIT_ACCEPTANCE_REVIEW.md` — `PASS WITH ISSUES`（7,713 B / `7B08DC25…F37C76`）；结论"BLOCKED 判定成立"；P2/P3 已在本版修正或记录（见 §7） |
| 边界 | 未裁决任何 D/Q；未执行 N1.5；未启动 N2；未改 N1 基线；无代码/DB/Git |

---

## 1. 证据清单（已核对存在性/哈希）

| 证据 | 路径 | 状态 |
|---|---|---|
| N1 基线 v0.2 | `docs/product/N1_PRODUCT_REQUIREMENTS.md` | 存在；哈希匹配 |
| 历史基线 v0.1 | `docs/product/N1_PRODUCT_REQUIREMENTS_v0.1.md` | 存在（`499FAA64…`） |
| 修订 Patch | `docs/product/N1_PRODUCT_REQUIREMENTS_REVISION_DRAFT.md` | 存在（REV-DRAFT-3，已应用） |
| 需求独立评审 | `agents/reports/N1-01/INDEPENDENT_REVIEW.md` | 存在（`PASS WITH ISSUES`；IR-P0-02 已由 v0.2 关闭） |
| 修订三轮复审 | `agents/reports/N1-01/REVISION_REVIEW*.md` | 存在（3 份） |
| 应用后验证 | `agents/reports/N1-01/APPLICATION_VERIFICATION.md` | 存在（`PASS WITH ISSUES`；其 P3 项处理记录见 v0.2 §10，本报告未重新核验） |
| D-01…D-05 决策单 | `docs/decisions/D01-D05_DECISION_SHEET.md` | 存在；**未裁决** |
| N1.5 准备方案 | `docs/plans/N1_5_CONCEPT_STRESS_TEST.md` | 存在；**未执行** |
| 决策登记 | `DECISIONS.md` §3.1 | 已登记 D-01…D-05/Q-01/D-09/Q-10/阈值为待决（本次增量补齐） |
| 验收证据门 | `ENGINEERING_RULES.md` §3 第 4/5 条 | 已落地（T-048 第四批） |

---

## 2. 出口条件逐项检查

| # | 条件（v0.2 §8） | 结果 | 证据/缺口 |
|---|---|---|---|
| 1 | 产品愿景、范围、非目标经用户确认；**Q-01 已确认** | **未满足** | 用户尚未确认 §1/§1.1；Q-01 目标用户优先级**未决定**（`DECISIONS.md` §3.1） |
| 2 | 核心场景 S1–S11 经用户审阅；优先级/阶段/依赖一致；每场景有可执行验收方法 | **部分满足** | 文档侧一致（S1–S11、§3.1 摘要、阶段/依赖已对齐；见 `APPLICATION_VERIFICATION.md`）；但"经用户审阅"**未发生** |
| 3 | D-01…D-05 已裁决，或书面接受临时方案+风险 | **未满足** | 5 项均**未裁决**；无用户书面风险接受记录（`DECISIONS.md` §3.1、`PROJECT_STATE.md` §8） |
| 4 | 术语表/概念边界（§5.1）经独立评审；三概念未合并；Event↔Assertion↔Entity 明确；候选/权威分离明确 | **满足（有证据）** | `INDEPENDENT_REVIEW.md` + `REVISION_REVIEW_ROUND3.md` + `APPLICATION_VERIFICATION.md` 确认 §5.1 条款；三概念分离/关系明确 |
| 5 | 关键不变量（§6 含 6a/6b/锚点）可作 N2 设计约束引用 | **满足（有证据）** | v0.2 §6 已固化（含 6a/6b 与 6a→S5/S6/S11 锚点）；`APPLICATION_VERIFICATION.md` 确认条款存在；**N2 引用在 N2 启动后执行**（N2 计划任务承接 N1，见其 §2.2） |
| 6 | 独立于设计者的 Reviewer 出具评审结论；设计者不得自我验收 | **满足（流程已执行）** | 需求评审/三轮修订复审/应用验证均由 fresh 独立评审子代理出具；本验收报告的独立复核见 §6（待复核文件落盘后确认） |
| 7 | N1.5（Q-07）二选一记录明确 | **未满足** | D-09 未决定；N1.5 **未执行**、也未记录"不执行+接受风险" |
| 8 | 验收阈值（§3 全部指标）经用户确认或调参 | **未满足** | 阈值为建议值（20/20、≤10%、6/6 等），用户未确认 |

**统计：** 满足 3/8（#4/#5/#6）；部分满足 1/8（#2）；未满足 4/8（#1/#3/#7/#8）。

---

## 3. D-01…D-05 记录核对（不代为裁决）

| 编号 | 是否已正式记录为裁决 | 当前记录位置 |
|---|---|---|
| D-01 | **否（仅登记待决）** | `DECISIONS.md` §3.1；`docs/decisions/D01-D05_DECISION_SHEET.md` |
| D-02 | **否（仅登记待决）** | 同上 |
| D-03 | **否（仅登记待决）** | 同上 |
| D-04 | **否（仅登记待决）** | 同上 |
| D-05 | **否（仅登记待决）** | 同上 |

> 本次已增量补齐 `DECISIONS.md` §3.1 的待决登记（含 Q-01/D-09/Q-10/阈值）；**未添加任何"已批准"标记**，未改动决策内容。

---

## 4. 待用户决定事项（不代替用户决定）

1. **D-01…D-05**：逐项裁决，或书面接受"临时方案 + 风险登记"（若选后者，须记录于 `DECISIONS.md` 并由用户确认）。
2. **Q-01**：目标用户优先级（作者 / 研究者 / 内部平台）与首批场景。
3. **D-09 + Q-10（N1.5）**：二选一 —— (a) 执行 3 段文本手写建模并回填 G1；或 (b) 明确不执行 + 接受验证力风险（记入 `DECISIONS.md`）。若执行，需先确认材料来源与授权（Q-10）。
4. **§3 验收阈值**：确认建议阈值或给出调整值。

---

## 5. 结论与阻塞原因

**结论：`BLOCKED`（N1 未验收通过，保持未验收状态）。**

**阻塞原因（4 项，均为用户决定类，非工程缺陷）：**

1. 出口条件 #1：用户未确认愿景/范围/非目标，Q-01 未定；
2. 出口条件 #3：D-01…D-05 未裁决且无书面临时方案+风险接受；
3. 出口条件 #7：N1.5 二选一未记录；
4. 出口条件 #8：验收阈值未经用户确认。

**解除条件：** 上述 4 项由用户给出决定后，更新 `DECISIONS.md` 与 N1 记录，重新运行 T-037 检查；独立 Reviewer 复核后提交最终验收报告。

## 6. 独立复核

本报告按验收证据门（`ENGINEERING_RULES.md` §3）提交 fresh 独立评审复核（非设计者、只读）。复核文件：`agents/reports/N1-01/N1_EXIT_ACCEPTANCE_REVIEW.md`（`PASS WITH ISSUES`，7,713 B / `7B08DC25…F37C76`）。

复核结论要点：`BLOCKED` 判定成立（由 #1/#3/#7/#8 四项用户决定类缺口支撑）；未把未满足判为满足；D-01…D-05 确未裁决、无"已批准"误标；未越界。复核提出 3 项 P2 与若干 P3，已在本版修正/记录（见 §7）。

## 7. 复核问题处置

| ID | 严重度 | 问题 | 处置 |
|---|---|---|---|
| Q-01 | P2 | 复核文件在落盘前被列为已存在证据 | 本版已按实际文件与哈希登记（§1/§6） |
| Q-02 | P2 | #5 证据误引"N2 计划 §5"（其来源不含 N1 §6） | 已改为"v0.2 §6 + APPLICATION_VERIFICATION；N2 引用待 N2 启动后执行" |
| Q-03 | P2 | "P3 已修正"表述不准确 | 已改为"处理记录见 v0.2 §10，本报告未重新核验" |
| 其他 | P3 | 证据归属误引、缺命令/退出码、T-037 状态未同步 | 本版补充 §8 命令证据；T-037 已在 `TASKS.md` 置 `BLOCKED` 并登记报告路径 |

## 8. 核验命令与退出码（只读）

| 检查 | 命令 | 结果 |
|---|---|---|
| 基线哈希 | `Get-FileHash docs/product/N1_PRODUCT_REQUIREMENTS.md -Algorithm SHA256` | `81557E8B…B2E1`（exit 0） |
| v0.1 保留 | `Get-FileHash docs/product/N1_PRODUCT_REQUIREMENTS_v0.1.md` | `499FAA64…EFCD7`（exit 0） |
| 受管文件计数 | `Get-ChildItem -Recurse -File` 过滤 `.git`/备份 | 67→69（含本报告与复核） |
| 链接检查 | 全 `.md` 相对链接存在性检查 | 0 断链（exit 0） |
| 边界 | `git status --porcelain`、profile `package.json` | staged 0；`dependencies` 空（未安装插件） |

> 无动态运行测试：本验收为文档/证据核对，不涉及代码或数据库。

## 7. 未做事项（边界）

- 未裁决/未代填 D-01…D-05、Q-01、D-09/Q-10；
- 未执行 N1.5；未修改 N1 v0.2 内容；
- 未启动 N2（T-038 保持 WAITING）；
- 未安装插件、未改 Harness 配置、未创建业务代码/数据库、未执行 Git 操作。
