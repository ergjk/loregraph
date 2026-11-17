# N4 证据 — 小说融合 + 重命名样本（2026-11-17）

| 项 | 值 |
|---|---|
| 用途 | 用你提供的本地小说素材生成**融合 + 重命名**测试样本，验证 N4 流水线在较长/融合文本上的处理 |
| 来源 | `D:\loregraph-data\samples\魔女学院_第1-200章.txt`、`魔女学院_第201-400章.txt`（**工作区外，未提交 Git**） |
| 输出 | `D:\loregraph-data\samples\fused_renamed\text.txt`（4 章：1、2、201、202，5558  chars）+ `meta.json`（源哈希/重命名表/统计） |
| 重命名 | 杨月涵→林昭；白姐姐→苏晚；魔女学院→星澜学院；阿芙赫弥学院→云岚学院；巫师学院→天衡学院（可用 `D:\loregraph-data\rename_map.json` 覆盖） |
| 生成命令 | `python scripts\harness\prepare_fusion_sample.py`（仅标准库；源文本不复制进仓库） |
| E2E 结果 | `-Action n4-e2e -SamplePath D:\loregraph-data\samples\fused_renamed\text.txt`：**exit 0**；`chapters=4 paragraphs=63 spans=63 evidence=63 events=63 characters=2 entities=2 assertions=15 candidates=15 decisions=15`；快照 1 个 |
| 边界 | 无外部模型、无依赖安装、无 Docker；系统服务保持 Stopped/Disabled；数据目录/密码清理；**原文/融合文本均在工作区外，不提交 Git** |

## 说明

- 融合策略：取早期章节（1、2）+ 后期章节（201、202）拼接，按章节截断至约 1200 字/章，并统一重命名实体/机构名。
- 本样本用于本地/stub 验证；**真实 LLM 抽取**需要 `D:\loregraph-secrets\model.env` 填写 key 后执行（当前 `NOT_RUN`）。
- 源小说版权归原权利人；仅用于你授权的测试环境，不进入仓库、不再分发。
