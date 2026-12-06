#!/usr/bin/env python3
"""Local read-only HTTP API for the LoreGraph contract v1.0.0 objects.

This is a P2 vertical slice.  It serves only localhost, performs only SELECTs,
and reuses the same queries and contract validation as ``contract_export``.
It is not an authentication boundary and is not safe to expose publicly.

Endpoints:
    GET /health
    GET /objects?type=Work&limit=50&cursor=...
    GET /objects/<contract-id>
    GET /changes?since=0&limit=50

Usage:
    python src/loregraph/contract_api.py --database lg_p1_align
"""
from __future__ import annotations

import argparse
import base64
import hmac
import json
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

_SRC = Path(__file__).resolve().parents[1]
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from loregraph.contract_export import (
    CONTRACT_VERSION,
    ExportError,
    UNSUPPORTED_TYPES,
    _psql_json,
    assertion_readiness,
    coverage,
    export,
    validate_envelopes,
)
from loregraph.quality_scan import gate_status, scan as quality_scan
from loregraph.entity_review import fetch_rows as entity_review_rows, review_rows as entity_review_queue, filter_rows as entity_review_filter, reason_counts as entity_review_reason_counts, page_rows as entity_review_page, candidate_rows as entity_candidate_rows, REASON_NAMES as ENTITY_REASON_NAMES
from loregraph.assertion_binding import report as assertion_binding_report, REASON_NAMES as ASSERTION_REASON_NAMES

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8791
SCHEMA_PATH = Path(__file__).resolve().parents[2] / "docs" / "contracts" / "KB_CONTRACT_SCHEMA.json"
DEFAULT_LIMIT = 50
MAX_LIMIT = 200


def encode_cursor(object_type: str, object_id: str) -> str:
    raw = f"{object_type}\0{object_id}".encode("utf-8")
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def decode_cursor(cursor: str) -> tuple[str, str]:
    if not cursor or len(cursor) > 512:
        raise ValueError("invalid cursor")
    padded = cursor + "=" * (-len(cursor) % 4)
    try:
        raw = base64.urlsafe_b64decode(padded.encode("ascii")).decode("utf-8")
    except Exception as exc:  # binascii/Unicode errors are all client errors
        raise ValueError("invalid cursor") from exc
    if "\0" not in raw:
        raise ValueError("invalid cursor")
    object_type, object_id = raw.split("\0", 1)
    if not object_type or not object_id:
        raise ValueError("invalid cursor")
    return object_type, object_id


def page_objects(
    envelopes: list[dict[str, Any]],
    object_type: str | None = None,
    limit: int = DEFAULT_LIMIT,
    cursor: str | None = None,
) -> tuple[list[dict[str, Any]], str | None]:
    """Return one stable page and an opaque continuation cursor.

    Ordering is by (object_type, object_id); the cursor contains that pair so
    callers can resume even when object types are interleaved.
    """
    if limit < 1 or limit > MAX_LIMIT:
        raise ValueError(f"limit must be between 1 and {MAX_LIMIT}")
    rows = [
        env for env in envelopes
        if object_type is None or env.get("object_type") == object_type
    ]
    rows.sort(key=lambda env: (env["object_type"], env["object"]["id"]))
    after = decode_cursor(cursor) if cursor else None
    if after is not None:
        rows = [
            env for env in rows
            if (env["object_type"], env["object"]["id"]) > after
        ]
    page = rows[:limit]
    next_cursor = None
    if len(rows) > limit and page:
        last = page[-1]
        next_cursor = encode_cursor(last["object_type"], last["object"]["id"])
    return page, next_cursor


def find_object(envelopes: list[dict[str, Any]], object_id: str) -> dict[str, Any] | None:
    for env in envelopes:
        if env["object"]["id"] == object_id:
            return env
    return None


def load_envelopes(*, psql: str, host: str, port: int, user: str, database: str) -> list[dict[str, Any]]:
    envelopes = export(
        psql=psql, host=host, port=port, user=user, database=database,
    )
    errors = validate_envelopes(envelopes)
    if errors:
        raise ExportError(f"contract validation failed: {errors[:3]}")
    return envelopes


class Metrics:
    """Small in-memory request counter; no persistence, reset on restart."""

    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.started_at = time.time()
        self.total = 0
        self.by_status: dict[str, int] = {}
        self.by_path: dict[str, int] = {}

    def record(self, path: str, status: int) -> None:
        with self.lock:
            self.total += 1
            key = str(status)
            self.by_status[key] = self.by_status.get(key, 0) + 1
            self.by_path[path] = self.by_path.get(path, 0) + 1

    def snapshot(self) -> dict[str, Any]:
        with self.lock:
            return {
                "requests_total": self.total,
                "by_status": dict(self.by_status),
                "by_path": dict(self.by_path),
                "uptime_seconds": round(time.time() - self.started_at, 3),
            }


_METRIC_PATHS = {
    "/", "/health", "/coverage", "/readiness", "/schema", "/quality",
    "/metrics", "/review/entities", "/review/entity-candidates", "/review/assertions", "/objects", "/changes",
}


def metric_path(path: str) -> str:
    """Bound metrics cardinality for per-object detail routes."""
    if path.startswith("/objects/") and path.count("/") == 2 and len(path) > len("/objects/"):
        return "/objects/:id"
    return path if path in _METRIC_PATHS else "/other"


class ContractHandler(BaseHTTPRequestHandler):
    server_version = "LoreGraphContract/1.0"
    db_config: dict[str, Any] = {}

    def log_message(self, fmt: str, *args: Any) -> None:
        # Keep stdout clean for tests; use stderr only.
        print(f"{self.address_string()} {fmt % args}", file=sys.stderr)

    def _send(self, status: int, payload: dict[str, Any]) -> None:
        metrics = getattr(self.server, "metrics", None)
        if metrics is not None:
            metrics.record(metric_path(urlparse(self.path).path), status)
        body = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(body)

    def _error(self, status: int, message: str) -> None:
        self._send(status, {"ok": False, "error": message})

    def _authorized(self) -> bool:
        token = getattr(self.server, "token", None)
        if not token:
            return True
        header = self.headers.get("Authorization", "")
        try:
            return hmac.compare_digest(header, f"Bearer {token}")
        except (TypeError, UnicodeEncodeError):
            return False

    def do_GET(self) -> None:  # noqa: N802 (BaseHTTPRequestHandler API)
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)
        try:
            if parsed.path != "/health" and not self._authorized():
                self._error(401, "unauthorized")
                return
            if parsed.path == "/health":
                self._health()
            elif parsed.path == "/coverage":
                self._coverage()
            elif parsed.path == "/readiness":
                self._readiness()
            elif parsed.path == "/schema":
                self._schema()
            elif parsed.path == "/quality":
                self._quality(query)
            elif parsed.path == "/metrics":
                self._metrics()
            elif parsed.path == "/review/entities":
                self._entity_review(query)
            elif parsed.path == "/review/entity-candidates":
                self._entity_candidates(query)
            elif parsed.path == "/review/assertions":
                self._assertion_review(query)
            elif parsed.path == "/objects":
                self._objects(query)
            elif parsed.path.startswith("/objects/"):
                self._object(parsed.path[len("/objects/"):])
            elif parsed.path == "/changes":
                self._changes(query)
            elif parsed.path == "/":
                self._send(200, {
                    "ok": True,
                    "contract_version": CONTRACT_VERSION,
                    "endpoints": ["/health", "/coverage", "/schema", "/readiness", "/quality", "/metrics", "/review/entities", "/review/entity-candidates", "/review/assertions", "/objects", "/objects/<id>", "/changes"],
                })
            else:
                self._error(404, "not found")
        except ValueError as exc:
            self._error(400, str(exc))
        except ExportError as exc:
            self._error(503, str(exc)[:500])
        except Exception as exc:  # keep the local server alive; never leak a traceback
            self._error(500, f"internal error: {type(exc).__name__}")

    def do_POST(self) -> None:  # noqa: N802
        self._error(405, "read-only API")

    do_PUT = do_POST
    do_PATCH = do_POST
    do_DELETE = do_POST

    def _health(self) -> None:
        rows = _psql_json(
            **self.db_config,
            sql="SELECT json_build_array(json_build_object('db', current_database(), 'now', now(), 'schema_version', (SELECT max(version) FROM admin.schema_migration))) AS x",
        )
        row = rows[0] if rows else {}
        self._send(200, {
            "ok": True,
            "contract_version": CONTRACT_VERSION,
            "database": row.get("db"),
            "schema_version": row.get("schema_version"),
            "read_only": True,
            "token_required": bool(getattr(self.server, "token", None)),
        })

    def _metrics(self) -> None:
        self._send(200, {"ok": True, **self.server.metrics.snapshot()})

    def _coverage(self) -> None:
        self._send(200, {"ok": True, **coverage()})

    def _readiness(self) -> None:
        report = assertion_readiness(**self.db_config)
        self._send(200, {"ok": True, **report})

    def _schema(self) -> None:
        try:
            schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ExportError(f"contract schema unavailable: {type(exc).__name__}") from exc
        self._send(200, schema)

    def _quality(self, query: dict[str, list[str]]) -> None:
        raw = (query.get("max_warnings") or [None])[0]
        max_warnings = None
        if raw is not None:
            try:
                max_warnings = int(raw)
            except ValueError as exc:
                raise ValueError("max_warnings must be an integer") from exc
            if max_warnings < 0:
                raise ValueError("max_warnings must be >= 0")
        strict = (query.get("strict") or ["0"])[0] in {"1", "true"}
        report = quality_scan(**self.db_config)
        gate = gate_status(report, strict=strict, max_warnings=max_warnings)
        self._send(200, {**report, "gate_exit": gate, "gate_ok": gate == 0})

    def _entity_review(self, query: dict[str, list[str]]) -> None:
        raw = (query.get("limit") or ["50"])[0]
        try:
            limit = int(raw)
        except ValueError as exc:
            raise ValueError("limit must be an integer") from exc
        if not 1 <= limit <= 500:
            raise ValueError("limit must be between 1 and 500")
        raw_offset = (query.get("offset") or ["0"])[0]
        try:
            offset = int(raw_offset)
        except ValueError as exc:
            raise ValueError("offset must be an integer") from exc
        if offset < 0 or offset > 1_000_000:
            raise ValueError("offset must be between 0 and 1000000")
        include_resolved = (query.get("all") or ["0"])[0] in {"1", "true"}
        reason = (query.get("reason") or [None])[0]
        work_id = (query.get("work_id") or [None])[0]
        rows = entity_review_rows(**self.db_config)
        queue = entity_review_queue(rows, unresolved_only=not include_resolved)
        queue = entity_review_filter(queue, reason=reason, work_id=work_id)
        reasons = entity_review_reason_counts(queue)
        page, has_more = entity_review_page(queue, limit=limit, offset=offset)
        self._send(200, {"ok": True, "total": len(rows), "queued": len(queue),
                         "returned": len(page), "offset": offset, "has_more": has_more,
                         "reason": reason, "work_id": work_id, "reasons": reasons,
                         "reason_names": list(ENTITY_REASON_NAMES), "rows": page})

    def _entity_candidates(self, query: dict[str, list[str]]) -> None:
        raw = (query.get("limit") or ["50"])[0]
        try:
            limit = int(raw)
        except ValueError as exc:
            raise ValueError("limit must be an integer") from exc
        if not 1 <= limit <= 500:
            raise ValueError("limit must be between 1 and 500")
        raw_offset = (query.get("offset") or ["0"])[0]
        try:
            offset = int(raw_offset)
        except ValueError as exc:
            raise ValueError("offset must be an integer") from exc
        if offset < 0 or offset > 1_000_000:
            raise ValueError("offset must be between 0 and 1000000")
        work_id = (query.get("work_id") or [None])[0]
        rows = entity_candidate_rows(**self.db_config)
        if work_id:
            rows = [row for row in rows if row.get("work_id") == work_id]
        page, has_more = entity_review_page(rows, limit=limit, offset=offset)
        self._send(200, {
            "ok": True,
            "contract_version": CONTRACT_VERSION,
            "total": len(rows),
            "returned": len(page),
            "offset": offset,
            "has_more": has_more,
            "work_id": work_id,
            "rows": page,
        })

    def _assertion_review(self, query: dict[str, list[str]]) -> None:
        raw = (query.get("limit") or ["50"])[0]
        try:
            limit = int(raw)
        except ValueError as exc:
            raise ValueError("limit must be an integer") from exc
        if not 1 <= limit <= 500:
            raise ValueError("limit must be between 1 and 500")
        raw_offset = (query.get("offset") or ["0"])[0]
        try:
            offset = int(raw_offset)
        except ValueError as exc:
            raise ValueError("offset must be an integer") from exc
        if offset < 0 or offset > 1_000_000:
            raise ValueError("offset must be between 0 and 1000000")
        result = assertion_binding_report(**self.db_config, with_details=True)
        details = result.pop("details", [])
        reason = (query.get("reason") or [None])[0]
        work_id = (query.get("work_id") or [None])[0]
        if reason:
            details = [row for row in details if reason in row.get("reasons", [])]
        if work_id:
            details = [row for row in details if work_id in row.get("work_ids", [])]
        page, has_more = entity_review_page(details, limit=limit, offset=offset)
        self._send(200, {"ok": True, "total": result["counts"]["total"],
                         "queued": len(details), "returned": len(page), "offset": offset,
                         "has_more": has_more, "reason": reason, "work_id": work_id,
                         "reason_names": list(ASSERTION_REASON_NAMES),
                         "rows": page, **result})

    def _objects(self, query: dict[str, list[str]]) -> None:
        raw_type = (query.get("type") or [None])[0]
        object_types: list[str] = []
        if raw_type:
            object_types = [part.strip() for part in raw_type.split(",") if part.strip()]
        known = set(coverage()["supported"]) | set(UNSUPPORTED_TYPES)
        unknown = [t for t in object_types if t not in known]
        if unknown:
            raise ValueError(f"unknown object type: {unknown[0]}")
        unsupported = [t for t in object_types if t in UNSUPPORTED_TYPES]
        if unsupported:
            self._error(
                501,
                f"object type {unsupported[0]} is not exported: {UNSUPPORTED_TYPES[unsupported[0]]}",
            )
            return
        limit = int((query.get("limit") or [str(DEFAULT_LIMIT)])[0])
        cursor = (query.get("cursor") or [None])[0]
        envelopes = load_envelopes(**self.db_config)
        if object_types:
            wanted = set(object_types)
            envelopes = [env for env in envelopes if env["object_type"] in wanted]
        page, next_cursor = page_objects(envelopes, None, limit, cursor)
        object_type = object_types[0] if len(object_types) == 1 else None
        self._send(200, {
            "ok": True,
            "contract_version": CONTRACT_VERSION,
            "object_type": object_type,
            "object_types": object_types or None,
            "items": page,
            "next_cursor": next_cursor,
        })

    def _object(self, object_id: str) -> None:
        if not object_id or "/" in object_id or len(object_id) > 200:
            raise ValueError("invalid object id")
        envelopes = load_envelopes(**self.db_config)
        found = find_object(envelopes, object_id)
        if found is None:
            self._error(404, "object not found")
            return
        self._send(200, {"ok": True, "contract_version": CONTRACT_VERSION, "item": found})

    def _changes(self, query: dict[str, list[str]]) -> None:
        since = int((query.get("since") or ["0"])[0])
        limit = int((query.get("limit") or [str(DEFAULT_LIMIT)])[0])
        if since < 0 or since > 2**63 - 1 or limit < 1 or limit > 1000:
            raise ValueError("since must be 0..2^63-1 and limit must be 1..1000")
        rows = _psql_json(
            **self.db_config,
            sql=f"SELECT jsonb_build_array(contract.read_changes({since}, {limit})) AS x",
        )
        payload = rows[0] if rows else {"cursor": since, "changes": [], "next_cursor": since}
        self._send(200, {"ok": True, "contract_version": CONTRACT_VERSION, **payload})


def read_token_file(path: str | Path) -> str:
    """Read the first line of a token file; empty/missing is an error."""
    try:
        token = Path(path).read_text(encoding="utf-8").splitlines()[0].strip()
    except (OSError, IndexError) as exc:
        raise ValueError(f"cannot read token file: {exc}") from exc
    if not token:
        raise ValueError("token file is empty")
    return token


def serve(
    *, host: str = DEFAULT_HOST, port: int = DEFAULT_PORT,
    psql: str = "psql", db_host: str = "127.0.0.1", db_port: int = 55432,
    user: str = "loregraph", database: str = "postgres", token: str | None = None,
) -> None:
    if host not in {"127.0.0.1", "localhost", "::1"}:
        raise SystemExit("refusing non-loopback bind; this API has no authentication")
    ContractHandler.db_config = {
        "psql": psql, "host": db_host, "port": db_port, "user": user, "database": database,
    }
    httpd = ThreadingHTTPServer((host, port), ContractHandler)
    httpd.token = token  # type: ignore[attr-defined]
    httpd.metrics = Metrics()  # type: ignore[attr-defined]
    print(f"contract-api listening on http://{host}:{port} db={database} auth={'token' if token else 'none'}", file=sys.stderr)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default=DEFAULT_HOST)
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--psql", default="psql")
    parser.add_argument("--db-host", default="127.0.0.1")
    parser.add_argument("--db-port", type=int, default=55432)
    parser.add_argument("--user", default="loregraph")
    parser.add_argument("--database", default="postgres")
    token_group = parser.add_mutually_exclusive_group()
    token_group.add_argument("--token", default=None, help="optional bearer token; /health stays public")
    token_group.add_argument("--token-file", default=None, help="read bearer token from a UTF-8 file (first line)")
    args = parser.parse_args(argv)
    token = args.token
    if args.token_file:
        try:
            token = read_token_file(args.token_file)
        except ValueError as exc:
            parser.error(str(exc))
    if token is not None and not token.strip():
        parser.error("--token/--token-file must be non-empty")
    if token is not None and not token.isascii():
        parser.error("--token/--token-file must be ASCII")
    serve(
        host=args.host, port=args.port, psql=args.psql,
        db_host=args.db_host, db_port=args.db_port,
        user=args.user, database=args.database, token=token,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
