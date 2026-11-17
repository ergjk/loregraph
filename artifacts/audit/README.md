# artifacts/audit/ — 审计工件（索引）

| 项 | 值 |
|---|---|
| 用途 | 存放审计类产物（N0 组、Harness 证据组、阶段审计） |
| 状态 | 索引已建（S2）；**内容尚未迁入**（迁移冻结：需 DS-D-06 首次提交 + AP-12） |
| 现状 | 相关文件暂在根目录（路线 A 原位保留）：`N0_*.md`、`HARNESS_CAPABILITY_AUDIT.md` 等 |

## 1. 计划归档结构

```text
artifacts/audit/
├─ n0/        # N0 组（审计报告/资产分类/差距分析）
└─ harness/   # Harness 证据（能力审计/清点/协议对照）
```

## 2. 规则

- 迁移前不得移动根目录证据文件（`FILE_MAP.md` §4）；迁移后须同批更新引用与 `FILE_MAP.md`。
- 历史报告正文不得改写；如需更新超链接，须用户单独授权（DS-D-07 路线 B）。
- 本目录工件不复制 `PROJECT_STATE.md` 的进度状态。
