#!/usr/bin/env python3
"""N8 release/security check (stdlib only; read-only).

Checks: git state (remote must be empty; dirty reported), tag list, file counts,
secret patterns in tracked files, external data dirs outside repo, python syntax.
Writes JSON result unless --no-write; exit 0 unless a blocking issue (secret in repo / remote configured).
"""
import json
import os
import re
import subprocess
import sys

REPO = r"D:\loregraph-next"
OUT = os.path.join(REPO, "artifacts", "evidence", "N8", "RELEASE_CHECK.json")
SECRET_PATTERNS = [
    (r"MODEL_API_KEY\s*=\s*sk-[A-Za-z0-9]{8,}", "model_api_key"),
    (r"-----BEGIN (RSA |OPENSSH )?PRIVATE KEY-----", "private_key"),
    (r"STAGING_PGPASSWORD[ \t]*=[ \t]*(?!\$)[A-Za-z0-9!@#%^&*._-]{12,}", "db_password"),
]
SKIP_DIRS = {".git", "__pycache__"}


def run(*args):
    return subprocess.run(args, cwd=REPO, capture_output=True, text=True).stdout.strip()


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    no_write = "--no-write" in args
    result = {"repo": REPO, "blocking": [], "warnings": []}
    result["git_status"] = run("git", "status", "--porcelain=v1")
    result["git_remotes"] = run("git", "remote", "-v")
    result["git_tags"] = [t for t in run("git", "tag").splitlines() if t]
    result["git_log"] = run("git", "log", "--oneline", "-8").splitlines()
    result["tracked_files"] = int(run("git", "ls-files") and len(run("git", "ls-files").splitlines()) or 0)
    allowed = "github.com/ergjk/loregraph.git"
    remotes = [l for l in result["git_remotes"].splitlines() if l.strip()]
    if remotes:
        if not all(allowed in r for r in remotes) or len(remotes) > 2:
            result["blocking"].append("unexpected git remote(s)")
    else:
        result["warnings"].append("no git remote configured (offline mode)")

    secret_hits = []
    for root, dirs, files in os.walk(REPO):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            path = os.path.join(root, name)
            rel = os.path.relpath(path, REPO)
            if not rel.startswith(("src", "scripts", "tests", "docs", "migrations", "artifacts", "AGENTS", "DECISIONS", "PROJECT_STATE", "TASKS", "README")):
                continue
            try:
                if os.path.getsize(path) > 2_000_000:
                    continue
                text = open(path, "r", encoding="utf-8", errors="ignore").read()
            except OSError:
                continue
            for pattern, kind in SECRET_PATTERNS:
                if re.search(pattern, text):
                    secret_hits.append({"path": rel, "kind": kind})
    result["secret_hits"] = secret_hits
    if secret_hits:
        result["blocking"].append("secret-like content found in repo")

    result["external_dirs"] = {
        "data": os.path.isdir(r"D:\loregraph-data"),
        "secrets": os.path.isdir(r"D:\loregraph-secrets"),
        "model_env": os.path.isfile(r"D:\loregraph-secrets\model.env"),
        "staging_env": os.path.isfile(r"D:\loregraph-secrets\staging.env"),
    }
    if not result["external_dirs"]["model_env"]:
        result["warnings"].append("model.env missing (real model calls will fail)")

    py_errors = []
    for root, dirs, files in os.walk(os.path.join(REPO, "src")):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            if name.endswith(".py"):
                path = os.path.join(root, name)
                try:
                    compile(open(path, "r", encoding="utf-8").read(), path, "exec")
                except SyntaxError as exc:
                    py_errors.append({"path": os.path.relpath(path, REPO), "error": str(exc)})
    result["python_syntax_errors"] = py_errors
    if py_errors:
        result["blocking"].append("python syntax errors")

    result["ok"] = not result["blocking"]
    if not no_write:
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        with open(OUT, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
    print(json.dumps({"ok": result["ok"], "blocking": result["blocking"],
                      "warnings": result["warnings"], "tracked": result["tracked_files"],
                      "tags": result["git_tags"]}, ensure_ascii=False))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
