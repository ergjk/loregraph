#!/usr/bin/env python3
"""P1 import CLI: book.json -> Work/Document/SourceVersion/Chapter/Span/Evidence.

This is the first real DB-first import path. It is deliberately small and
stdlib-only (psql subprocess), and it never invents full source text:
without ``--text-dir`` it imports structure and assertions as ``ref_only``.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

DEFAULT_PSQL = r"C:\Program Files\PostgreSQL\18\bin\psql.exe"
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = "55432"
DEFAULT_USER = "loregraph"
DEFAULT_DB = "postgres"


class P1Error(RuntimeError):
    """A deterministic import error suitable for CLI output."""


def _sha256_text(text: str) -> str:
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()


def _canonical_json(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _sql_lit(value) -> str:
    if value is None:
        return "NULL"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    return "'" + str(value).replace("'", "''") + "'"


def _sql_json(value) -> str:
    return _sql_lit(_canonical_json(value)) + "::jsonb"


def _read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise P1Error("file not found: %s" % path)
    except json.JSONDecodeError as exc:
        raise P1Error("invalid JSON %s: %s" % (path, exc))


def _normalize_text(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n").rstrip("\n")


def load_book(book_path: Path) -> dict:
    book = _read_json(Path(book_path))
    if not isinstance(book, dict):
        raise P1Error("book.json must be an object")
    for key in ("book_id", "title", "chapters"):
        if not book.get(key):
            raise P1Error("book.json missing %s" % key)
    if not isinstance(book["chapters"], list) or not book["chapters"]:
        raise P1Error("book.json chapters must be a non-empty list")
    seen = set()
    for chapter in book["chapters"]:
        if not isinstance(chapter, dict):
            raise P1Error("chapter must be an object")
        no = chapter.get("no")
        if not isinstance(no, int) or no <= 0:
            raise P1Error("chapter.no must be a positive integer")
        if no in seen:
            raise P1Error("duplicate chapter.no %s" % no)
        seen.add(no)
        if not isinstance(chapter.get("assertions", []), list):
            raise P1Error("chapter %s assertions must be a list" % no)
    if book.get("chapters_total") not in (None, len(book["chapters"])):
        raise P1Error("chapters_total does not match chapters length")
    return book


def load_texts(book: dict, text_dir: Path | None):
    if text_dir is not None:
        text_dir = Path(text_dir)
    if text_dir is None:
        return None, None, None
    if not text_dir.is_dir():
        raise P1Error("text dir not found: %s" % text_dir)
    parts = []
    offsets = {}
    cursor = 0
    for chapter in book["chapters"]:
        path = text_dir / ("%s.txt" % chapter["no"])
        if not path.is_file():
            raise P1Error("chapter text missing: %s" % path)
        text = _normalize_text(path.read_text(encoding="utf-8"))
        if not text:
            raise P1Error("chapter text is empty: %s" % path)
        offsets[chapter["no"]] = (cursor, cursor + len(text), text)
        parts.append(text)
        cursor += len(text) + 1  # join with one newline
    full = "\n".join(parts)
    return full, offsets, _sha256_text(full)


ENTITY_TYPES = {"person", "place", "org", "item", "event", "concept", "work", "other"}


def _entity_names(book: dict) -> set:
    names = set()
    for chapter in book["chapters"]:
        for entity in chapter.get("entities", []) or []:
            if isinstance(entity, dict) and entity.get("name"):
                names.add(str(entity["name"]))
    return names


def _entity_records(book: dict) -> list:
    seen = set()
    records = []
    for chapter in book["chapters"]:
        for entity in chapter.get("entities", []) or []:
            if not isinstance(entity, dict):
                raise P1Error("entity must be an object in chapter %s" % chapter["no"])
            name = str(entity.get("name") or "").strip()
            kind = str(entity.get("type") or "").strip()
            if not name or kind not in ENTITY_TYPES:
                raise P1Error("invalid entity in chapter %s: %r" % (chapter["no"], entity))
            key = (kind, name.lower())
            if key in seen:
                continue
            seen.add(key)
            records.append({"name": name, "type": kind})
    return records


def build_plan(book: dict, text_dir: Path | None, allow_missing_quotes: bool,
               include_entities: bool = True) -> dict:
    content, chapter_offsets, content_hash = load_texts(book, text_dir)
    if content is None:
        content_policy = "ref_only"
        content_hash = _sha256_text("book-json:" + _canonical_json(book))
    else:
        content_policy = "stored_authorized"
    entities = _entity_names(book)
    entity_records = _entity_records(book) if include_entities else []
    assertions = []
    spans = []
    evidence = []
    missing = []
    span_keys = {}
    for chapter in book["chapters"]:
        chapter_no = chapter["no"]
        chapter_text = chapter_offsets[chapter_no][2] if chapter_offsets else None
        for item in chapter.get("assertions", []) or []:
            if not isinstance(item, dict):
                raise P1Error("assertion must be an object in chapter %s" % chapter_no)
            subject = str(item.get("subject") or "").strip()
            predicate = str(item.get("predicate") or "").strip()
            obj = str(item.get("object") or "").strip()
            quote = item.get("quote")
            if not subject or not predicate or not obj:
                raise P1Error("assertion missing subject/predicate/object in chapter %s" % chapter_no)
            obj_kind = "entity" if obj in entities else "literal"
            assertion = {
                "subject": subject,
                "predicate": predicate,
                "object_kind": obj_kind,
                "object_ref": obj,
                "modality": str(item.get("modality") or "asserted"),
                "chapter": chapter_no,
            }
            if content is not None:
                if not isinstance(quote, str) or not quote:
                    raise P1Error("text import requires a quote on every assertion (chapter %s)" % chapter_no)
                local = chapter_text.find(quote)
                if local < 0:
                    missing.append({"chapter": chapter_no, "quote": quote[:80]})
                    if not allow_missing_quotes:
                        raise P1Error("quote not found in chapter %s text: %s" % (chapter_no, quote[:80]))
                else:
                    start = chapter_offsets[chapter_no][0] + local
                    end = start + len(quote)
                    key = (start, end)
                    if key not in span_keys:
                        span_id = "p1sp_%s_%s" % (chapter_no, len(spans) + 1)
                        span_keys[key] = span_id
                        spans.append({"span_key": span_id, "start": start, "end": end})
                    assertion["span_key"] = span_keys[key]
                    assertion["quote"] = quote
                    assertion["quote_hash"] = _sha256_text(quote)
                    evidence.append(assertion.copy())
            assertions.append(assertion)
    return {
        "content": content,
        "content_hash": content_hash,
        "content_policy": content_policy,
        "chapter_offsets": chapter_offsets,
        "assertions": assertions,
        "spans": spans,
        "evidence": evidence,
        "entities": entity_records,
        "missing_quotes": missing,
    }


def _psql_args(args):
    return [
        args.psql, "-h", args.host, "-p", str(args.port), "-U", args.user,
        "-d", args.database, "-w", "-v", "ON_ERROR_STOP=1", "-q", "-t", "-A",
        "-f", "-",
    ]


def _run_sql(args, sql: str) -> str:
    env = dict(os.environ)
    if args.password:
        env["PGPASSWORD"] = args.password
    env["PGCLIENTENCODING"] = "UTF8"
    try:
        completed = subprocess.run(
            _psql_args(args), input=sql.encode("utf-8"),
            capture_output=True, env=env, timeout=120,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise P1Error("psql invocation failed: %s" % type(exc).__name__)
    if completed.returncode != 0:
        lines = completed.stderr.decode("utf-8", errors="replace").strip().splitlines()
        detail = "\n".join(lines[-8:]) if lines else "unknown psql failure"
        raise P1Error("database error: %s" % detail)
    return completed.stdout.decode("utf-8", errors="replace").strip()


def _query_json(args, sql: str):
    raw = _run_sql(args, sql)
    if not raw:
        return None
    try:
        return json.loads(raw.splitlines()[-1])
    except json.JSONDecodeError as exc:
        raise P1Error("unexpected query output: %s" % exc)


UUID_RE = re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")


def _resolve_parent_contract(args, value: str | None) -> str | None:
    """Accept either a contract ID or a source_version UUID for --parent-version.

    The CLI/documentation use contract IDs, but UUIDs are the natural value
    returned by the database and by ``psql``. Resolve UUIDs once, before
    preflight, so both forms have identical semantics.
    """
    if not value or not UUID_RE.match(value):
        return value
    row = _query_json(
        args,
        "SELECT json_build_object('contract_id', contract_id) AS row "
        "FROM source.source_version WHERE version_id = %s::uuid;" % _sql_lit(value),
    )
    if not row or not row.get("contract_id"):
        raise P1Error("parent version not found: %s" % value)
    return row["contract_id"]


def _assert_parent_document(state: dict, parent: dict) -> None:
    """A parent version must belong to the same Document as the target Work."""
    doc = state.get("doc") or {}
    if not doc or parent.get("document_id") != doc.get("document_id"):
        raise P1Error("parent version belongs to a different document")


def _preflight(args, book: dict, plan: dict, parent_contract: str | None):
    if not re.fullmatch(r"[A-Za-z0-9_.:-]+", book["book_id"]):
        raise P1Error("book_id contains unsupported characters")
    state = _query_json(args, """
SELECT json_build_object(
  'novel', (SELECT json_build_object('contract_id', contract_id)
              FROM source.novel WHERE novel_id = %s),
  'doc', (SELECT json_build_object('document_id', document_id::text,
                                   'contract_id', contract_id)
            FROM source.document WHERE work_id = %s AND doc_type = 'book'
           ORDER BY created_at LIMIT 1),
  'active', (SELECT json_build_object('version_id', v.version_id::text,
                                      'contract_id', v.contract_id,
                                      'content_hash', v.content_hash)
               FROM source.source_version v
               JOIN source.document d ON d.document_id = v.document_id
              WHERE d.work_id = %s AND v.status = 'active'
              ORDER BY v.version_no DESC LIMIT 1),
  'same', (SELECT count(*) FROM source.source_version v
             JOIN source.document d ON d.document_id = v.document_id
            WHERE d.work_id = %s AND v.content_hash = %s
              AND %s)
)::text;
""" % (_sql_lit(book["book_id"]), _sql_lit(book["book_id"]), _sql_lit(book["book_id"]),
       _sql_lit(book["book_id"]), _sql_lit(plan["content_hash"]),
       ("v.parent_version_id = (SELECT version_id FROM source.source_version "
        "WHERE contract_id = %s)" % _sql_lit(parent_contract))
       if parent_contract else "v.parent_version_id IS NULL"))
    if not state:
        raise P1Error("preflight query returned no state")
    if state.get("same"):
        return state, "already_imported"
    active = state.get("active") or {}
    if active.get("content_hash") == plan["content_hash"] and (
            not parent_contract or parent_contract == active.get("contract_id")):
        return state, "already_imported"
    if state.get("active") and not parent_contract:
        raise P1Error("an active version exists; use --parent-version to import a new version")
    if parent_contract:
        parent = _query_json(args, """
SELECT json_build_object('version_id', version_id::text, 'document_id', document_id::text,
                         'status', status, 'contract_id', contract_id)::text
  FROM source.source_version WHERE contract_id = %s;
""" % _sql_lit(parent_contract))
        if not parent:
            raise P1Error("parent version not found: %s" % parent_contract)
        _assert_parent_document(state, parent)
    return state, "new"


def _doc_contract(state) -> str | None:
    return (state.get("doc") or {}).get("contract_id")


def _version_sql(args, book, plan, state, parent_contract, meta: dict):
    doc_contract = _doc_contract(state)
    work_contract = (state.get("novel") or {}).get("contract_id")
    lines = ["\\set ON_ERROR_STOP on", "BEGIN;"]
    lines.append(
        "INSERT INTO source.novel (novel_id, title, metadata, contract_id) "
        "VALUES (%s, %s, %s, contract.make_id('wrk', %s)) "
        "ON CONFLICT (novel_id) DO UPDATE SET title = EXCLUDED.title "
        "RETURNING contract_id AS work_contract \\gset" % (
            _sql_lit(book["book_id"]), _sql_lit(book["title"]),
            _sql_json(meta), _sql_lit(book["book_id"])))
    if doc_contract:
        lines.append("SELECT contract_id AS doc_contract, document_id::text AS doc_id "
                     "FROM source.document WHERE contract_id = %s \\gset" % _sql_lit(doc_contract))
    else:
        lines.append(
            "INSERT INTO source.document (work_id, title, doc_type, language) "
            "SELECT %s, %s, 'book', 'zh' WHERE NOT EXISTS "
            "(SELECT 1 FROM source.document WHERE work_id = %s AND doc_type = 'book') "
            "RETURNING contract_id AS doc_contract, document_id::text AS doc_id \\gset" % (
                _sql_lit(book["book_id"]), _sql_lit(book["title"]), _sql_lit(book["book_id"])))
        lines.append("SELECT contract_id AS doc_contract, document_id::text AS doc_id "
                     "FROM source.document WHERE work_id = %s AND doc_type = 'book' "
                     "ORDER BY created_at LIMIT 1 \\gset" % _sql_lit(book["book_id"]))

    for entity in plan.get("entities", []):
        lines.append(
            "INSERT INTO knowledge.entity (work_id, type, canonical_name, status) "
            "SELECT :'work_contract', %s, %s, 'candidate' WHERE NOT EXISTS "
            "(SELECT 1 FROM knowledge.entity WHERE work_id = :'work_contract' AND type = %s AND lower(canonical_name) = lower(%s));" % (
                _sql_lit(entity["type"]), _sql_lit(entity["name"]),
                _sql_lit(entity["type"]), _sql_lit(entity["name"])))

    if parent_contract:
        lines.append("SELECT version_id::text AS parent_id, document_id::text AS parent_doc "
                     "FROM source.source_version WHERE contract_id = %s \\gset" % _sql_lit(parent_contract))
        lines.append("UPDATE source.source_version SET status = 'superseded' "
                     "WHERE version_id = :'parent_id' AND status = 'active';")
    lines.append("SELECT coalesce(max(version_no), 0) + 1 AS version_no "
                 "FROM source.source_version WHERE document_id = :'doc_id' \\gset")
    lines.append(
        "INSERT INTO source.source_version "
        "(novel_id, version_no, content_hash, status, imported_by, document_id, "
        " parent_version_id, contract_id, raw_ref, normalization_version, change_reason, "
        " created_by, char_count, content, content_policy) VALUES "
        "(%s, :version_no, %s, 'active', %s, :'doc_id', %s, contract.make_id('ver', %s), "
        " %s, 'N-1', %s, %s, %s, %s, %s) "
        "RETURNING version_id::text AS version_id, contract_id AS version_contract \\gset" % (
            _sql_lit(book["book_id"]), _sql_lit(plan["content_hash"]), _sql_lit("p1_import"),
            (":'parent_id'" if parent_contract else "NULL"),
            _sql_lit(book["book_id"] + ":" + plan["content_hash"] + ":" + (parent_contract or "")),
            _sql_lit(meta.get("source") or book.get("source") or ""),
            _sql_lit(args.change_reason or "P1 import"), _sql_lit("p1_import"),
            _sql_lit(len(plan["content"]) if plan["content"] is not None else 0),
            _sql_lit(plan["content"]), _sql_lit(plan["content_policy"])))

    for chapter in book["chapters"]:
        chapter_no = chapter["no"]
        title = chapter.get("title") or ("Chapter %s" % chapter_no)
        lines.append(
            "INSERT INTO source.chapter (novel_id, chapter_no, title, order_index) "
            "VALUES (%s, %s, %s, %s) ON CONFLICT (novel_id, chapter_no) "
            "DO UPDATE SET title = EXCLUDED.title, order_index = EXCLUDED.order_index "
            "RETURNING chapter_id::text AS chapter_id \\gset" % (
                _sql_lit(book["book_id"]), chapter_no, _sql_lit(title), chapter_no))
        if plan["content"] is not None:
            start, end, text = plan["chapter_offsets"][chapter_no]
            lines.append(
                "INSERT INTO source.chapter_version "
                "(version_id, chapter_id, order_index, title, char_start, char_end, content_hash) "
                "VALUES (:'version_id', :'chapter_id', %s, %s, %s, %s, %s) "
                "ON CONFLICT (version_id, chapter_id) DO NOTHING;" % (
                    chapter_no, _sql_lit(title), start, end, _sql_lit(_sha256_text(text))))
        else:
            lines.append(
                "INSERT INTO source.chapter_version "
                "(version_id, chapter_id, order_index, title, status) "
                "VALUES (:'version_id', :'chapter_id', %s, %s, 'mapped') "
                "ON CONFLICT (version_id, chapter_id) DO NOTHING;" % (
                    chapter_no, _sql_lit(title)))

    if parent_contract:
        # Chapter-level alignment is derived from the chapter order. Both
        # versions already carry char offsets, so this is deterministic and
        # does not require a model or a second extraction pass.
        lines.append(
            "INSERT INTO source.version_alignment "
            "(from_version_id, to_version_id, kind, mapping, algorithm_version, created_by) "
            "SELECT :'parent_id', :'version_id', 'chapter', "
            "jsonb_agg(jsonb_build_object("
            "'from', jsonb_build_object('start', p.char_start, 'end', p.char_end),"
            "'to', jsonb_build_object('start', n.char_start, 'end', n.char_end),"
            "'status', 'mapped') ORDER BY p.order_index), "
            "'chapter-order-v1', 'p1_import' "
            "FROM source.chapter_version p "
            "JOIN source.chapter_version n ON n.version_id = :'version_id' "
            "AND n.order_index = p.order_index "
            "WHERE p.version_id = :'parent_id' "
            "AND p.char_start IS NOT NULL AND p.char_end IS NOT NULL "
            "AND n.char_start IS NOT NULL AND n.char_end IS NOT NULL "
            "AND NOT EXISTS (SELECT 1 FROM source.version_alignment a "
            "WHERE a.from_version_id = :'parent_id' AND a.to_version_id = :'version_id' "
            "AND a.kind = 'chapter' AND a.status = 'active') "
            "HAVING count(*) > 0;")

    span_by_key = {s["span_key"]: s for s in plan["spans"]}
    for index, span in enumerate(plan["spans"], start=1):
        lines.append(
            "INSERT INTO source.span "
            "(span_id, version_id, start_offset, end_offset, fingerprint, contract_id) "
            "VALUES (gen_random_uuid(), :'version_id', %s, %s, %s, contract.make_id('spn', %s));" % (
                span["start"], span["end"],
                _sql_lit("p1:%s:%s:%s" % (span["start"], span["end"], plan["content_hash"])),
                _sql_lit("p1:%s:%s:%s" % (plan["content_hash"], span["span_key"], index))))

    for index, item in enumerate(plan["evidence"], start=1):
        span = span_by_key[item["span_key"]]
        span_subquery = (
            "(SELECT span_id FROM source.span WHERE version_id = :'version_id' "
            "AND start_offset = %s AND end_offset = %s ORDER BY span_id LIMIT 1)"
            % (span["start"], span["end"]))
        lines.append(
            "INSERT INTO evidence.evidence "
            "(evidence_id, version_id, span_id, fingerprint, quote_hash, contract_id, "
            " created_by, quote, validation_status) "
            "VALUES (gen_random_uuid(), :'version_id', %s, %s, %s, "
            " contract.make_id('evd', %s), 'p1_import', %s, 'pending');" % (
                span_subquery,
                _sql_lit("p1:%s:%s" % (item["chapter"], item["quote_hash"])),
                _sql_lit(item["quote_hash"]),
                _sql_lit("p1:%s:%s:%s:%s" % (plan["content_hash"], item["chapter"], index,
                                             item["quote_hash"])),
                _sql_lit(item["quote"])))

    for item in plan["assertions"]:
        lines.append(
            "INSERT INTO knowledge.assertion "
            "(work_id, subject_ref, predicate_id, object_kind, object_ref, modality, truth_status, state) "
            "SELECT :'work_contract', %s, %s, %s, %s, %s, 'UNDECIDED', 'candidate' "
            "WHERE NOT EXISTS (SELECT 1 FROM knowledge.assertion WHERE subject_ref = %s "
            "AND predicate_id = %s AND object_kind = %s AND coalesce(object_ref, '') = %s "
            "AND modality = %s AND state IN ('candidate', 'accepted'));" % (
                _sql_lit(item["subject"]), _sql_lit(item["predicate"]), _sql_lit(item["object_kind"]),
                _sql_lit(item["object_ref"]), _sql_lit(item["modality"]),
                _sql_lit(item["subject"]), _sql_lit(item["predicate"]),
                _sql_lit(item["object_kind"]), _sql_lit(item["object_ref"]), _sql_lit(item["modality"])))

    for item in plan["evidence"]:
        span = span_by_key[item["span_key"]]
        lines.append(
            "INSERT INTO knowledge.evidence_assertion_link "
            "(evidence_id, assertion_id, support_scope, is_primary) "
            "SELECT e.evidence_id, a.assertion_id, 'quote', true "
            "FROM evidence.evidence e JOIN knowledge.assertion a "
            "ON a.subject_ref = %s AND a.predicate_id = %s AND a.object_kind = %s "
            "AND coalesce(a.object_ref, '') = %s AND a.modality = %s "
            "AND a.state IN ('candidate', 'accepted') "
            "WHERE e.version_id = :'version_id' "
            "AND e.span_id = (SELECT span_id FROM source.span WHERE version_id = :'version_id' "
            "AND start_offset = %s AND end_offset = %s ORDER BY span_id LIMIT 1) "
            "AND e.quote_hash = %s "
            "ON CONFLICT (evidence_id, assertion_id) DO NOTHING;" % (
                _sql_lit(item["subject"]), _sql_lit(item["predicate"]), _sql_lit(item["object_kind"]),
                _sql_lit(item["object_ref"]), _sql_lit(item["modality"]),
                span["start"], span["end"], _sql_lit(item["quote_hash"])))

    lines.append("COMMIT;")
    lines.append(
        "SELECT json_build_object('ok', true, 'work_id', :'work_contract', "
        "'document_id', :'doc_id', "
        "'version_id', :'version_id', 'version_contract', :'version_contract', "
        "'version_no', :version_no, 'chapters', %s, 'assertions', %s, "
        "'spans', %s, 'evidence', %s, 'entities', %s, 'content_policy', %s, "
        "'content_hash', %s)::text;" % (
            len(book["chapters"]), len(plan["assertions"]), len(plan["spans"]),
            len(plan["evidence"]), len(plan.get("entities", [])), _sql_lit(plan["content_policy"]), _sql_lit(plan["content_hash"])))
    return "\n".join(lines) + "\n"


def run_import(args) -> dict:
    book_path = Path(args.book_json)
    book = load_book(book_path)
    meta = {}
    meta_path = book_path.parent / "meta.json"
    if meta_path.is_file():
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            meta = {}
    meta = {
        "author": meta.get("author") or book.get("author") or "",
        "kind": meta.get("kind") or "",
        "source": meta.get("source_note") or book.get("source") or "",
        "import_schema": "p1",
    }
    plan = build_plan(book, Path(args.text_dir) if args.text_dir else None,
                      args.allow_missing_quotes, include_entities=not args.skip_entities)
    args.parent_version = _resolve_parent_contract(args, args.parent_version)
    state, status = _preflight(args, book, plan, args.parent_version)
    if status == "already_imported":
        active = state.get("active") or {}
        return {
            "ok": True, "status": "already_imported", "dry_run": bool(args.dry_run),
            "book_id": book["book_id"], "document_contract": (state.get("doc") or {}).get("contract_id"),
            "version_contract": active.get("contract_id"),
            "version_id": active.get("version_id"),
            "content_hash": plan["content_hash"],
            "chapters": len(book["chapters"]), "assertions": len(plan["assertions"]),
            "spans": len(plan["spans"]), "evidence": len(plan["evidence"]),
            "entities": len(plan.get("entities", [])),
            "content_policy": plan["content_policy"],
        }
    if args.dry_run:
        return {
            "ok": True, "status": "dry_run", "dry_run": True, "book_id": book["book_id"],
            "chapters": len(book["chapters"]), "assertions": len(plan["assertions"]),
            "spans": len(plan["spans"]), "evidence": len(plan["evidence"]),
            "entities": len(plan.get("entities", [])),
            "content_policy": plan["content_policy"], "content_hash": plan["content_hash"],
            "parent_version": args.parent_version,
        }
    sql = _version_sql(args, book, plan, state, args.parent_version, meta)
    raw = _run_sql(args, sql)
    try:
        result = json.loads(raw.splitlines()[-1])
    except (IndexError, json.JSONDecodeError) as exc:
        raise P1Error("import did not return a result: %s" % exc)
    result.update({"status": "imported", "dry_run": False, "book_id": book["book_id"],
                   "content_hash": plan["content_hash"],
                   "missing_quotes": len(plan["missing_quotes"]),
                   "parent_version": args.parent_version})
    return result


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="P1 import: book.json -> LoreGraph work/version")
    sub = parser.add_subparsers(dest="command", required=True)
    imp = sub.add_parser("import", help="import a book.json")
    imp.add_argument("--book-json", required=True)
    imp.add_argument("--text-dir", default=None,
                     help="directory with <chapter-no>.txt; omit for ref_only")
    imp.add_argument("--parent-version", default=None,
                     help="contract_id of the parent source version")
    imp.add_argument("--change-reason", default=None,
                     help="reason recorded on the source version (default: P1 import)")
    imp.add_argument("--allow-missing-quotes", action="store_true")
    imp.add_argument("--skip-entities", action="store_true", help="do not import candidate entities")
    imp.add_argument("--dry-run", action="store_true")
    imp.add_argument("--json", action="store_true")
    for name, default in (("host", DEFAULT_HOST), ("port", DEFAULT_PORT),
                          ("user", DEFAULT_USER), ("database", DEFAULT_DB)):
        imp.add_argument("--" + name, default=default)
    imp.add_argument("--psql", default=os.environ.get("LOREGRAPH_PSQL", DEFAULT_PSQL))
    imp.add_argument("--password", default=os.environ.get("PGPASSWORD"))
    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command != "import":
        parser.error("unknown command")
    try:
        result = run_import(args)
    except P1Error as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 2
    if args.json:
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    else:
        print("P1_IMPORT_%s book=%s chapters=%s assertions=%s spans=%s evidence=%s entities=%s" % (
            result["status"].upper(), result["book_id"], result["chapters"],
            result["assertions"], result["spans"], result["evidence"],
            result.get("entities", 0)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
