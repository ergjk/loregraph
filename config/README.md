# config/ — 设计/登记配置（**非 Harness 运行时配置**）

> ⚠️ **重要：本目录不产生任何运行时效果。** DSH Harness **没有项目级配置文件概念**；插件/MCP/Hook/权限均为 **profile 级**，修改会影响该 profile 下所有工作区（含 Legacy），需 AP-13/AP-14/AP-06/AP-08 批准（审计 §2、§4.2–4.7）。

| 项 | 值 |
|---|---|
| 用途 | 存放**设计稿/登记表**（如 Skills 目录、MCP 设计），供人类阅读与评审 |
| 真正的运行根 | Skill 运行根 = `.dsh/skills/`（原生 rank 100，Phase C 建）；角色契约 = `agents/roles/` |
| 状态 | 索引已建（S2）；`skills/`、`mcp/` 内容待 Phase C/E |

## 1. 计划内容

| 路径 | 内容 | 阶段/前置 |
|---|---|---|
| `config/skills/SKILLS_CATALOG.md` | Skills 清单、触发、权限、维护者、最后验证日期（**仅登记**；正文在 `.dsh/skills/`） | Phase C（AP-03/HD-01） |
| `config/mcp/MCP_DESIGN.md` | MCP 候选、工具、权限、数据边界、回滚（默认 **0 安装**） | Phase E（HD-03） |

## 2. 禁止

- 不得把 `config/` 当作运行时配置目录；不得据此修改 profile / 全局配置。
- 不得在项目内写凭据、令牌、连接串秘密值。
- 不得创建空壳设计文档冒充已完成（占位须写状态与前置）。
