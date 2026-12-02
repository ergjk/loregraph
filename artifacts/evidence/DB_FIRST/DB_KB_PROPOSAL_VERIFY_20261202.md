# DB-first P0 提案/评审包 — 验证证据（2026-12-02）

> **AI 生成声明：** 本文件由 AI 代理生成；内容为本地验证记录，非独立 QA 验收。

## 1. 目标与范围

- 目标：在**不修改已批准基线/ADR/契约/schema**的前提下，产出 G-01/G-02/G-03 修订提案（N1 产品基线、ADR-008、ADR-007）与 G-04 契约评审包。
- 范围：仅文档（`docs/`）+ 台账/状态登记，无代码行为变更、无迁移、无 DB、无模型调用。
- 约束遵守：未安装依赖、未连数据库、未改 `migrations/`、未改 N1/ADR 正文、未执行 DDL、未 Git 提交。

## 2. 产出文件

| 文件 | 类型 | 说明 |
|---|---|---|
| `docs/decisions/DB_KB_BASELINE_REVISION_PROPOSAL.md` | 新建 | N1 v0.4.0 编辑清单 N1-1…N1-11；ADR-010 草案（PG 唯一权威、ADR-008 替代、ADR-007 修订） |
| `docs/contracts/CONTRACT_V0_REVIEW.md` | 新建 | G-04 评审包：P0=0/P1=7/P2=8、开放决策 D-C01…D-C05、冻结条件 |
| `docs/contracts/KNOWLEDGE_CONTRACT.md` | 修订 | v0.1.0 → **v0.1.1 DRAFT**（修复 C-01…C-08、C-10…C-11、C-13…C-15 的契约文本部分） |

同步登记：`docs/plans/DB_FIRST_GATES.md`（G-01…G-04 状态）、`TASKS.md`（T-134/T-135）、`BACKLOG.md`（BL-017…BL-020）、`PROJECT_STATE.md`（头部/§1/§9.1/§10）、`docs/README.md`、`FILE_MAP.md`。

## 3. 验证命令与结果

| 检查 | 命令 | 结果 |
|---|---|---|
| Python 语法 | `python -m compileall -q src` | exit 0（`VERIFIED`） |
| 单元测试 | `python -m unittest discover -s tests\unit -q` | exit 0，`OK`（`VERIFIED`） |
| 密钥/远程扫描 | `python src/loregraph/release_check.py` | exit 0，`{"ok": true}`（`VERIFIED`） |
| 预提交检查 | `powershell -File scripts/harness/precommit_check.ps1` | 登记前 file-count FAIL（预期：registered=273/disk=283）；登记 #274–#276 并修正文件计数过滤器后 **PASS**：registered=276/disk=283/diff=7，exit 0（`VERIFIED`） |

环境：Windows + Python 3.14 + 本仓库；未连接数据库，未调用模型。

## 4. 证据可信度与限制

- 文档内容：`UNVERIFIED`（草案，待用户批准/独立评审；本证据只证明“文件存在 + 机械检查通过”）。
- G-04 评审为 **Lead 自审，非独立 QA**；G-09 独立 QA 仍缺失，因此不满足“G-04 完成”的独立评审条件。
- 契约 v0.1.1 仍为 `DRAFT`；D-C01…D-C05 未确认前不得冻结或进入迁移设计。
- 未验证：JSON Schema、迁移、DB 行为、性能、AI 接口。

## 5. 后续

1. 请求用户批准 G-01…G-03、确认 D-C01…D-C05；
2. 批准后生成 JSON Schema 骨架（仍不写 DB）并冻结契约 v1.0.0；
3. 用户明确批准后再 Git 提交/推送（AGENTS AP-11）；在此之前不改 N1/ADR 正文、不做迁移。

## 6. 结论

文档产出与本地机械检查（语法、单测、密钥/远程扫描、文件计数）全部通过；提案与评审包均为 **DRAFT/PENDING USER**，不构成基线变更或实现授权。`release_check.py` 运行会重写 `artifacts/evidence/N8/RELEASE_CHECK.json`（生成物，预期副作用）。
