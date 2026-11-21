#!/usr/bin/env python3
"""CLI end-to-end test (T-086; stdlib only). Expects PGHOST/PGPORT/PGUSER/PGPASSWORD/PGDATABASE."""
import json
import os
import subprocess
import sys

CLI = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "src", "loregraph", "cli.py")


def run(args):
    proc = subprocess.run([sys.executable, CLI] + args, capture_output=True, text=True, env=dict(os.environ))
    return proc.returncode, proc.stdout, proc.stderr


def main():
    failures = []

    code, out, err = run(["status"])
    if code != 0:
        failures.append("status exit %s %s" % (code, err.strip()))
    else:
        data = json.loads(out)
        if data["counts"]["entities"] != 2:
            failures.append("status entities expected 2 got %s" % data["counts"]["entities"])
        if "PGPASSWORD" in data["db"] and data["db"]["PGPASSWORD"].strip("*") != "":
            failures.append("password not masked: %s" % data["db"]["PGPASSWORD"])

    code, out, err = run(["search", "--query", "secret", "--position", "3"])
    if code != 0 or json.loads(out)["count"] != 0:
        failures.append("spoiler leak before reveal (pos 3)")

    code, out, err = run(["search", "--query", "secret", "--position", "4"])
    if code != 0 or json.loads(out)["count"] != 1:
        failures.append("reveal not visible at pos 4")

    code, out, err = run(["search", "--query", "secret", "--position", "not-a-number"])
    if code != 2:
        failures.append("invalid position should exit 2, got %s" % code)

    code, out, err = run(["version"])
    if code != 0 or "loregraph-cli" not in out:
        failures.append("version command failed")

    code, out, err = run(["entity", "--name", "林昭"])
    if code != 0 or json.loads(out)["count"] < 1:
        failures.append("entity query failed")

    code, out, err = run(["assertion", "--predicate", "knows"])
    if code != 0 or json.loads(out)["count"] != 1:
        failures.append("assertion query failed")

    if failures:
        print("CLI_TEST_FAILED: " + "; ".join(failures))
        return 1
    print("CLI_TEST_PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
