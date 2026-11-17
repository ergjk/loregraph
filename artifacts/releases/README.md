# artifacts/releases/ — 发布工件（索引）

| 项 | 值 |
|---|---|
| 用途 | 发布清单、构建产物摘要、发布验收记录（N6 及之后） |
| 状态 | 索引已建（S2）；**当前无内容**（N6 前不发布；默认不推送/不部署） |
| 前置 | N6 产品级验收 + 用户批准发布（AP-11/部署审批） |

## 1. 计划结构

```text
artifacts/releases/
└─ vX.Y.Z/
   ├─ NOTES.md       # 发布说明
   ├─ CHECKSUMS.txt  # 产物校验
   └─ ACCEPTANCE.md  # 验收证据链接
```

## 2. 规则

- 未获用户批准，不产生发布工件、不部署、不推送（Master §6.4；`SECURITY_RULES.md` §4）。
- 发布验收须引用 `PROJECT_STATE.md` §7 与 `artifacts/evidence/` 证据。
