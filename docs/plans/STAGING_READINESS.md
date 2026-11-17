# staging 接入准备清单（T-104，WAITING：需凭据）

> AI 生成声明 / AI-Generated Notice：AI 代理清单，需用户提供凭据后执行。

## 需要用户提供（安全渠道，不入库）
在 `D:\loregraph-secrets\staging.env` 填写：
```ini
STAGING_PGHOST=
STAGING_PGPORT=5432
STAGING_PGUSER=
STAGING_PGPASSWORD=
STAGING_PGDATABASE=
```
要求：仅 **隔离 staging**；账号只读写 staging；生产库禁止。

## 接入验证（我方执行）
1. 只读连通：`SELECT version();`（不迁移、不写入）；
2. 迁移台账 dry-check（是否已有 admin.schema_migration）；不一致则停止；
3. 备份/回滚点确认；
4. 以最小样本跑 N5/N6 CLI 查询（不跑真实模型，除非另批）。

## 回滚
- 测试库可重建；不触碰生产；失败保留证据后清理 staging 测试数据。

## 状态
**WAITING**：凭据缺失；准备清单已就绪（issue #3/#4）。
