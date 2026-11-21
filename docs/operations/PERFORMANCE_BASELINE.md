# 性能基线（本地合成，E1/E2）

> AI 生成声明 / AI-Generated Notice：AI 代理在授权下生成；合成规模非生产基准。

| 规模 | 指标 | 值 | 环境 |
|---|---|---|---|
| 5,000 断言 / 500 实体 / 1,000 事件 | seed | 125 ms | 本机 PG 18.6 隔离集群 |
| 5,000 断言 | wiki.current_assertion 查询 | 6 ms | 同上 |
| 5,000 断言 | assertion count | 1 ms | 同上 |
| 50,000 断言 / 5,000 实体 | seed | **1897 ms**（`-Action bench50k`） | 同上 |
| 50,000 断言 | current_assertion / subject lookup | **7 ms / 0 ms** | 同上 |

索引（`012_perf_indexes.sql`）：canonical(target_kind,target_id,state)、assertion(subject_ref,state)、evidence(version_id,span_id)、reveal(proposition_key,order_index)。

**限制：** 单机、无并发、合成数据；不代表生产吞吐/延迟；未做 EXPLAIN ANALYZE 深度分析。
