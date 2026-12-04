# FILE_MAP 哈希基线校准审计（2026-12-03）

- **任务：** T-157 / BL-031
- **执行者：** Lead（AI 代理）
- **状态：** VERIFIED（哈希与当前文件字节一致；不代表内容语义复核）
- **命令：** `python scripts/harness/check_file_hashes.py --check` 与 `--update`

## 1. 目的

`FILE_MAP.md` 登记了 279 行 SHA256。随着后续阶段修改文件，部分登记值未同步，导致“哈希基线”不再可信。本次用只读审计脚本逐行比对，并在脚本确认后仅重写哈希字段，不修改路径/状态/说明。

## 2. 审计前结果

- 登记行：279
- 哈希不一致：50
- 文件缺失：0

## 3. 不一致清单（旧值 → 当前值）

| # | 路径 | 旧 SHA256（前 8） | 当前 SHA256（前 8） |
|---|---|---|---|
| 1 | `PROJECT_STATE.md` | `EF80DC6A` | `D1692FC2` |
| 35 | `docs/decisions/ADR/README.md` | `1471831D` | `FF6252BA` |
| 52 | `docs/product/N1_PRODUCT_REQUIREMENTS.md` | `229CB4F7` | `0C15CC3F` |
| 80 | `agents/reports/N2-00/CONSTRAINTS_CHECKLIST.md` | `3C9C644D` | `DE28499B` |
| 96 | `docs/decisions/ADR/ADR-007-hybrid-route-pg-candidate.md` | `EED26489` | `2A313990` |
| 97 | `docs/decisions/ADR/ADR-008-reader-first-rks-spoiler-semantics.md` | `4CA1CFC3` | `D253C67E` |
| 104 | `docs/plans/N3_PG_ACCEPTANCE_PLAN.md` | `A139D703` | `455BD535` |
| 105 | `src/README.md` | `4F1A23E9` | `F2036651` |
| 108 | `tests/README.md` | `55E250A0` | `F7748045` |
| 109 | `scripts/harness/pg_local_acceptance.ps1` | `B5835F22` | `E2F791C2` |
| 134 | `src/loregraph/pipeline.py` | `8B61FF74` | `4B0E339E` |
| 138 | `docs/plans/PREPROD_TEST_PLAN.md` | `0B84EF18` | `348BF293` |
| 139 | `docs/plans/PREPROD_INPUT_CHECKLIST.md` | `18B7AF96` | `15101843` |
| 140 | `scripts/harness/prepare_fusion_sample.py` | `8A2ACC8B` | `D64CF798` |
| 144 | `src/loregraph/model_extract.py` | `3824195D` | `39B688D6` |
| 149 | `tests/pg/N5-02_conflict.sql` | `B4EE8034` | `37E04CE4` |
| 151 | `docs/plans/N4_N9_EXECUTION_AND_ACCEPTANCE.md` | `C1AF418E` | `257EA1DD` |
| 157 | `artifacts/wiki/wiki.json` | `0731634F` | `1102C799` |
| 158 | `artifacts/wiki/timeline.json` | `B49C2632` | `1360145C` |
| 159 | `artifacts/wiki/graph.json` | `17F768DF` | `CCE15D2E` |
| 160 | `artifacts/wiki/search_demo.json` | `30E71736` | `6E7D8AF4` |
| 162 | `src/loregraph/eval.py` | `BD8A7877` | `408445D9` |
| 164 | `artifacts/evidence/N7/metrics.json` | `54DE7CCD` | `C9323600` |
| 166 | `src/loregraph/release_check.py` | `01FF65D2` | `352494FD` |
| 167 | `docs/plans/N8_RELEASE_PLAN.md` | `B31AA09B` | `2397BE6F` |
| 168 | `artifacts/evidence/N8/RELEASE_CHECK.json` | `958B3B71` | `9BBA6E18` |
| 170 | `artifacts/evidence/N9/ACCEPTANCE_REPORT.md` | `31FACE6E` | `48EF0204` |
| 176 | `scripts/harness/precommit_check.ps1` | `47D507CC` | `A68B048E` |
| 178 | `artifacts/releases/RELEASE_NOTES.md` | `DF0F22EE` | `D82EC862` |
| 179 | `artifacts/evidence/ENGINEERING_20261117.md` | `51F0C63E` | `B728FBF3` |
| 182 | `src/loregraph/cli.py` | `4B9BB789` | `962F44ED` |
| 183 | `tests/cli/test_cli.py` | `D1A80727` | `C31C772F` |
| 188 | `tests/pg/N7-01_rks_leakage.sql` | `D3BA43D6` | `DEB8DBA8` |
| 191 | `scripts/harness/apply_migrations.ps1` | `F8150A03` | `6E1E440E` |
| 193 | `src/loregraph/data_quality.py` | `1AA5AF56` | `B7A301CD` |
| 195 | `artifacts/evidence/DATAOPS/dq.json` | `DC4C0EE5` | `BD0E8F0E` |
| 212 | `scripts/harness/run_all_checks.ps1` | `1E94C788` | `2C3633DA` |
| 233 | `docs/plans/PROBE_FULLBOOK_ACCUMULATION.md` | `43BBC9AD` | `06581C57` |
| 234 | `src/loregraph/fullbook_probe.py` | `18A61181` | `F4594DD1` |
| 264 | `docs/research/README.md` | `04E02ACB` | `5F8D7A56` |
| 266 | `docs/plans/DB_FIRST_KB_ROADMAP.md` | `4BB85C68` | `E161368F` |
| 269 | `docs/plans/DB_FIRST_MIGRATION_PLAN.md` | `3F9AB8C1` | `08B8267C` |
| 271 | `docs/plans/KB_ACCEPTANCE_PLAN.md` | `788322FF` | `687671A5` |
| 272 | `docs/plans/DB_FIRST_GATES.md` | `7B123C6B` | `E359105E` |
| 281 | `tests/fixtures/contracts/valid_assertion.json` | `11CF41EB` | `D89CAEC0` |
| 282 | `tests/fixtures/contracts/invalid_accepted_pending.json` | `B5A4FFD3` | `A934CA6C` |
| 283 | `tests/fixtures/contracts/valid_evidence.json` | `870FC476` | `E6551D98` |
| 285 | `docs/plans/TODAY_PLAN_20261202.md` | `A67BC841` | `200855F4` |
| 288 | `docs/decisions/DB_KB_DECISIONS_20261202.md` | `2F69D31F` | `1A4E9973` |
| 342 | `artifacts/evidence/DB_FIRST/P3_QUALITY_SCAN_20261203.md` | `6161BF22` | `98BE8439` |

## 4. 处理与复验

1. 先用 `--check` 得到上述清单（exit 1）。
2. 运行 `--update` 仅替换行内 64 位 SHA256；不改变大小/行数注释、状态或路径。
3. 再运行 `--check`，要求 `mismatches=0 missing=0` 且 exit 0。
4. 脚本自身有 3 项单测：检测/重写、CRLF 保留、CLI `--check`/`--update`。

## 5. 限制

- 只证明登记哈希与当前字节一致；不证明文件内容正确、来源可信或未被恶意替换。
- 大小/行数注释未自动校正；本次只处理哈希。
- 未对历史证据文件做语义复核；如需“证据不可变”审计，应另建只读清单并对历史提交比对。
- 脚本不进入 precommit 强制门禁；是否加入需另批。

## 6. 结论

本次将 50 行陈旧哈希校准到当前字节，并在校准后复验为 0 不一致、0 缺失。该结论仅覆盖哈希一致性。

## 9. 2026-12-04 补强：大小/行数也纳入门禁

- 原工具只校验 SHA256，不校验 `(N B / M 行)`，导致 #1 PROJECT_STATE 大小陈旧而门禁仍绿（第二轮 QA I-2）。
- 现 `check_file_hashes.py` 同时解析并校验大小/行数：`--check` 在任一 hash 或 size/line 不符时 exit 1；`--update` 同步重写 hash 与大小/行数；`rewrite` 仍保留 CRLF。
- 全量重算：`updated=279 missing=0 rows=306`，随后 `rows=306 mismatches=0 missing=0`；diff 为 284 行大小/行数更新，无描述/状态改动。
- 测试 `tests/unit/test_check_file_hashes.py` 增加 size 重写用例（4 tests）；全量单测 93。

限制：大小/行数只是弱一致性信号，不是内容正确性证明；历史行被批量更新，diff 噪声较大。
