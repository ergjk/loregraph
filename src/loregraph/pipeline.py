#!/usr/bin/env python3
"""LoreGraph Next - N4 pipeline skeleton (deterministic stub, no external model).

Purpose: prove the N4 core knowledge pipeline end-to-end on a synthetic sample:
  sample text -> chapters/paragraphs/spans -> evidence -> entities/events ->
  assertion candidates -> rule-based review decision -> canonical revision ->
  derived snapshot.
It uses ONLY the Python standard library plus the local `psql` client (no third-party
packages, no LLM, no external network). Real model-based extraction requires the
D-10 / external-model approval and is intentionally out of scope here.

Usage:
  python src/loregraph/pipeline.py --text tests/data/sample_story.txt \
      --database lg_n4_e2e --host 127.0.0.1 --port 55432 --user loregraph \
      --psql "C:\\Program Files\\PostgreSQL\\18\\bin\\psql.exe"
"""
import argparse
import hashlib
import os
import subprocess
import sys
import uuid


def q(text):
    return "'" + str(text).replace("'", "''") + "'"


def run_sql(psql, host, port, user, database, sql):
    env = dict(os.environ)
    env["PGCLIENTENCODING"] = "UTF8"
    proc = subprocess.run(
        [psql, "-h", host, "-p", str(port), "-U", user, "-d", database,
         "-w", "-v", "ON_ERROR_STOP=1", "-q", "-t", "-A", "-f", "-"],
        input=sql.encode("utf-8"), capture_output=True, env=env)
    if proc.returncode != 0:
        err = proc.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError("psql failed (%s): %s" % (proc.returncode, err))
    return proc.stdout.decode("utf-8", errors="replace").strip()


def parse_sample(text):
    chapters, characters = [], []
    cur_title, cur_paras = None, []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("CHAPTER:"):
            if cur_title is not None:
                chapters.append({"title": cur_title, "paragraphs": cur_paras})
            cur_title, cur_paras = line[len("CHAPTER:"):].strip(), []
        elif line.startswith("CHARACTER:"):
            for c in line[len("CHARACTER:"):].split(","):
                c = c.strip()
                if c and c not in characters:
                    characters.append(c)
        elif cur_title is not None:
            cur_paras.append(line)
    if cur_title is not None:
        chapters.append({"title": cur_title, "paragraphs": cur_paras})
    return chapters, characters


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", required=True)
    ap.add_argument("--database", required=True)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=55432)
    ap.add_argument("--user", default="loregraph")
    ap.add_argument("--psql", default=r"C:\Program Files\PostgreSQL\18\bin\psql.exe")
    args = ap.parse_args()

    with open(args.text, "r", encoding="utf-8") as f:
        content = f.read()
    chapters, characters = parse_sample(content)
    if not chapters or not characters:
        raise SystemExit("sample must contain CHAPTER and CHARACTER lines")

    def sql(s):
        return run_sql(args.psql, args.host, args.port, args.user, args.database, s)

    def sid():
        return str(uuid.uuid4())

    content_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()
    sql("INSERT INTO source.novel(novel_id,title,metadata) VALUES ('sample-story','合成样本：雪夜来客','{\"synthetic\":true}'::jsonb) ON CONFLICT (novel_id) DO NOTHING;")
    version_id = sid()
    sql("INSERT INTO source.source_version(version_id,novel_id,version_no,content_hash,imported_by) VALUES (%s,'sample-story',1,%s,'stub-pipeline');" % (q(version_id), q(content_hash)))

    # blueprint (approved core version) - predicates are controlled identifiers
    sql("INSERT INTO blueprint.blueprint_version(blueprint_id,version_no,status,approved_by,approved_at) VALUES ('bp-core',1,'approved','stub-pipeline',now()) ON CONFLICT DO NOTHING;")
    sql("INSERT INTO blueprint.predicate(blueprint_id,version_no,predicate_id,name,allowed_subject_types,allowed_object_types,arity,reversible,semantics_version) VALUES ('bp-core',1,'mentioned_with','提及','[\"person\"]','[\"literal\"]',2,false,'v1') ON CONFLICT DO NOTHING;")

    offsets = 0
    order = 0
    spans, evidences = [], []
    events, assertions, candidates = [], [], []
    paragraph_index = 0
    for chapter in chapters:
        chapter_id = sid()
        sql("INSERT INTO source.chapter(chapter_id,novel_id,chapter_no,title,order_index) VALUES (%s,'sample-story',%d,%s,%d);" % (q(chapter_id), order + 1, q(chapter["title"]), order))
        order += 1
        for para in chapter["paragraphs"]:
            paragraph_index += 1
            start = content.find(para, offsets)
            if start < 0:
                start = offsets
            end = start + len(para)
            offsets = end
            span_id = sid()
            fp = hashlib.sha256(para.encode("utf-8")).hexdigest()[:32]
            sql("INSERT INTO source.span(span_id,version_id,start_offset,end_offset,normalize_version,fingerprint) VALUES (%s,%s,%d,%d,'N-1',%s);" % (q(span_id), q(version_id), start, end, q(fp)))
            ev_id = sid()
            sql("INSERT INTO evidence.evidence(evidence_id,version_id,span_id,fingerprint,quote_hash,created_by) VALUES (%s,%s,%s,%s,%s,'stub-pipeline');" % (q(ev_id), q(version_id), q(span_id), q(fp), q(hashlib.sha256(para.encode("utf-8")).hexdigest())))
            spans.append(span_id); evidences.append(ev_id)
            event_id = sid()
            sql("INSERT INTO knowledge.event(event_id,story_time_start,story_time_end,time_precision,status) VALUES (%s,%s,%s,'paragraph','accepted');" % (q(event_id), q(paragraph_index), q(paragraph_index)))
            events.append(event_id)
            mentioned = [c for c in characters if c in para]
            for ch in mentioned:
                assertion_id = sid()
                sql("INSERT INTO knowledge.assertion(assertion_id,subject_ref,predicate_id,object_kind,object_ref,modality,truth_status,blueprint_version,revision,state) VALUES (%s,%s,'mentioned_with','literal',%s,'reader_claim','UNDECIDED','bp-core:1',1,'accepted');" % (q(assertion_id), q("person:" + ch), q("paragraph:%d" % paragraph_index)))
                sql("INSERT INTO knowledge.evidence_assertion_link(evidence_id,assertion_id,is_primary) VALUES (%s,%s,true);" % (q(ev_id), q(assertion_id)))
                assertions.append(assertion_id)
    # entities
    entity_ids = {}
    for ch in characters:
        eid = sid(); entity_ids[ch] = eid
        sql("INSERT INTO knowledge.entity(entity_id,type,canonical_name,status) VALUES (%s,'person',%s,'accepted');" % (q(eid), q(ch)))
    # candidates + rule-based review + canonical (all assertions; rule = approved predicate + evidence link)
    decisions = 0
    for aid in assertions:
        cid = sid()
        sql("INSERT INTO governance.candidate(candidate_id,kind,payload_ref,evidence_refs,blueprint_version,state) VALUES (%s,'assertion',jsonb_build_object('assertion_id',%s),'[]'::jsonb,'bp-core:1','accepted');" % (q(cid), q(aid)))
        did = sid()
        sql("INSERT INTO governance.review_decision(decision_id,candidate_id,action,actor,reason) VALUES (%s,%s,'accept','rule:stub-v1','approved predicate + evidence link');" % (q(did), q(cid)))
        sql("INSERT INTO governance.canonical_revision(target_kind,target_id,revision,decision_id,state) VALUES ('assertion',%s,1,%s,'active');" % (q(aid), q(did)))
        decisions += 1
        candidates.append(cid)
    # derived snapshot (wiki view) via 004 function
    snapshot_id = sid()
    items = [{"item_id": eid, "view_type": "wiki", "payload_ref": "entity:" + ch, "source_authority_refs": "assertion"} for ch, eid in entity_ids.items()]
    import json
    sql("SELECT derived.lg_publish_snapshot(%s,'sample-v1',%s::jsonb);" % (q(snapshot_id), q(json.dumps(items, ensure_ascii=False))))
    summary = {
        "novel": "sample-story", "version_id": version_id, "content_hash": content_hash,
        "chapters": len(chapters), "paragraphs": paragraph_index, "spans": len(spans),
        "evidence": len(evidences), "events": len(events), "characters": len(characters),
        "entities": len(entity_ids), "assertions": len(assertions),
        "candidates": len(candidates), "decisions": decisions,
        "snapshot_id": snapshot_id,
    }
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001
        print("PIPELINE_FAILED: %s" % exc, file=sys.stderr)
        sys.exit(1)
