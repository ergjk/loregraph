#!/usr/bin/env python3
"""Readiness must count valid evidence, not merely any evidence link.

Temporarily marks every evidence row linked to an assertion as pending, checks
that readiness keeps `with_evidence` but drops `with_valid_evidence` and
`exportable`, then restores the exact previous statuses.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from loregraph.assertion_binding import report as binding_report  # noqa: E402
from loregraph.contract_export import assertion_readiness  # noqa: E402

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


def linked_evidence() -> list[tuple[str, str]]:
    env = dict(os.environ, PGCLIENTENCODING="UTF-8")
    proc = subprocess.run(
        ["psql", "-h", HOST, "-p", PORT, "-U", USER, "-d", DATABASE,
         "-At", "-F", "|", "-c",
         "SELECT DISTINCT e.evidence_id::text, e.validation_status "
         "FROM evidence.evidence e JOIN knowledge.evidence_assertion_link l "
         "ON l.evidence_id=e.evidence_id ORDER BY 1"],
        capture_output=True, text=True, encoding="utf-8", env=env,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip())
    return [tuple(line.split("|", 1)) for line in proc.stdout.splitlines() if line.strip()]


def main() -> int:
    before = assertion_readiness(database=DATABASE, host=HOST, port=int(PORT), user=USER)
    if before["with_valid_evidence"] != before["assertions_total"]:
        print(f"P2_10_PRECHECK_FAIL {json.dumps(before, ensure_ascii=False)}", file=sys.stderr)
        return 1

    rows = linked_evidence()
    if not rows:
        print("P2_10_NO_LINKS", file=sys.stderr)
        return 1
    ids = ",".join(f"'{eid}'" for eid, _ in rows)
    update = psql(
        "BEGIN;\n"
        f"UPDATE evidence.evidence SET validation_status='pending', validated_at=NULL WHERE evidence_id IN ({ids});\n"
        "COMMIT;\n"
    )
    if update.returncode != 0:
        print(f"P2_10_UPDATE_FAIL {update.stderr.strip()}", file=sys.stderr)
        return 1

    try:
        pending = assertion_readiness(database=DATABASE, host=HOST, port=int(PORT), user=USER)
        ok = (
            pending["with_evidence"] == before["with_evidence"]
            and pending["with_valid_evidence"] == 0
            and pending["exportable"] == 0
            and "no valid evidence link" in pending["reasons"]
        )
        binding = binding_report(
            psql="psql", host=HOST, port=int(PORT), user=USER, database=DATABASE,
            with_details=True,
        )
        if binding["counts"]["fully_bound"] != 0:
            print(f"P2_10_BINDING_FAIL {json.dumps(binding['counts'], ensure_ascii=False)}", file=sys.stderr)
            return 1
        if not ok:
            print(f"P2_10_PENDING_FAIL {json.dumps(pending, ensure_ascii=False)}", file=sys.stderr)
            return 1
        print(
            "P2_10_VALID_EVIDENCE_OK "
            f"with_evidence={pending['with_evidence']} "
            f"with_valid={pending['with_valid_evidence']} exportable={pending['exportable']}"
        )
        return 0
    finally:
        restore_cases = " ".join(
            f"WHEN '{eid}' THEN '{status}'" for eid, status in rows
        )
        restore = psql(
            "BEGIN;\n"
            "UPDATE evidence.evidence SET validation_status = CASE evidence_id::text "
            f"{restore_cases} END WHERE evidence_id IN ({ids});\n"
            "COMMIT;\n"
        )
        if restore.returncode != 0:
            print(f"P2_10_RESTORE_FAIL {restore.stderr.strip()}", file=sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main())
