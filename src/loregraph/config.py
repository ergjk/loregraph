#!/usr/bin/env python3
"""Configuration loading with secret masking (T-087, stdlib only)."""
import os

DB_KEYS = ("PGHOST", "PGPORT", "PGUSER", "PGPASSWORD", "PGDATABASE")


def load_env_file(path):
    data = {}
    if not path or not os.path.exists(path):
        return data
    for line in open(path, "r", encoding="utf-8", errors="replace"):
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        data[key.strip()] = value.strip()
    return data


ARG_TO_KEY = {"host": "PGHOST", "port": "PGPORT", "user": "PGUSER",
              "database": "PGDATABASE"}


def db_config(args=None, env_file=None):
    if args is None:
        args_map = {}
    elif isinstance(args, dict):
        args_map = args
    else:
        args_map = vars(args)
    file_cfg = load_env_file(env_file)
    cfg = {}
    for key in DB_KEYS:
        arg_name = next((name for name, k in ARG_TO_KEY.items() if k == key), None)
        cli_value = args_map.get(arg_name) if arg_name else None
        value = cli_value or file_cfg.get("STAGING_" + key) or os.environ.get(key)
        cfg[key] = value
    cfg["PGHOST"] = cfg["PGHOST"] or "127.0.0.1"
    cfg["PGPORT"] = str(cfg["PGPORT"] or "55432")
    cfg["PGUSER"] = cfg["PGUSER"] or "loregraph"
    cfg["PGDATABASE"] = cfg["PGDATABASE"] or "postgres"
    return cfg


def mask(value, keep=2):
    text = str(value or "")
    if not text:
        return "<empty>"
    return "***"


def masked_config(cfg):
    out = dict(cfg)
    if out.get("PGPASSWORD"):
        out["PGPASSWORD"] = mask(out["PGPASSWORD"])
    return out
