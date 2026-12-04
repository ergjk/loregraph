#!/usr/bin/env python3
"""Audit and optionally refresh SHA256 hashes registered in FILE_MAP.md.

The map is a human-maintained ledger; it is not a security boundary.  This
tool rewrites the 64-hex hash and the optional `(N B / M 行)` size/line
annotation of a registered row.  It does not change descriptions or status.

Usage:
    python scripts/harness/check_file_hashes.py --check
    python scripts/harness/check_file_hashes.py --update
    python scripts/harness/check_file_hashes.py --check --json
    python scripts/harness/check_file_hashes.py --check --require-all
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
    declared_size: int | None = None
    declared_lines: int | None = None


def parse_rows(text: str) -> list[Row]:
    rows: list[Row] = []
    for index, line in enumerate(text.splitlines()):
        match = ROW_RE.match(line)
        if not match:
            continue
        hash_match = HASH_RE.search(line)
        if not hash_match:
            continue
        size_match = SIZE_RE.search(line)
        rows.append(
            Row(
                number=int(match.group(1)),
                path=match.group(2).replace("\\", "/"),
                declared=hash_match.group(1).upper(),
                line_index=index,
                declared_size=int(size_match.group(1).replace(",", "")) if size_match else None,
                declared_lines=int(size_match.group(2)) if size_match else None,
            )
        )
    return rows


def unhashed_rows(text: str) -> list[dict[str, object]]:
    """Rows that carry a path but no SHA256 annotation (cannot be audited)."""
    rows: list[dict[str, object]] = []
    for line in text.splitlines():
        match = ROW_RE.match(line)
        if match and not HASH_RE.search(line):
            rows.append({"number": int(match.group(1)), "path": match.group(2).replace("\\", "/")})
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
        size_actual = target.stat().st_size
        with target.open("rb") as handle:
            lines_actual = sum(1 for _ in handle)
        hash_bad = actual != row.declared
        size_bad = row.declared_size is not None and (
            size_actual != row.declared_size or lines_actual != row.declared_lines
        )
        if hash_bad or size_bad:
            mismatches.append(
                {
                    "number": row.number,
                    "path": row.path,
                    "declared": row.declared,
                    "actual": actual,
                    "hash_ok": not hash_bad,
                    "declared_size": row.declared_size,
                    "declared_lines": row.declared_lines,
                    "actual_size": size_actual,
                    "actual_lines": lines_actual,
                }
            )
    return mismatches, missing


def rewrite(text: str, updates: dict[int, tuple[str, int, int] | str]) -> str:
    """Return text with hashes and optional size/line annotations replaced."""
    lines = text.splitlines()
    for index, line in enumerate(lines):
        match = ROW_RE.match(line)
        if not match:
            continue
        number = int(match.group(1))
        update = updates.get(number)
        if not update:
            continue
        if isinstance(update, str):
            new_hash, new_size, new_lines = update, None, None
        else:
            new_hash, new_size, new_lines = update
        line = HASH_RE.sub(f"SHA256 `{new_hash}`", line, count=1)
        if new_size is not None and new_lines is not None:
            line = SIZE_RE.sub(f"（{new_size:,} B / {new_lines} 行）", line, count=1)
        lines[index] = line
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
    parser.add_argument("--require-all", action="store_true", help="exit 1 if any row lacks a SHA256 annotation")
    args = parser.parse_args(argv)

    map_path = Path(args.map)
    root = Path(args.root)
    text = map_path.read_text(encoding="utf-8")
    mismatches, missing = inspect(root, text)
    unhashed = unhashed_rows(text)

    if args.update:
        updates = {
            int(item["number"]): (
                str(item["actual"]), int(item["actual_size"]), int(item["actual_lines"])
            )
            for item in mismatches
        }
        if updates:
            map_path.write_text(rewrite(text, updates), encoding="utf-8", newline="")
        result = {"updated": len(updates), "missing": missing, "rows": len(parse_rows(text)),
                  "unhashed": len(unhashed)}
        print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else
              f"updated={len(updates)} missing={len(missing)} rows={len(parse_rows(text))} unhashed={len(unhashed)}")
        return 0

    result = {"ok": not mismatches and not missing and not (args.require_all and unhashed),
              "rows": len(parse_rows(text)), "unhashed": len(unhashed),
              "mismatches": mismatches, "missing": missing}
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"rows={result['rows']} mismatches={len(mismatches)} missing={len(missing)} unhashed={len(unhashed)}")
        for item in mismatches[:50]:
            flag = "hash" if not item["hash_ok"] else "size"
            print(f"  #{item['number']} {item['path']} [{flag}] {str(item['declared'])[:8]} -> {str(item['actual'])[:8]}")
        for item in missing[:50]:
            print(f"  #{item['number']} {item['path']} MISSING")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
