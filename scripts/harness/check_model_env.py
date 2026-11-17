#!/usr/bin/env python3
"""Check model credential file before any real extraction (stdlib only).

Reads D:\\loregraph-secrets\\model.env (outside the repo) with keys:
  MODEL_BASE_URL=   e.g. https://api.deepseek.com/v1   (OpenAI-compatible)
  MODEL_NAME=       e.g. deepseek-chat
  MODEL_API_KEY=    secret

Usage:
  python scripts/harness/check_model_env.py                # check file/keys only (no network)
  python scripts/harness/check_model_env.py --ping        # one minimal request (no novel text)
Never prints the API key. Exit code 0 = ready.
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request

DEFAULT_PATH = r"D:\loregraph-secrets\model.env"


def load_env(path):
    data = {}
    if not os.path.exists(path):
        return data
    for line in open(path, "r", encoding="utf-8", errors="replace"):
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        data[k.strip()] = v.strip()
    return data


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--env", default=DEFAULT_PATH)
    ap.add_argument("--ping", action="store_true")
    args = ap.parse_args()
    cfg = load_env(args.env)
    required = ["MODEL_BASE_URL", "MODEL_NAME", "MODEL_API_KEY"]
    missing = [k for k in required if not cfg.get(k)]
    if missing:
        print(json.dumps({"ready": False, "env": args.env, "missing": missing}, ensure_ascii=False))
        return 2
    print(json.dumps({"ready": True, "env": args.env,
                      "base_url": cfg["MODEL_BASE_URL"], "model": cfg["MODEL_NAME"],
                      "api_key": "SET(not printed)"}, ensure_ascii=False))
    if not args.ping:
        return 0
    url = cfg["MODEL_BASE_URL"].rstrip("/") + "/chat/completions"
    payload = json.dumps({"model": cfg["MODEL_NAME"], "max_tokens": 5,
                          "messages": [{"role": "user", "content": "ping"}]}).encode("utf-8")
    req = urllib.request.Request(url, data=payload, method="POST",
                                 headers={"Content-Type": "application/json",
                                          "Authorization": "Bearer " + cfg["MODEL_API_KEY"]})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            body = resp.read(400).decode("utf-8", errors="replace")
            print(json.dumps({"ping": True, "status": resp.status, "body_head": body}, ensure_ascii=False))
            return 0
    except urllib.error.HTTPError as exc:
        print(json.dumps({"ping": False, "status": exc.code, "reason": "http_error"}, ensure_ascii=False))
        return 3
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({"ping": False, "error": type(exc).__name__}, ensure_ascii=False))
        return 4


if __name__ == "__main__":
    sys.exit(main())
