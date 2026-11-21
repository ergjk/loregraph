#!/usr/bin/env python3
"""Unit tests for full-book probe parser (no DB/model)."""
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src", "loregraph"))

import fullbook_probe  # noqa: E402


class TestParseBook(unittest.TestCase):
    def _write(self, text):
        fh = tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".txt", delete=False)
        fh.write(text)
        fh.close()
        return fh.name

    def test_normal_chapters(self):
        path = self._write("第1章 开端\n\n第一段\n第二段\n\n第2章 继续\n\n第三段\n")
        chapters = fullbook_probe.parse_book([path])
        self.assertEqual([c["no"] for c in chapters], [1, 2])
        self.assertEqual(chapters[0]["title"], "开端")
        self.assertEqual(chapters[0]["paragraphs"], ["第一段", "第二段"])

    def test_inline_body_after_fullwidth_gap(self):
        path = self._write("第123章 标题　　正文第一句　　正文第二句\n")
        chapters = fullbook_probe.parse_book([path])
        self.assertEqual(len(chapters), 1)
        self.assertEqual(chapters[0]["title"], "标题")
        self.assertEqual(len(chapters[0]["paragraphs"]), 1)
        self.assertIn("正文第一句", chapters[0]["paragraphs"][0])

    def test_duplicate_chapter_keeps_longer(self):
        path = self._write("第5章 短\n\n短正文\n第5章 长标题\n\n长正文一\n长正文二\n")
        chapters = fullbook_probe.parse_book([path])
        self.assertEqual(len(chapters), 1)
        self.assertEqual(chapters[0]["title"], "长标题")
        self.assertEqual(len(chapters[0]["paragraphs"]), 2)

    def test_chapter_number_filter(self):
        path = self._write("第1章 A\n\n甲\n第2章 B\n\n乙\n")
        chapters = fullbook_probe.parse_book([path])
        self.assertEqual(len(chapters), 2)


if __name__ == "__main__":
    unittest.main()
