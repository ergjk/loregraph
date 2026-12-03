#!/usr/bin/env python3
"""P2-03: concurrent read-only smoke test for the local contract API.

This starts the real ThreadingHTTPServer in-process against an isolated
database, then issues overlapping GET requests from several threads. It
checks HTTP status, JSON shape and contract_version; it is not a load,
latency, auth or production test.
"""
from __future__ import annotations

import json
import sys
import threading
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from http.server import ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from loregraph.contract_api import ContractHandler, DEFAULT_HOST  # noqa: E402


def _get(base: str, path: str) -> tuple[int, dict]:
    try:
        with urllib.request.urlopen(base + path, timeout=30) as response:
            return response.status, json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:  # pragma: no cover - failure evidence
        return exc.code, json.loads(exc.read().decode("utf-8"))


def main() -> int:
    ContractHandler.db_config = {
        "psql": "psql",
        "host": "127.0.0.1",
        "port": 55432,
        "user": "loregraph",
        "database": sys.argv[1] if len(sys.argv) > 1 else "lg_p1_align",
    }
    server = ThreadingHTTPServer((DEFAULT_HOST, 0), ContractHandler)
    server.daemon_threads = True
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://{DEFAULT_HOST}:{server.server_port}"

    paths = [
        "/health",
        "/coverage",
        "/objects?type=Evidence&limit=2",
        "/objects?limit=3",
        "/changes?since=0&limit=2",
    ]
    failures: list[str] = []
    statuses: dict[str, int] = {}

    def one(index: int) -> None:
        path = paths[index % len(paths)]
        try:
            status, body = _get(base, path)
        except Exception as exc:  # pragma: no cover - failure evidence
            failures.append(f"{path}: {type(exc).__name__}: {exc}")
            return
        statuses[str(status)] = statuses.get(str(status), 0) + 1
        if status != 200:
            failures.append(f"{path}: http={status} body={body}")
        elif body.get("ok") is not True:
            failures.append(f"{path}: ok={body.get('ok')!r}")
        elif path not in {"/health", "/coverage"} and "contract_version" not in body:
            failures.append(f"{path}: missing contract_version")

    with ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(one, range(32)))

    server.shutdown()
    server.server_close()
    thread.join(timeout=5)

    print(json.dumps({
        "requests": 32,
        "workers": 8,
        "statuses": statuses,
        "failures": failures,
        "database": ContractHandler.db_config["database"],
    }, ensure_ascii=False, sort_keys=True))
    if failures or statuses != {"200": 32}:
        print("P2_API_CONCURRENCY_FAIL", file=sys.stderr)
        return 1
    print("P2_API_CONCURRENCY_OK requests=32 status=200")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
