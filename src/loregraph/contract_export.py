#!/usr/bin/env python3
"""Export the isolated LoreGraph database as contract v1.0.0 JSONL.

This is a read-only P2 vertical slice: Work, Document, SourceVersion, Chapter,
Span, Evidence, Entity, Assertion, Alignment, ExtractionRun, Interpretation,
ChangeRequest and ChangeSet objects are emitted as envelope records and validated
with :mod:`loregraph.contract`.  Span fingerprints are hashed again into the
contract's ``sha256:`` fingerprint form; the raw legacy fingerprint remains in
the database.  Assertion rows are exported only when their subject and object resolve to
exactly one accepted entity (or a non-empty literal) and they have valid evidence;
unbound rows are omitted rather than fabricated.

Usage:
    python src/loregraph/contract_export.py export --database lg_p1_align \
        --out artifacts/tmp/contract-export.jsonl

No third-party dependencies; psql is used only as a transport.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess

PSQL_TIMEOUT_SECONDS = 30
import sys
from pathlib import Path
from typing import Any, Iterable

_SRC = Path(__file__).resolve().parents[1]
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from loregraph.contract import load_schema, make_envelope, validate_document

CONTRACT_VERSION = "1.0.0"
DEFAULT_PSQL = "psql"


class ExportError(RuntimeError):
    pass


def _psql_json(*, psql: str, host: str, port: int, user: str, database: str, sql: str) -> list[dict[str, Any]]:
    cmd = [psql, "-h", host, "-p", str(port), "-U", user, "-d", database,
           "-X", "-q", "-A", "-t", "-w", "-v", "ON_ERROR_STOP=1", "-c", sql]
    env = dict(os.environ)
    env["PGCLIENTENCODING"] = "UTF8"
    # The caller supplies PGPASSWORD through the environment; never put it in argv.
    try:
        run = subprocess.run(cmd, text=True, encoding="utf-8", errors="replace",
                             capture_output=True, env=env, timeout=PSQL_TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired as exc:
        raise ExportError(f"psql timed out after {PSQL_TIMEOUT_SECONDS}s") from exc
    if run.returncode != 0:
        raise ExportError(f"psql failed ({run.returncode}): {run.stderr.strip()[:500]}")
    raw = run.stdout.strip()
    if not raw:
        return []
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ExportError(f"psql returned non-JSON: {raw[:200]}") from exc
    if not isinstance(data, list):
        raise ExportError(f"psql returned {type(data).__name__}, expected list")
    return data


def _ts_sql(column: str) -> str:
    return f"to_char({column} AT TIME ZONE 'UTC', 'YYYY-MM-DD\"T\"HH24:MI:SS.US\"Z\"')"


def _query_works() -> str:
    return f"""
    WITH data AS (
      SELECT contract_id AS id, title,
             NULLIF(metadata->>'author', '') AS author,
             NULLIF(metadata->>'language', '') AS language,
             {_ts_sql('created_at')} AS recorded_at
      FROM source.novel
      WHERE contract_id IS NOT NULL
    )
    SELECT COALESCE(json_agg(row_to_json(data)), '[]'::json) FROM data;
    """


def _query_documents() -> str:
    return f"""
    WITH data AS (
      SELECT d.contract_id AS id, n.contract_id AS work_id,
             'original_txt'::text AS source_type,
             d.title AS edition_label,
             COALESCE(NULLIF(d.language, ''), 'zh') AS language
      FROM source.document d
      JOIN source.novel n ON n.novel_id = d.work_id
      WHERE d.contract_id IS NOT NULL AND n.contract_id IS NOT NULL
    )
    SELECT COALESCE(json_agg(row_to_json(data)), '[]'::json) FROM data;
    """


def _query_versions() -> str:
    return f"""
    WITH data AS (
      SELECT v.contract_id AS id, d.contract_id AS document_id,
             p.contract_id AS parent_version_id,
             v.content_hash, COALESCE(NULLIF(v.normalization_version, ''), 'unknown') AS normalization_version,
             COALESCE(v.char_count, length(v.content), 0) AS char_count,
             v.status, v.change_reason, v.created_by,
             {_ts_sql('v.created_at')} AS created_at,
             v.content, v.content_policy
      FROM source.source_version v
      JOIN source.document d ON d.document_id = v.document_id
      LEFT JOIN source.source_version p ON p.version_id = v.parent_version_id
      WHERE v.contract_id IS NOT NULL AND d.contract_id IS NOT NULL
    )
    SELECT COALESCE(json_agg(row_to_json(data)), '[]'::json) FROM data;
    """


def _query_chapters() -> str:
    return f"""
    WITH data AS (
      SELECT cv.contract_id AS id, v.contract_id AS version_id,
             (cv.order_index - 1) AS ordinal, cv.title,
             cv.char_start AS start, cv.char_end AS end
      FROM source.chapter_version cv
      JOIN source.source_version v ON v.version_id = cv.version_id
      WHERE cv.contract_id IS NOT NULL AND v.contract_id IS NOT NULL
    )
    SELECT COALESCE(json_agg(row_to_json(data)), '[]'::json) FROM data;
    """


def _query_spans() -> str:
    return f"""
    WITH data AS (
      SELECT s.contract_id AS id, v.contract_id AS version_id,
             s.start_offset AS start, s.end_offset AS end,
             s.fingerprint
      FROM source.span s
      JOIN source.source_version v ON v.version_id = s.version_id
      WHERE s.contract_id IS NOT NULL AND v.contract_id IS NOT NULL
        AND s.end_offset > s.start_offset
    )
    SELECT COALESCE(json_agg(row_to_json(data)), '[]'::json) FROM data;
    """


def _query_evidence() -> str:
    return f"""
    WITH data AS (
      SELECT e.contract_id AS id, v.contract_id AS version_id,
             s.contract_id AS span_id,
             json_build_object('start', s.start_offset, 'end', s.end_offset) AS span,
             e.quote, e.quote_hash, e.created_by,
             {_ts_sql('e.created_at')} AS created_at
      FROM evidence.evidence e
      JOIN source.source_version v ON v.version_id = e.version_id
      JOIN source.span s ON s.span_id = e.span_id
      WHERE e.contract_id IS NOT NULL AND v.contract_id IS NOT NULL AND s.contract_id IS NOT NULL
    )
    SELECT COALESCE(json_agg(row_to_json(data)), '[]'::json) FROM data;
    """


def _query_entities() -> str:
    return f"""
    WITH data AS (
      SELECT e.contract_id AS id, e.work_id, e.type, e.canonical_name,
             COALESCE((
               SELECT jsonb_agg(a.alias ORDER BY a.alias)
               FROM knowledge.entity_alias a
               WHERE a.entity_id = e.entity_id
             ), '[]'::jsonb) AS aliases,
             CASE e.status
               WHEN 'accepted' THEN 'approved'
               WHEN 'rejected' THEN 'deprecated'
               WHEN 'superseded' THEN 'deprecated'
               ELSE 'candidate'
             END AS status,
             1 AS revision
      FROM knowledge.entity e
      WHERE e.contract_id IS NOT NULL
        AND e.work_id IS NOT NULL
        AND e.status <> 'rejected'
    )
    SELECT COALESCE(json_agg(row_to_json(data)), '[]'::json) FROM data;
    """


def _query_assertions() -> str:
    return f"""
    WITH data AS (
      SELECT a.contract_id AS id, a.work_id,
             jsonb_build_object('kind', 'entity', 'entity_id', se.cid) AS subject,
             a.predicate_id AS predicate,
             CASE WHEN a.object_kind = 'literal'
                  THEN jsonb_build_object('kind', 'literal', 'value', a.object_ref)
                  ELSE jsonb_build_object('kind', 'entity', 'entity_id', oe.cid)
             END AS object,
             a.modality, a.truth_status,
             ev.ids AS evidence_ids, 'valid'::text AS evidence_status,
             a.state AS status, a.revision
        FROM knowledge.assertion a
        JOIN LATERAL (
          SELECT count(*) AS n, min(e.contract_id) AS cid
            FROM knowledge.entity e
           WHERE e.work_id = a.work_id
             AND e.status = 'accepted'
             AND e.contract_id IS NOT NULL
             AND (lower(e.canonical_name) = lower(a.subject_ref)
                  OR EXISTS (SELECT 1 FROM knowledge.entity_alias ea
                              WHERE ea.entity_id = e.entity_id
                                AND lower(ea.alias) = lower(a.subject_ref)))
        ) se ON se.n = 1
        LEFT JOIN LATERAL (
          SELECT count(*) AS n, min(e.contract_id) AS cid
            FROM knowledge.entity e
           WHERE a.object_kind = 'entity'
             AND e.work_id = a.work_id
             AND e.status = 'accepted'
             AND e.contract_id IS NOT NULL
             AND (lower(e.canonical_name) = lower(a.object_ref)
                  OR EXISTS (SELECT 1 FROM knowledge.entity_alias ea
                              WHERE ea.entity_id = e.entity_id
                                AND lower(ea.alias) = lower(a.object_ref)))
        ) oe ON true
        JOIN LATERAL (
          SELECT array_agg(e.contract_id ORDER BY e.contract_id) AS ids
            FROM knowledge.evidence_assertion_link l
            JOIN evidence.evidence e ON e.evidence_id = l.evidence_id
           WHERE l.assertion_id = a.assertion_id
             AND e.contract_id IS NOT NULL
             AND e.validation_status = 'valid'
        ) ev ON ev.ids IS NOT NULL
       WHERE a.contract_id IS NOT NULL
         AND a.work_id IS NOT NULL
         AND a.state IN ('candidate', 'accepted', 'superseded')
         AND a.predicate_id ~ '^[a-z][a-z0-9_]*$'
         AND (a.object_kind = 'literal' AND btrim(a.object_ref) <> ''
              OR a.object_kind = 'entity' AND oe.n = 1)
    )
    SELECT COALESCE(json_agg(row_to_json(data)), '[]'::json) FROM data;
    """


def _query_alignments() -> str:
    return f"""
    WITH data AS (
      SELECT a.contract_id AS id, fv.contract_id AS from_version, tv.contract_id AS to_version,
             a.kind, a.mapping, {_ts_sql('a.created_at')} AS created_at
      FROM source.version_alignment a
      JOIN source.source_version fv ON fv.version_id = a.from_version_id
      JOIN source.source_version tv ON tv.version_id = a.to_version_id
      WHERE a.contract_id IS NOT NULL AND fv.contract_id IS NOT NULL AND tv.contract_id IS NOT NULL
    )
    SELECT COALESCE(json_agg(row_to_json(data)), '[]'::json) FROM data;
    """


def _query_extraction_runs() -> str:
    return f"""
    WITH data AS (
      SELECT id, version_id, model, prompt_hash, schema_version,
             params, token_usage, status, failures,
             {_ts_sql('started_at')} AS started_at,
             {_ts_sql('finished_at')} AS finished_at
      FROM contract.v_extraction_run
      WHERE id IS NOT NULL AND version_id IS NOT NULL
    )
    SELECT COALESCE(json_agg(row_to_json(data)), '[]'::json) FROM data;
    """


def _query_change_requests() -> str:
    return f"""
    WITH data AS (
      SELECT contract_id AS id, target_kind, target_refs, kind, proposed,
             reason, evidence_ids, submitted_by, status,
             {_ts_sql('created_at')} AS created_at,
             reviewed_by, review_note
      FROM governance.change_request
      WHERE contract_id IS NOT NULL
    )
    SELECT COALESCE(json_agg(row_to_json(data)), '[]'::json) FROM data;
    """


def _query_interpretations() -> str:
    return """
    WITH data AS (
      SELECT i.contract_id AS id, n.contract_id AS work_id, i.claim, i.about_refs,
             COALESCE((
               SELECT jsonb_agg(e.contract_id ORDER BY e.contract_id)
               FROM evidence.evidence e
               WHERE e.evidence_id = ANY(i.evidence_ids)
                 AND e.contract_id IS NOT NULL
             ), '[]'::jsonb) AS evidence_ids,
             i.confidence, i.provenance, i.status
      FROM knowledge.interpretation i
      JOIN source.novel n ON n.novel_id = i.work_id
      WHERE i.provenance IN ('human', 'model', 'scholar')
    )
    SELECT COALESCE(json_agg(row_to_json(data)), '[]'::json) FROM data;
    """


def _query_changesets() -> str:
    return f"""
    WITH data AS (
      SELECT c.contract_id AS id, r.contract_id AS change_request_id,
             c.target_kind, c.seq, c.applied_by,
             {_ts_sql('c.applied_at')} AS applied_at,
             c.before, c.after, c.revision, c.rollback_of, c.status
      FROM governance.change_set c
      LEFT JOIN governance.change_request r ON r.request_id = c.request_id
      WHERE c.contract_id IS NOT NULL
    )
    SELECT COALESCE(json_agg(row_to_json(data)), '[]'::json) FROM data;
    """


_QUERIES: tuple[tuple[str, str], ...] = (
    ("Work", _query_works),
    ("Document", _query_documents),
    ("SourceVersion", _query_versions),
    ("Chapter", _query_chapters),
    ("Span", _query_spans),
    ("Evidence", _query_evidence),
    ("Entity", _query_entities),
    ("Assertion", _query_assertions),
    ("Alignment", _query_alignments),
    ("ExtractionRun", _query_extraction_runs),
    ("Interpretation", _query_interpretations),
    ("ChangeRequest", _query_change_requests),
    ("ChangeSet", _query_changesets),
)

# Types that exist in the frozen contract but cannot be exported from the
# current schema without inventing identifiers or semantics.  This is an
# explicit coverage boundary, not a silent omission: the CLI reports it and
# ``--require-full`` can turn it into a hard failure for release gates.
UNSUPPORTED_TYPES: dict[str, str] = {
    "Collection": "no persisted collection binding in the current schema",
    "Event": "knowledge.event has no contract_id/work_id/description/participants",
    "ChangeCursor": "cursors are not persisted rows; they are produced by contract.read_changes",
}


def coverage() -> dict[str, Any]:
    """Describe what the export guarantees, including known gaps."""
    return {
        "contract_version": CONTRACT_VERSION,
        "supported": [name for name, _ in _QUERIES],
        "unsupported": dict(UNSUPPORTED_TYPES),
    }



def _strip_none(value: Any) -> Any:
    if isinstance(value, dict):
        return {k: _strip_none(v) for k, v in value.items() if v is not None}
    if isinstance(value, list):
        return [_strip_none(v) for v in value]
    return value


def _normalise(obj: dict[str, Any]) -> dict[str, Any]:
    """Drop NULL optional fields so additionalProperties=false stays satisfied."""
    return _strip_none(obj)


def filter_envelopes(envelopes: list[dict[str, Any]], types: list[str] | None) -> list[dict[str, Any]]:
    """Return only the requested object types; None/empty means no filter."""
    if not types:
        return envelopes
    wanted = set(types)
    return [env for env in envelopes if env.get("object_type") in wanted]


def build_envelopes(rows_by_type: dict[str, list[dict[str, Any]]]) -> list[dict[str, Any]]:
    envelopes: list[dict[str, Any]] = []
    for object_type, _ in _QUERIES:
        for row in rows_by_type.get(object_type, []):
            if object_type == "Span":
                row = dict(row)
                raw = str(row.get("fingerprint") or "")
                if not raw.startswith("sha256:"):
                    row["fingerprint"] = "sha256:" + hashlib.sha256(raw.encode("utf-8")).hexdigest()
            envelopes.append(make_envelope(object_type, _normalise(row)))
    type_order = {name: index for index, (name, _) in enumerate(_QUERIES)}
    envelopes.sort(key=lambda item: (type_order[item["object_type"]], item["object"]["id"]))
    return envelopes


def export(
    *,
    psql: str,
    host: str,
    port: int,
    user: str,
    database: str,
) -> list[dict[str, Any]]:
    rows_by_type: dict[str, list[dict[str, Any]]] = {}
    for object_type, query in _QUERIES:
        rows_by_type[object_type] = _psql_json(
            psql=psql, host=host, port=port, user=user, database=database, sql=query()
        )
    return build_envelopes(rows_by_type)


def validate_envelopes(envelopes: Iterable[dict[str, Any]], schema: dict[str, Any] | None = None) -> list[str]:
    if schema is None:
        schema = load_schema()
    errors: list[str] = []
    for index, envelope in enumerate(envelopes):
        result = validate_document(envelope, schema=schema)
        for error in result:
            errors.append(f"line {index}: {error}")
    return errors


def assertion_readiness(*, psql: str = DEFAULT_PSQL, host: str = "127.0.0.1", port: int = 55432,
                        user: str = "loregraph", database: str = "postgres") -> dict[str, Any]:
    """Read-only readiness report for Assertion export.

    Assertion requires work_id and EntityRef subjects/objects; the legacy
    `knowledge.assertion` table has neither.  This reports how many rows could
    be mapped without inventing IDs, instead of exporting partial fabrications.
    """
    sql = """
WITH subj AS (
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
), obj AS (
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
), ev AS (
  SELECT l.assertion_id,
         count(DISTINCT x.evidence_id) AS total,
         count(DISTINCT x.evidence_id) FILTER (WHERE x.validation_status = 'valid') AS valid,
         count(DISTINCT n.contract_id) FILTER (WHERE x.validation_status = 'valid') AS works
  FROM knowledge.evidence_assertion_link l
  JOIN evidence.evidence x ON x.evidence_id = l.evidence_id
  JOIN source.span spn ON spn.span_id = x.span_id
  JOIN source.source_version sv ON sv.version_id = spn.version_id
  JOIN source.document d ON d.document_id = sv.document_id
  LEFT JOIN source.novel n ON n.novel_id = d.work_id
  GROUP BY l.assertion_id
), readiness AS (
  SELECT count(*) AS assertions_total,
         count(*) FILTER (WHERE coalesce(subj.n, 0) = 1) AS subject_resolved,
         count(*) FILTER (WHERE coalesce(subj.n, 0) > 1) AS subject_ambiguous,
         count(*) FILTER (WHERE coalesce(subj.n, 0) = 0 AND coalesce(subj.all_n, 0) > 0) AS subject_unapproved,
         count(*) FILTER (WHERE a.object_kind = 'literal' AND btrim(a.object_ref) <> '') AS literal_objects,
         count(*) FILTER (WHERE a.object_kind = 'entity' AND coalesce(obj.n, 0) = 1) AS entity_objects_resolved,
         count(*) FILTER (WHERE a.object_kind = 'entity' AND coalesce(obj.n, 0) > 1) AS entity_objects_ambiguous,
         count(*) FILTER (WHERE a.object_kind = 'entity' AND coalesce(obj.n, 0) = 0 AND coalesce(obj.all_n, 0) > 0) AS entity_objects_unapproved,
         count(*) FILTER (WHERE coalesce(ev.total, 0) > 0) AS with_evidence,
         count(*) FILTER (WHERE coalesce(ev.valid, 0) > 0) AS with_valid_evidence,
         count(*) FILTER (WHERE coalesce(ev.works, 0) = 1) AS with_single_work,
         count(*) FILTER (
           WHERE coalesce(subj.n, 0) = 1
             AND (a.object_kind = 'literal' AND btrim(a.object_ref) <> ''
                  OR a.object_kind = 'entity' AND coalesce(obj.n, 0) = 1)
             AND coalesce(ev.valid, 0) > 0
             AND coalesce(ev.works, 0) = 1
         ) AS exportable
  FROM knowledge.assertion a
  LEFT JOIN subj ON subj.assertion_id = a.assertion_id
  LEFT JOIN obj ON obj.assertion_id = a.assertion_id
  LEFT JOIN ev ON ev.assertion_id = a.assertion_id
)
SELECT json_build_array(json_build_object(
  'assertions_total', assertions_total,
  'subject_resolved', subject_resolved,
  'subject_ambiguous', subject_ambiguous,
  'subject_unapproved', subject_unapproved,
  'literal_objects', literal_objects,
  'entity_objects_resolved', entity_objects_resolved,
  'entity_objects_ambiguous', entity_objects_ambiguous,
  'entity_objects_unapproved', entity_objects_unapproved,
  'with_evidence', with_evidence,
  'with_valid_evidence', with_valid_evidence,
  'with_single_work', with_single_work,
  'exportable', exportable
)) FROM readiness;
"""
    rows = _psql_json(psql=psql, host=host, port=port, user=user, database=database, sql=sql)
    result = rows[0] if rows else {}
    total = int(result.get("assertions_total", 0))
    exportable = int(result.get("exportable", 0))
    reasons: list[str] = []
    subject_resolved = int(result.get("subject_resolved", 0))
    subject_ambiguous = int(result.get("subject_ambiguous", 0))
    subject_unapproved = int(result.get("subject_unapproved", 0))
    literal_objects = int(result.get("literal_objects", 0))
    entity_objects_resolved = int(result.get("entity_objects_resolved", 0))
    entity_objects_ambiguous = int(result.get("entity_objects_ambiguous", 0))
    entity_objects_unapproved = int(result.get("entity_objects_unapproved", 0))
    with_valid = int(result.get("with_valid_evidence", 0))
    if subject_resolved < total:
        reasons.append("subject not exactly one knowledge.entity")
    if subject_ambiguous:
        reasons.append("subject ambiguous")
    if subject_unapproved:
        reasons.append("subject matched only non-accepted entities")
    if literal_objects + entity_objects_resolved < total:
        reasons.append("object not exactly one entity or non-empty literal")
    if entity_objects_ambiguous:
        reasons.append("object ambiguous")
    if entity_objects_unapproved:
        reasons.append("object matched only non-accepted entities")
    if with_valid < total:
        reasons.append("no valid evidence link")
    if int(result.get("with_single_work", 0)) < total:
        reasons.append("work not exactly one")
    return {
        "ok": exportable == total,
        "contract_version": CONTRACT_VERSION,
        "assertions_total": total,
        "subject_resolved": subject_resolved,
        "subject_ambiguous": subject_ambiguous,
        "subject_unapproved": subject_unapproved,
        "literal_objects": literal_objects,
        "entity_objects_resolved": entity_objects_resolved,
        "entity_objects_ambiguous": entity_objects_ambiguous,
        "entity_objects_unapproved": entity_objects_unapproved,
        "with_evidence": int(result.get("with_evidence", 0)),
        "with_valid_evidence": with_valid,
        "with_single_work": int(result.get("with_single_work", 0)),
        "exportable": exportable,
        "blocked": total - exportable,
        "reasons": reasons,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Contract v1.0.0 JSONL export")
    sub = parser.add_subparsers(dest="command", required=True)

    exp = sub.add_parser("export", help="write envelope JSONL")
    exp.add_argument("--database", required=True)
    exp.add_argument("--host", default="127.0.0.1")
    exp.add_argument("--port", type=int, default=55432)
    exp.add_argument("--user", default="loregraph")
    exp.add_argument("--psql", default=DEFAULT_PSQL)
    exp.add_argument("--out", required=True)
    exp.add_argument("--type", action="append", choices=[name for name, _ in _QUERIES],
                     help="only emit this object type; repeat for multiple")
    exp.add_argument("--coverage-out", default=None,
                     help="write the coverage manifest (supported/unsupported types) as JSON")
    exp.add_argument("--require-full", action="store_true",
                     help="exit 3 if any contract type is not exported")
    exp.add_argument("--validate", dest="validate", action="store_true", default=True)
    exp.add_argument("--no-validate", dest="validate", action="store_false")
    exp.add_argument("--quiet", action="store_true")

    ready = sub.add_parser("readiness", help="report Assertion export readiness without fabricating IDs")
    ready.add_argument("--database", required=True)
    ready.add_argument("--host", default="127.0.0.1")
    ready.add_argument("--port", type=int, default=55432)
    ready.add_argument("--user", default="loregraph")
    ready.add_argument("--psql", default=DEFAULT_PSQL)
    ready.add_argument("--json", action="store_true")
    ready.add_argument("--require-exportable", action="store_true")

    args = parser.parse_args(argv)
    if args.command == "readiness":
        try:
            report = assertion_readiness(psql=args.psql, host=args.host, port=args.port,
                                         user=args.user, database=args.database)
        except ExportError as exc:
            print(f"READINESS_ERROR: {exc}", file=sys.stderr)
            return 2
        print(json.dumps(report, ensure_ascii=False, indent=None if args.json else 2))
        if args.require_exportable and report["exportable"] != report["assertions_total"]:
            return 4
        return 0
    if args.command != "export":
        return 2

    try:
        envelopes = export(
            psql=args.psql, host=args.host, port=args.port,
            user=args.user, database=args.database,
        )
    except ExportError as exc:
        print(f"EXPORT_ERROR: {exc}", file=sys.stderr)
        return 2
    envelopes = filter_envelopes(envelopes, args.type)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="\n") as handle:
        for envelope in envelopes:
            handle.write(json.dumps(envelope, ensure_ascii=False, sort_keys=True) + "\n")

    cov = coverage()
    if args.coverage_out:
        cov_path = Path(args.coverage_out)
        cov_path.parent.mkdir(parents=True, exist_ok=True)
        cov_path.write_text(json.dumps(cov, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if args.require_full and cov["unsupported"]:
        print(f"EXPORT_INCOMPLETE unsupported={','.join(sorted(cov['unsupported']))}", file=sys.stderr)
        return 3

    errors = validate_envelopes(envelopes) if args.validate else []
    if errors:
        for error in errors:
            print(f"INVALID: {error}", file=sys.stderr)
        print(f"EXPORT_INVALID objects={len(envelopes)} errors={len(errors)} file={out}", file=sys.stderr)
        return 1

    if not args.quiet:
        counts: dict[str, int] = {}
        for envelope in envelopes:
            counts[envelope["object_type"]] = counts.get(envelope["object_type"], 0) + 1
        print(json.dumps({
            "ok": True, "contract_version": CONTRACT_VERSION,
            "objects": len(envelopes), "by_type": counts,
            "unsupported": sorted(cov["unsupported"]), "file": str(out),
        }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
