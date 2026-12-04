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
         array_agg(DISTINCT d.work_id) FILTER (WHERE d.work_id IS NOT NULL) AS work_ids
  FROM knowledge.evidence_assertion_link eal
  JOIN evidence.evidence ev ON ev.evidence_id = eal.evidence_id
  JOIN source.span spn ON spn.span_id = ev.span_id
  JOIN source.source_version sv ON sv.version_id = spn.version_id
  JOIN source.document d ON d.document_id = sv.document_id
  GROUP BY eal.assertion_id
),
subj AS (
  SELECT a.assertion_id, count(DISTINCT e.entity_id) AS n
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
  SELECT a.assertion_id, count(DISTINCT e.entity_id) AS n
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
       coalesce(ev.work_ids, ARRAY[]::text[]) AS work_ids,
       coalesce(subj.n, 0) AS subject_matches,
       coalesce(obj.n, 0) AS object_matches
FROM knowledge.assertion a
LEFT JOIN ev ON ev.assertion_id = a.assertion_id
LEFT JOIN subj ON subj.assertion_id = a.assertion_id
LEFT JOIN obj ON obj.assertion_id = a.assertion_id
ORDER BY a.assertion_id
) data;
"""


def analyze(rows: list[dict[str, Any]]) -> dict[str, Any]:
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
        "subject_missing": 0,
        "object_literal": 0,
        "object_resolved": 0,
        "object_ambiguous": 0,
        "object_missing": 0,
        "fully_bound": 0,
    }
    accepted = {"total": 0, "fully_bound": 0}
    for row in rows:
        evidence = int(row.get("evidence_count") or 0)
        works = row.get("work_ids") or []
        subject_n = int(row.get("subject_matches") or 0)
        object_n = int(row.get("object_matches") or 0)
        if evidence:
            counts["with_evidence"] += 1
        if len(works) == 1:
            counts["work_bound"] += 1
            work_ok = True
        else:
            work_ok = False
            if len(works) > 1:
                counts["multi_work"] += 1
                blockers["multiple_works"] += 1
            else:
                counts["no_work"] += 1
                blockers["no_evidence_work"] += 1
        if subject_n == 1:
            counts["subject_resolved"] += 1
            subject_ok = True
        elif subject_n > 1:
            counts["subject_ambiguous"] += 1
            subject_ok = False
            blockers["subject_ambiguous"] += 1
        else:
            counts["subject_missing"] += 1
            subject_ok = False
            blockers["subject_missing"] += 1
        kind = row.get("object_kind")
        if kind == "literal":
            counts["object_literal"] += 1
            object_ok = True
        elif kind == "entity" and object_n == 1:
            counts["object_resolved"] += 1
            object_ok = True
        elif kind == "entity" and object_n > 1:
            counts["object_ambiguous"] += 1
            object_ok = False
            blockers["object_ambiguous"] += 1
        else:
            counts["object_missing"] += 1
            object_ok = False
            blockers["object_missing"] += 1
        fully = work_ok and subject_ok and object_ok
        if fully:
            counts["fully_bound"] += 1
        if row.get("state") == "accepted":
            accepted["total"] += 1
            if fully:
                accepted["fully_bound"] += 1
    return {
        "ok": True,
        "counts": counts,
        "accepted": accepted,
        "blockers": dict(blockers.most_common()),
    }


def report(*, psql: str = "psql", host: str = "127.0.0.1", port: int = 55432,
           user: str = "loregraph", database: str = "postgres") -> dict[str, Any]:
    rows = _psql_json(psql=psql, host=host, port=port, user=user, database=database, sql=_SQL)
    return analyze(rows)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--psql", default="psql")
    parser.add_argument("--db-host", default="127.0.0.1")
    parser.add_argument("--db-port", type=int, default=55432)
    parser.add_argument("--user", default="loregraph")
    parser.add_argument("--database", default="postgres")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        result = report(psql=args.psql, host=args.db_host, port=args.db_port,
                        user=args.user, database=args.database)
    except ExportError as exc:
        print(f"ASSERTION_BINDING_FAILED: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2 if args.json else None))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
