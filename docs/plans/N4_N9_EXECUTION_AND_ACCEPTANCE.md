# N4→N9 执行与验收标准（ACTIVE，2026-11-17，用户指令"N4，git，N5，git，…，N9，git"）

> **AI 生成声明 / AI-Generated Notice：** 本文件由 AI 代理（DeepSeek Harness）在用户授权、评审与登记流程下生成或维护；可能存在未经人工逐字复核的内容。状态事实以 `PROJECT_STATE.md` 为准，决策效力以用户批准与 `DECISIONS.md` 为准；未经用户验收，不构成生产承诺。Content is AI-generated/assisted under user authorization; verify before production use.

| 项 | 值 |
|---|---|
| 状态 | **ACTIVE**：N4 已收口；N5 已验收待提交；N6–N9 按本文件门禁推进 |
| 依据 | `LOREGRAPH_NEXT_MASTER_PLAN.md`（N4–N6 定义）；用户指令扩展 N7–N9；`DECISIONS.md` §1.11 |
| 不变边界 | 无 Docker、不装依赖（除非获批）、无生产/外部库访问、原文/密钥不入库、Git 仅本地（不 push/无远程） |

## 1. 阶段执行六步（每阶段固定）

1. 范围/验收点（对照已批准架构）；
2. 实现（迁移/SQL/Python 标准库/harness）；
3. 验证（原生 PG 18.6 隔离集群，工作区外、localhost、非默认端口、用完即删）；
4. 证据（`artifacts/evidence/<phase>/…`：命令/环境/退出码/结果/限制/NOT_RUN）；
5. 登记（PROJECT_STATE §9.1/§10、TASKS、FILE_MAP、README、必要时 DECISIONS；计数一致）；
6. Git（本地 `git commit`；`git status` clean；无 push/远程）。

## 2. 阶段定义与验收标准

| 阶段 | 范围 | 验收标准（硬证据） |
|---|---|---|
| **N4** 已收口 | 核心知识构建流水线 | 代表性样本端到端：真实模型 4 章 `N4-03 PASS`（tokens=2595/实体 11/断言 19/快照 11）+ 证据 + 提交 `2785993` |
| **N5** 增量知识与叙事理解 | 增量/冲突/时间/叙事/RKS | RKS：P 前无知识、clue→SUSPECTED、reveal→KNOWN_TRUE、misdirection→MISLED；增量失效仅 `≥from`；重算幂等；冲突候选不自动改权威、supersede 保留历史、恰 1 active；`-Action n5` exit 0；证据 + 提交 + 标签 `n5-done` |
| **N6** Wiki 与产品化 | Wiki/图谱/时间线/搜索/审阅 | 从 current 快照生成静态 Wiki/时间线/图谱/搜索；搜索按位置过滤不泄漏；单快照原子、旧快照 stale；`-Action n6` 断言 + 证据 + 提交 |
| **N7** 质量评测与加固（master 未定义，按目标扩展） | 金标准/指标/修复 | 自建金标准（用户未提供时基于融合/合成样本人工标注，方法与限制写入证据）；实体/断言 P/R、证据覆盖、RKS 泄漏率；如实报告达标与否；修复可修 P0/P1；证据 + 提交 |
| **N8** 发布准备与安全加固 | 离线包/安全/恢复 | 离线可复现包；密钥/原文扫描为 0；备份/恢复与清理演练；全新副本按文档跑通 harness；证据 + 提交 |
| **N9** 验收与交付 | 汇总/用户包/手册 | N4–N8 验收矩阵含证据路径与结果；用户验收包 + 运行/回滚手册；限制显式；全门禁绿；最终提交 + 标签 `n9-done` |

## 3. 全局门禁（全绿才允许阶段提交）

| 门禁 | 判据 |
|---|---|
| G1 可重复 | 迁移/SQL 幂等重复应用；测试可重复 |
| G2 真实验收 | 原生 PG 18.6 隔离实例，命令 exit 0，日志/退出码落盘 |
| G3 状态一致 | PROJECT_STATE/TASKS/FILE_MAP/README 计数与哈希一致；无"计划写成已执行" |
| G4 安全边界 | 无生产/外部库；无依赖安装；无 Docker；密钥/原文不入库；无 push/远程 |
| G5 Git | 每阶段一个本地提交；工作区 clean；提交信息含阶段号 |
| G6 诚实标注 | 未执行=`NOT_RUN`；失败不降级；指标附样本与限制 |

## 4. Git 协议

- 仅本地：`git add -A` → `git commit -m "feat(nX): <阶段成果>"`；阶段完成打本地标签 `nX-done`（如 `n5-done`）。
- 验收检查：`git log --oneline` 含阶段提交；`git status --porcelain` 为空；`git remote -v` 为空。
- 不 amend/不 rebase/不 push。

## 5. 停止条件

需装依赖/改环境；staging 凭据缺失且必须用 staging；成本超预算；无可用金标准且无法合理自建；P0/P1 安全/数据完整性事件；连续 3 次无进展（C11）。

## 6. 当前状态与下一步

- N4 `DONE`（`2785993`）；N5 实现+测试已 PASS（`N5-01/N5-02`），待证据/登记/提交；
- 批准后/本轮即执行：N5 证据 → 登记 → `git commit` + `n5-done`；随后 N6。
