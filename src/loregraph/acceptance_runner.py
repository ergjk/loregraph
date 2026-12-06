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
    "P3-01_quality.ps1",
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
    for name in SCRIPTS:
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
        "exit": proc.returncode,
        "stdout_tail": proc.stdout.strip().splitlines()[-3:],
        "stderr_tail": proc.stderr.strip().splitlines()[-3:],
    }


def run_all(*, timeout: int = 180) -> dict[str, Any]:
    results: list[dict[str, Any]] = []
    for name in SCRIPTS:
        result = run_one(script_path(name), timeout=timeout)
        results.append(result)
        if result["exit"] != 0:
            break
    failed = [r for r in results if r["exit"] != 0]
    return {
        "ok": not failed and len(results) == len(SCRIPTS),
        "total": len(SCRIPTS),
        "completed": len(results),
        "failed": failed,
        "results": results,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="run the local P2/P3 acceptance suite")
    ap.add_argument("--json", action="store_true", help="print one JSON document")
    ap.add_argument("--out", default=None, help="write JSON result to this UTF-8 file")
    ap.add_argument("--timeout", type=int, default=180)
    args = ap.parse_args(argv)

    missing = check_environment()
    if missing:
        print(f"ACCEPTANCE_PREREQ_MISSING {','.join(missing)}", file=sys.stderr)
        return 2
    result = run_all(timeout=args.timeout)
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
