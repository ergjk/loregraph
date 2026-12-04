#!/usr/bin/env python3
"""P2 determinism check: export the same database twice and compare bytes.

Requires PGPASSWORD or a local trust/pgpass setup; uses only the CLI surface.
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CLI = ROOT / "src" / "loregraph" / "contract_export.py"
PY = sys.executable


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(out: Path, database: str) -> None:
    env = dict(os.environ)
    env["PYTHONPATH"] = str(ROOT / "src")
    env.setdefault("PGCLIENTENCODING", "UTF8")
    result = subprocess.run(
        [PY, str(CLI), "export", "--database", database, "--out", str(out), "--quiet"],
        cwd=ROOT, env=env, text=True, capture_output=True,
    )
    if result.returncode != 0:
        sys.stderr.write(result.stderr)
        raise SystemExit(f"export failed: {result.returncode}")


def main() -> int:
    database = os.environ.get("LOREGRAPH_TEST_DB", "lg_p1_align")
    with tempfile.TemporaryDirectory(prefix="lg-export-det-") as temp:
        first = Path(temp) / "first.jsonl"
        second = Path(temp) / "second.jsonl"
        run(first, database)
        run(second, database)
        objects = sum(1 for line in first.read_text(encoding="utf-8").splitlines() if line)
        if first.read_bytes() != second.read_bytes():
            raise SystemExit("P2_DETERMINISM_FAIL: exports differ")
        if objects == 0:
            raise SystemExit("P2_DETERMINISM_FAIL: empty export")
        print(f"P2_DETERMINISM_OK objects={objects} hash={sha(first)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
