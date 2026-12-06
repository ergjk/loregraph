#!/usr/bin/env python3
"""Prove candidate entities do not satisfy Assertion binding/readiness."""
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
from loregraph.contract_export import assertion_readiness  # noqa: E402
from loregraph.entity_review import fetch_rows, review_rows  # noqa: E402

DATABASE = os.environ.get("LGRAPH_DB", "lg_p1_align")
HOST = os.environ.get("LGRAPH_HOST", "127.0.0.1")
PORT = os.environ.get("LGRAPH_PORT", "55432")
USER = os.environ.get("LGRAPH_USER", "loregraph")


def psql(sql: str) -> subprocess.CompletedProcess[str]:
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
    row = subprocess.run(
        ["psql", "-h", HOST, "-p", PORT, "-U", USER, "-d", DATABASE, "-tAc",
         "SELECT subject_ref FROM knowledge.assertion ORDER BY assertion_id LIMIT 1;"],
        capture_output=True, text=True, encoding="utf-8",
        env=dict(os.environ, PGCLIENTENCODING="UTF-8"),
    )
    if row.returncode != 0:
        print(f"P2_11_QUERY_FAIL {row.stderr.strip()}", file=sys.stderr)
        return 1
    subject = row.stdout.strip()
    if not subject:
        print("P2_11_NO_ASSERTION", file=sys.stderr)
        return 1
    eid = str(uuid.uuid4())
    quoted = subject.replace("'", "''")
    ins = psql(
        "BEGIN;\n"
        f"INSERT INTO knowledge.entity(entity_id,type,canonical_name,status) "
        f"VALUES ('{eid}','person','{quoted}','candidate');\n"
        "COMMIT;\n"
    )
    if ins.returncode != 0:
        print(f"P2_11_INSERT_FAIL {ins.stderr.strip()}", file=sys.stderr)
        return 1
    try:
        run = subprocess.run(
            [sys.executable, str(ROOT / "src" / "loregraph" / "assertion_binding.py"),
             "--database", DATABASE, "--json"],
            capture_output=True, text=True, encoding="utf-8",
            env=dict(os.environ, PGCLIENTENCODING="UTF-8"),
        )
        if run.returncode != 0:
            print(f"P2_11_BINDING_FAIL {run.stderr.strip()}", file=sys.stderr)
            return 1
        c = json.loads(run.stdout)["counts"]
        if c["subject_unapproved"] < 1 or c["subject_resolved"] != 0 or c["fully_bound"] != 0:
            print(f"P2_11_BINDING_COUNTS_FAIL {json.dumps(c, ensure_ascii=False)}", file=sys.stderr)
            return 1
        r = assertion_readiness(database=DATABASE, host=HOST, port=int(PORT), user=USER)
        if r["subject_unapproved"] < 1 or r["exportable"] != 0:
            print(f"P2_11_READINESS_FAIL {json.dumps(r, ensure_ascii=False)}", file=sys.stderr)
            return 1
        rows = fetch_rows(psql="psql", host=HOST, port=int(PORT), user=USER, database=DATABASE)
        unapproved = [row for row in review_rows(rows, unresolved_only=False)
                      if "subject_unapproved" in row["reasons"]]
        if not unapproved or unapproved[0]["subject_entity_id"] is not None:
            print(f"P2_11_REVIEW_FAIL rows={len(unapproved)}", file=sys.stderr)
            return 1
        print(
            "P2_11_UNAPPROVED_OK "
            f"subject_unapproved={c['subject_unapproved']} "
            f"subject_resolved={c['subject_resolved']} exportable={r['exportable']}"
        )
        return 0
    finally:
        cleanup = psql(f"DELETE FROM knowledge.entity WHERE entity_id = '{eid}';\n")
        if cleanup.returncode != 0:
            print(f"P2_11_CLEANUP_FAIL {cleanup.stderr.strip()}", file=sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main())
