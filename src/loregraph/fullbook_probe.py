#!/usr/bin/env python3
"""P-01 full-book technical accumulation probe (NOT a demo/version).

Reuses existing schema and extraction contract; adds batching, per-chapter
checkpoint, token budget, failure list and parallel model calls. Local isolated
PostgreSQL only. Never stores full source text in DB/repo; only spans,
fingerprints and structured claims.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import time
import uuid
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from llm import chat, load_model_config  # noqa: E402
from model_extract import (  # noqa: E402
    ALLOWED_MODALITY, ALLOWED_PREDICATES, SYSTEM, ensure_list, parse_json,
)
from pipeline import q, run_sql  # noqa: E402

CHAPTER_RE = re.compile(r"^第(\d+)章\s*(.*)$")


def parse_book(paths):
    """Parse chapters; merges duplicate chapter numbers and splits inline body after full-width gap."""
    merged = {}
    order = []
    for path in paths:
        with open(path, "r", encoding="utf-8") as fh:
            text = fh.read()
        cur_no, cur_title, cur_paras = None, None, []
        for raw in text.splitlines():
            line = raw.strip()
            if not line:
                continue
            m = CHAPTER_RE.match(line)
            if m:
                if cur_no is not None:
                    _merge_chapter(merged, order, cur_no, cur_title, cur_paras)
                rest = m.group(2).strip()
                if "　　" in rest:
                    cur_title, inline = rest.split("　　", 1)
                    cur_paras = [inline.strip()] if inline.strip() else []
                else:
                    cur_title, cur_paras = rest, []
                cur_no = int(m.group(1))
            elif cur_no is not None:
                cur_paras.append(line)
        if cur_no is not None:
            _merge_chapter(merged, order, cur_no, cur_title, cur_paras)
    return [merged[no] for no in sorted(order)]


def _merge_chapter(merged, order, no, title, paras):
    entry = {"no": no, "title": title, "paragraphs": list(paras)}
    if no not in merged:
        merged[no] = entry
        order.append(no)
        return
    old = merged[no]
    old_len = sum(len(p) for p in old["paragraphs"]) + len(old["title"] or "")
    new_len = sum(len(p) for p in entry["paragraphs"]) + len(entry["title"] or "")
    if new_len > old_len:
        merged[no] = entry


def call_extract(cfg, user):
    """One chapter extraction with one repair retry; returns (data, prompt, completion) or raises."""
    raw, usage, _lat = chat(cfg, [{"role": "system", "content": SYSTEM},
                                  {"role": "user", "content": user}], max_tokens=900, temperature=0.0)
    prompt = int(usage.get("prompt_tokens", 0) or 0)
    completion = int(usage.get("completion_tokens", 0) or 0)
    try:
        return parse_json(raw), prompt, completion
    except Exception:
        repair = user + "\n\n注意：上一次输出不是合法 JSON，请只输出合法 JSON 对象。"
        raw2, usage2, _lat2 = chat(cfg, [{"role": "system", "content": SYSTEM},
                                         {"role": "user", "content": repair}], max_tokens=900, temperature=0.0)
        return parse_json(raw2), prompt + int(usage2.get("prompt_tokens", 0) or 0), completion + int(usage2.get("completion_tokens", 0) or 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", action="append", required=True)
    ap.add_argument("--database", required=True)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=55432)
    ap.add_argument("--user", default="loregraph")
    ap.add_argument("--psql", default=r"C:\Program Files\PostgreSQL\18\bin\psql.exe")
    ap.add_argument("--model-env", default=r"D:\loregraph-secrets\model.env")
    ap.add_argument("--max-chars", type=int, default=1200)
    ap.add_argument("--max-chapters", type=int, default=0)
    ap.add_argument("--chapters", default="", help="comma-separated chapter numbers (e.g. 123,124)")
    ap.add_argument("--budget-tokens", type=int, default=1200000)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--batch-size", type=int, default=8)
    ap.add_argument("--checkpoint", default="artifacts/evidence/PROBE/checkpoint.json")
    ap.add_argument("--out", default="artifacts/evidence/PROBE")
    ap.add_argument("--save-json", default="", help="write aggregated per-chapter extraction JSON")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    os.makedirs(os.path.dirname(args.checkpoint) or ".", exist_ok=True)
    cfg = load_model_config(args.model_env)
    chapters = parse_book(args.text)
    if args.chapters.strip():
        wanted = {int(x) for x in args.chapters.split(",") if x.strip().isdigit()}
        chapters = [c for c in chapters if c["no"] in wanted]
    if args.max_chapters > 0:
        chapters = chapters[:args.max_chapters]
    if not chapters:
        raise SystemExit("no chapters parsed")

    combined = "\n".join("%d|%s|%s" % (c["no"], c["title"], "\n".join(c["paragraphs"])) for c in chapters)
    content_hash = hashlib.sha256(combined.encode("utf-8")).hexdigest()

    def sql(s):
        return run_sql(args.psql, args.host, args.port, args.user, args.database, s)

    def sid():
        return str(uuid.uuid4())

    state = {"content_hash": content_hash, "done": [], "failures": [], "calls": 0,
             "prompt": 0, "completion": 0, "started_at": time.time()}
    if os.path.exists(args.checkpoint):
        try:
            old = json.load(open(args.checkpoint, encoding="utf-8"))
            if old.get("content_hash") == content_hash:
                for k in ("done", "failures", "calls", "prompt", "completion"):
                    state[k] = old.get(k, state[k])
                state["started_at"] = time.time()
        except Exception:
            pass
    done = set(state["done"])

    run_id = sid()
    sql("INSERT INTO runtime.processing_run(run_id,kind,trigger_ref,status,budget_limit) VALUES (%s,'model-probe',%s,'RUNNING',%d);"
        % (q(run_id), q(os.path.basename(args.text[0])), args.budget_tokens))
    sql("INSERT INTO source.novel(novel_id,title,metadata) VALUES ('probe-fullbook','全书技术积累样本','{\"synthetic\":false,\"probe\":true}'::jsonb) ON CONFLICT (novel_id) DO NOTHING;")
    existing = sql("SELECT version_id FROM source.source_version WHERE content_hash=%s LIMIT 1;" % q(content_hash)).strip()
    if existing:
        version_id = existing
    else:
        version_id = sid()
        sql("INSERT INTO source.source_version(version_id,novel_id,version_no,content_hash,imported_by) VALUES (%s,'probe-fullbook',1,%s,'probe');"
            % (q(version_id), q(content_hash)))

    entities = {}
    collected = []
    stopped_budget = False
    pending = [c for c in chapters if c["no"] not in done]
    batch_no = 0
    t_start = time.time()
    while pending:
        if state["prompt"] + state["completion"] >= args.budget_tokens:
            stopped_budget = True
            break
        batch, pending = pending[:args.batch_size], pending[args.batch_size:]
        batch_no += 1
        jobs = []
        for ch in batch:
            body = "\n".join(ch["paragraphs"])[:args.max_chars]
            if not body.strip():
                state["failures"].append({"chapter": ch["no"], "reason": "empty-body"})
                state["done"].append(ch["no"]); done.add(ch["no"])
                continue
            jobs.append((ch, "章节标题：第%d章 %s\n正文：\n%s" % (ch["no"], ch["title"], body), body))

        results = {}
        with ThreadPoolExecutor(max_workers=max(1, args.workers)) as ex:
            futs = {ex.submit(call_extract, cfg, user): (ch, body) for ch, user, body in jobs}
            for fut in futs:
                ch, body = futs[fut]
                try:
                    data, prompt, completion = fut.result()
                    results[ch["no"]] = (ch, body, data, prompt, completion, None)
                except Exception as exc:  # noqa: BLE001
                    results[ch["no"]] = (ch, body, None, 0, 0, type(exc).__name__)

        for no in sorted(results):
            ch, body, data, prompt, completion, err = results[no]
            state["calls"] += 1
            state["prompt"] += prompt
            state["completion"] += completion
            if prompt or completion:
                sql("INSERT INTO runtime.token_usage(run_id,cache_read,uncached_input,output) VALUES (%s,0,%d,%d);"
                    % (q(run_id), prompt, completion))
            state["done"].append(no); done.add(no)
            if err:
                state["failures"].append({"chapter": no, "reason": err})
                collected.append({"no": no, "title": ch["title"], "error": err})
                continue
            fp = hashlib.sha256(body.encode("utf-8")).hexdigest()[:32]
            collected.append({
                "no": no, "title": ch["title"], "evidence_fp": fp,
                "entities": ensure_list(data, "entities"),
                "events": ensure_list(data, "events"),
                "assertions": ensure_list(data, "assertions"),
                "tokens": {"prompt": prompt, "completion": completion},
            })
            span_id, ev_id = sid(), sid()
            sql("INSERT INTO source.span(span_id,version_id,start_offset,end_offset,normalize_version,fingerprint) VALUES (%s,%s,0,%d,'N-1',%s);"
                % (q(span_id), q(version_id), len(body), q(fp)))
            sql("INSERT INTO evidence.evidence(evidence_id,version_id,span_id,fingerprint,quote_hash,created_by) VALUES (%s,%s,%s,%s,%s,'probe');"
                % (q(ev_id), q(version_id), q(span_id), q(fp), q(hashlib.sha256(body.encode("utf-8")).hexdigest())))
            for ent in ensure_list(data, "entities"):
                name = str(ent.get("name", "")).strip()
                if not name or name in entities:
                    continue
                etype = ent.get("type") if ent.get("type") in ("person", "place", "org", "item") else "item"
                exists = sql("SELECT count(*) FROM knowledge.entity WHERE type=%s AND lower(canonical_name)=lower(%s);" % (q(etype), q(name))).strip()
                if exists != "0":
                    continue
                eid = sid()
                entities[name] = eid
                sql("INSERT INTO knowledge.entity(entity_id,type,canonical_name,status) VALUES (%s,%s,%s,'candidate');"
                    % (q(eid), q(etype), q(name)))
            for a in ensure_list(data, "assertions"):
                subj, pred, obj = (str(a.get("subject", "")).strip(), str(a.get("predicate", "")).strip(),
                                   str(a.get("object", "")).strip())
                modality = a.get("modality") if a.get("modality") in ALLOWED_MODALITY else "reader_claim"
                if not subj or not obj:
                    continue
                if pred not in ALLOWED_PREDICATES:
                    pred = "mentioned_with"
                dup = sql("SELECT count(*) FROM knowledge.assertion WHERE subject_ref=%s AND predicate_id=%s AND object_kind='literal' AND coalesce(object_ref,'')=%s AND modality=%s AND state='accepted';"
                          % (q(subj), q(pred), q(obj), q(modality))).strip()
                if dup != "0":
                    continue
                aid, cid, did = sid(), sid(), sid()
                sql("INSERT INTO knowledge.assertion(assertion_id,subject_ref,predicate_id,object_kind,object_ref,modality,truth_status,blueprint_version,revision,state) VALUES (%s,%s,%s,'literal',%s,%s,'UNDECIDED','probe',1,'accepted');"
                    % (q(aid), q(subj), q(pred), q(obj), q(modality)))
                sql("INSERT INTO knowledge.evidence_assertion_link(evidence_id,assertion_id,is_primary) VALUES (%s,%s,true);"
                    % (q(ev_id), q(aid)))
                sql("INSERT INTO governance.candidate(candidate_id,kind,payload_ref,evidence_refs,run_id,blueprint_version,state) VALUES (%s,'assertion',jsonb_build_object('assertion_id',%s),'[]'::jsonb,%s,'probe','accepted');"
                    % (q(cid), q(aid), q(run_id)))
                sql("INSERT INTO governance.review_decision(decision_id,candidate_id,action,actor,reason) VALUES (%s,%s,'accept','rule:probe-v1','schema-valid + evidence-anchored');"
                    % (q(did), q(cid)))
                sql("INSERT INTO governance.canonical_revision(target_kind,target_id,revision,decision_id,state) VALUES ('assertion',%s,1,%s,'active');"
                    % (q(aid), q(did)))
            for ev in ensure_list(data, "events"):
                if str(ev.get("summary", "")).strip():
                    sql("INSERT INTO knowledge.event(status) VALUES ('candidate');")
        json.dump(state, open(args.checkpoint, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print("PROBE_PROGRESS done=%d/%d tokens=%d batch=%d" % (len(state["done"]), len(chapters),
              state["prompt"] + state["completion"], batch_no), flush=True)

    status = "BLOCKED" if stopped_budget else "DONE"
    sql("UPDATE runtime.processing_run SET status=%s, updated_at=now() WHERE run_id=%s AND status='RUNNING';" % (q(status), q(run_id)))
    ents = sql("SELECT count(*) FROM knowledge.entity;").strip()
    assertions = sql("SELECT count(*) FROM knowledge.assertion;").strip()
    evidence = sql("SELECT count(*) FROM evidence.evidence WHERE version_id=%s;" % q(version_id)).strip()
    summary = {
        "node": "P-01", "not_a_demo": True, "run_id": run_id, "status": status,
        "chapters_total": len(chapters), "chapters_done": len(state["done"]),
        "coverage": round(len(state["done"]) / len(chapters), 4) if chapters else 0,
        "model_calls": state["calls"],
        "tokens": {"prompt": state["prompt"], "completion": state["completion"],
                   "total": state["prompt"] + state["completion"]},
        "budget_tokens": args.budget_tokens, "stopped_budget": stopped_budget,
        "elapsed_sec": round(time.time() - t_start, 1),
        "entities_total": int(ents), "assertions_total": int(assertions),
        "evidence_total": int(evidence), "failures": state["failures"][:50],
        "content_hash": content_hash, "database": args.database,
        "workers": args.workers, "batch_size": args.batch_size,
    }
    json.dump(summary, open(os.path.join(args.out, "summary.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    json.dump(state, open(args.checkpoint, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    if args.save_json:
        collected.sort(key=lambda c: c["no"])
        book = {"node": "P-01", "not_a_demo": True, "content_hash": content_hash,
                "chapters_total": len(chapters), "chapters_saved": len(collected),
                "chapters": collected}
        os.makedirs(os.path.dirname(os.path.abspath(args.save_json)), exist_ok=True)
        json.dump(book, open(args.save_json, "w", encoding="utf-8"), ensure_ascii=False)
        print("PROBE_BOOK_SAVED path=%s chapters=%d" % (args.save_json, len(collected)), flush=True)
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("PROBE_FAILED: %s" % type(sys.exc_info()[1]).__name__, file=sys.stderr)
        raise
