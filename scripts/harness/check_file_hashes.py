#!/usr/bin/env python3
"""Audit and optionally refresh SHA256 hashes registered in FILE_MAP.md.

The map is a human-maintained ledger; it is not a security boundary.  This
tool deliberately keeps the edit narrow: it only rewrites the 64-hex hash of a
registered row.  Size/line annotations are reported separately and are not
silently changed.

Usage:
    python scripts/harness/check_file_hashes.py --check
    python scripts/harness/check_file_hashes.py --update
    python scripts/harness/check_file_hashes.py --check --json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

ROW_RE = re.compile(r"^\| (\d+) \| `([^`]+)` \|")
HASH_RE = re.compile(r"SHA256 `([0-9A-Fa-f]{64})`")
SIZE_RE = re.compile(r"（([\d,]+) B / (\d+) 行）")


@dataclass(frozen=True)
class Row:
    number: int
    path: str
    declared: str
    line_index: int


def parse_rows(text: str) -> list[Row]:
    rows: list[Row] = []
    for index, line in enumerate(text.splitlines()):
        match = ROW_RE.match(line)
        if not match:
            continue
        hash_match = HASH_RE.search(line)
        if not hash_match:
            continue
        rows.append(
            Row(
                number=int(match.group(1)),
                path=match.group(2).replace("\\", "/"),
                declared=hash_match.group(1).upper(),
                line_index=index,
            )
        )
    return rows


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def inspect(root: Path, text: str) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    mismatches: list[dict[str, object]] = []
    missing: list[dict[str, object]] = []
    for row in parse_rows(text):
        target = root / row.path
        if not target.is_file():
            missing.append({"number": row.number, "path": row.path})
            continue
        actual = sha256_file(target)
        if actual != row.declared:
            mismatches.append(
                {
                    "number": row.number,
                    "path": row.path,
                    "declared": row.declared,
                    "actual": actual,
                }
            )
    return mismatches, missing


def rewrite(text: str, updates: dict[int, str]) -> str:
    """Return text with hashes for the given row numbers replaced."""
    lines = text.splitlines()
    for index, line in enumerate(lines):
        match = ROW_RE.match(line)
        if not match:
            continue
        number = int(match.group(1))
        new_hash = updates.get(number)
        if not new_hash:
            continue
        lines[index] = HASH_RE.sub(f"SHA256 `{new_hash}`", line, count=1)
    newline = "\r\n" if "\r\n" in text else "\n"
    trailing = newline if text.endswith(("\n", "\r\n")) else ""
    return newline.join(lines) + trailing


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="exit 1 if any registered hash is stale")
    mode.add_argument("--update", action="store_true", help="rewrite stale hashes in FILE_MAP.md")
    parser.add_argument("--map", default="FILE_MAP.md", help="path to FILE_MAP.md")
    parser.add_argument("--root", default=".", help="repository root used to resolve registered paths")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    args = parser.parse_args(argv)

    map_path = Path(args.map)
    root = Path(args.root)
    text = map_path.read_text(encoding="utf-8")
    mismatches, missing = inspect(root, text)

    if args.update:
        updates = {int(item["number"]): str(item["actual"]) for item in mismatches}
        if updates:
            map_path.write_text(rewrite(text, updates), encoding="utf-8", newline="")
        result = {"updated": len(updates), "missing": missing, "rows": len(parse_rows(text))}
        print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else
              f"updated={len(updates)} missing={len(missing)} rows={len(parse_rows(text))}")
        return 0

    result = {"ok": not mismatches and not missing, "rows": len(parse_rows(text)),
              "mismatches": mismatches, "missing": missing}
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"rows={result['rows']} mismatches={len(mismatches)} missing={len(missing)}")
        for item in mismatches[:50]:
            print(f"  #{item['number']} {item['path']} {str(item['declared'])[:8]} -> {str(item['actual'])[:8]}")
        for item in missing[:50]:
            print(f"  #{item['number']} {item['path']} MISSING")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
