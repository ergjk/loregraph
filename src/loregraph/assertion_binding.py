#!/usr/bin/env python3
"""Read-only readiness analysis for binding legacy assertions to contract objects.

The legacy ``knowledge.assertion`` table stores free-text ``subject_ref`` and
``object_ref`` and has no work/contract binding.  This module does not write or
fabricate bindings; it reports which assertions *could* be bound unambiguously
from evidence and entity names/aliases, so a later migration can be planned.

No third-party dependencies; psql is the transport.
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import sys

_SRC = pathlib.Path(__file__).resolve().parents[1]
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))
from collections import Counter
from typing import Any

from loregraph.contract_export import ExportError, _psql_json

_SQL = """
WITH ev AS (
  SELECT eal.assertion_id,
         count(DISTINCT ev.evidence_id) AS evidence_count,
         count(DISTINCT ev.evidence_id) FILTER (WHERE ev.validation_status = 'valid') AS valid_evidence_count,
         array_agg(DISTINCT d.work_id) FILTER (WHERE d.work_id IS NOT NULL) AS work_ids_internal,
         array_agg(DISTINCT n.contract_id) FILTER (WHERE n.contract_id IS NOT NULL) AS work_ids
  FROM knowledge.evidence_assertion_link eal
  JOIN evidence.evidence ev ON ev.evidence_id = eal.evidence_id
  JOIN source.span spn ON spn.span_id = ev.span_id
  JOIN source.source_version sv ON sv.version_id = spn.version_id
  JOIN source.document d ON d.document_id = sv.document_id
  LEFT JOIN source.novel n ON n.novel_id = d.work_id
  GROUP BY eal.assertion_id
),
subj AS (
  SELECT a.assertion_id,
         count(DISTINCT e.entity_id) AS all_n,
         count(DISTINCT e.entity_id) FILTER (WHERE e.status = 'accepted') AS n
  FROM knowledge.assertion a
  LEFT JOIN knowledge.entity e
    ON lower(e.canonical_name) = lower(a.subject_ref)
    OR EXISTS (
      SELECT 1 FROM knowledge.entity_alias ea
      WHERE ea.entity_id = e.entity_id AND lower(ea.alias) = lower(a.subject_ref)
    )
  GROUP BY a.assertion_id
),
obj AS (
  SELECT a.assertion_id,
         count(DISTINCT e.entity_id) AS all_n,
         count(DISTINCT e.entity_id) FILTER (WHERE e.status = 'accepted') AS n
  FROM knowledge.assertion a
  LEFT JOIN knowledge.entity e
    ON a.object_kind = 'entity' AND (
      lower(e.canonical_name) = lower(a.object_ref)
      OR EXISTS (
        SELECT 1 FROM knowledge.entity_alias ea
        WHERE ea.entity_id = e.entity_id AND lower(ea.alias) = lower(a.object_ref)
      )
    )
  GROUP BY a.assertion_id
)
SELECT COALESCE(json_agg(row_to_json(data)), '[]'::json) FROM (
SELECT a.assertion_id,
       a.state, a.subject_ref, a.object_kind, a.object_ref,
       coalesce(ev.evidence_count, 0) AS evidence_count,
       coalesce(ev.valid_evidence_count, 0) AS valid_evidence_count,
       coalesce(ev.work_ids, ARRAY[]::text[]) AS work_ids,
       coalesce(ev.work_ids_internal, ARRAY[]::text[]) AS work_ids_internal,
       coalesce(subj.all_n, 0) AS subject_matches,
       coalesce(subj.n, 0) AS subject_accepted,
       coalesce(obj.all_n, 0) AS object_matches,
       coalesce(obj.n, 0) AS object_accepted
FROM knowledge.assertion a
LEFT JOIN ev ON ev.assertion_id = a.assertion_id
LEFT JOIN subj ON subj.assertion_id = a.assertion_id
LEFT JOIN obj ON obj.assertion_id = a.assertion_id
ORDER BY a.assertion_id
) data;
"""


REASON_NAMES = (
    "multiple_works", "no_evidence_work",
    "subject_ambiguous", "subject_unapproved", "subject_missing",
    "object_ambiguous", "object_unapproved", "object_event_unsupported",
    "object_missing", "no_evidence", "no_valid_evidence",
)


def _reasons(row: dict[str, Any]) -> tuple[bool, bool, bool, list[str]]:
    evidence = int(row.get("evidence_count") or 0)
    valid_evidence = int(row.get("valid_evidence_count", evidence))
    works = row.get("work_ids") or []
    subject_n = int(row.get("subject_accepted", row.get("subject_matches")) or 0)
    object_n = int(row.get("object_accepted", row.get("object_matches")) or 0)
    subject_all = int(row.get("subject_matches") or 0)
    object_all = int(row.get("object_matches") or 0)
    reasons: list[str] = []
    if len(works) == 1:
        work_ok = True
    else:
        work_ok = False
        reasons.append("multiple_works" if len(works) > 1 else "no_evidence_work")
    if subject_n == 1:
        subject_ok = True
    elif subject_n > 1:
        subject_ok = False
        reasons.append("subject_ambiguous")
    elif subject_all > 0:
        subject_ok = False
        reasons.append("subject_unapproved")
    else:
        subject_ok = False
        reasons.append("subject_missing")
    kind = row.get("object_kind")
    literal = str(row.get("object_ref") or "").strip()
    if kind == "literal" and literal:
        object_ok = True
    elif kind == "literal":
        object_ok = False
        reasons.append("object_missing")
    elif kind == "entity" and object_n == 1:
        object_ok = True
    elif kind == "entity" and object_n > 1:
        object_ok = False
        reasons.append("object_ambiguous")
    elif kind == "entity" and object_all > 0:
        object_ok = False
        reasons.append("object_unapproved")
    elif kind == "event":
        object_ok = False
        reasons.append("object_event_unsupported")
    else:
        object_ok = False
        reasons.append("object_missing")
    if evidence == 0:
        reasons.append("no_evidence")
    elif valid_evidence == 0:
        reasons.append("no_valid_evidence")
    return work_ok, subject_ok, object_ok, reasons


def analyze(rows: list[dict[str, Any]], *, with_details: bool = False) -> dict[str, Any]:
    """Classify rows returned by :func:`_SQL` without writing anything."""
    blockers: Counter[str] = Counter()
    counts = {
        "total": len(rows),
        "with_evidence": 0,
        "work_bound": 0,
        "multi_work": 0,
        "no_work": 0,
        "subject_resolved": 0,
        "subject_ambiguous": 0,
        "subject_unapproved": 0,
        "subject_missing": 0,
        "object_literal": 0,
        "object_resolved": 0,
        "object_ambiguous": 0,
        "object_unapproved": 0,
        "object_missing": 0,
        "fully_bound": 0,
    }
    accepted = {"total": 0, "fully_bound": 0}
    details: list[dict[str, Any]] = []
    for row in rows:
        evidence = int(row.get("evidence_count") or 0)
        valid_evidence = int(row.get("valid_evidence_count", evidence))
        works = row.get("work_ids") or []
        subject_all = int(row.get("subject_matches") or 0)
        object_all = int(row.get("object_matches") or 0)
        subject_n = int(row.get("subject_accepted", subject_all) or 0)
        object_n = int(row.get("object_accepted", object_all) or 0)
        if evidence:
            counts["with_evidence"] += 1
        if len(works) == 1:
            counts["work_bound"] += 1
        elif len(works) > 1:
            counts["multi_work"] += 1
        else:
            counts["no_work"] += 1
        if subject_n == 1:
            counts["subject_resolved"] += 1
        elif subject_n > 1:
            counts["subject_ambiguous"] += 1
        elif subject_all > 0:
            counts["subject_unapproved"] += 1
        else:
            counts["subject_missing"] += 1
        kind = row.get("object_kind")
        if kind == "literal" and str(row.get("object_ref") or "").strip():
            counts["object_literal"] += 1
        elif kind == "entity" and object_n == 1:
            counts["object_resolved"] += 1
        elif kind == "entity" and object_n > 1:
            counts["object_ambiguous"] += 1
        elif kind == "entity" and object_all > 0:
            counts["object_unapproved"] += 1
        else:
            counts["object_missing"] += 1
        _, _, _, reasons = _reasons(row)
        for reason in reasons:
            blockers[reason] += 1
        fully = not reasons
        if fully:
            counts["fully_bound"] += 1
        if row.get("state") == "accepted":
            accepted["total"] += 1
            if fully:
                accepted["fully_bound"] += 1
        if with_details and not fully:
            details.append({
                "assertion_id": row.get("assertion_id"),
                "state": row.get("state"),
                "subject_ref": row.get("subject_ref"),
                "object_kind": row.get("object_kind"),
                "object_ref": row.get("object_ref"),
                "evidence_count": evidence,
                "valid_evidence_count": valid_evidence,
                "work_ids": works,
                "reasons": reasons,
            })
    result: dict[str, Any] = {
        "ok": True,
        "counts": counts,
        "accepted": accepted,
        "blockers": dict(blockers.most_common()),
    }
    if with_details:
        result["details"] = details
    return result


def report(*, psql: str = "psql", host: str = "127.0.0.1", port: int = 55432,
           user: str = "loregraph", database: str = "postgres",
           with_details: bool = False) -> dict[str, Any]:
    rows = _psql_json(psql=psql, host=host, port=port, user=user, database=database, sql=_SQL)
    return analyze(rows, with_details=with_details)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--psql", default="psql")
    parser.add_argument("--db-host", default="127.0.0.1")
    parser.add_argument("--db-port", type=int, default=55432)
    parser.add_argument("--user", default="loregraph")
    parser.add_argument("--database", default="postgres")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--details", action="store_true", help="include one row per blocked assertion")
    args = parser.parse_args(argv)
    try:
        result = report(psql=args.psql, host=args.db_host, port=args.db_port,
                        user=args.user, database=args.database,
                        with_details=args.details)
    except ExportError as exc:
        print(f"ASSERTION_BINDING_FAILED: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2 if args.json else None))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
