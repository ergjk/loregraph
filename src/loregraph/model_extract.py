#!/usr/bin/env python3
"""N4 real model extraction on the fused/renamed sample (local isolated PG only).

Flow: sample chapters -> LLM extraction (JSON) -> evidence-anchored candidates ->
rule-based governance -> canonical revisions -> derived snapshot.
Safety: sends only the provided sample text; no production DB; API key never printed.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from llm import chat, load_model_config  # noqa: E402
from pipeline import parse_sample, q, run_sql  # noqa: E402

ALLOWED_PREDICATES = {"mentioned_with", "located_at", "knows", "is_a", "possesses"}
ALLOWED_MODALITY = {"world_fact", "character_belief", "hypothesis", "reader_claim"}
MAX_CALLS = 12
MAX_PROMPT_TOKENS_EST = 20000

SYSTEM = (
    "你是小说知识抽取器。只输出一个 JSON 对象，不要解释、不要 markdown 代码块。"
    "JSON schema: {\"entities\":[{\"name\":str,\"type\":\"person|place|org|item\"}],"
    "\"events\":[{\"summary\":str,\"participants\":[str]}],"
    "\"assertions\":[{\"subject\":str,\"predicate\":str,\"object\":str,"
    "\"modality\":\"world_fact|character_belief|hypothesis|reader_claim\"}]}。"
    "predicate 只能取 mentioned_with/located_at/knows/is_a/possesses 之一；"
    "assertions 必须能在给定文本中找到依据，宁少勿造。"
)


def parse_json(text):
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < 0:
        raise ValueError("no JSON object found")
    return json.loads(text[start:end + 1])


def ensure_list(obj, key):
    value = obj.get(key, [])
    if not isinstance(value, list):
        return []
    return [x for x in value if isinstance(x, dict)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", required=True)
    ap.add_argument("--database", required=True)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=55432)
    ap.add_argument("--user", default="loregraph")
    ap.add_argument("--psql", default=r"C:\Program Files\PostgreSQL\18\bin\psql.exe")
    ap.add_argument("--model-env", default=r"D:\loregraph-secrets\model.env")
    ap.add_argument("--max-chars", type=int, default=1200)
    ap.add_argument("--save-json", default="")
    args = ap.parse_args()

    cfg = load_model_config(args.model_env)
    content = open(args.sample, "r", encoding="utf-8").read()
    chapters, characters = parse_sample(content)
    if not chapters:
        raise SystemExit("no chapters parsed from sample")
    chapters = chapters[:MAX_CALLS]

    def sql(s):
        return run_sql(args.psql, args.host, args.port, args.user, args.database, s)

    def sid():
        return str(uuid.uuid4())

    content_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()
    run_id = sid()
    budget_limit = 30000
    sql("INSERT INTO runtime.processing_run(run_id,kind,trigger_ref,status,budget_limit) VALUES (%s,'model-extract',%s,'RUNNING',%d);" % (q(run_id), q(os.path.basename(args.sample)), budget_limit))
    sql("INSERT INTO source.novel(novel_id,title,metadata) VALUES ('fused-sample','融合重命名样本','{\"synthetic\":false}'::jsonb) ON CONFLICT (novel_id) DO NOTHING;")
    version_id = sid()
    sql("INSERT INTO source.source_version(version_id,novel_id,version_no,content_hash,imported_by) VALUES (%s,'fused-sample',1,%s,'model-extract');" % (q(version_id), q(content_hash)))

    usage_total = {"prompt": 0, "completion": 0}
    collected = []
    calls = 0
    parse_failures = []
    entities = {}
    assertion_rows = []
    for idx, chapter in enumerate(chapters):
        title = chapter["title"]
        body = "\n".join(chapter["paragraphs"])[:args.max_chars]
        if not body.strip():
            continue
        user = "章节标题：%s\n正文：\n%s" % (title, body)
        raw, usage, latency = chat(cfg, [{"role": "system", "content": SYSTEM},
                                          {"role": "user", "content": user}],
                                    max_tokens=900, temperature=0.0)
        calls += 1
        usage_total["prompt"] += int(usage.get("prompt_tokens", 0) or 0)
        usage_total["completion"] += int(usage.get("completion_tokens", 0) or 0)
        sql("INSERT INTO runtime.token_usage(run_id,cache_read,uncached_input,output) VALUES (%s,0,%d,%d);" % (q(run_id), int(usage.get("prompt_tokens", 0) or 0), int(usage.get("completion_tokens", 0) or 0)))
        try:
            data = parse_json(raw)
        except Exception:
            repair_user = user + "\n\n注意：你上一次输出无法解析为 JSON。请只输出一个合法 JSON 对象（不要 markdown 代码块）。"
            raw2, usage2, _lat2 = chat(cfg, [{"role": "system", "content": SYSTEM},
                                             {"role": "user", "content": repair_user}],
                                       max_tokens=900, temperature=0.0)
            calls += 1
            usage_total["prompt"] += int(usage2.get("prompt_tokens", 0) or 0)
            usage_total["completion"] += int(usage2.get("completion_tokens", 0) or 0)
            sql("INSERT INTO runtime.token_usage(run_id,cache_read,uncached_input,output) VALUES (%s,0,%d,%d);" % (q(run_id), int(usage2.get("prompt_tokens", 0) or 0), int(usage2.get("completion_tokens", 0) or 0)))
            try:
                data = parse_json(raw2)
            except Exception:
                parse_failures.append(title)
                continue
        collected.append({"chapter": title, "entities": ensure_list(data, "entities"), "assertions": ensure_list(data, "assertions")})
        # evidence: chapter text as one span/evidence (single anchored unit)
        fp = hashlib.sha256(body.encode("utf-8")).hexdigest()[:32]
        span_id, ev_id = sid(), sid()
        sql("INSERT INTO source.span(span_id,version_id,start_offset,end_offset,normalize_version,fingerprint) VALUES (%s,%s,0,%d,'N-1',%s);" % (q(span_id), q(version_id), len(body), q(fp)))
        sql("INSERT INTO evidence.evidence(evidence_id,version_id,span_id,fingerprint,quote_hash,created_by) VALUES (%s,%s,%s,%s,%s,'model-extract');" % (q(ev_id), q(version_id), q(span_id), q(fp), q(hashlib.sha256(body.encode("utf-8")).hexdigest())))
        # entities
        for ent in ensure_list(data, "entities"):
            name = str(ent.get("name", "")).strip()
            if not name:
                continue
            if name not in entities:
                etype = ent.get("type") if ent.get("type") in ("person", "place", "org", "item") else "item"
                exists = sql("SELECT count(*) FROM knowledge.entity WHERE type=%s AND lower(canonical_name)=lower(%s);" % (q(etype), q(name))).strip()
                if exists != "0":
                    continue
                eid = sid()
                entities[name] = eid
                sql("INSERT INTO knowledge.entity(entity_id,type,canonical_name,status) VALUES (%s,%s,%s,'candidate');" % (q(eid), q(etype), q(name)))
        # events (one per model event)
        for ev in ensure_list(data, "events"):
            summary = str(ev.get("summary", "")).strip()[:300]
            if summary:
                sql("INSERT INTO knowledge.event(status) VALUES ('candidate');")
        # assertions -> candidates -> rule accept -> canonical
        for a in ensure_list(data, "assertions"):
            subj = str(a.get("subject", "")).strip()
            pred = str(a.get("predicate", "")).strip()
            obj = str(a.get("object", "")).strip()
            modality = a.get("modality") if a.get("modality") in ALLOWED_MODALITY else "reader_claim"
            if not subj or not obj:
                continue
            if pred not in ALLOWED_PREDICATES:
                pred = "mentioned_with"
            dup = sql("SELECT count(*) FROM knowledge.assertion WHERE subject_ref=%s AND predicate_id=%s AND object_kind='literal' AND coalesce(object_ref,'')=%s AND modality=%s AND state='accepted';" % (q(subj), q(pred), q(obj), q(modality))).strip()
            if dup != "0":
                continue
            aid, cid, did = sid(), sid(), sid()
            sql("INSERT INTO knowledge.assertion(assertion_id,subject_ref,predicate_id,object_kind,object_ref,modality,truth_status,blueprint_version,revision,state) VALUES (%s,%s,%s,'literal',%s,%s,'UNDECIDED','model-run',1,'accepted');" % (q(aid), q(subj), q(pred), q(obj), q(modality)))
            sql("INSERT INTO knowledge.evidence_assertion_link(evidence_id,assertion_id,is_primary) VALUES (%s,%s,true);" % (q(ev_id), q(aid)))
            sql("INSERT INTO governance.candidate(candidate_id,kind,payload_ref,evidence_refs,run_id,blueprint_version,state) VALUES (%s,'assertion',jsonb_build_object('assertion_id',%s),'[]'::jsonb,%s,'model-run','accepted');" % (q(cid), q(aid), q(run_id)))
            sql("INSERT INTO governance.review_decision(decision_id,candidate_id,action,actor,reason) VALUES (%s,%s,'accept','rule:model-v1','schema-valid + evidence-anchored');" % (q(did), q(cid)))
            sql("INSERT INTO governance.canonical_revision(target_kind,target_id,revision,decision_id,state) VALUES ('assertion',%s,1,%s,'active');" % (q(aid), q(did)))
            assertion_rows.append({"chapter": title, "subject": subj, "predicate": pred, "object": obj})
    # derived snapshot
    snapshot_id = sid()
    items = [{"item_id": eid, "view_type": "wiki", "payload_ref": "entity:" + name, "source_authority_refs": "assertion"} for name, eid in entities.items()]
    if items:
        sql("SELECT derived.lg_publish_snapshot(%s,'model-run-v1',%s::jsonb);" % (q(snapshot_id), q(json.dumps(items, ensure_ascii=False))))
    sql("UPDATE runtime.processing_run SET status='DONE', updated_at=now() WHERE run_id=%s AND status='RUNNING';" % q(run_id))
    summary = {
        "run_id": run_id, "chapters": len(chapters), "model_calls": calls,
        "usage": usage_total, "entities": len(entities), "assertions": len(assertion_rows),
        "parse_failures": parse_failures,
        "snapshot_id": snapshot_id if entities else None,
        "sample_sha256": content_hash,
    }
    if args.save_json:
        with open(args.save_json, "w", encoding="utf-8") as fh:
            json.dump({"summary": summary, "chapters": collected}, fh, ensure_ascii=False, indent=2)
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001
        print("MODEL_EXTRACT_FAILED: %s" % exc, file=sys.stderr)
        sys.exit(1)
