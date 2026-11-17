#!/usr/bin/env python3
"""N6 static wiki/product views generator (stdlib + psql only; read-only queries).

Emits: wiki.json, timeline.json, graph.json, search_demo.json, index.html
from canonical/derived views (no writes to DB, no spoiler leakage on search demo).
"""
import argparse
import html
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pipeline import run_sql  # noqa: E402


def json_query(psql, host, port, user, db, sql):
    out = run_sql(psql, host, port, user, db, sql)
    return json.loads(out) if out else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--database", required=True)
    ap.add_argument("--out", default="artifacts/wiki")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=55432)
    ap.add_argument("--user", default="loregraph")
    ap.add_argument("--psql", default=r"C:\Program Files\PostgreSQL\18\bin\psql.exe")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    def q(sql):
        return json_query(args.psql, args.host, args.port, args.user, args.database, sql)

    entities = q("SELECT coalesce(json_agg(row_to_json(t)),'[]') FROM (SELECT entity_id::text, canonical_name, type, assertion_count FROM wiki.entity_page ORDER BY canonical_name) t;")
    timeline = q("SELECT coalesce(json_agg(row_to_json(t)),'[]') FROM (SELECT event_id::text, story_time_start, story_time_end, status, assertion_count FROM wiki.timeline) t;")
    graph = q("""
      SELECT json_build_object(
        'nodes', coalesce((SELECT json_agg(json_build_object('id', entity_id::text, 'label', canonical_name, 'type', type)) FROM wiki.entity_page), '[]'::json),
        'edges', coalesce((SELECT json_agg(json_build_object('source', subject_ref, 'predicate', predicate_id, 'target', object_ref)) FROM wiki.current_assertion WHERE object_ref IS NOT NULL), '[]'::json)
      );""")
    search_demo = {
        "query": "secret",
        "at_position_3": q("SELECT coalesce(json_agg(row_to_json(t)),'[]') FROM (SELECT kind,item_key,title,visible_from FROM wiki.lg_search('secret',3)) t;"),
        "at_position_4": q("SELECT coalesce(json_agg(row_to_json(t)),'[]') FROM (SELECT kind,item_key,title,visible_from FROM wiki.lg_search('secret',4)) t;"),
    }

    with open(os.path.join(args.out, "wiki.json"), "w", encoding="utf-8") as f:
        json.dump(entities, f, ensure_ascii=False, indent=2)
    with open(os.path.join(args.out, "timeline.json"), "w", encoding="utf-8") as f:
        json.dump(timeline, f, ensure_ascii=False, indent=2)
    with open(os.path.join(args.out, "graph.json"), "w", encoding="utf-8") as f:
        json.dump(graph, f, ensure_ascii=False, indent=2)
    with open(os.path.join(args.out, "search_demo.json"), "w", encoding="utf-8") as f:
        json.dump(search_demo, f, ensure_ascii=False, indent=2)

    rows = "".join("<li><strong>%s</strong>（%s，断言 %s）</li>" % (
        html.escape(e["canonical_name"]), html.escape(str(e.get("type"))), e.get("assertion_count")) for e in entities)
    tl = "".join("<li>%s · 断言 %s</li>" % (html.escape(str(t.get("story_time_start"))), t.get("assertion_count")) for t in timeline)
    page = ("<!doctype html><html><head><meta charset='utf-8'><title>LoreGraph Wiki</title></head><body>"
            "<h1>LoreGraph Wiki（N6 静态样例）</h1><h2>实体</h2><ul>" + rows + "</ul>"
            "<h2>时间线</h2><ul>" + tl + "</ul>"
            "<p>搜索示例：位置 3 对 'secret' 返回 %d 条（应为 0），位置 4 返回 %d 条（应为 1）。</p>"
            "</body></html>") % (len(search_demo["at_position_3"]), len(search_demo["at_position_4"]))
    with open(os.path.join(args.out, "index.html"), "w", encoding="utf-8") as f:
        f.write(page)
    print(json.dumps({"out": os.path.abspath(args.out), "entities": len(entities), "timeline": len(timeline),
                      "graph_edges": len(graph.get("edges", [])),
                      "search_at_3": len(search_demo["at_position_3"]),
                      "search_at_4": len(search_demo["at_position_4"])}, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001
        print("WIKI_FAILED: %s" % exc, file=sys.stderr)
        sys.exit(1)
