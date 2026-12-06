#!/usr/bin/env python3
"""P1 importer tests (stdlib only; no database, no network)."""
import os
import shutil
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src", "loregraph"))

import p1_import  # noqa: E402

FIXTURES = os.path.join(ROOT, "tests", "fixtures", "p1_mini")


class TestP1Import(unittest.TestCase):
    def setUp(self):
        self.book_path = os.path.join(FIXTURES, "book.json")
        self.book = p1_import.load_book(self.book_path)

    def test_load_book(self):
        self.assertEqual(self.book["book_id"], "p1_mini")
        self.assertEqual(len(self.book["chapters"]), 2)
        self.assertEqual(sum(len(c.get("assertions") or []) for c in self.book["chapters"]), 4)

    def test_text_plan_offsets_and_evidence(self):
        plan = p1_import.build_plan(
            self.book, os.path.join(FIXTURES, "text"), allow_missing_quotes=False)
        self.assertEqual(plan["content_policy"], "stored_authorized")
        self.assertEqual(len(plan["spans"]), 4)
        self.assertEqual(len(plan["evidence"]), 4)
        spans = {s["span_key"]: s for s in plan["spans"]}
        for item in plan["evidence"]:
            span = spans[item["span_key"]]
            self.assertEqual(plan["content"][span["start"]:span["end"]], item["quote"])
            self.assertEqual(item["quote_hash"], p1_import._sha256_text(item["quote"]))

    def test_entities_are_deduplicated_candidates(self):
        plan = p1_import.build_plan(self.book, None, False)
        self.assertEqual(len(plan["entities"]), 5)
        names = {e["name"] for e in plan["entities"]}
        self.assertIn("林舟", names)
        self.assertEqual(sum(1 for e in plan["entities"] if e["name"] == "林舟"), 1)
        self.assertTrue(all(e["type"] in p1_import.ENTITY_TYPES for e in plan["entities"]))

    def test_skip_entities(self):
        plan = p1_import.build_plan(self.book, None, False, include_entities=False)
        self.assertEqual(plan["entities"], [])

    def test_ref_only_plan_has_no_quotes(self):
        plan = p1_import.build_plan(self.book, None, allow_missing_quotes=False)
        self.assertEqual(plan["content_policy"], "ref_only")
        self.assertIsNone(plan["content"])
        self.assertEqual(plan["spans"], [])
        self.assertEqual(plan["evidence"], [])
        self.assertTrue(plan["content_hash"].startswith("sha256:"))

    def test_missing_quote_is_rejected_or_recorded(self):
        quote = self.book["chapters"][1]["assertions"][0]["quote"]
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("1.txt", "2.txt"):
                shutil.copy(os.path.join(FIXTURES, "text", name), os.path.join(tmp, name))
            path = os.path.join(tmp, "2.txt")
            with open(path, "r", encoding="utf-8") as handle:
                text = handle.read()
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(text.replace(quote, "不存在的句子"))
            with self.assertRaises(p1_import.P1Error):
                p1_import.build_plan(self.book, tmp, allow_missing_quotes=False)
            plan = p1_import.build_plan(self.book, tmp, allow_missing_quotes=True)
            self.assertEqual(len(plan["missing_quotes"]), 1)
            self.assertEqual(len(plan["evidence"]), 3)

    def test_v2_changes_hash_but_keeps_quotes(self):
        v1 = p1_import.build_plan(self.book, os.path.join(FIXTURES, "text"), False)
        v2 = p1_import.build_plan(self.book, os.path.join(FIXTURES, "text_v2"), False)
        self.assertNotEqual(v1["content_hash"], v2["content_hash"])
        self.assertTrue(v2["content"].endswith("风从塔顶吹下来。"))
        self.assertEqual(len(v2["evidence"]), 4)

    def test_version_sql_uses_change_reason_and_span_subquery(self):
        plan = p1_import.build_plan(self.book, os.path.join(FIXTURES, "text"), False)
        state = {"novel": {"contract_id": "wrk_x"}, "doc": {"contract_id": "doc_x"}}
        args = SimpleNamespace(change_reason="a reason")
        sql = p1_import._version_sql(args, self.book, plan, state, "ver_parent", {})
        self.assertIn("a reason", sql)
        self.assertIn("SET status = 'superseded'", sql)
        self.assertNotIn(":'span_id'", sql)
        self.assertIn("contract.make_id('ver'", sql)

    def test_version_sql_inserts_candidate_entities(self):
        plan = p1_import.build_plan(self.book, os.path.join(FIXTURES, "text"), False)
        state = {"novel": {"contract_id": "wrk_x"}, "doc": {"contract_id": "doc_x"}}
        args = SimpleNamespace(change_reason="a reason")
        sql = p1_import._version_sql(args, self.book, plan, state, None, {})
        self.assertIn("INSERT INTO knowledge.entity", sql)
        self.assertIn("'candidate'", sql)

    def test_parent_version_adds_chapter_alignment(self):
        plan = p1_import.build_plan(self.book, os.path.join(FIXTURES, "text"), False)
        state = {"novel": {"contract_id": "wrk_x"}, "doc": {"contract_id": "doc_x"}}
        args = SimpleNamespace(change_reason="a reason")
        sql = p1_import._version_sql(args, self.book, plan, state, "ver_parent", {})
        self.assertIn("source.version_alignment", sql)
        self.assertIn("chapter-order-v1", sql)
        self.assertIn("n.order_index = p.order_index", sql)

    def test_root_version_has_no_alignment(self):
        plan = p1_import.build_plan(self.book, os.path.join(FIXTURES, "text"), False)
        state = {"novel": {"contract_id": "wrk_x"}, "doc": {"contract_id": "doc_x"}}
        args = SimpleNamespace(change_reason="a reason")
        sql = p1_import._version_sql(args, self.book, plan, state, None, {})
        self.assertNotIn("source.version_alignment", sql)

    def test_parent_document_check_rejects_missing_document(self):
        state = {"novel": {"contract_id": "wrk_x"}, "doc": None}
        parent = {"document_id": "doc-a", "contract_id": "ver_a"}
        with self.assertRaises(p1_import.P1Error):
            p1_import._assert_parent_document(state, parent)

    def test_parent_document_check_rejects_other_document(self):
        state = {"novel": {"contract_id": "wrk_x"}, "doc": {"document_id": "doc-a"}}
        parent = {"document_id": "doc-b", "contract_id": "ver_b"}
        with self.assertRaises(p1_import.P1Error):
            p1_import._assert_parent_document(state, parent)

    def test_parent_document_check_accepts_same_document(self):
        state = {"novel": {"contract_id": "wrk_x"}, "doc": {"document_id": "doc-a"}}
        parent = {"document_id": "doc-a", "contract_id": "ver_a"}
        p1_import._assert_parent_document(state, parent)

    def test_resolve_parent_uuid(self):
        args = SimpleNamespace()
        with mock.patch.object(p1_import, "_query_json", return_value={"contract_id": "ver_x"}):
            got = p1_import._resolve_parent_contract(
                args, "11111111-2222-3333-4444-555555555555")
        self.assertEqual(got, "ver_x")

    def test_resolve_parent_contract_passthrough(self):
        args = SimpleNamespace()
        with mock.patch.object(p1_import, "_query_json") as query:
            got = p1_import._resolve_parent_contract(args, "ver_x")
        self.assertEqual(got, "ver_x")
        query.assert_not_called()

    def test_resolve_parent_uuid_missing(self):
        args = SimpleNamespace()
        with mock.patch.object(p1_import, "_query_json", return_value=None):
            with self.assertRaises(p1_import.P1Error):
                p1_import._resolve_parent_contract(
                    args, "11111111-2222-3333-4444-555555555555")


if __name__ == "__main__":
    unittest.main()
