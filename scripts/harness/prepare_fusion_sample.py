#!/usr/bin/env python3
"""Prepare a fused + renamed sample from authorized local novels (stdout summary).

- Reads source novels from --source-dir (outside the repo by default).
- Parses `第N章 标题` chapters, de-duplicates by chapter number.
- Selects early + late chapters ("fusion"), applies a rename map (entity/person/place),
  and emits the pipeline's sample format (CHAPTER: / CHARACTER: / paragraph lines).
- Writes output only under D:\loregraph-data (outside the repo); never copies source text
  into the repository. Prints JSON summary (paths + SHA256, no text content).
"""
import argparse
import hashlib
import json
import os
import re


DEFAULT_RENAME = {
    "杨月涵": "林昭",
    "白姐姐": "苏晚",
    "魔女学院": "星澜学院",
    "阿芙赫弥学院": "云岚学院",
    "巫师学院": "天衡学院",
}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_chapters(path):
    text = open(path, "r", encoding="utf-8", errors="replace").read()
    text = text.replace("\r\n", "\n")
    parts = re.split(r"(?=第\d+章)", text)
    chapters = {}
    for part in parts:
        m = re.match(r"第(\d+)章\s*([^\n]*)", part)
        if not m:
            continue
        no = int(m.group(1))
        title = m.group(2).strip() or ("第%d章" % no)
        body = part[m.end():].strip()
        if no not in chapters:
            chapters[no] = (title, body)
    return chapters


def truncate(body, limit):
    paras = [p.strip() for p in re.split(r"\n+", body) if p.strip()]
    out, total = [], 0
    for p in paras:
        if total + len(p) > limit and out:
            break
        out.append(p)
        total += len(p)
    return out


def render_chapter(title, paras, rename):
    for key, value in rename.items():
        title = title.replace(key, value)
    title = title.strip()
    if len(title) > 60:
        head, rest = title[:60], title[60:]
        paras = [rest] + list(paras)
        title = head
    lines = ["CHAPTER: " + title]
    for p in paras:
        for key, value in rename.items():
            p = p.replace(key, value)
        lines.append(p)
    return lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source-dir", default=r"D:\loregraph-data\samples")
    ap.add_argument("--out-dir", default=r"D:\loregraph-data\samples\fused_renamed")
    ap.add_argument("--early", default="1,2")
    ap.add_argument("--late", default="201,202")
    ap.add_argument("--chars-per-chapter", type=int, default=1200)
    ap.add_argument("--rename-map", default=r"D:\loregraph-data\rename_map.json")
    args = ap.parse_args()

    sources = sorted(
        os.path.join(args.source_dir, n)
        for n in os.listdir(args.source_dir)
        if n.lower().endswith(".txt") and "fused" not in n
    )
    if not sources:
        raise SystemExit("no source .txt found in %s" % args.source_dir)

    rename = dict(DEFAULT_RENAME)
    if os.path.exists(args.rename_map):
        rename.update(json.load(open(args.rename_map, "r", encoding="utf-8")))

    all_chapters = {}
    for src in sources:
        for no, item in parse_chapters(src).items():
            all_chapters.setdefault(no, item)

    wanted = []
    for spec in (args.early, args.late):
        for token in spec.split(","):
            token = token.strip()
            if token.isdigit() and int(token) in all_chapters:
                wanted.append(int(token))
    if not wanted:
        raise SystemExit("requested chapters not found; available range: %s..%s" % (min(all_chapters), max(all_chapters)))

    lines, stats = [], []
    for no in wanted:
        title, body = all_chapters[no]
        paras = truncate(body, args.chars_per_chapter)
        lines.extend(render_chapter(title, paras, rename))
        stats.append({"chapter": no, "title": title, "paragraphs": len(paras), "chars": sum(len(p) for p in paras)})

    # character list: renamed PERSONAL names present in text
    text = "\n".join(p for p in lines if not p.startswith(("CHAPTER:", "CHARACTER:")))
    chars = [v for k, v in DEFAULT_RENAME.items() if v in text and v in ("林昭", "苏晚")]
    final = ["CHARACTER: " + ", ".join(chars) if chars else "CHARACTER: 林昭"] + lines
    output = "\n\n".join(final) + "\n"

    os.makedirs(args.out_dir, exist_ok=True)
    text_path = os.path.join(args.out_dir, "text.txt")
    with open(text_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(output)
    meta = {
        "kind": "fused_renamed_sample",
        "sources": [{"name": os.path.basename(s), "chars": os.path.getsize(s), "sha256": sha256_file(s)} for s in sources],
        "rename_map": rename,
        "chapters": stats,
        "output": {"path": text_path, "chars": len(output), "sha256": hashlib.sha256(output.encode("utf-8")).hexdigest()},
        "note": "merged early+late chapters, entities renamed; source text stays outside the repo",
    }
    meta_path = os.path.join(args.out_dir, "meta.json")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print(json.dumps({"text": text_path, "meta": meta_path, "chapters": len(wanted),
                      "chars": len(output), "characters": chars}, ensure_ascii=False))


if __name__ == "__main__":
    main()
