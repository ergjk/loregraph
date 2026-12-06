#!/usr/bin/env python3
"""Readiness must count canonical names and entity aliases, without exporting."""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))

from loregraph.contract_export import ExportError, assertion_readiness  # noqa: E402
from loregraph.quality_scan import scan  # noqa: E402

ENTITY = "00000000-0000-0000-0000-0000000000a1"
ASSERTION = "00000000-0000-0000-0000-0000000000a2"
ALIAS = "Alias Probe Alias"


def run_sql(psql: str, database: str, sql: str) -> None:
    cmd = [psql, "-h", "127.0.0.1", "-p", "55432", "-U", "loregraph", "-d", database,
           "-X", "-q", "-w", "-v", "ON_ERROR_STOP=1", "-c", sql]
    env = dict(os.environ)
    env["PGCLIENTENCODING"] = "UTF8"
    proc = subprocess.run(cmd, text=True, encoding="utf-8", errors="replace",
                          capture_output=True, env=env)
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip()[:500])


def cleanup(psql: str, database: str) -> None:
    run_sql(psql, database, f"""
        DELETE FROM knowledge.evidence_assertion_link WHERE assertion_id = '{ASSERTION}';
        DELETE FROM knowledge.assertion WHERE assertion_id = '{ASSERTION}';
        DELETE FROM knowledge.entity_alias WHERE entity_id = '{ENTITY}';
        DELETE FROM knowledge.entity WHERE entity_id = '{ENTITY}';
    """)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--database", default="lg_p1_align")
    parser.add_argument("--psql", default=r"C:\Program Files\PostgreSQL\18\bin\psql.exe")
    args = parser.parse_args()
    before = assertion_readiness(psql=args.psql, database=args.database)
    before_scan = scan(psql=args.psql, host="127.0.0.1", port=55432, user="loregraph", database=args.database)
    try:
        cleanup(args.psql, args.database)
        run_sql(args.psql, args.database, f"""
            INSERT INTO knowledge.entity (entity_id, type, canonical_name, status)
            VALUES ('{ENTITY}', 'character', 'Alias Probe', 'accepted');
            INSERT INTO knowledge.entity_alias (entity_id, alias)
            VALUES ('{ENTITY}', '{ALIAS}');
            INSERT INTO knowledge.assertion
              (assertion_id, subject_ref, predicate_id, object_kind, object_ref, modality)
            VALUES
              ('{ASSERTION}', '{ALIAS}', 'alias_probe', 'literal', 'x', 'asserted');
            INSERT INTO knowledge.evidence_assertion_link (assertion_id, evidence_id)
            SELECT '{ASSERTION}', evidence_id FROM evidence.evidence LIMIT 1;
        """)
        after = assertion_readiness(psql=args.psql, database=args.database)
        if after["subject_resolved"] < before["subject_resolved"] + 1:
            raise SystemExit(f"alias subject not counted: {before} -> {after}")
        if after["exportable"] < before["exportable"] + 1:
            raise SystemExit(f"alias row not exportable: {before} -> {after}")
        if after["assertions_total"] <= before["assertions_total"]:
            raise SystemExit("probe row missing")
        after_scan = scan(psql=args.psql, host="127.0.0.1", port=55432, user="loregraph", database=args.database)
        if after_scan["metrics"]["assertions_subject_unresolved"] > before_scan["metrics"]["assertions_subject_unresolved"]:
            raise SystemExit("quality scan does not resolve alias subject")
    finally:
        cleanup(args.psql, args.database)
    print(f"P2_READINESS_ALIAS_OK before={before['subject_resolved']} after={after['subject_resolved']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
