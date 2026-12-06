#!/usr/bin/env python3
"""Behavior-level acceptance for /review/entity-candidates semantics.

The fixture deliberately mixes Work A and Work B, candidate/accepted/rejected
states, aliases and literal objects.  It verifies that mentions count only
assertions from the entity's own Work whose state is candidate or accepted.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from loregraph.entity_review import candidate_rows  # noqa: E402

DB = "lg_p1_align"
PSQL = "psql"
HOST = "127.0.0.1"
PORT = "55432"
USER = "loregraph"


def sql(statement: str) -> None:
    env = dict(os.environ)
    env.setdefault("PGCLIENTENCODING", "UTF8")
    result = subprocess.run(
        [PSQL, "-X", "-q", "-h", HOST, "-p", PORT, "-U", USER, "-d", DB,
         "-v", "ON_ERROR_STOP=1", "-c", statement],
        capture_output=True, text=True, encoding="utf-8", env=env,
    )
    if result.returncode != 0:
        raise SystemExit(f"psql failed ({result.returncode}): {result.stderr[:500]}")


SETUP = """
DELETE FROM knowledge.assertion WHERE predicate_id LIKE 'p215_%';
DELETE FROM knowledge.entity_alias WHERE alias = 'P215Alias';
DELETE FROM knowledge.entity WHERE canonical_name IN ('P215 Alpha', 'P215 Delta', 'P215 Old');
DELETE FROM source.novel WHERE novel_id = 'p2_15_work_b';
INSERT INTO source.novel (novel_id, title) VALUES ('p2_15_work_b', 'P2 15 Work B');
INSERT INTO knowledge.entity (type, canonical_name, status, work_id)
SELECT 'person', 'P215 Alpha', 'candidate', contract_id FROM source.novel WHERE novel_id = 'p1_mini';
INSERT INTO knowledge.entity (type, canonical_name, status, work_id)
SELECT 'place', 'P215 Alpha', 'candidate', contract_id FROM source.novel WHERE novel_id = 'p2_15_work_b';
INSERT INTO knowledge.entity (type, canonical_name, status, work_id)
SELECT 'person', 'P215 Delta', 'candidate', contract_id FROM source.novel WHERE novel_id = 'p1_mini';
INSERT INTO knowledge.entity (type, canonical_name, status, work_id)
SELECT 'person', 'P215 Old', 'superseded', contract_id FROM source.novel WHERE novel_id = 'p1_mini';
INSERT INTO knowledge.entity_alias (entity_id, alias)
SELECT entity_id, 'P215Alias' FROM knowledge.entity
WHERE canonical_name = 'P215 Delta' AND type = 'person';
INSERT INTO knowledge.assertion (subject_ref, predicate_id, object_kind, object_ref, modality, state, work_id)
SELECT 'P215 Alpha', 'p215_subject', 'literal', 'x', 'world_fact', 'candidate', contract_id
FROM source.novel WHERE novel_id = 'p1_mini'
UNION ALL
SELECT 'P215 Alpha', 'p215_object', 'entity', 'P215 Alpha', 'world_fact', 'accepted', contract_id
FROM source.novel WHERE novel_id = 'p1_mini'
UNION ALL
SELECT 'P215 Alpha', 'p215_rejected', 'entity', 'P215 Alpha', 'world_fact', 'rejected', contract_id
FROM source.novel WHERE novel_id = 'p1_mini'
UNION ALL
SELECT 'P215 Alpha', 'p215_literal', 'literal', 'P215 Alpha', 'world_fact', 'candidate', contract_id
FROM source.novel WHERE novel_id = 'p1_mini'
UNION ALL
SELECT 'P215 Alpha', 'p215_cross', 'literal', 'x', 'world_fact', 'candidate', contract_id
FROM source.novel WHERE novel_id = 'p2_15_work_b'
UNION ALL
SELECT 'P215Alias', 'p215_alias', 'literal', 'x', 'world_fact', 'candidate', contract_id
FROM source.novel WHERE novel_id = 'p1_mini';
"""

CLEANUP = """
DELETE FROM knowledge.assertion WHERE predicate_id LIKE 'p215_%';
DELETE FROM knowledge.entity_alias WHERE alias = 'P215Alias';
DELETE FROM knowledge.entity WHERE canonical_name IN ('P215 Alpha', 'P215 Delta', 'P215 Old');
DELETE FROM source.novel WHERE novel_id = 'p2_15_work_b';
"""


def main() -> int:
    sql(SETUP)
    try:
        rows = candidate_rows(psql=PSQL, host=HOST, port=PORT, user=USER, database=DB)
        by_key = {(row["canonical_name"], row["type"]): row for row in rows}
        expected = {("P215 Alpha", "person"), ("P215 Alpha", "place"), ("P215 Delta", "person")}
        if set(by_key) != expected:
            raise SystemExit(f"candidate set mismatch: {sorted(by_key)}")

        a = by_key[("P215 Alpha", "person")]
        b = by_key[("P215 Alpha", "place")]
        d = by_key[("P215 Delta", "person")]
        if (a["subject_mentions"], a["object_mentions"]) != (3, 1):
            raise SystemExit(f"same-work candidate/accepted counts mismatch: {a}")
        if (b["subject_mentions"], b["object_mentions"]) != (1, 0):
            raise SystemExit(f"cross-work isolation mismatch: {b}")
        if (d["subject_mentions"], d["object_mentions"]) != (1, 0):
            raise SystemExit(f"alias count mismatch: {d}")
        if len({row["contract_id"] for row in rows}) != len(rows):
            raise SystemExit("duplicate contract ids in candidates")

        work_a = a["work_id"]
        filtered = candidate_rows(psql=PSQL, host=HOST, port=PORT, user=USER, database=DB)
        filtered = [row for row in filtered if row["work_id"] == work_a]
        if {row["canonical_name"] for row in filtered} != {"P215 Alpha", "P215 Delta"}:
            raise SystemExit(f"work filter mismatch: {[row['canonical_name'] for row in filtered]}")
        if any(row["status"] != "candidate" for row in rows):
            raise SystemExit("candidate endpoint returned a non-candidate entity")

        print("P2_15_CANDIDATE_SEMANTICS_OK total=3 rows=3 filtered=2")
        return 0
    finally:
        sql(CLEANUP)


if __name__ == "__main__":
    raise SystemExit(main())
