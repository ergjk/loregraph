#!/usr/bin/env python3
"""Prove duplicate entity names are reported as ambiguous, not silently picked.

Inserts two accepted entities with the same canonical name for an assertion
subject, runs the binding analyzer, checks ambiguity counters, and removes the
exact rows in a finally block.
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
from loregraph.contract_export import assertion_readiness  # noqa: E402
from loregraph.entity_review import fetch_rows as fetch_entity_rows, review_rows  # noqa: E402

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
    ids = [str(uuid.uuid4()), str(uuid.uuid4())]
    insert = psql(
        "BEGIN;\n"
        "INSERT INTO knowledge.entity(entity_id,type,canonical_name,status) VALUES\n"
        + ",\n".join(
            f"('{eid}','{kind}','林舟','accepted')"
            for eid, kind in zip(ids, ["person", "place"])
        )
        + ";\nCOMMIT;\n"
    )
    if insert.returncode != 0:
        print(f"P2_09_INSERT_FAIL {insert.stderr.strip()}", file=sys.stderr)
        return 1
    try:
        run = subprocess.run(
            [sys.executable, str(ROOT / "src" / "loregraph" / "assertion_binding.py"),
             "--database", DATABASE, "--json"],
            capture_output=True, text=True, encoding="utf-8",
            env=dict(os.environ, PGCLIENTENCODING="UTF-8"),
        )
        if run.returncode != 0:
            print(f"P2_09_ANALYZE_FAIL {run.stderr.strip()}", file=sys.stderr)
            return 1
        c = json.loads(run.stdout)["counts"]
        expected = {"subject_ambiguous": 2, "subject_missing": 2, "fully_bound": 0}
        bad = {k: c[k] for k, v in expected.items() if c[k] != v}
        if bad:
            print(f"P2_09_COUNTS_FAIL {bad} got={json.dumps(c, ensure_ascii=False)}", file=sys.stderr)
            return 1
        q = subprocess.run(
            [sys.executable, str(ROOT / "src" / "loregraph" / "quality_scan.py"),
             "--database", DATABASE, "--json"],
            capture_output=True, text=True, encoding="utf-8",
            env=dict(os.environ, PGCLIENTENCODING="UTF-8"),
        )
        r = assertion_readiness(database=DATABASE, host=HOST, port=int(PORT), user=USER)
        if r["exportable"] != 0 or r["subject_ambiguous"] != 2:
            print(f"P2_09_READINESS_FAIL {json.dumps(r, ensure_ascii=False)}", file=sys.stderr)
            return 1
        erows = fetch_entity_rows(psql="psql", host=HOST, port=int(PORT), user=USER, database=DATABASE)
        ambiguous = [r for r in review_rows(erows, unresolved_only=False)
                     if "subject_ambiguous" in r["reasons"]]
        if len(ambiguous) < 2:
            print(f"P2_09_ENTITY_REVIEW_FAIL ambiguous={len(ambiguous)}", file=sys.stderr)
            return 1
        if any(row.get("subject_entity_id") is not None for row in ambiguous):
            print("P2_09_ENTITY_REVIEW_FAIL ambiguous rows leaked a subject_entity_id", file=sys.stderr)
            return 1
        if q.returncode != 0:
            print(f"P2_09_QUALITY_FAIL {q.stderr.strip()}", file=sys.stderr)
            return 1
        report = json.loads(q.stdout)
        cross = report["metrics"]["cross_type_duplicate_entity_names"]
        if cross != 1 or not any("cross-type duplicate" in w for w in report["warnings"]):
            print(f"P2_09_QUALITY_COUNTS_FAIL cross={cross} warnings={report['warnings']}", file=sys.stderr)
            return 1
        print(
            "P2_09_AMBIGUITY_OK "
            f"total={c['total']} subject_ambiguous={c['subject_ambiguous']} "
            f"subject_missing={c['subject_missing']} fully_bound={c['fully_bound']} "
            f"cross_type_duplicates={cross} entity_review_ambiguous={len(ambiguous)}"
        )
        return 0
    finally:
        cleanup = psql(
            "DELETE FROM knowledge.entity WHERE entity_id IN ("
            + ",".join(f"'{eid}'" for eid in ids) + ");\n"
        )
        if cleanup.returncode != 0:
            print(f"P2_09_CLEANUP_FAIL {cleanup.stderr.strip()}", file=sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main())
