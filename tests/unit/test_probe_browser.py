#!/usr/bin/env python3
"""Unit tests for the P-01 book browser generator (no DB/network)."""
import json
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src", "loregraph"))

import probe_browser  # noqa: E402

BOOK = {
    "node": "P-01", "not_a_demo": True, "chapters_total": 2, "chapters_saved": 2,
    "chapters": [
        {"no": 1, "title": "开端", "entities": [{"name": "林昭", "type": "person"}, {"name": "星澜学院", "type": "org"}],
         "events": [{"summary": "入学"}],
         "assertions": [{"subject": "林昭", "predicate": "located_at", "object": "星澜学院", "modality": "world_fact"}]},
        {"no": 2, "title": "第二天", "entities": [{"name": "林昭", "type": "person"}],
         "assertions": [{"subject": "林昭", "predicate": "knows", "object": "苏晚", "modality": "world_fact"}]},
    ],
}


class TestBrowser(unittest.TestCase):
    def test_build_aggregates(self):
        data = probe_browser.build(BOOK)
        self.assertEqual(data["stats"]["entities"], 3)   # 林昭/星澜学院/苏晚
        self.assertEqual(data["stats"]["assertions"], 2)
        self.assertEqual(len(data["graph"]["edges"]), 2)
        self.assertEqual(data["chapters"][0]["no"], 1)

    def test_render_embedded_and_offline(self):
        page = probe_browser.render(probe_browser.build(BOOK))
        self.assertIn("P-01", page)
        self.assertIn("NOT A DEMO / NOT A RELEASE", page)
        self.assertIn("林昭", page)
        self.assertNotIn("http://", page)
        self.assertNotIn("https://", page)

    def test_html_script_escape(self):
        book = json.loads(json.dumps(BOOK))
        book["chapters"][0]["entities"][0]["name"] = "</script><img src=x>"
        page = probe_browser.render(probe_browser.build(book))
        self.assertNotIn("</script><img", page)
        self.assertIn("<\\/script>", page)

    def test_main_writes_file(self):
        d = tempfile.mkdtemp()
        bp = os.path.join(d, "book.json")
        with open(bp, "w", encoding="utf-8") as fh:
            json.dump(BOOK, fh, ensure_ascii=False)
        out = os.path.join(d, "browse", "index.html")
        self.assertEqual(probe_browser.main(["--book", bp, "--out", out]), 0)
        self.assertTrue(os.path.exists(out))
        page = open(out, encoding="utf-8").read()
        self.assertIn("林昭", page)


if __name__ == "__main__":
    unittest.main()
