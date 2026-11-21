#!/usr/bin/env python3
"""Tests for stdlib multi-book server (no model/network)."""
import json
import os
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src", "loregraph"))

import book_web  # noqa: E402

BOOK = {"node": "P-01", "not_a_demo": True, "book_id": "demo", "title": "演示书", "chapters_total": 1,
        "chapters": [{"no": 1, "title": "开端", "entities": [{"name": "林昭", "type": "person"}],
                      "events": [], "assertions": [{"subject": "林昭", "predicate": "knows", "object": "苏晚",
                                                     "modality": "world_fact", "quote": "林昭认识苏晚。", "chapter": 1}]}],
        "stats": {"entities": 1, "assertions": 1}}
META = {"id": "demo", "title": "演示书", "author": "测试", "chapters": 1, "entities": 1, "assertions": 1}


class TestBookWeb(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        book_dir = os.path.join(cls.tmp, "demo")
        os.makedirs(book_dir)
        with open(os.path.join(book_dir, "meta.json"), "w", encoding="utf-8") as fh:
            json.dump(META, fh, ensure_ascii=False)
        with open(os.path.join(book_dir, "book.json"), "w", encoding="utf-8") as fh:
            json.dump(BOOK, fh, ensure_ascii=False)
        cls.server, _lib = book_web.make_server(cls.tmp, 0)
        cls.port = cls.server.server_port
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def get(self, path):
        return urllib.request.urlopen("http://127.0.0.1:%d%s" % (self.port, path), timeout=5)

    def test_health(self):
        data = json.loads(self.get("/api/health").read())
        self.assertTrue(data["ok"])

    def test_books_list(self):
        data = json.loads(self.get("/api/books").read())
        self.assertEqual(data["books"][0]["id"], "demo")

    def test_book_detail(self):
        data = json.loads(self.get("/api/books/demo").read())
        self.assertEqual(data["meta"]["title"], "演示书")
        self.assertEqual(data["book"]["chapters"][0]["assertions"][0]["quote"], "林昭认识苏晚。")

    def test_static_index_and_js(self):
        html = self.get("/").read().decode("utf-8")
        self.assertIn("LoreGraph 书库浏览", html)
        js = self.get("/app.js").read().decode("utf-8")
        self.assertIn("openBook", js)
        self.assertNotIn("http://", js)

    def test_unknown_book_404(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self.get("/api/books/nope")
        self.assertEqual(ctx.exception.code, 404)

    def test_traversal_404(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self.get("/../etc/passwd")
        self.assertEqual(ctx.exception.code, 404)

    def test_invalid_id_rejected(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self.get("/api/books/UPPER")
        self.assertEqual(ctx.exception.code, 404)


if __name__ == "__main__":
    unittest.main()
