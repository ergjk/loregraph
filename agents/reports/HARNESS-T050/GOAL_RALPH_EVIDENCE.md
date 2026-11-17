# T-050 原生 goal-round-driver / tool-ralph 行为证据与差距结论

| 项 | 值 |
|---|---|
| 任务 | T-050（只读实测；**未创建 goal、未执行 ralph、未改配置**） |
| 日期 | 2026-10-31 |
| 方法 | 读取已安装包 README/源码与 `dsh-base` 配置；读取当前会话 goal 状态；未做运行态触发（无 mutation） |
| 结论状态 | 静态/配置证据 `DOCUMENTED`（`CONFIRMED` 仅限读取事实）；**运行态行为 `NOT_RUN`** |
| 边界 | 未安装插件、未改 Harness 配置、未启动 N1/N2 变更、未写 Legacy |

---

## 1. goal-round-driver（`@deepseek-ai/dsh-goal-round-driver`）

**证据（README.zh.md）：**

1. 同会话内自动继续 active goal：前提是 agent 空闲、**续行已启用**、Round 额度仍有剩余（`:12`）。
2. 每个 Round = 模型另一次推进机会；**只有进入模型历史的 Round 消耗额度**，人类消息与陈旧预留不消耗；额度耗尽记录稳定代码 `round-limit` 的 blocker（`:12,49,53`）。
3. 停止条件：轮次因 max tokens 结束、持久性写入失败、agent 被取消、插件卸载、Round 上限耗尽（`:53`）。
4. **resume / fork / 卸载之后**：挂载驱动器不会启用任何 goal 续行；**会话 resume/fork 后 active goal 保持停用续行，直到用户显式授权 resume**——"驱动器绝不会自行复活工作"（`:55-57`）。
5. 驱动器**只调度轮次**，不定义任务图/依赖/预算；goal 状态由 `dsh-goal` 拥有，Round 上限属于 goal 定义（`:12,28,45`）。

**结论：** 原生覆盖"**同一会话内、经用户 resume 后的无人值守续跑**"；**不覆盖**跨会话自动恢复（需显式 resume + 文件状态），也不提供任务级调度/依赖/预算/无进展中断。

## 2. tool-ralph（`@deepseek-ai/dsh-tool-ralph`）

**证据（README.zh.md + base 配置）：**

1. **当前 profile 中该工具未启用**：`dsh-base/cordis.patch.yml:446-451` 为 `- id: tool-ralph ... disabled: true`，`maxRounds: 64`；注释说明"off by default，需 overlay 行恢复"（`:439-445`）→ **当前不可调用**；启用需改配置（超出本轮授权）。
2. 行为：针对不可变目标运行"全新子 agent"前台序列；每 Round 只接收上一份**有界报告**与共享工作区；父对话与先前子会话**不复制**到新 Round（`:12,28`）。
3. 终态 `complete / blocked / budget-limited`；普通子 agent 失败返回错误并保留上次成功交接；`maxHandoffChars` / `maxResultChars` 默认 16,384（`:32,44-45`）。
4. **完成/阻塞是 worker 自报，非独立验证**（`:12,77`）；要求提供方满足 `inheritsParentContext: false`（`:47`）。
5. 该工具是固定脚本（基于 workflowEngine + subagents），**不向 agent-loop 添加 Ralph 模式**，与同会话 goal 域独立（`:61`）。

**结论：** 原生存在"有界 fresh-agent 迭代"能力，但**当前禁用**；其完成声明不构成独立验收，仍须 Lead/Reviewer 复核。

## 3. repeat-tool-reminder（补充）

`dsh-base/cordis.patch.yml:453-458`：阈值 `[3,5,8]`，仅"连续重复工具链提醒"，**不打断、不升级**。

---

## 4. 实际行为证据（运行态）

| 检查 | 结果 |
|---|---|
| 当前会话 goal 状态 | `null`（`get_goal` 返回 `{"goal":null}`） |
| goal-round-driver 实际触发 | `NOT_RUN`（未创建 goal；避免 mutation） |
| tool-ralph 实际调用 | `NOT_RUN`（profile 中 `disabled: true`，工具不可用） |
| 原生是否存在跨会话任务图/依赖调度 | **UNSUPPORTED**（无相关包/配置；goal 只存目标） |
| 原生预算强制 | **UNSUPPORTED**（`token-meter` 只测量；`agent-loop` 仅逐请求 maxTokens） |

## 5. 差距结论

| 差距 | 原生是否覆盖 | 结论 |
|---|---|---|
| 同会话无人值守续跑（用户 resume 后） | ✅ goal + round-driver | 可用；但**每会话仅 1 个 goal**，非任务图 |
| 跨会话任务级恢复 | ❌ | 需文件状态（`PROJECT_STATE`/`TASKS`）+ 恢复声明；原生不会自动复活 |
| 任务依赖/ready-set | ❌ | 需 `TASKS.md` depends_on + `scripts/harness/ready_set_check.ps1`（已建） |
| 预算记录/预警 | ❌ | 需轻量台账 + `scripts/harness/budget_warn.ps1`（已建） |
| 无进展自动打断 | ❌（仅 reminder 提醒） | 维持 C11 人工规则；插件不引入（T-046 裁定） |
| 有界迭代（ralph） | ⚠️ 存在但禁用 | 不启用；如需，需配置变更审批（本轮不做） |

**对方案 A 的影响：** 第二批（depends_on/ready-set）、第三批（预算记录/预警）、第一批（恢复声明）、第四批（评审门）**仍必要**；goal 绑定按裁定**暂缓**（因 resume 语义要求人工显式授权，不符合"跨会话自动续跑"假设）。
