#!/usr/bin/env python3
"""Minimal OpenAI-compatible LLM client (stdlib only) reading model.env.

Never prints the API key. Used by model_extract.py for real extraction tests.
"""
import json
import os
import time
import urllib.error
import urllib.request

DEFAULT_ENV = r"D:\loregraph-secrets\model.env"


def load_model_config(path=DEFAULT_ENV):
    cfg = {}
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            cfg[k.strip()] = v.strip()
    for key in ("MODEL_BASE_URL", "MODEL_NAME", "MODEL_API_KEY"):
        if not cfg.get(key):
            raise RuntimeError("missing %s in %s" % (key, path))
    return cfg


def chat(cfg, messages, max_tokens=800, temperature=0.0, timeout=120, retries=1):
    url = cfg["MODEL_BASE_URL"].rstrip("/") + "/chat/completions"
    payload = json.dumps({
        "model": cfg["MODEL_NAME"],
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": temperature,
    }).encode("utf-8")
    last_err = None
    for attempt in range(retries + 1):
        req = urllib.request.Request(url, data=payload, method="POST", headers={
            "Content-Type": "application/json",
            "Authorization": "Bearer " + cfg["MODEL_API_KEY"],
        })
        started = time.time()
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                body = json.loads(resp.read().decode("utf-8"))
            latency = time.time() - started
            content = body["choices"][0]["message"]["content"]
            usage = body.get("usage", {}) or {}
            return content, usage, latency
        except urllib.error.HTTPError as exc:
            last_err = "HTTP %s" % exc.code
            if exc.code not in (429, 500, 502, 503, 504) or attempt >= retries:
                raise RuntimeError("model call failed: %s" % last_err)
            time.sleep(2)
        except Exception as exc:  # noqa: BLE001
            last_err = type(exc).__name__
            if attempt >= retries:
                raise RuntimeError("model call failed: %s" % last_err)
            time.sleep(2)
    raise RuntimeError("model call failed: %s" % last_err)
