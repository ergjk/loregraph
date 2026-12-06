#!/usr/bin/env python3
"""Prove Assertion binding resolves subjects/objects when entities exist.

This is an integration probe against an isolated fixture database. It inserts
temporary accepted entities, runs the read-only binding analyzer, checks the
counters, and always removes the exact rows it inserted.

Requires: psql on PATH and PGPASSWORD for the isolated cluster.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from loregraph.contract_export import assertion_readiness, export, validate_envelopes  # noqa: E402

DATABASE = os.environ.get("LGRAPH_DB", "lg_p1_align")
HOST = os.environ.get("LGRAPH_HOST", "127.0.0.1")
PORT = os.environ.get("LGRAPH_PORT", "55432")
USER = os.environ.get("LGRAPH_USER", "loregraph")


def psql_file(sql: str) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ, PGCLIENTENCODING="UTF-8")
    with tempfile.NamedTemporaryFile("w", suffix=".sql", delete=False, encoding="utf-8") as fh:
        fh.write(sql)
        path = fh.name
    try:
        return subprocess.run(
            ["psql", "-h", HOST, "-p", PORT, "-U", USER, "-d", DATABASE,
             "-v", "ON_ERROR_STOP=1", "-f", path],
            capture_output=True, text=True, encoding="utf-8", env=env,
        )
    finally:
        os.unlink(path)


def main() -> int:
    names = [("person", "林舟"), ("concept", "信"), ("person", "白发老人"), ("place", "北塔"), ("place", "旧书店（分店）")]
    ids = [str(uuid.uuid4()) for _ in names]
    values = ",\n".join(
        f"('{eid}','{kind}','{name}','accepted',(SELECT contract_id FROM source.novel WHERE contract_id IS NOT NULL LIMIT 1))" for eid, (kind, name) in zip(ids, names)
    )
    insert = psql_file(
        "BEGIN;\n"
        "INSERT INTO knowledge.entity(entity_id,type,canonical_name,status,work_id) VALUES\n"
        + values + ";\n"
        "INSERT INTO knowledge.entity_alias(entity_id,alias,alias_type) VALUES\n"
        + f"('{ids[-1]}','旧书店','short');\n"
        "COMMIT;\n"
    )
    if insert.returncode != 0:
        print(f"P2_08_INSERT_FAIL {insert.stderr.strip()}", file=sys.stderr)
        return 1

    try:
        run = subprocess.run(
            [sys.executable, str(ROOT / "src" / "loregraph" / "assertion_binding.py"),
             "--database", DATABASE, "--json"],
            capture_output=True, text=True, encoding="utf-8",
            env=dict(os.environ, PGCLIENTENCODING="UTF-8"),
        )
        if run.returncode != 0:
            print(f"P2_08_ANALYZE_FAIL {run.stderr.strip()}", file=sys.stderr)
            return 1
        data = json.loads(run.stdout)
        c = data["counts"]
        expected = {
            "total": 4,
            "subject_resolved": 4,
            "subject_missing": 0,
            "object_resolved": 2,
            "object_missing": 0,
            "fully_bound": 4,
        }
        bad = {k: c[k] for k, v in expected.items() if c[k] != v}
        if bad:
            print(f"P2_08_COUNTS_FAIL {bad} got={json.dumps(c, ensure_ascii=False)}", file=sys.stderr)
            return 1
        r = assertion_readiness(database=DATABASE, host=HOST, port=int(PORT), user=USER)
        if r["exportable"] != c["fully_bound"] or r["subject_ambiguous"]:
            print(f"P2_08_READINESS_FAIL {json.dumps(r, ensure_ascii=False)}", file=sys.stderr)
            return 1
        envelopes = export(
            psql="psql", host=HOST, port=int(PORT), user=USER, database=DATABASE
        )
        assertions = [e for e in envelopes if e.get("object_type") == "Assertion"]
        if len(assertions) != c["fully_bound"]:
            print(
                f"P2_08_EXPORT_FAIL expected={c['fully_bound']} got={len(assertions)}",
                file=sys.stderr,
            )
            return 1
        errors = validate_envelopes(assertions)
        if errors:
            print(f"P2_08_EXPORT_INVALID {errors[:3]}", file=sys.stderr)
            return 1
        print(
            "P2_08_BINDING_OK "
            f"total={c['total']} fully_bound={c['fully_bound']} "
            f"subject_resolved={c['subject_resolved']} object_resolved={c['object_resolved']} "
            f"assertion_envelopes={len(assertions)}"
        )
        return 0
    finally:
        cleanup = psql_file(
            "BEGIN;\n"
            "DELETE FROM knowledge.entity_alias WHERE entity_id IN ("
            + ",".join(f"'{eid}'" for eid in ids) + ");\n"
            "DELETE FROM knowledge.entity WHERE entity_id IN ("
            + ",".join(f"'{eid}'" for eid in ids) + ");\n"
            "COMMIT;\n"
        )
        if cleanup.returncode != 0:
            print(f"P2_08_CLEANUP_FAIL {cleanup.stderr.strip()}", file=sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main())
