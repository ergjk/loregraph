"""Run the P2/P3 acceptance scripts in a fixed order.

This is a local, read-only harness. It does not start PostgreSQL or create
databases; callers must provide PGPASSWORD and a running isolated cluster.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
PG_DIR = ROOT / "tests" / "pg"

# Keep the order explicit; discovery alone can hide a missing script.
SCRIPTS = [
    "P2-01_export.ps1",
    "P2-02_api.ps1",
    "P2-03_api_concurrency.py",
    "P2-04_changeset_export.py",
    "P2-05_export_determinism.py",
    "P2-06_readiness_alias.py",
    "P2-07_api_auth.ps1",
    "P2-08_binding_entities.py",
    "P2-09_binding_ambiguity.py",
    "P2-10_readiness_valid_evidence.py",
    "P2-11_binding_unapproved.py",
    "P2-12_empty_literal.py",
    "P2-13_event_object.py",
    "P2-15_candidate_semantics.py",
    "P3-01_quality.ps1",
]

# SQL scripts that are safe to run against the isolated acceptance database.
# They are rollback-only or explicitly self-cleaning; down/legacy scripts are
# intentionally excluded because they need a fresh or specially prepared DB.
SQL_SCRIPTS = [
    "M1-01.sql",
    "M2-01.sql",
    "M3-01.sql",
    "M4-01.sql",
    "M5-01.sql",
    "M6-01.sql",
    "P0-02_validator_db_parity.sql",
    "P1-01_correction_alignment.sql",
    "P1-02_parent_guard.sql",
]


def script_path(name: str) -> Path:
    return PG_DIR / name


def command_for(path: Path) -> list[str]:
    if path.suffix == ".ps1":
        return ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(path)]
    if path.suffix == ".py":
        return [sys.executable, str(path)]
    raise ValueError(f"unsupported acceptance script: {path}")


def check_environment(env: dict[str, str] | None = None) -> list[str]:
    actual = env if env is not None else dict(os.environ)
    missing: list[str] = []
    if not actual.get("PGPASSWORD"):
        missing.append("PGPASSWORD")
    for name in [*SCRIPTS, *SQL_SCRIPTS]:
        if not script_path(name).is_file():
            missing.append(name)
    return missing


def run_one(path: Path, *, timeout: int = 180) -> dict[str, Any]:
    proc = subprocess.run(
        command_for(path),
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )
    return {
        "script": path.name,
        "kind": "script",
        "exit": proc.returncode,
        "stdout_tail": proc.stdout.strip().splitlines()[-3:],
        "stderr_tail": proc.stderr.strip().splitlines()[-3:],
    }


def sql_command(
    path: Path,
    *,
    database: str,
    psql: str = "psql",
    host: str = "127.0.0.1",
    port: int = 55432,
    user: str = "loregraph",
) -> list[str]:
    return [
        psql,
        "-h", host,
        "-p", str(port),
        "-U", user,
        "-d", database,
        "-v", "ON_ERROR_STOP=1",
        "-f", str(path),
    ]


def run_sql_one(path: Path, *, database: str, psql: str = "psql", timeout: int = 180) -> dict[str, Any]:
    proc = subprocess.run(
        sql_command(path, database=database, psql=psql),
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )
    return {
        "script": path.name,
        "kind": "sql",
        "exit": proc.returncode,
        "stdout_tail": proc.stdout.strip().splitlines()[-3:],
        "stderr_tail": proc.stderr.strip().splitlines()[-3:],
    }


def run_all(*, timeout: int = 180, suite: str = "p2p3", database: str = "lg_p1_align", psql: str = "psql") -> dict[str, Any]:
    names = SCRIPTS if suite == "p2p3" else SQL_SCRIPTS
    results: list[dict[str, Any]] = []
    for name in names:
        if suite == "p2p3":
            result = run_one(script_path(name), timeout=timeout)
        else:
            result = run_sql_one(script_path(name), database=database, psql=psql, timeout=timeout)
        results.append(result)
        if result["exit"] != 0:
            break
    failed = [r for r in results if r["exit"] != 0]
    return {
        "ok": not failed and len(results) == len(names),
        "suite": suite,
        "total": len(names),
        "completed": len(results),
        "failed": failed,
        "results": results,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="run the local P2/P3 acceptance suite")
    ap.add_argument("--json", action="store_true", help="print one JSON document")
    ap.add_argument("--out", default=None, help="write JSON result to this UTF-8 file")
    ap.add_argument("--timeout", type=int, default=180)
    ap.add_argument("--suite", choices=["p2p3", "sql"], default="p2p3")
    ap.add_argument("--database", default="lg_p1_align", help="database for the sql suite")
    ap.add_argument("--psql", default="psql")
    args = ap.parse_args(argv)

    missing = check_environment()
    if missing:
        print(f"ACCEPTANCE_PREREQ_MISSING {','.join(missing)}", file=sys.stderr)
        return 2
    result = run_all(timeout=args.timeout, suite=args.suite, database=args.database, psql=args.psql)
    text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.out:
        path = Path(args.out)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text + "\n", encoding="utf-8", newline="\n")
    if args.json:
        print(text)
    else:
        for item in result["results"]:
            print(f"{item['script']}: exit={item['exit']}")
        print(f"ACCEPTANCE_OK={result['ok']} completed={result['completed']}/{result['total']}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
