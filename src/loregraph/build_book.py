#!/usr/bin/env python3
"""Build a multi-book library entry from P-01 extraction + source text.

- input: book.json produced by fullbook_probe.py --save-json + original TXT files;
- adds short evidence quotes (<=200 chars, located in the source chapter) to assertions;
- output: books/<id>/meta.json + books/<id>/book.json (no full source text stored).
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fullbook_probe import parse_book  # noqa: E402

QUOTE_LIMIT = 200


def find_quote(body, subject, obj):
    """Locate a short quote covering subject/object in the chapter body (deterministic)."""
    body = body or ""
    if not body:
        return ""
    s_idx = body.find(subject) if subject else -1
    o_idx = body.find(obj) if obj else -1
    anchors = [i for i in (s_idx, o_idx) if i >= 0]
    if not anchors:
        return ""
    start = max(0, min(anchors) - 60)
    end = min(len(body), max(anchors) + 140)
    if s_idx >= 0 and o_idx >= 0 and abs(s_idx - o_idx) <= 200:
        start = max(0, min(s_idx, o_idx) - 40)
        end = min(len(body), max(s_idx, o_idx) + 120)
    left = max(body.rfind("。", 0, start), body.rfind("！", 0, start), body.rfind("？", 0, start))
    if left >= 0 and start - left <= 80:
        start = left + 1
    right = [i for i in (body.find("。", end), body.find("！", end), body.find("？", end)) if i >= 0]
    if right and min(right) - end <= 60:
        end = min(right) + 1
    quote = re.sub(r"\s+", " ", body[start:end]).strip()
    return quote[:QUOTE_LIMIT]


def build(extracted, chapter_bodies, book_id, title, author="", source_note=""):
    chapters = extracted.get("chapters") or []
    out_chapters = []
    predicates, modalities = {}, {}
    for ch in chapters:
        no = ch.get("no")
        body = chapter_bodies.get(no, "")
        asserts = []
        for a in ch.get("assertions") or []:
            subj = str(a.get("subject") or "").strip()
            pred = str(a.get("predicate") or "").strip()
            obj = str(a.get("object") or "").strip()
            modality = str(a.get("modality") or "").strip()
            if not subj or not obj:
                continue
            asserts.append({"subject": subj, "predicate": pred, "object": obj,
                            "modality": modality, "quote": find_quote(body, subj, obj),
                            "chapter": no})
            predicates[pred] = predicates.get(pred, 0) + 1
            modalities[modality] = modalities.get(modality, 0) + 1
        out_chapters.append({"no": no, "title": ch.get("title") or "",
                             "entities": ch.get("entities") or [],
                             "events": ch.get("events") or [],
                             "assertions": asserts})
    entities = {}
    for ch in out_chapters:
        for e in ch["entities"]:
            name = str((e or {}).get("name") or "").strip()
            if name:
                entities.setdefault(name, {"name": name, "type": str(e.get("type") or "unknown")})
    book = {
        "node": "P-01", "not_a_demo": True, "book_id": book_id, "title": title,
        "chapters_total": len(out_chapters),
        "chapters": out_chapters,
        "stats": {
            "entities": len(entities), "assertions": sum(len(c["assertions"]) for c in out_chapters),
            "predicates": predicates, "modalities": modalities,
            "chapters_with_data": sum(1 for c in out_chapters if c["assertions"]),
        },
    }
    meta = {
        "id": book_id, "title": title, "author": author, "kind": "technical-accumulation",
        "not_a_demo": True, "chapters": len(out_chapters),
        "entities": book["stats"]["entities"], "assertions": book["stats"]["assertions"],
        "source_note": source_note,
        "quote_limit": QUOTE_LIMIT,
        "note": "AI-extracted; quotes are short evidence snippets (<=200 chars); no full source text stored.",
    }
    return meta, book


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--extracted", required=True)
    ap.add_argument("--source", action="append", required=True)
    ap.add_argument("--out", required=True, help="books/<id> directory")
    ap.add_argument("--id", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--author", default="")
    args = ap.parse_args(argv)
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}", args.id):
        raise SystemExit("invalid --id (lowercase letters/digits/-_)")
    extracted = json.load(open(args.extracted, encoding="utf-8"))
    source_chapters = parse_book(args.source)
    bodies = {c["no"]: "\n".join(c["paragraphs"]) for c in source_chapters}
    meta, book = build(extracted, bodies, args.id, args.title, args.author,
                       source_note=";".join(os.path.basename(p) for p in args.source))
    os.makedirs(args.out, exist_ok=True)
    json.dump(meta, open(os.path.join(args.out, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    json.dump(book, open(os.path.join(args.out, "book.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print("BUILD_BOOK_OK id=%s chapters=%d entities=%d assertions=%d path=%s"
          % (args.id, len(book["chapters"]), meta["entities"], meta["assertions"], args.out))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # noqa: BLE001
        print("BUILD_BOOK_FAILED: %s" % exc, file=sys.stderr)
        sys.exit(2)
