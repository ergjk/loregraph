#!/usr/bin/env python3
"""Unit tests for the P-01 probe dashboard generator (no DB/network)."""
import json
import os
import re
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src", "loregraph"))

import probe_dashboard  # noqa: E402

SUMMARY = {
    "node": "P-01", "not_a_demo": True, "status": "DONE", "chapters_total": 3,
    "model_calls": 3, "tokens": {"prompt": 100, "completion": 50, "total": 150},
    "elapsed_sec": 60.0, "entities_total": 5, "assertions_total": 7, "evidence_total": 3,
}
STATS = {
    "chapters_productive": 2, "predicates": {"knows": 5, "is_a": 2},
    "modalities": {"world_fact": 6, "reader_claim": 1},
    "entity_types": {"person": 3, "item": 2},
    "failures": [{"chapter": 3, "reason": "empty-body", "note": "测试"}],
    "budget_tokens": 1000, "db_size_mb": 1.2, "query_ms": 1.0,
    "per_chapter_assertions": {"min": 1, "max": 4, "avg": 2.5},
    "run_id": "test-run", "events": 2, "workers": 4, "batch_size": 8,
}


class TestDashboard(unittest.TestCase):
    def _evidence(self, summary=None, stats=None):
        d = tempfile.mkdtemp()
        with open(os.path.join(d, "summary.json"), "w", encoding="utf-8") as fh:
            json.dump(summary or SUMMARY, fh, ensure_ascii=False)
        with open(os.path.join(d, "stats.json"), "w", encoding="utf-8") as fh:
            json.dump(stats or STATS, fh, ensure_ascii=False)
        return d

    def test_render_contains_kpis_and_no_external_assets(self):
        html_text = probe_dashboard.render(SUMMARY, STATS)
        self.assertIn("<!doctype html>", html_text)
        self.assertIn("</html>", html_text)
        self.assertIn("NOT A DEMO / NOT A RELEASE", html_text)
        self.assertIn("3", html_text)       # chapters
        self.assertIn("150", html_text)     # tokens total
        self.assertIn("15.0%", html_text)   # budget 150/1000
        # no external assets (only relative evidence links are allowed)
        self.assertIsNone(re.search(r'(src|href)\s*=\s*["\']https?://', html_text))

    def test_html_escaping(self):
        stats = dict(STATS)
        stats["entity_types"] = {"<script>": 1}
        html_text = probe_dashboard.render(SUMMARY, stats)
        self.assertNotIn("<script>", html_text)
        self.assertIn("&lt;script&gt;", html_text)

    def test_missing_keys_fail_closed(self):
        with self.assertRaises(ValueError):
            probe_dashboard.render({}, STATS)
        with self.assertRaises(ValueError):
            probe_dashboard.render(SUMMARY, {})

    def test_main_writes_deterministic_file(self):
        d = self._evidence()
        out = os.path.join(d, "index.html")
        self.assertEqual(probe_dashboard.main(["--evidence-dir", d, "--out", out]), 0)
        with open(out, "rb") as fh:
            first = fh.read()
        self.assertEqual(probe_dashboard.main(["--evidence-dir", d, "--out", out]), 0)
        with open(out, "rb") as fh:
            second = fh.read()
        self.assertEqual(first, second)
        self.assertIn(b"P-01", first)


if __name__ == "__main__":
    unittest.main()
