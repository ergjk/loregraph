#!/usr/bin/env python3
"""Thin PostgreSQL API for the CLI (T-085; stdlib + psql only)."""
import os
import subprocess


class DBError(RuntimeError):
    """Database operation failed; message is masked before display."""


def _psql():
    return os.environ.get("LOREGRAPH_PSQL", r"C:\Program Files\PostgreSQL\18\bin\psql.exe")


def _args(cfg):
    return [
        _psql(), "-h", cfg["PGHOST"], "-p", str(cfg["PGPORT"]), "-U", cfg["PGUSER"],
        "-d", cfg["PGDATABASE"], "-w", "-v", "ON_ERROR_STOP=1", "-q", "-t", "-A", "-f", "-",
    ]


def _run(cfg, sql, stdin=False):
    env = dict(os.environ)
    if cfg.get("PGPASSWORD"):
        env["PGPASSWORD"] = cfg["PGPASSWORD"]
    env["PGCLIENTENCODING"] = "UTF8"
    try:
        proc = subprocess.run(_args(cfg), input=sql.encode("utf-8"),
                              capture_output=True, env=env)
    except OSError as exc:
        raise DBError("psql executable not available: %s" % type(exc).__name__)
    if proc.returncode != 0:
        detail = proc.stderr.decode("utf-8", errors="replace").strip().splitlines()
        raise DBError("db query failed: %s" % (detail[-1] if detail else "unknown error"))
    return proc.stdout.decode("utf-8", errors="replace").strip()


def query(cfg, sql):
    return _run(cfg, sql)


def query_json(cfg, sql):
    import json
    raw = _run(cfg, sql)
    if not raw:
        return None
    return json.loads(raw)


def execute(cfg, sql):
    return _run(cfg, sql)


def ping(cfg):
    return query_json(cfg, "SELECT json_build_object('ok', true, 'version', version())::text;")
