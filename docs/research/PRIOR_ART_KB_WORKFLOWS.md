# 前期工作：长文本知识库/协作/版本 prior art（只读调研）

> AI 生成声明 / AI-Generated Notice：只读调研摘要；**不复制代码、不引入依赖**；外部项目许可/能力以各自官方为准，未逐一实测。

## 1. 为什么调研

用户确认目标为"可维护、可记录版本的长文本知识库 + AI 接口"。在自研前先确认：**哪些轮子已存在、能复用到什么程度、哪些必须自研**。结论：无完整开箱实现；可组合出 70–85% 骨架，核心证据/版本/变更语义仍需自研。

## 2. Prior art（按能力分组）

### A. Wiki / 协作文本 + 版本
| 项目 | 已有能力 | 参考价值 |
|---|---|---|
| [Wikisource Proofread](https://en.wikisource.org/wiki/Help:Proofread) | 校对、页面历史、版本对比、协作 | 文本版本/校对流程 |
| [Wikidata](https://www.wikidata.org/) / Wikibase | claims + references + revision history + API | 知识/证据/版本骨架 |
| [Wikisource + Wikidata](https://upload.wikimedia.org/wikipedia/commons/a/a3/%28WM-CL%29_Wikisource_Conference_2025_-_Wikisource_y_Wikidata_juntos_-_Lecciones_de_la_Conferencia_Wikisource_2025.pdf) | 文本与结构化数据关联 | 原文-知识关联模式 |

### B. 证据锚定 / 研究知识
| 项目 | 已有能力 | 参考价值 |
|---|---|---|
| [Nanopublications](https://nanopub.net/docs/handbook/nanopublication/) | claim + provenance + 发布/版本（RDF） | 断言-溯源-版本模型 |
| [ORKG](https://orkg.org/) | 研究贡献→结构化 claim/比较 + provenance | 主张/比较模型 |
| [Taguette](https://www.taguette.org/fr/) | 长文本摘录/编码/协作 | 证据切片与人工编码 |
| [Recogito](https://www.recogito.pelagios.org/help/faq) | 协作标注、W3C Annotation/TEI 导出 | 标注模型 |
| [FromThePage](https://fromthepage.com/) | 众包转录/版本化/审校 | 转录协作工作流 |

### C. 古籍/文本库与校勘
| 项目 | 已有能力 | 参考价值 |
|---|---|---|
| [Chinese Text Project（ctext）](https://ctext.cn/tools) | 古籍全文、检索、平行段落、数据接口 | 多来源文本对照 |
| [Kanseki Repository](https://www.kanripo.org/) | 汉籍 Git 仓库、TEI 化 | 中文古籍 Git 管理 |
| [古籍智能整理平台（北大）](https://gujiai.pkudh.net/ai-collation/index.html) / [识典古籍](https://library.suda.edu.cn/df/fd/c4807a712701/pagem.htm) | OCR/校勘/版本对照 | 古籍版本与校勘 |
| [CollateX](https://collatex.net/) / [Versioning Machine](http://v-machine.org/) | 异文对齐/多版本并列 | 跨版本对齐 |

### D. 版本/类 Git 数据
| 项目 | 已有能力 | 参考价值 |
|---|---|---|
| Git/GitHub PR | 不可变版本、diff、PR 审阅 | 原文版本 + 审阅流程 |
| [Dolt](https://www.dolthub.com/) | SQL + commit/branch/diff/merge | 数据库内类 Git |
| [TerminusDB](https://terminusdb.com/) | 版本化图数据库 | 版本化知识图谱 |
| [Manubot](https://manubot.org/) / [Standard Ebooks](https://standardebooks.org/) | GitHub 长文本协作/审阅 | PR 式工作流 |

### E. 自托管 AI 知识库（新兴）
| 项目 | 已有能力 | 参考价值 |
|---|---|---|
| [agent-knowledge-base](https://github.com/mothieras/agent-knowledge-base) | 混合检索、证据回查、HTTP/MCP、评测 | AI 接口/证据回查参考 |

## 3. 组合结论

| 我们的需求 | 可复用 | 仍需自研 |
|---|---|---|
| 原文多版本 | Git + TEI 模式 | 版本链与知识层打通 |
| 类 Git 数据版本 | Dolt/TerminusDB 语义 | 四层版本/变更集/审批 |
| 知识/证据模型 | Wikibase/Nanopub/ORKG 模型 | 长文本坐标/引文校验 |
| 多版本对照 | CollateX/Versioning Machine | 跨作品对齐/解释层 |
| 协作审阅 | GitHub PR/Manubot | 产品内 ChangeRequest |
| Wiki 呈现 | Wikisource/MediaWiki 模式 | 定制视图 |
| AI 接口 | OpenAPI/MCP/JSON-LD | 契约/稳定 ID/游标 |

## 4. 决策建议

1. **不引入服务型组件**（Wikibase/Dolt/TerminusDB）作为默认；先做契约与自研核心；如需引入，走 G-07 批准。
2. **复用标准/流程**：TEI（文本结构）、W3C Annotation（引文区域）、CTS URN（引用）、Git/PR（版本/审阅）、JSON-LD/OpenAPI（接口）。
3. **不复制代码**；外部项目许可需逐一确认（NovelCanon NOASSERTION、lore-weave AGPL 已知红线）。
4. 登记到研究索引 R-017；后续如评估组件，另立提案。

**状态：** REFERENCE；未实测、未引入。
