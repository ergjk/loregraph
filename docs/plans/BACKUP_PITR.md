# 备份 / PITR 方案（T-094，设计 + 已做演练记录）

| 项 | 值 |
|---|---|
| 已演练 | N8 `-Action n8`：`pg_dump` → 新库恢复 → 校验标记行（plain dump，非 PITR） |
| 生产前目标 | 定义 RPO/RTO；启用 WAL 归档（`archive_mode=on`、`archive_command`）；定期 `pg_basebackup` + WAL 归档；恢复演练 |
| 隔离要求 | 备份/恢复只在隔离 staging/本地进行；生产库不连接（现行规则） |
| 加密/保留 | 备份加密与保留期由用户策略确定；不得含密钥/原文进入仓库 |
| 回滚 | 恢复前保留旧快照；失败保留证据并停止 |
| 下一步（需批准/环境） | staging 环境可用后实施 WAL 归档与 PITR 演练；本任务仅完成方案与 plain dump 演练 |

**状态：** 方案已产出；PITR/WAL 归档 **未执行**（`NOT_RUN`，无 staging 环境）。
