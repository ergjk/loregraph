# 预生产测试输入清单（PREPROD INPUT CHECKLIST，待用户提供）

> **AI 生成声明 / AI-Generated Notice：** 本文件由 AI 代理（DeepSeek Harness）在用户授权、评审与登记流程下生成或维护；可能存在未经人工逐字复核的内容。状态事实以 `PROJECT_STATE.md` 为准，决策效力以用户批准与 `DECISIONS.md` 为准；未经用户验收，不构成生产承诺。Content is AI-generated/assisted under user authorization; verify before production use.

| 项 | 值 |
|---|---|
| 用途 | 逐项列明 staging 真实抽取验收所需输入；**未齐不执行** |
| 状态 | **待提供（2026-11-17）**；状态列：`待提供` / `已提供` / `不适用` / `需批准` |
| 安全 | **不要把密钥/密码/原文直接贴到聊天或提交仓库**；使用约定安全渠道/环境变量；本清单只登记"是否存在" |

## A. 授权与决策（最高优先级）

| ID | 输入 | 必需 | 提供形式 | 状态 |
|---|---|---|---|---|
| A-01 | D-10 技术栈与依赖安装批准（Python 版本、允许包、安装方式） | 必需 | 决策回复/`DECISIONS.md` 登记 | 待提供 |
| A-02 | 外部模型处理原文批准：服务商/模型/端点/数据处理条款（不训练/留存）/调用上限 | 必需 | 书面确认 + 端点信息（密钥另渠道） | 待提供 |
| A-03 | 样本文本授权：篇目/来源/版权/无敏感信息确认 | 必需 | 清单 + 文件存放位置（不入仓库） | 待提供 |
| A-04 | staging 数据库授权：连接信息、读写账号、隔离确认（非生产） | 必需 | 安全渠道（不贴聊天） | 待提供 |
| A-05 | 密钥管理方式：API key/DB 密码的提供与轮换责任 | 必需 | 约定渠道（环境变量/密钥管理） | 待提供 |
| A-06 | 成本/时间预算：token/费用上限、允许时长 | 必需 | 数字（示例：单次 ≤ X 元/token） | 待提供 |
| A-07 | 验收责任人与通过/失败处置（回退/放宽/重测） | 必需 | 人名 + 规则 | 待提供 |
| A-08 | 是否允许安装依赖/服务（非 Docker） | 必需 | 是/否 + 范围 | 待提供 |

## B. 环境与运维

| ID | 输入 | 必需 | 形式 | 状态 |
|---|---|---|---|---|
| B-01 | staging 主机/OS/CPU/内存/磁盘 | 必需 | 规格 | 待提供 |
| B-02 | PostgreSQL 版本（建议 18.x）/扩展（是否 pgvector） | 必需 | 版本号 | 待提供 |
| B-03 | staging 网络：模型端点出口白名单/TLS/代理 | 必需 | 规则 | 待提供 |
| B-04 | 备份/恢复策略与证据存储位置 | 必需 | 路径/策略 | 待提供 |
| B-05 | 允许的部署方式（本机/服务器；Docker 是否继续禁止） | 必需 | 选项 | 待提供 |

## C. 数据与评测集

| ID | 输入 | 必需 | 形式 | 状态 |
|---|---|---|---|---|
| C-01 | 授权样本文本（建议 1–3 部，10 万–100 万字级；txt/epub 等） | 必需 | 安全路径/格式 | 待提供 |
| C-02 | 章节/段落结构元数据（章号、标题、顺序） | 必需 | JSON/CSV | 待提供 |
| C-03 | 金标准抽取集：实体/事件/断言/揭示（覆盖倒叙/误信/身份反转/多证据） | 必需 | 表格/JSON | 待提供 |
| C-04 | 防剧透问题集：问题 + 阅读位置 P + 期望答案 + 期望不泄漏信息（建议 20–50 条） | 必需 | 表格 | 待提供 |
| C-05 | 指标阈值：精确率/召回率/证据覆盖/RKS 泄漏率/延迟/成本 | 必需 | 数值 | 待提供 |
| C-06 | 数据分级：是否含个人隐私/敏感信息/脱敏要求 | 必需 | 说明 | 待提供 |

## D. 生产安全边界

| ID | 输入 | 必需 | 形式 | 状态 |
|---|---|---|---|---|
| D-01 | 生产库保持只读/不连接的确认 | 必需 | 书面确认 | 待提供 |
| D-02 | 未来生产试点范围（若有）与只读/脱敏要求 | 可选 | 说明 | 待提供 |
| D-03 | 事故/回滚联系人与流程 | 必需 | 名单/流程 | 待提供 |

## 提供方式与具体位置（已创建，均在工作区外）

### 1. 样本文本 / 评测集 → `D:\loregraph-data\`
```text
D:\loregraph-data\
├─ README.txt                      # 说明（已创建）
├─ samples\<novel-id>\text.txt     # 授权样本文本（UTF-8）
├─ samples\<novel-id>\meta.json    # 章节/段落结构
└─ eval\
   ├─ gold.json                    # 金标准（实体/事件/断言/揭示）
   ├─ questions.csv                # 防剧透问题集
   └─ thresholds.json              # 指标阈值
```
操作：把这些文件放到上述目录（可用资源管理器/记事本）；**不要复制进 `D:\loregraph-next`**。放好后告诉我目录名即可，我只会登记路径与 SHA256，不会把原文提交到 Git。

### 2. 模型/key → `D:\loregraph-secrets\model.env`（已创建，只需填 3 行）

```text
D:\loregraph-secrets\
├─ model.env.template   # 模板（英文 3 行说明）
├─ model.env            # ★ 你唯一需要填的模型文件（已创建，key 留空）
├─ staging.env.template # staging 数据库模板
├─ staging.env          # staging 数据库凭据（仅 staging，勿填生产）
└─ README.txt           # 说明
```

**model.env 内容（打开填入第 3 行即可，前两行已预置默认值，可改）：**
```ini
MODEL_BASE_URL=https://api.deepseek.com/v1
MODEL_NAME=deepseek-chat
MODEL_API_KEY=在这里粘贴你的 API Key
```
- 只支持 **OpenAI 兼容接口**（`/chat/completions`）；换服务商改 `MODEL_BASE_URL`/`MODEL_NAME` 即可；
- **不要把 key 贴到聊天/仓库**；不要把生产库填进 `staging.env`；
- 填好后告诉我一声，我会运行只读检查（不打印 key）：
  `python scripts\harness\check_model_env.py`（检查格式）、`--ping`（最小连通测试，不含小说文本）。

### 3. 数据库凭据 → `D:\loregraph-secrets\staging.env`
```ini
STAGING_PGHOST=...
STAGING_PGPORT=5432
STAGING_PGUSER=...
STAGING_PGPASSWORD=...
STAGING_PGDATABASE=...
```
仅填 **隔离 staging 库**；生产库不连不写。

### 4. 融合/重命名样本（已生成，可直接用）
- 源素材：`D:\loregraph-data\samples\魔女学院_第1-200章.txt`、`..._第201-400章.txt`（你已放置，工作区外）；
- 融合+重命名输出：`D:\loregraph-data\samples\fused_renamed\text.txt` + `meta.json`
  （4 章 = 1、2、201、202；重命名：杨月涵→林昭、白姐姐→苏晚、魔女学院→星澜学院 等）；
- 可自行改 `D:\loregraph-data\rename_map.json` 后重跑 `python scripts\harness\prepare_fusion_sample.py`。

### 5. 决策/授权类（A-01/A-02/A-03/A-07/A-08、D-01）→ 直接在对话回复
例如："A-01 批准：Python 3.14；A-02 批准：使用 model.env 中模型；A-03 授权 D:\loregraph-data\samples；A-06 预算：…元；A-07 验收人：我；D-01 生产库不连不写"。我会登记到 `DECISIONS.md`。

### 6. 预算/阈值数字（A-06/C-05）→ 对话给数字或写入 `eval/thresholds.json`

## 完整判定

- 全部"必需"项状态为 `已提供` 或经用户明确 `不适用` → 进入 P1 staging 就绪；
- 任一必需项缺失 → 保持 `BLOCKED`，不执行真实模型/真实样本测试。
