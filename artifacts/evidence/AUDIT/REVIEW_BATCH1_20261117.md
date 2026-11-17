# 批次 1 复核报告（R-01…R-04 合并，2026-11-17）

| 项 | 值 |
|---|---|
| 结论 | **复核完成**：修复 TASKS/PROJECT_STATE 结构性问题；测试复现 n5/n6/n7/n8 全部 exit 0；计数 170→（本轮新增后）一致 |
| 方式 | 只读核对 + 本地隔离 PG；无生产写入；原报告按 R-01…R-04 合并为本文件以保留证据链 |

## R-01 状态一致性

- **发现并修复**：`TASKS.md` 头部存在 4 行孤儿任务行（T-073/074/075/077），T-077 重复、T-001…T-030 等行在重建中丢失 → 从 `git show HEAD:TASKS.md` 恢复并重建 §2 表（现 77 行，T-001…T-078）；补 T-071/T-072；新增 T-078（下一任务群）。
- `PROJECT_STATE.md` §9.1 四条重复/陈旧"下一步/最近完成"（含"无远程""N6 进行中"）→ 重建为单一 5 行块，remote 指向 `origin=https://github.com/ergjk/loregraph.git`。
- 计数：`FILE_MAP` 登记 170 / 磁盘 177（=170+7 未登记 TECH-AUDIT）一致；README 170 一致。
- 遗留：TASKS 历史行描述风格不统一（不阻塞）；T-076 从未分配（历史缺号）。

## R-02 证据完整性

- N3–N9 证据目录全部存在（N3-PG/N4/N5/N6/N7/N8/N9/PREPROD）；关键报告与生成物存在。
- `RELEASE_CHECK.json` 与 `artifacts/wiki/*` 随复跑更新属预期（非漂移）；模型输出非确定性已在 N7 限制中说明。
- 未发现"声称已执行但无证据"的条目（N7 RKS 泄漏率等均显式 `NOT_RUN`）。

## R-03 GitHub 仓库

- 私有仓库 `https://github.com/ergjk/loregraph`；remote origin 正确；main 已推送；tags n5…n9 存在；About/topics 已写；10 issues 存在（#1–#10）；AI 声明 18 文档；仓库内无 token/密钥（release_check secret_hits=[]）。
- 修复：`release_check.py` 旧策略"remote 必须为空"已过时 → 改为允许 origin=本仓库，其他异常 remote 才阻塞；`--Action n8` 复跑 exit 0。

## R-04 测试可复现

| Action | 结果 |
|---|---|
| n5（RKS/冲突） | **exit 0** |
| n6（Wiki/防剧透） | **exit 0** |
| n7（真实模型评测） | **exit 0**（tokens≈2732，entity P=0.2727/R=1.0，assertion P=0.0435/R=1.0；模型输出有非确定性） |
| n8（备份+安全） | **exit 0**（release_check ok=true） |

系统服务 `postgresql-x64-18` 全程 Stopped/Disabled，隔离数据目录已清理。

## 门禁与下一步

G1–G6 均满足（G5 提交/推送在批次 1 完成）；进入批次 2（T-080…T-083）。
