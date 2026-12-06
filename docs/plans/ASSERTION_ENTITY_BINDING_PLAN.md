# Assertion / Entity 契约绑定方案（DRAFT）

> 状态：**IMPLEMENTED（020/021，仅隔离库）**。020 Entity、021 Assertion 已实现并导出；Event 仍未实现。
> 设计保留为历史依据；生产/新迁移批次仍需批准。

## 1. 问题

契约 v1.0.0 要求 `Assertion.work_id/subject/object/evidence_ids` 与
`Entity.work_id/type/canonical_name`，但 legacy 表没有这些绑定：

- `knowledge.assertion`：`subject_ref`/`object_ref` 为自由文本，无 `work_id`/`contract_id`；
- `knowledge.entity`：无 `work_id`/`contract_id`；实体表当前为空；
- `knowledge.entity_alias` 只有 `evidence_id`，可间接指向版本/作品；
- 证据链：`evidence_assertion_link` → `evidence` → `span` → `source_version` → `document` → `work_id`。

只读分析 `src/loregraph/assertion_binding.py` 的实测：

| 库 | total | with_evidence | work_bound | subject_resolved | fully_bound |
|---|---:|---:|---:|---:|---:|
| `lg_p1_align` | 4 | 4 | 4 | 0 | 0 |
| `lg_p1_20261203` | 81 | 4 | 4 | 0 | 0 |

结论（2026-12-06 前）：当时不能导出 Assertion/Entity；伪造 ID 或把名称当 ID 都违反冻结契约。现 020/021 已按“仅可解析/valid/accepted”边界实施。

## 2. 目标与非目标

**目标（迁移 020 之后）**

- 给 Entity/Assertion 增加稳定的 `contract_id`、`work_id` 和绑定状态；
- 只回填**可证明唯一**的绑定；无法证明的保持 blocked；
- 导出器只导出 `fully_bound` 的对象；未绑定继续 501；
- 全过程可审计、可回滚，不改变原文/证据。

**非目标**

- 不自动做实体识别/消歧；不引入模型依赖；
- 不保证实体精度；不把“名称相同”直接当同一实体；
- 不覆盖跨作品同名实体、代词、事件宾语；
- 不连接生产/staging。

## 3. 迁移 020 草案（未执行）

### 3.1 Entity

```sql
ALTER TABLE knowledge.entity
  ADD COLUMN contract_id text,
  ADD COLUMN work_id text,
  ADD COLUMN binding_status text NOT NULL DEFAULT 'unbound',
  ADD COLUMN binding_method text,
  ADD COLUMN bound_at timestamptz;
-- 约束：contract_id UNIQUE、work_id → source.novel(novel_id)、
-- binding_status IN ('unbound','candidate','bound','rejected')
```

`Entity.work_id` 只能来自可证明的来源：

1. `entity_alias.evidence_id` → 版本 → document → work，且唯一；
2. 人工复核记录（后续表/ChangeRequest）；
3. 否则 `unbound`，不猜。

### 3.2 Assertion

```sql
ALTER TABLE knowledge.assertion
  ADD COLUMN contract_id text,
  ADD COLUMN work_id text,
  ADD COLUMN subject_entity_id uuid REFERENCES knowledge.entity(entity_id),
  ADD COLUMN object_entity_id uuid REFERENCES knowledge.entity(entity_id),
  ADD COLUMN binding_status text NOT NULL DEFAULT 'unbound',
  ADD COLUMN binding_method text,
  ADD COLUMN binding_confidence numeric(4,3),
  ADD COLUMN bound_at timestamptz;
```

约束：`contract_id UNIQUE`、`work_id` 外键、`binding_status` 枚举、
`subject_entity_id`/`object_entity_id` 与绑定状态一致（bound 时不得为空，literal 宾语除外）。

### 3.3 ID

- contract_id 由迁移生成并持久化（`ent_`/`asr_` 前缀），不得每次导出重算；
- 生成前先检查冲突；冲突即失败，不静默覆盖；
- 旧对象保留原始 UUID。

## 4. 回填算法（只处理唯一证据）

对每个 assertion：

1. 取所有 evidence → version → document；若 work_id 集合不唯一 → blocked(`multiple_works`/`no_work`)；
2. 主语：canonical_name/alias 精确小写匹配；唯一 → 候选；0/多 → blocked；
3. 宾语：literal → 直接；entity → 同法匹配；0/多 → blocked；
4. 实体本身必须已 `bound` 且同 work；否则 blocked；
5. 只有 2–4 全通过才写 `binding_status='bound'`，否则保持 `unbound` 并记录原因；
6. 不修改 `subject_ref`/`object_ref`/证据/状态。

实体回填顺序：先通过 alias evidence 绑定实体，再绑定 assertion；无法绑定的实体不参与 assertion 绑定。

## 5. 导出与 API 变更

- `contract_export` 的 `UNSUPPORTED_TYPES` 移除 Assertion/Entity 前，必须满足：
  - 所有 accepted assertion 要么 bound，要么显式 blocked；
  - `asr_`/`ent_` ID 稳定且过 Schema；
- `/coverage` 支持 13 类（Collection/Event/ChangeCursor 仍未导出）；
- `/readiness` 增加 entity/assertion 的 bound/unbound 计数；
- `/review/assertions` 的 blocked reasons 与迁移原因一致。

## 6. 验收（迁移 020）

1. `MIGRATIONS_OK` + 回滚脚本；空库/已有库各一次。
2. 回填前后计数不变；无新增/删除原文、证据、断言。
3. 正例：唯一 work+唯一实体+literal/实体宾语 → bound，导出过 Schema。
4. 负例：多 work、0/多实体、跨 work 实体、空宾语 → 保持 unbound，导出 501。
5. 重复迁移幂等；contract_id 冲突显式失败。
6. 独立 QA 复核，不以工具计数替代金标准。

## 7. 风险与待决

- **无实体金标准**：绑定正确率不可测；需人工抽样/正式评测。
- **同名跨类型**：`entity_type_name_uidx` 允许同名不同类型；必须报 ambiguous。
- **跨作品同名**：当前无 work 作用域；需在匹配时加 work 过滤。
- **迁移不可逆**：新增列可 down，但回填数据/ID 需保留导出；down 不承诺恢复旧导出。
- **审批**：迁移 020 属 schema 变更，需用户批准 AP-07 新批次；本文件不构成授权。

## 8. 下一步

1. 用户评审本方案，确认是否进入迁移 020。
2. 若批准：先写迁移/回滚/测试，空库+样书各验证一次。
3. 已批准范围（020/021）内：Assertion/Entity 仅在可解析 + valid + accepted 时导出；Event 仍不导出，不伪造 ID。

## 6. 实施记录

- 2026-12-06：020 Entity 导出（`ent_`/`wrk_`）；021 Assertion 导出（`asr_`/`wrk_`，accepted 实体 + valid 证据 + 单 Work）。
- 证据：`artifacts/evidence/DB_FIRST/ENTITY_CONTRACT_020_20261206.md`、`ASSERTION_CONTRACT_021_20261206.md`。
- Event：仍 blocked（无 contract_id/work 绑定）；实体接受工作流未实现。
