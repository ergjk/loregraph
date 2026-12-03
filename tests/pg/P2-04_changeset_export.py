#!/usr/bin/env python3
"""P2-04: export a real ChangeSet and validate it as a contract object.

Creates one CR/review/apply in an isolated database, runs the normal JSONL
exporter, validates the ChangeSet envelope, then rolls back and removes the
probe rows.  It is deliberately not a CR workflow test (M3-01 owns that).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PSQL = os.environ.get("PSQL", "psql")
DB = sys.argv[1] if len(sys.argv) > 1 else "lg_final_e2e"
HOST = "127.0.0.1"
PORT = "55432"
USER = "loregraph"


def run_psql(sql: str) -> str:
    proc = subprocess.run(
        [PSQL, "-h", HOST, "-p", PORT, "-U", USER, "-d", DB, "-X", "-q", "-t", "-A", "-v", "ON_ERROR_STOP=1"],
        input=sql, text=True, capture_output=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or proc.stdout.strip())
    return proc.stdout.strip()


def main() -> int:
    seed = r"""BEGIN;
INSERT INTO governance.change_request(
  target_kind, target_refs, kind, proposed, reason, submitted_by)
VALUES ('assertion', ARRAY['asr_p2_probe'], 'correct',
        '{"op":"replace_field","field":"state","value":"accepted"}'::jsonb,
        'P2-04 export probe', 'p2-export-probe')
RETURNING request_id AS req \gset
SELECT governance.review_change_request(:'req', 'accept', 'p2', 'probe') AS rev \gset
SELECT governance.apply_change_request(
  :'req', '{"state":"pending"}'::jsonb, '{"state":"accepted"}'::jsonb, 'p2') AS chg \gset
COMMIT;
\echo :req :rev :chg
"""
    ids = run_psql(seed).split()
    if len(ids) != 3:
        print(f"P2_04_FAIL seed ids={ids!r}", file=sys.stderr)
        return 1
    req, _rev, chg = ids
    out = Path(tempfile.mkdtemp(prefix="p2-04-")) / "export.jsonl"
    try:
        exp = subprocess.run(
            [sys.executable, str(ROOT / "src" / "loregraph" / "contract_export.py"), "export",
             "--database", DB, "--host", HOST, "--port", PORT, "--user", USER,
             "--out", str(out), "--quiet"],
            text=True, capture_output=True,
        )
        if exp.returncode != 0:
            print(f"P2_04_FAIL export: {exp.stderr.strip()}", file=sys.stderr)
            return 1
        changes = []
        for line in out.read_text(encoding="utf-8").splitlines():
            env = json.loads(line)
            if env.get("object_type") == "ChangeSet":
                changes.append(env)
        if len(changes) != 1:
            print(f"P2_04_FAIL changesets={len(changes)}", file=sys.stderr)
            return 1
        obj = changes[0]["object"]
        if obj.get("before") != {"state": "pending"} or obj.get("after") != {"state": "accepted"}:
            print(f"P2_04_FAIL before/after={obj.get('before')}/{obj.get('after')}", file=sys.stderr)
            return 1
        print(f"P2_04_CHANGESET_EXPORT_OK id={obj.get('id')} seq={obj.get('seq')}")
        return 0
    finally:
        cleanup = f"""SELECT governance.rollback_change_set('{chg}', 'p2-cleanup', 'probe') AS rb;
DELETE FROM governance.change_set WHERE request_id = '{req}';
DELETE FROM governance.change_review WHERE request_id = '{req}';
DELETE FROM governance.change_request WHERE request_id = '{req}';
"""
        try:
            run_psql(cleanup)
        except Exception as exc:  # cleanup failure is reported, not hidden
            print(f"P2_04_WARN cleanup: {exc}", file=sys.stderr)
        try:
            out.unlink()
            out.parent.rmdir()
        except OSError:
            pass


if __name__ == "__main__":
    raise SystemExit(main())
