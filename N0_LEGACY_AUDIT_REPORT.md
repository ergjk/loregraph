# N0 Legacy 审计报告

**文档标识：** N0_LEGACY_AUDIT_REPORT
**阶段：** N0 — Legacy 资产审计与新项目立项
**状态：** 已提交，等待用户审阅
**审计日期：** 2026-10-31
**审计方式：** 纯只读静态审计。未连接数据库、未执行迁移、未运行测试、未执行 git 写操作、未修改 Legacy 任何文件。

> 证据规则：本报告中 `CONFIRMED` 表示有源码/DDL/文档原文可直接证明；`PLAUSIBLE` 表示合理怀疑但未复现；`UNKNOWN` 表示证据不足；`NOT_RUN` 表示未执行。**历史文档中的 PASS 一律不作为当前验证结论。**

---

## 1. 审计范围与未覆盖范围

### 1.1 已覆盖

| 范围 | 内容 |
|---|---|
| 源码 | `src/loregraph/` 全部 13 个模块（521 KB Python 中约 250 KB） |
| 数据库 | `migrations/001–004` 全部 4 个迁移（56 KB SQL） |
| 测试 | `tests/` 全部 17 个文件 + `scripts/` 6 个验收脚本 |
| 文档 | 18 份仓库内 Markdown（含 README、HANDOFF、PHASE2–6 各阶段文档、两份技术规格） |
| 环境 | `pyproject.toml`、`.venv`、`.pytest_cache` 既有产物 |

### 1.2 明确未覆盖

| 未覆盖项 | 原因 | 影响 |
|---|---|---|
| 真实 PostgreSQL 上的任何行为 | N0 禁止数据库操作 | 所有「PostgreSQL 通过」结论均为 `NOT_RUN` |
| 运行 pytest / 任何测试 | 运行会在 Legacy 目录写 `.pytest_cache`，违反只读边界 | 测试「当前是否通过」= `NOT_RUN` |
| Legacy 工作的 `git status` | 仓库属主为 `z`，执行身份为 `test123`；解除需写 `~/.gitconfig`，超出授权范围 | 是否存在未提交修改 = `NOT_VERIFIED` |
| 真实 LLM provider 行为 | 仓库内无 provider adapter（`README.md:109` 自述未实现） | 模型侧可靠性 = `UNKNOWN` |
| Legacy 之外的代码/数据 | 无授权、无资料 | 可能存在的 UI、回填脚本 = `UNKNOWN` |

### 1.3 并行审计与交叉核验

本报告由主代理自读关键路径，并委派三路只读审计代理（数据模型 / 运行时可靠性 / 测试证据）分头执行，结论由主代理合并。

主代理**独立复现**了以下关键断言，未发现代理误报：

| 断言 | 独立核验方式 | 结果 |
|---|---|---|
| `link_contributions` 无关系谓词列 | 主代理完整读取 `001:253-274` 定义 | 确认 |
| 迁移中无 offset/span/relation_type/predicate | 全迁移文件 grep | 零命中，确认 |
| 无 Event/Narrative/Reader 表 | 全迁移 `CREATE TABLE` 列表 | 20 张表，确认无 |
| 补丁已落地 | `extraction.py:68,273-274` 存在补丁新增签名 | 确认 |
| run 锁全程持有 | 主代理完整读取 `run_coordinator.py` | 确认（`:200-203`、`:131-149`） |
| PG-01…PG-12 未执行 | 主代理读取验收清单原文 | 确认（`:111`） |

**主代理修正了一处代理结论**：测试审计代理称 `final_review`/`finalization` 未被任何模块 import。实际 `final_review.py:14` 导入了 `finalization`。准确结论见 §5.3。

---

## 2. 位置、边界与环境盘点（N0-A）

### 2.1 候选仓库判定

工作目录 `D:\loregraph-next` 在接管时**为空**，不含任何代码或文档。磁盘上存在三个候选 Legacy 目录，按修改时间与版本控制状态判定：

| 候选 | 文件数 | 最新文件时间 | Git | 判定 |
|---|---|---|---|---|
| `D:\LoreGraph` | 13 | 2026-10-22 02:09 | 无 | Phase 1–2 早期 schema 快照，非权威 |
| `D:\loregraph-pipeline\loregraph-pipeline` | 71 | 2026-10-24 16:18 | 无 | 无版本控制的工作副本，非权威 |
| **`D:\loregraph-pipeline-phase6-review\loregraph-pipeline`** | **70**（266 含 `.git`/`.venv`） | **2026-10-25 21:47** | **有** | **← 权威 Legacy 库** |

判定依据：唯一受版本控制、最新、且含完整 Phase 3–6 测试与文档。

### 2.2 Legacy Git 状态

| 项 | 值 | 证据 |
|---|---|---|
| 分支 | `main` | `.git/HEAD` |
| HEAD | `8f6f316b7c9d9e8feee8e2c9627999f60d5506f1` | `.git/refs/heads/main` |
| remote | **无** | `.git/config` 无 `[remote]` 段 |
| 工作区状态 | `NOT_VERIFIED` | `git status` 被 dubious ownership 拒绝；解除需写用户级 config，未获授权 |

HEAD 提交信息的含义（据 `LOREGRAPH_AGENT_HANDOFF.md:59` 记载）：`fix(phase6): recover threshold review after lost commit acknowledgement`。

### 2.3 新项目（Next）状态

| 项 | 值 |
|---|---|
| 路径 | `D:\loregraph-next` |
| Git | 已 `git init -b main`，**无提交**（unborn branch），暂存区 0 文件 |
| 文件 | 4 份项目书 + 1 个启动包 zip |
| 仓库路径与 Legacy 隔离 | 是，物理独立目录、独立 Git 仓库 |

### 2.4 开发环境

| 项 | 值 | 证据 |
|---|---|---|
| Python | 3.14.7（`.venv`） | `\.venv\Scripts\python.exe --version` |
| 声明要求 | `>=3.11` | `pyproject.toml:10` |
| 运行时依赖 | **`dependencies = []`**（空） | `pyproject.toml:11` |
| 可选依赖 | `pytest>=8.0`（dev）、`psycopg[binary]>=3.2,<4`（postgres） | `pyproject.toml:14-16` |
| 已装包 | `psycopg`、`psycopg_binary`、`pytest`、`colorama`、`iniconfig`、`packaging`、`pluggy`、`pygments`、`tzdata` | `\.venv\Lib\site-packages` |
| 配置文件 | **无 `.env` / 无 `config.*`** | 递归搜索 |
| 数据库连接 | 硬编码 + `getpass` 交互密码，**无环境变量** | 三路代理一致确认 |

**环境风险**：venv 为 Python 3.14.7，而项目声明 `>=3.11`。3.14 属很新的解释器版本，未来在 Next 中复现 Legacy 行为时存在第三方库（尤其 `psycopg` 二进制 wheel）兼容性差异，须在 N3 明确基线版本。

### 2.5 文件清单与证据索引

```
70 个文件 / 772,160 字节（排除 .git/.venv/__pycache__/.pytest_cache）
├── .py      38 个   521,063 B   源码 13 + 测试 17 + 脚本 6 + examples 2
├── .md      18 个   165,186 B   项目书 4 + 阶段报告 14
├── .sql      6 个    55,629 B   迁移 4 + 测试 SQL 2
├── .patch    1 个    15,861 B   Phase 6 恢复补丁（已过期，见 §6.3）
├── .toml     1 个       581 B
└── 其他      4 个       780 B
```

| 关键文件 | 大小 | 证据价值 |
|---|---|---|
| `src/loregraph/postgres_extraction_repository.py` | 34 KB | 锁生命周期、提交事务、`record_failure` 守卫 |
| `src/loregraph/review_lifecycle.py` | 31 KB | 审核状态机、决策幂等 |
| `src/loregraph/curated_operation_applier.py` | 25 KB | 7 类人工策展操作 |
| `src/loregraph/final_review.py` | 22 KB | 终局审查 |
| `src/loregraph/threshold_repository.py` | 19 KB | 阈值处理、快照 |
| `migrations/001_initial_schema.sql` | 30 KB | 20 张表、触发器、视图 |
| `tests/phase6/test_run_coordinator.py` | 51 KB | 41 个协调器用例 |
| `PHASE6_POSTGRES_ACCEPTANCE_CHECKLIST.md` | 18 KB | PG-01…PG-12 权威清单 |

---

## 3. 现有系统实际形态（CONFIRMED）

### 3.1 产品定位的自我描述与 Next 目标不一致

Legacy 自述为「**世界观批量抽取流水线**」：

- `README.md:1`：`# LoreGraph — 世界观批量抽取流水线`
- `pyproject.toml:6`：`A deterministic, budget-capped worldbuilding extraction pipeline`

Next 的目标是「**长篇小说知识构建与叙事理解平台**」。这不是措辞差异，而是领域模型的根本差异（详见 `N0_PRODUCT_GAP_ANALYSIS.md`）。

### 3.2 数据库：20 张表，纯实体/关系模型

`projects`、`runs`、`run_slices`、`slice_attempts`、`entities`、`source_identity_bindings`、`slice_entity_contributions`、`review_stages`、`snapshots`、`review_reports`、`review_decisions`、`curated_operations`、`entity_aliases`、`entity_redirects`、`link_contributions`、`llm_invocations`、`slice_exceptions`、`missing_links`、`audit_events`、`entity_attribute_overrides`。

加 2 个视图：`v_current_slice_entity_contributions`、`v_current_link_contributions`。

**核心判断：** 三个产品要求必须区分的概念在数据层完全不存在。

| 概念 | 是否存在 | 证据 |
|---|---|---|
| Event（故事事件） | **无独立表**。仅 `entity_type` 枚举含 `'事件'`（`001:92`），事件即普通实体，无参与者/故事时间/地点/因果字段 | 主代理核验 |
| Narrative Unit（叙事单元） | **无表、无字段**。全迁移 grep `narrative` 零命中 | 主代理核验 |
| Reader Knowledge State（读者认知） | **无表、无字段**。全迁移 grep `reader` 零命中 | 主代理核验 |
| Clue / Interpretation / Narrative Thread | **均无** | 数据模型审计 |
| Fact（事实） | **无表**。事实只存在于 `core_attr` 自由文本数组与 `link_snippet` | 数据模型审计 |

### 3.3 关系与证据的表达能力缺陷（CONFIRMED）

- **关系无谓词**：`link_contributions`（`001:253-274`）只有 `source_contribution_id → target_entity_id` 与 `link_snippet`，**没有关系类型列**。系统无法查询「谁杀了谁」，只能全文匹配 ≤150 字摘要（`001:262`）。
- **证据无坐标**：无 `offset`/`span_start`/`span_end`/`chunk_id` 列。定位靠「在 `source_text` 里按未固化的空白归一规则反查摘录」（`TECHNICAL_SPEC_v1.1:201`）。同一摘录多次出现时无法区分。
- **属性结构性不对称**：抽取侧 `core_attr` 是字符串数组（`001:124`），人工侧 `entity_attribute_overrides` 是 key/value（`003:9-10`）。两侧模型不可对齐。
- **尝试未绑定原文版本**：`slice_attempts`（`001:61-77`）无 `source_hash`/revision 列，原文一旦修改，历史证据「可在原文中找到」这一不变式即失效且不可检测。

### 3.4 可靠性机制中真正有价值的设计（CONFIRMED）

Legacy 在 Phase 6 建立了一套**值得继承的恢复协议**：

1. **session 级 advisory lock 全程持有**：协调器入口加锁（`run_coordinator.py:88-89`），整轮调用期间持有，仅在退出时释放（`:131-149`）；`commit_extraction()` 默认释放但协调器显式传 `retain_run_lock=True`（`:200-203`）。
2. **持久 pending 标记与提交同事务**：`commit_extraction` 在同一事务内 `threshold_check_pending = TRUE`（`postgres_extraction_repository.py:596-602`），阈值事务成功后才清零（`threshold_repository.py:214-217, 244-247, 270-273, 336-339`）。这消除了「已提交但未后处理」的静默丢失。
3. **未知提交结果不盲重试**：`commit_outcome_unknown` 分支用 `get_commit_state` 只读核对，只有「精确 attempt 且为 `current_successful`」才认定已提交，否则返回 `reconciliation_required` 且**不写任何状态**（`run_coordinator.py:222-250`）。
4. **失败记录不得降级成功**：`record_failure` 双重防线——Python 守卫 `if slice_status == "succeeded" or attempt_status == "committed": return`（`:657-660`）+ SQL 谓词 `WHERE status IN ('processing','exception')`（`:674-681`）。
5. **空队列不等于完成**：`idle` 与 `completed` 明确分离（`run_coordinator.py:215-217`、`:273-275`）。
6. **人工覆盖强制绑定决策**：`entity_attribute_overrides.decision_id` 外键指向 `review_decisions`（`003:11`），人工修改模型结论必须留下决策依据。
7. **快照不可变**：`snapshots` 有不可变触发器（`001:553-561`），每阶段唯一（`001:162`）。

### 3.5 系统当前并不构成一个可运行产品（CONFIRMED）

| 事实 | 证据 |
|---|---|
| 协调器无任何生产入口，仅被测试与手工脚本引用 | `run_coordinator.py:36` 为唯一定义，其余引用全在 `tests/` |
| 协调器**从不把 run 置为 `completed`** | `run_coordinator.py:273-275` 明示「没有将 run 标记为 completed」 |
| src 内是两条互不相连的顶层链，均无驱动者 | `run_coordinator` 链（imports extraction/repository/threshold_repository）与 `final_review → finalization` 链（`final_review.py:14`），无 CLI、无 main |
| 抽取→阈值→终局→导出**从未被一条测试串起来** | 测试证据审计 |
| 无 UI、无 API、无 CLI | 全仓无入口文件 |
| 无真实 LLM provider adapter | `README.md:109` 自述，全仓无 adapter 实现 |

**结论：** Legacy 是「一组边界清晰、局部经过严格单元测试的可靠性内核模块」，**不是一个可运行、可验收的系统**。

---

## 4. 测试与验收证据的真实状态（N0-C）

### 4.1 可自动收集的测试

| 范围 | 用例数 | 是否碰数据库 |
|---|---|---|
| `tests/phase3` | 19（identity 10 + gateway 9） | 否 |
| `tests/phase4` | 11 | 否 |
| `tests/phase5` | 56 | 否 |
| `tests/phase6` | 41 | 否（全 Fake） |
| **pytest 合计** | **127** | **0 个碰真实数据库** |

127 与 `.pytest_cache/v/cache/nodeids` 记录的 127 个 nodeid 完全一致，说明该集合确曾被执行收集。

### 4.2 真实 PostgreSQL 测试的真实形态

存在 1 个 phase3 + 4 个 phase6 手工脚本 + 6 个 `scripts/` + 2 个 SQL 文件连接真实 PostgreSQL，但：

- **全部是 `main()` 手工脚本，pytest 收集 0 个**（nodeids 中无任何 phase6 集成脚本条目）。
- **需要交互输入密码**（`getpass`），无法在 CI 无交互运行。
- **无 conftest.py、无 CI 配置、无环境变量**（全仓 grep `os.environ|getenv|DATABASE_URL|PG*` 零命中）。
- **无任何执行日志入库**，因此「是否通过」无法复核。

### 4.3 Phase 6 验收的真实状态

`PHASE6_POSTGRES_ACCEPTANCE_CHECKLIST.md` 是该阶段的权威清单，其自身记录：

| 项 | 状态 | 证据 |
|---|---|---|
| PG-01 … PG-12（全部 12 个真实验收用例） | **Not run** | `:111` |
| 验收签署 | **Pending** | `:113` |
| 隔离单元测试 | Phase 6: 38 passed；Phase 3/4/5: 86 passed | `:110` |
| PostgreSQL 锁行为 | 「仍未验证」 | `:27` |

**这是本阶段最重要的单一事实：Legacy 从未通过真实 PostgreSQL 验收。**

### 4.4 文档数字自相矛盾（CONFIRMED）

| 文档 | 声称 | 当前可收集 | 判定 |
|---|---|---|---|
| `PHASE6_..._CHECKLIST.md:110` | Phase 6: **38** passed | **41** | 过期，差 3 例 |
| `LOREGRAPH_AGENT_HANDOFF.md:56` | Phase 6 定向 **41** passed | 41 | 数字一致，但「passed」不可复核 |
| `PHASE6_..._CHECKLIST.md:110` | Phase 3/4/5: **86** passed | 19+11+56 = 86 | 精确吻合 |
| `LOREGRAPH_AGENT_HANDOFF.md:57` | 全量 **127** passed | 127 | 数字一致，但「passed」不可复核 |
| `PHASE3_SIGNOFF.md:9`、`README.md:99`、`PHASE3_TEST_REPORT.md:20` | phase3 **17** 项 | **19** | 过期，差 2 例 |

**结论：** 「127 passed」这个数字在文档间流转，但没有任何一份产物能证明它对应当前 HEAD。`lastfailed = {}` 不等于全绿（空缓存不是通过证明）。

### 4.5 六个关键可靠性场景的覆盖情况

| 场景 | 判定 | 说明 |
|---|---|---|
| ① 两执行者并发抢同一 run | **仅假件** | 无真实 PG 双协调器竞争测试 |
| ② 提交成功后、阈值处理前崩溃 | **仅进程内异常**，非真实进程崩溃 | 清单 PG-06 自标未跑；HANDOFF 亦声明代理异常不可代替 |
| ③ 阈值提交成功但 ACK 丢失 | **有手工脚本**（真实 PG） | 但其中协调器版含死代码，`main` 不调用 |
| ④ 模型调用结果未知 | **仅 mock** | 无真实 adapter |
| ⑤ 失败记录覆盖已成功状态 | **完全无测试** | 生产守卫 `:657-660` 无任何测试锚定，且 Fake 未实现该守卫 |
| ⑥ 重复恢复不重复写入 | **部分真实 PG** | 仅串行重复，无并发重复恢复 |

---

## 5. 关键结论

### 5.1 一句话结论

Legacy 是一套**领域模型错误、但可靠性内核实证扎实**的系统；它的可靠性与治理经验应当被吸收，它的数据模型与产品定位不应被继承。

### 5.2 三类资产的价值梯度

| 层次 | 价值 | 代表 |
|---|---|---|
| **可靠性内核** | 高，可直接借鉴设计 | 锁生命周期、pending 标记、未知结果对账、失败不降级、快照不可变、决策驱动的人工覆盖 |
| **工程机械化** | 中，需改造 | 幂等键体系、预算网关、分片版本化、7 类策展操作 |
| **领域模型** | 低，须重建 | 20 张表、实体为中心的知识模型、无叙事维度的证据定位 |
| **文档权威性** | 负，须废弃 | README/PHASE*/HANDOFF 的状态描述已过期或矛盾；`.patch` 已过期 |

### 5.3 必须向用户前置说明的两个认知纠偏

1. **「Phase 6 已完成」不成立。** 单元级行为有 41 个严格用例，但集成级从未验收，且系统无入口、无端到端。准确表述是「Phase 6 单元级设计已实现，集成级未验收，产品级未接线」。
2. **旧风险表已过时，不能直接沿用。** `LOREGRAPH_SYSTEM_ARCHITECTURE.md:567-577` 列出的「commit 后释放锁/阈值在另一事务」等风险，在 HEAD `8f6f316` 上已被持久 pending 标记 + 全程持锁修复。真正的当前风险已转移为**状态机缺口**（`processing` 无重领、阈值跨档不重算、`blocked` 四义混用），详见 `N0_TECHNICAL_RISK_REGISTER.md`。

---

## 6. 附录

### 6.1 证据定位速查

| 主题 | 文件:行 |
|---|---|
| 20 张表 | `migrations/001_initial_schema.sql:9-349`、`003:5` |
| 关系无谓词 | `001:253-274` |
| 证据无坐标 | `001:115-128`；`TECHNICAL_SPEC_v1.1.md:201` |
| 锁生命周期 | `postgres_extraction_repository.py:80-101, 256-314`；`run_coordinator.py:88-89, 131-149` |
| pending 标记 | `004:5-6`；`postgres_extraction_repository.py:596-602`；`threshold_repository.py:214-217, 244-247, 270-273, 336-339` |
| 未知结果对账 | `run_coordinator.py:222-250` |
| 失败不降级 | `postgres_extraction_repository.py:657-660, 674-681` |
| 人工覆盖绑决策 | `003:11` |
| 快照不可变 | `001:553-561` |
| PG-01…12 未跑 | `PHASE6_POSTGRES_ACCEPTANCE_CHECKLIST.md:111, 113` |
| 无生产入口 | `run_coordinator.py:36`（全仓引用均在 tests/） |
| README 过期 | `README.md:7, 209` |

### 6.2 本次审计刻意未做的事

- 未运行任何测试，因此本报告**不含任何当前执行结果**。
- 未连接任何数据库，因此不掌握任何实际数据状态。
- 未修改 Legacy 任何文件、未改数据库、未迁移数据。
- 未把历史 PASS 表述为当前通过。
- 未对 `D:\LoreGraph` 与 `D:\loregraph-pipeline` 做深度审计（非权威库，仅做定位比对）。
