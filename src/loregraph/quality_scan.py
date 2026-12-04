#!/usr/bin/env python3
"""Read-only structural quality scan for the isolated LoreGraph database.

This is not an accuracy evaluation: it checks referential/contract invariants
(active versions, evidence validation, contract IDs, alignment shape, orphan
assertions/evidence).  Accuracy still requires a gold set and is out of scope.

Usage:
    python src/loregraph/quality_scan.py --database lg_p1_align --json
    python src/loregraph/quality_scan.py --database lg_p1_align --strict
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

_SRC = Path(__file__).resolve().parents[1]
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from loregraph.contract_export import ExportError, _psql_json

CONTRACT_VERSION = "1.0.0"


def _query_metrics() -> str:
    return r"""
    WITH work_rows AS (
      SELECT n.novel_id AS work_id, n.title,
             (SELECT count(*) FROM source.document d WHERE d.work_id = n.novel_id) AS documents,
             (SELECT count(*) FROM source.source_version v
                JOIN source.document d ON d.document_id = v.document_id
               WHERE d.work_id = n.novel_id) AS versions,
             (SELECT count(*) FROM source.source_version v
                JOIN source.document d ON d.document_id = v.document_id
               WHERE d.work_id = n.novel_id AND v.status = 'active') AS active_versions,
             (SELECT count(*) FROM source.source_version v
                JOIN source.document d ON d.document_id = v.document_id
               WHERE d.work_id = n.novel_id AND v.content_policy = 'ref_only') AS ref_only_versions,
             (SELECT count(*) FROM source.chapter_version cv
                JOIN source.source_version v ON v.version_id = cv.version_id
                JOIN source.document d ON d.document_id = v.document_id
               WHERE d.work_id = n.novel_id) AS chapters,
             (SELECT count(*) FROM source.span s
                JOIN source.source_version v ON v.version_id = s.version_id
                JOIN source.document d ON d.document_id = v.document_id
               WHERE d.work_id = n.novel_id) AS spans,
             (SELECT count(*) FROM evidence.evidence e
                JOIN source.span s ON s.span_id = e.span_id
                JOIN source.source_version v ON v.version_id = s.version_id
                JOIN source.document d ON d.document_id = v.document_id
               WHERE d.work_id = n.novel_id) AS evidence,
             (SELECT count(DISTINCT l.assertion_id) FROM knowledge.evidence_assertion_link l
                JOIN evidence.evidence e ON e.evidence_id = l.evidence_id
                JOIN source.span s ON s.span_id = e.span_id
                JOIN source.source_version v ON v.version_id = s.version_id
                JOIN source.document d ON d.document_id = v.document_id
               WHERE d.work_id = n.novel_id) AS assertions_linked
        FROM source.novel n
       ORDER BY n.novel_id
    ), metrics AS (
      SELECT
        (SELECT count(*) FROM source.novel) AS works,
        (SELECT count(*) FROM source.document) AS documents,
        (SELECT count(*) FROM source.source_version) AS versions_total,
        (SELECT count(*) FROM source.source_version WHERE status = 'active') AS versions_active,
        (SELECT count(*) FROM source.source_version WHERE content_policy = 'ref_only') AS versions_ref_only,
        (SELECT count(*) FROM source.chapter_version) AS chapters,
        (SELECT count(*) FROM source.span) AS spans,
        (SELECT count(*) FROM evidence.evidence) AS evidence_total,
        (SELECT count(*) FROM evidence.evidence WHERE validation_status = 'valid') AS evidence_valid,
        (SELECT count(*) FROM evidence.evidence WHERE validation_status = 'pending') AS evidence_pending,
        (SELECT count(*) FROM evidence.evidence WHERE validation_status = 'invalid') AS evidence_invalid,
        (SELECT count(*) FROM knowledge.assertion) AS assertions_total,
        (SELECT count(*) FROM knowledge.entity) AS entities_total,
        (SELECT count(*) FROM knowledge.entity_alias) AS entity_aliases_total,
        (SELECT count(DISTINCT assertion_id) FROM knowledge.evidence_assertion_link) AS assertions_linked,
        (SELECT count(*) FROM knowledge.assertion a WHERE NOT EXISTS
           (SELECT 1 FROM knowledge.evidence_assertion_link l WHERE l.assertion_id = a.assertion_id)) AS orphan_assertions,
        (SELECT count(*) FROM knowledge.assertion a WHERE a.state = 'accepted' AND NOT EXISTS
           (SELECT 1 FROM knowledge.evidence_assertion_link l
              JOIN evidence.evidence e ON e.evidence_id = l.evidence_id
             WHERE l.assertion_id = a.assertion_id AND e.validation_status = 'valid')) AS accepted_assertions_without_valid_evidence,
        (SELECT count(*) FROM evidence.evidence e WHERE NOT EXISTS
           (SELECT 1 FROM knowledge.evidence_assertion_link l WHERE l.evidence_id = e.evidence_id)) AS orphan_evidence,
        (SELECT count(*) FROM source.document d WHERE
           (SELECT count(*) FROM source.source_version v WHERE v.document_id = d.document_id AND v.status = 'active') > 1) AS duplicate_active_versions,
        (SELECT count(*) FROM (
           SELECT contract_id FROM source.novel WHERE contract_id IS NULL OR contract_id = ''
           UNION ALL SELECT contract_id FROM source.document WHERE contract_id IS NULL OR contract_id = ''
           UNION ALL SELECT contract_id FROM source.source_version WHERE contract_id IS NULL OR contract_id = ''
           UNION ALL SELECT contract_id FROM source.chapter_version WHERE contract_id IS NULL OR contract_id = ''
           UNION ALL SELECT contract_id FROM source.span WHERE contract_id IS NULL OR contract_id = ''
           UNION ALL SELECT contract_id FROM evidence.evidence WHERE contract_id IS NULL OR contract_id = ''
           UNION ALL SELECT contract_id FROM governance.change_request WHERE contract_id IS NULL OR contract_id = ''
           UNION ALL SELECT contract_id FROM governance.change_set WHERE contract_id IS NULL OR contract_id = ''
           UNION ALL SELECT contract_id FROM knowledge.interpretation WHERE contract_id IS NULL OR contract_id = ''
        ) bad) AS missing_contract_ids,
        (SELECT count(*) FROM knowledge.assertion a WHERE NOT EXISTS
           (SELECT 1 FROM knowledge.entity e WHERE e.canonical_name = a.subject_ref)
           AND NOT EXISTS (SELECT 1 FROM knowledge.entity_alias al WHERE al.alias = a.subject_ref)) AS assertions_subject_unresolved,
        (SELECT count(*) FROM knowledge.assertion a WHERE a.object_kind = 'entity' AND NOT EXISTS
           (SELECT 1 FROM knowledge.entity e WHERE e.canonical_name = a.object_ref)
           AND NOT EXISTS (SELECT 1 FROM knowledge.entity_alias al WHERE al.alias = a.object_ref)) AS assertions_object_unresolved,
        (SELECT count(*) FROM (
           SELECT type, lower(canonical_name) FROM knowledge.entity
            GROUP BY type, lower(canonical_name) HAVING count(*) > 1) AS duplicate_entity_names) AS duplicate_entity_names,
        (SELECT count(*) FROM (
           SELECT lower(canonical_name) FROM knowledge.entity
            GROUP BY lower(canonical_name) HAVING count(DISTINCT type) > 1) AS cross_type) AS cross_type_duplicate_entity_names,
        (SELECT count(*) FROM source.version_alignment WHERE status = 'active') AS alignments_active,
        (SELECT count(*) FROM source.version_alignment
          WHERE status = 'active' AND (from_version_id = to_version_id
                OR mapping IS NULL OR jsonb_array_length(mapping) = 0
                OR NOT contract.alignment_mapping_valid(kind, mapping))) AS alignments_invalid
    )
    SELECT jsonb_build_array(jsonb_build_object(
      'metrics', (SELECT to_jsonb(metrics) FROM metrics),
      'work_summary', (SELECT coalesce(jsonb_agg(to_jsonb(work_rows) ORDER BY work_id), '[]'::jsonb) FROM work_rows)
    ));
    """


def scan(*, psql: str, host: str, port: int, user: str, database: str) -> dict[str, Any]:
    rows = _psql_json(
        psql=psql, host=host, port=port, user=user, database=database,
        sql=_query_metrics(),
    )
    if not rows:
        raise ExportError("quality scan returned no rows")
    payload = rows[0]
    payload["critical"] = critical_issues(payload["metrics"])
    payload["warnings"] = warning_issues(payload["metrics"])
    payload["ok"] = not payload["critical"]
    payload["contract_version"] = CONTRACT_VERSION
    return payload


def critical_issues(metrics: dict[str, Any]) -> list[str]:
    issues: list[str] = []
    if metrics.get("duplicate_active_versions", 0):
        issues.append(f"duplicate active versions: {metrics['duplicate_active_versions']} document(s)")
    if metrics.get("missing_contract_ids", 0):
        issues.append(f"missing contract IDs: {metrics['missing_contract_ids']} row(s)")
    if metrics.get("evidence_invalid", 0):
        issues.append(f"invalid evidence: {metrics['evidence_invalid']}")
    if metrics.get("alignments_invalid", 0):
        issues.append(f"invalid active alignments: {metrics['alignments_invalid']}")
    if metrics.get("accepted_assertions_without_valid_evidence", 0):
        issues.append(f"accepted assertions without valid evidence: {metrics['accepted_assertions_without_valid_evidence']}")
    return issues


def warning_issues(metrics: dict[str, Any]) -> list[str]:
    issues: list[str] = []
    if metrics.get("orphan_assertions", 0):
        issues.append(f"assertions without evidence links: {metrics['orphan_assertions']}")
    if metrics.get("assertions_total", 0) and not metrics.get("entities_total", 0):
        issues.append(f"entity table is empty: {metrics['assertions_total']} assertions cannot resolve subjects/objects")
    if metrics.get("orphan_evidence", 0):
        issues.append(f"evidence without assertion links: {metrics['orphan_evidence']}")
    if metrics.get("versions_ref_only", 0):
        issues.append(f"ref-only versions (no full text): {metrics['versions_ref_only']}")
    if metrics.get("assertions_subject_unresolved", 0):
        issues.append(f"assertion subjects not found in entity table: {metrics['assertions_subject_unresolved']}")
    if metrics.get("assertions_object_unresolved", 0):
        issues.append(f"assertion entity objects not found in entity table: {metrics['assertions_object_unresolved']}")
    if metrics.get("duplicate_entity_names", 0):
        issues.append(f"duplicate entity names: {metrics['duplicate_entity_names']}")
    if metrics.get("cross_type_duplicate_entity_names", 0):
        issues.append(f"cross-type duplicate entity names: {metrics['cross_type_duplicate_entity_names']}")
    return issues


def gate_status(report: dict, *, strict: bool = False, max_warnings: int | None = None) -> int:
    """Return 0 (pass) or 1 (gate failure); pure, no DB access."""
    if report.get("critical"):
        return 1
    warnings = report.get("warnings") or []
    if strict and warnings:
        return 1
    if max_warnings is not None and len(warnings) > max_warnings:
        return 1
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--psql", default="psql")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=55432)
    parser.add_argument("--user", default="loregraph")
    parser.add_argument("--database", default="postgres")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--strict", action="store_true", help="exit 1 on warnings too")
    parser.add_argument("--max-warnings", type=int, default=None,
                        help="exit 1 when warnings exceed this count")
    parser.add_argument("--json", action="store_true", help="compact JSON on stdout")
    args = parser.parse_args(argv)
    try:
        report = scan(
            psql=args.psql, host=args.host, port=args.port,
            user=args.user, database=args.database,
        )
    except ExportError as exc:
        print(f"QUALITY_SCAN_FAILED {exc}", file=sys.stderr)
        return 2
    text = json.dumps(report, ensure_ascii=False, indent=None if args.json else 2)
    print(text)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text + "\n", encoding="utf-8")
    return gate_status(report, strict=args.strict, max_warnings=args.max_warnings)


if __name__ == "__main__":
    raise SystemExit(main())
