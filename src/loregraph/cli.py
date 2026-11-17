#!/usr/bin/env python3
"""LoreGraph CLI entry (T-084/T-088; stdlib only).

Subcommands: version | status | search | wiki | eval
Exit codes: 0 ok, 1 unexpected, 2 invalid arguments/config, 3 database error, 4 not found.
"""
import argparse
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import db_config, masked_config, mask  # noqa: E402
import db  # noqa: E402


def _print(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def cmd_version(args):
    _print({"name": "loregraph-cli", "version": "0.1.0",
            "python": sys.version.split()[0], "psql": db._psql()})
    return 0


def cmd_status(args):
    cfg = db_config(args, args.env_file)
    counts = db.query_json(cfg, """
      SELECT json_build_object(
        'novels', (SELECT count(*) FROM source.novel),
        'versions', (SELECT count(*) FROM source.source_version),
        'entities', (SELECT count(*) FROM knowledge.entity),
        'assertions', (SELECT count(*) FROM knowledge.assertion),
        'active_canonical', (SELECT count(*) FROM governance.canonical_revision WHERE state='active'),
        'current_snapshots', (SELECT count(*) FROM derived.derived_snapshot WHERE status='current')
      )::text;""")
    _print({"db": masked_config(cfg), "counts": counts})
    return 0


def cmd_search(args):
    cfg = db_config(args, args.env_file)
    query = args.query.replace("'", "''")
    rows = db.query_json(cfg, ("SELECT coalesce(json_agg(row_to_json(t)),'[]')::text FROM ("
                               "SELECT kind,item_key,title,visible_from FROM wiki.lg_search('%s',%d) LIMIT %d) t;" % (
                                   query, args.position, args.limit)))
    _print({"query": args.query, "position": args.position, "count": len(rows), "results": rows})
    return 0


def _delegate(args, script, extra):
    cfg = db_config(args, args.env_file)
    cmd = [sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), script)]
    cmd += ["--database", cfg["PGDATABASE"], "--host", cfg["PGHOST"],
            "--port", cfg["PGPORT"], "--user", cfg["PGUSER"], "--psql", db._psql()] + extra
    env = dict(os.environ)
    if cfg.get("PGPASSWORD"):
        env["PGPASSWORD"] = cfg["PGPASSWORD"]
    proc = subprocess.run(cmd, env=env)
    return proc.returncode


def cmd_wiki(args):
    return _delegate(args, "wiki.py", ["--out", args.out])


def cmd_eval(args):
    return _delegate(args, "eval.py", ["--extraction", args.extraction, "--gold", args.gold,
                                      "--out", args.out])


def build_parser():
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--database", help="database name (default PGDATABASE/postgres)")
    common.add_argument("--host", help="database host")
    common.add_argument("--port", help="database port")
    common.add_argument("--user", help="database user")
    common.add_argument("--env-file", help="key=value file (e.g. staging.env)")
    parser = argparse.ArgumentParser(prog="loregraph", description="LoreGraph CLI (AI-assisted, verify before production)")
    parser.add_argument("--version", action="store_true", help="print CLI version")
    sub = parser.add_subparsers(dest="command")
    p = sub.add_parser("version"); p.set_defaults(func=cmd_version)
    p = sub.add_parser("status", parents=[common]); p.set_defaults(func=cmd_status)
    p = sub.add_parser("search", parents=[common])
    p.add_argument("--query", required=True)
    p.add_argument("--position", type=int, required=True)
    p.add_argument("--limit", type=int, default=10)
    p.set_defaults(func=cmd_search)
    p = sub.add_parser("wiki", parents=[common])
    p.add_argument("--out", default="artifacts/wiki")
    p.set_defaults(func=cmd_wiki)
    p = sub.add_parser("eval", parents=[common])
    p.add_argument("--extraction", required=True)
    p.add_argument("--gold", required=True)
    p.add_argument("--out", required=True)
    p.set_defaults(func=cmd_eval)
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if getattr(args, "version", False) or args.command is None:
        return cmd_version(args)
    try:
        return args.func(args)
    except db.DBError as exc:
        print("DB_ERROR: %s" % exc, file=sys.stderr)
        return 3
    except (ValueError, KeyError) as exc:
        print("INVALID: %s" % exc, file=sys.stderr)
        return 2
    except Exception as exc:  # noqa: BLE001
        print("ERROR: %s" % type(exc).__name__, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
