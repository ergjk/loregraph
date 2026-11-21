#!/usr/bin/env python3
"""Tests for library builder (quote extraction, no DB/model)."""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src", "loregraph"))

import build_book  # noqa: E402

EXTRACTED = {"chapters": [{"no": 1, "title": "开端",
                           "entities": [{"name": "林昭", "type": "person"}],
                           "assertions": [{"subject": "林昭", "predicate": "knows", "object": "苏晚",
                                           "modality": "world_fact"}]}]}
BODIES = {1: "这是开场。林昭走进教室，看见苏晚正在看书。两人互相点头。"}


class TestBuildBook(unittest.TestCase):
    def test_quote_contains_both_names(self):
        meta, book = build_book.build(EXTRACTED, BODIES, "demo", "演示书")
        a = book["chapters"][0]["assertions"][0]
        self.assertIn("quote", a)
        self.assertLessEqual(len(a["quote"]), build_book.QUOTE_LIMIT)
        self.assertIn("林昭", a["quote"])
        self.assertIn("苏晚", a["quote"])
        self.assertEqual(meta["entities"], 1)
        self.assertEqual(meta["assertions"], 1)

    def test_missing_anchor_gives_empty_quote(self):
        extracted = {"chapters": [{"no": 1, "title": "x", "entities": [],
                                   "assertions": [{"subject": "不存在甲", "predicate": "knows",
                                                   "object": "不存在乙", "modality": "world_fact"}]}]}
        _meta, book = build_book.build(extracted, {1: "无关文本。"}, "demo", "演示书")
        self.assertEqual(book["chapters"][0]["assertions"][0]["quote"], "")

    def test_book_shape(self):
        _meta, book = build_book.build(EXTRACTED, BODIES, "demo", "演示书")
        self.assertTrue(book["not_a_demo"])
        self.assertEqual(book["book_id"], "demo")
        self.assertIn("stats", book)
        self.assertIn("title", book["chapters"][0])


if __name__ == "__main__":
    unittest.main()
