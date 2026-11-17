# Security Policy

> AI 生成声明 / AI-Generated Notice：本文件由 AI 代理在用户授权下生成，需人工复核。

## 报告安全问题

请**不要**在公开 issue 中披露密钥、原文或个人数据。请通过 GitHub 私有安全公告或仓库所有者私下渠道报告，并附最小复现。

## 范围与现状

- 当前为**私有仓库、早期工程**；无生产部署、无外部服务凭据入库。
- 密钥/模型 key/DB 密码只允许存放在工作区外（`D:\loregraph-secrets`），不得提交。
- 生产库**不连接、不写入**；测试仅隔离 PostgreSQL。
- 已知限制见 `PROJECT_STATE.md` 与 issues；质量指标不代表生产可用性。

## 支持版本

仅 `main` 分支最新提交；无长期支持版本。

## 安全基线

- 提交前运行 `scripts/harness/precommit_check.ps1`（AI 声明/secret/语法/计数）。
- 发布包由 `scripts/harness/build_release.ps1` 生成，不含数据/密钥。
- 外部模型调用仅发送融合/授权样本；不发送原始全文（除用户另行批准）。
