#!/usr/bin/env python3
"""P2-12: a blank literal object stays in the human-review queue.

Inserts one accepted subject entity and one assertion whose object_kind is
literal but whose object_ref is whitespace.  The review queue must flag
object_literal_empty rather than reporting the assertion as resolved.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from loregraph.entity_review import fetch_rows, review_rows  # noqa: E402

DATABASE = os.environ.get("LGRAPH_DB", "lg_p1_align")
HOST = os.environ.get("LGRAPH_HOST", "127.0.0.1")
PORT = os.environ.get("LGRAPH_PORT", "55432")
USER = os.environ.get("LGRAPH_USER", "loregraph")
SUBJECT = "P2_12_EMPTY_LITERAL_SUBJECT"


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
    setup = psql(
        "BEGIN;\n"
        f"INSERT INTO knowledge.entity(type,canonical_name,status) VALUES ('person','{SUBJECT}','accepted');\n"
        "INSERT INTO knowledge.assertion(subject_ref,predicate_id,object_kind,object_ref,modality,state) "
        f"VALUES ('{SUBJECT}','is_a','literal','   ','ASSERTED','candidate');\n"
        "COMMIT;\n"
    )
    if setup.returncode != 0:
        print(f"P2_12_SETUP_FAIL {setup.stderr.strip()}", file=sys.stderr)
        return 1
    try:
        rows = fetch_rows(psql="psql", host=HOST, port=int(PORT), user=USER, database=DATABASE)
        matches = [r for r in review_rows(rows, unresolved_only=False)
                   if r.get("subject_ref") == SUBJECT]
        if len(matches) != 1:
            print(f"P2_12_ROW_FAIL matches={len(matches)}", file=sys.stderr)
            return 1
        row = matches[0]
        if "object_literal_empty" not in row["reasons"]:
            print(f"P2_12_REASON_FAIL reasons={row['reasons']}", file=sys.stderr)
            return 1
        if row.get("object_entity_id") is not None:
            print("P2_12_OBJECT_FAIL object_entity_id leaked", file=sys.stderr)
            return 1
        print(
            "P2_12_EMPTY_LITERAL_OK "
            f"reasons={','.join(row['reasons'])} "
            f"subject_entity={'yes' if row.get('subject_entity_id') else 'no'}"
        )
        return 0
    finally:
        cleanup = psql(
            f"DELETE FROM knowledge.assertion WHERE subject_ref = '{SUBJECT}';\n"
            f"DELETE FROM knowledge.entity WHERE canonical_name = '{SUBJECT}';\n"
        )
        if cleanup.returncode != 0:
            print(f"P2_12_CLEANUP_FAIL {cleanup.stderr.strip()}", file=sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main())
