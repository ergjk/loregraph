"""Read-only review queue for Assertion subject/object resolution.

This does not create entities or aliases. It only reports which assertions a
maintainer should resolve before Assertion contract export is possible.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from loregraph.contract_export import DEFAULT_PSQL, ExportError, _psql_json


SQL = """
WITH resolved AS (
    SELECT a.assertion_id::text AS assertion_id,
           a.subject_ref,
           a.object_kind,
           a.object_ref,
           COALESCE(
               (SELECT e.entity_id FROM knowledge.entity e
                WHERE e.status = 'accepted' AND lower(e.canonical_name) = lower(a.subject_ref) LIMIT 1),
               (SELECT e.entity_id FROM knowledge.entity e
                JOIN knowledge.entity_alias ea ON ea.entity_id = e.entity_id
                WHERE e.status = 'accepted' AND lower(ea.alias) = lower(a.subject_ref) LIMIT 1)
           )::text AS subject_entity_id,
           CASE WHEN a.object_kind = 'entity' THEN COALESCE(
               (SELECT e.entity_id FROM knowledge.entity e
                WHERE e.status = 'accepted' AND lower(e.canonical_name) = lower(a.object_ref) LIMIT 1),
               (SELECT e.entity_id FROM knowledge.entity e
                JOIN knowledge.entity_alias ea ON ea.entity_id = e.entity_id
                WHERE e.status = 'accepted' AND lower(ea.alias) = lower(a.object_ref) LIMIT 1)
           )::text END AS object_entity_id,
           (SELECT count(*) FROM (
               SELECT e.entity_id FROM knowledge.entity e
               WHERE lower(e.canonical_name) = lower(a.subject_ref)
               UNION
               SELECT e.entity_id FROM knowledge.entity e
               JOIN knowledge.entity_alias ea ON ea.entity_id = e.entity_id
               WHERE lower(ea.alias) = lower(a.subject_ref)
           ) s) AS subject_matches,
           (SELECT count(*) FROM (
               SELECT e.entity_id FROM knowledge.entity e
               WHERE e.status = 'accepted' AND lower(e.canonical_name) = lower(a.subject_ref)
               UNION
               SELECT e.entity_id FROM knowledge.entity e
               JOIN knowledge.entity_alias ea ON ea.entity_id = e.entity_id
               WHERE e.status = 'accepted' AND lower(ea.alias) = lower(a.subject_ref)
           ) sa) AS subject_accepted,
           CASE WHEN a.object_kind = 'entity' THEN (SELECT count(*) FROM (
               SELECT e.entity_id FROM knowledge.entity e
               WHERE lower(e.canonical_name) = lower(a.object_ref)
               UNION
               SELECT e.entity_id FROM knowledge.entity e
               JOIN knowledge.entity_alias ea ON ea.entity_id = e.entity_id
               WHERE lower(ea.alias) = lower(a.object_ref)
           ) o) ELSE 0 END AS object_matches,
           CASE WHEN a.object_kind = 'entity' THEN (SELECT count(*) FROM (
               SELECT e.entity_id FROM knowledge.entity e
               WHERE e.status = 'accepted' AND lower(e.canonical_name) = lower(a.object_ref)
               UNION
               SELECT e.entity_id FROM knowledge.entity e
               JOIN knowledge.entity_alias ea ON ea.entity_id = e.entity_id
               WHERE e.status = 'accepted' AND lower(ea.alias) = lower(a.object_ref)
           ) oa) ELSE 0 END AS object_accepted,
           COALESCE((
               SELECT jsonb_agg(DISTINCT n.contract_id ORDER BY n.contract_id)
               FROM knowledge.evidence_assertion_link l
               JOIN evidence.evidence e ON e.evidence_id = l.evidence_id
               JOIN source.source_version v ON v.version_id = e.version_id
               JOIN source.document d ON d.document_id = v.document_id
               JOIN source.novel n ON n.novel_id = d.work_id
               WHERE l.assertion_id = a.assertion_id AND n.contract_id IS NOT NULL
           ), '[]'::jsonb) AS work_ids,
           COALESCE((
               SELECT jsonb_agg(DISTINCT n.novel_id ORDER BY n.novel_id)
               FROM knowledge.evidence_assertion_link l
               JOIN evidence.evidence e ON e.evidence_id = l.evidence_id
               JOIN source.source_version v ON v.version_id = e.version_id
               JOIN source.document d ON d.document_id = v.document_id
               JOIN source.novel n ON n.novel_id = d.work_id
               WHERE l.assertion_id = a.assertion_id
           ), '[]'::jsonb) AS work_ids_internal
    FROM knowledge.assertion a
    ORDER BY a.assertion_id
)
SELECT COALESCE(json_agg(row_to_json(resolved)), '[]'::json) FROM resolved
"""




CANDIDATE_SQL = """
WITH candidate AS (
  SELECT e.entity_id::text AS entity_id,
         e.contract_id,
         e.type,
         e.canonical_name,
         e.status,
         e.work_id,
         (SELECT count(*) FROM knowledge.assertion a
          WHERE a.work_id = e.work_id
            AND a.state IN ('candidate', 'accepted')
            AND (lower(a.subject_ref) = lower(e.canonical_name)
                 OR EXISTS (SELECT 1 FROM knowledge.entity_alias ea
                            WHERE ea.entity_id = e.entity_id
                              AND lower(ea.alias) = lower(a.subject_ref)))) AS subject_mentions,
         (SELECT count(*) FROM knowledge.assertion a
          WHERE a.work_id = e.work_id
            AND a.state IN ('candidate', 'accepted')
            AND a.object_kind = 'entity'
            AND (lower(a.object_ref) = lower(e.canonical_name)
                 OR EXISTS (SELECT 1 FROM knowledge.entity_alias ea
                            WHERE ea.entity_id = e.entity_id
                              AND lower(ea.alias) = lower(a.object_ref)))) AS object_mentions
  FROM knowledge.entity e
  WHERE e.status = 'candidate'
    AND e.contract_id IS NOT NULL
    AND e.work_id IS NOT NULL
)
SELECT COALESCE(json_agg(row_to_json(candidate) ORDER BY subject_mentions + object_mentions DESC,
                                                    canonical_name, type, entity_id), '[]'::json)
FROM candidate
"""


def candidate_rows(*, psql: str = "psql", host: str = "127.0.0.1", port: int = 55432,
                   user: str = "loregraph", database: str = "postgres") -> list[dict[str, Any]]:
    """List candidate entities that are bound to a Work, ranked by mentions.

    This is a read-only planning aid for human entity acceptance.  It does not
    change status and does not fabricate a contract ID.
    """
    return _psql_json(sql=CANDIDATE_SQL, psql=psql, host=host, port=port,
                      user=user, database=database)


def needs_review(row: dict[str, Any]) -> list[str]:
    reasons: list[str] = []
    subject_all = int(row.get("subject_matches") or 0)
    subject_ok = int(row.get("subject_accepted", subject_all) or 0)
    if subject_ok > 1:
        reasons.append("subject_ambiguous")
    elif subject_ok == 1:
        pass
    elif subject_all > 0:
        reasons.append("subject_unapproved")
    else:
        reasons.append("subject_unresolved")
    if row.get("object_kind") == "entity":
        object_all = int(row.get("object_matches") or 0)
        object_ok = int(row.get("object_accepted", object_all) or 0)
        if object_ok > 1:
            reasons.append("object_ambiguous")
        elif object_ok == 1:
            pass
        elif object_all > 0:
            reasons.append("object_unapproved")
        else:
            reasons.append("object_unresolved")
    elif row.get("object_kind") == "literal" and "object_ref" in row and not str(row.get("object_ref") or "").strip():
        # A blank literal is not a resolvable object.  Keep it in the queue
        # instead of silently reporting the assertion as resolved.
        reasons.append("object_literal_empty")
    elif row.get("object_kind") == "event":
        # Events have no label/participants/evidence binding in the current
        # contract slice; they must not look resolved in the review queue.
        reasons.append("object_event_unsupported")
    return reasons


def review_rows(rows: list[dict[str, Any]], *, unresolved_only: bool = True) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for row in rows:
        row = dict(row)
        # Never expose an arbitrary "first" entity unless exactly one is accepted.
        if int(row.get("subject_accepted", row.get("subject_matches") or 0) or 0) != 1:
            row["subject_entity_id"] = None
        if int(row.get("object_accepted", row.get("object_matches") or 0) or 0) != 1:
            row["object_entity_id"] = None
        reasons = needs_review(row)
        if unresolved_only and not reasons:
            continue
        out.append({**row, "reasons": reasons})
    return out


REASON_NAMES = ("subject_unresolved", "subject_ambiguous", "subject_unapproved",
                "object_unresolved", "object_ambiguous", "object_unapproved",
                "object_literal_empty", "object_event_unsupported")


def filter_rows(rows: list[dict[str, Any]], *, reason: str | None = None,
                work_id: str | None = None) -> list[dict[str, Any]]:
    """Filter already-built review rows without touching the database."""
    out = rows
    if reason:
        out = [row for row in out if reason in row.get("reasons", [])]
    if work_id:
        out = [row for row in out if work_id in row.get("work_ids", [])]
    return out


def reason_counts(rows: list[dict[str, Any]]) -> dict[str, int]:
    return {name: sum(name in row.get("reasons", []) for row in rows) for name in REASON_NAMES}


def page_rows(rows: list[dict[str, Any]], *, limit: int, offset: int = 0) -> tuple[list[dict[str, Any]], bool]:
    """Return a stable-order page and whether more rows exist after it."""
    if offset < 0:
        raise ValueError("offset must be >= 0")
    if limit < 0:
        raise ValueError("limit must be >= 0")
    if offset >= len(rows):
        return [], False
    page = rows[offset:] if limit == 0 else rows[offset:offset + limit]
    return page, offset + len(page) < len(rows)


def fetch_rows(*, psql: str, host: str, port: int, user: str, database: str) -> list[dict[str, Any]]:
    return _psql_json(psql=psql, host=host, port=port, user=user, database=database, sql=SQL)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="read-only Assertion entity review queue")
    ap.add_argument("--database", required=True)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=55432)
    ap.add_argument("--user", default="loregraph")
    ap.add_argument("--psql", default=DEFAULT_PSQL)
    ap.add_argument("--out", default=None)
    ap.add_argument("--all", action="store_true", help="include resolved assertions")
    ap.add_argument("--reason", default=None, help="only rows with this blocked reason")
    ap.add_argument("--work-id", default=None, help="only rows whose evidence belongs to this contract Work")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--offset", type=int, default=0, help="skip this many filtered rows")
    args = ap.parse_args(argv)
    try:
        rows = fetch_rows(psql=args.psql, host=args.host, port=args.port,
                          user=args.user, database=args.database)
    except ExportError as exc:
        print(f"REVIEW_ERROR: {exc}", file=sys.stderr)
        return 2
    queue = review_rows(rows, unresolved_only=not args.all)
    queue = filter_rows(queue, reason=args.reason, work_id=args.work_id)
    filtered_count = len(queue)
    try:
        page, has_more = page_rows(queue, limit=args.limit, offset=args.offset)
    except ValueError as exc:
        print(f"REVIEW_ERROR: {exc}", file=sys.stderr)
        return 2
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("w", encoding="utf-8", newline="\n") as handle:
            for row in page:
                handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
    print(json.dumps({"ok": True, "total": len(rows), "queued": filtered_count,
                      "returned": len(page), "offset": args.offset, "has_more": has_more,
                      "reason": args.reason, "work_id": args.work_id,
                      "reasons": reason_counts(queue), "file": args.out}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
