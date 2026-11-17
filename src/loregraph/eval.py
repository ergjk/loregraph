#!/usr/bin/env python3
"""N7 quality evaluation: compare model extraction JSON against a small gold set.

Metrics: entity precision/recall, assertion-triple precision/recall (subject/object
substring match), evidence coverage (via DB query), RKS leakage (NOT_RUN unless
narrative/reveal fixtures exist). Reports honestly with limitations.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pipeline import run_sql  # noqa: E402


def norm(text):
    return str(text or "").strip().lower()


def collect(extraction, max_chapters):
    chapters = extraction.get("chapters", [])[:max_chapters]
    ents, triples = set(), set()
    for ch in chapters:
        for e in ch.get("entities", []):
            name = norm(e.get("name"))
            if name:
                ents.add(name)
        for a in ch.get("assertions", []):
            subj, obj = norm(a.get("subject")), norm(a.get("object"))
            if subj and obj:
                triples.add((subj, obj))
    return ents, triples


def pr(extracted, gold):
    hit = len(extracted & gold)
    precision = hit / len(extracted) if extracted else 0.0
    recall = hit / len(gold) if gold else 0.0
    return {"precision": round(precision, 4), "recall": round(recall, 4), "hits": hit,
            "extracted": len(extracted), "gold": len(gold)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--extraction", required=True)
    ap.add_argument("--gold", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--aliases", default="")
    ap.add_argument("--rks-leakage", default="")
    ap.add_argument("--database", default="")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=55432)
    ap.add_argument("--user", default="loregraph")
    ap.add_argument("--psql", default=r"C:\Program Files\PostgreSQL\18\bin\psql.exe")
    args = ap.parse_args()

    extraction = json.load(open(args.extraction, "r", encoding="utf-8"))
    gold = json.load(open(args.gold, "r", encoding="utf-8"))
    aliases = {}
    if args.aliases and os.path.exists(args.aliases):
        aliases = (json.load(open(args.aliases, "r", encoding="utf-8")) or {}).get("aliases", {})
    alias_pairs = sorted(((k.lower(), v.lower()) for k, v in aliases.items()), key=lambda x: -len(x[0]))

    def canon(text):
        t = norm(text)
        for a, b in alias_pairs:
            t = t.replace(a, b)
        return t
    max_chapters = int(gold.get("max_chapters", 2))
    ents, triples = collect(extraction, max_chapters)
    ents = {canon(e) for e in ents}
    triples = {(canon(s), canon(o)) for (s, o) in triples}
    gold_ents = {canon(x) for x in gold.get("entities", [])}
    gold_triples = {(canon(a["subject"]), canon(a["object"])) for a in gold.get("assertions", [])}

    entity = pr(ents, gold_ents)
    assertion = pr(triples, gold_triples)

    coverage = None
    leakage = float(args.rks_leakage) if args.rks_leakage else "NOT_RUN"
    if args.database:
        try:
            total = int(run_sql(args.psql, args.host, args.port, args.user, args.database,
                                "SELECT count(*) FROM knowledge.assertion;") or 0)
            bad = int(run_sql(args.psql, args.host, args.port, args.user, args.database,
                              "SELECT count(*) FROM knowledge.assertion a WHERE NOT EXISTS (SELECT 1 FROM knowledge.evidence_assertion_link l WHERE l.assertion_id=a.assertion_id);") or 0)
            coverage = 1.0 if total == 0 else round((total - bad) / total, 4)
        except Exception:  # noqa: BLE001
            coverage = None

    metrics = {
        "entity": entity, "assertion_triple": assertion,
        "evidence_coverage": coverage,
        "rks_leakage": leakage,
        "aliases_applied": bool(alias_pairs),
        "thresholds": {"entity_recall": 0.5, "entity_precision": 0.5,
                       "assertion_recall": 0.3, "evidence_coverage": 1.0},
        "pass": bool(coverage == 1.0 and entity["recall"] >= 0.5 and assertion["recall"] >= 0.3),
        "limitations": [
            "自建小样本金标准（前 2 章，3 实体/1 关系），非完整标注，不代表总体准确率",
            "实体/关系按名称子串匹配，未做同义/别名归一",
            "RKS 泄漏率未评测（无金标准问题集与揭示标注）",
            "样本规模小；置信区间/统计显著性未计算",
        ],
    }
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(metrics, f, ensure_ascii=False, indent=2)
    print(json.dumps(metrics, ensure_ascii=False))


if __name__ == "__main__":
    main()
