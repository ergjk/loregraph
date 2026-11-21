#!/usr/bin/env python3
"""Unit tests for pure functions (stdlib unittest; no DB)."""
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src", "loregraph"))

import config  # noqa: E402
import eval as eval_mod  # noqa: E402
import model_extract  # noqa: E402
import pipeline  # noqa: E402


class TestConfig(unittest.TestCase):
    def test_db_config_defaults(self):
        cfg = config.db_config({})
        self.assertEqual(cfg["PGHOST"], "127.0.0.1")
        self.assertEqual(cfg["PGPORT"], "55432")
        self.assertEqual(cfg["PGUSER"], "loregraph")

    def test_db_config_cli_overrides(self):
        cfg = config.db_config({"database": "mydb", "host": "h", "port": 123, "user": "u"})
        self.assertEqual(cfg["PGDATABASE"], "mydb")
        self.assertEqual(cfg["PGPORT"], "123")
        self.assertEqual(cfg["PGHOST"], "h")

    def test_mask_never_leaks(self):
        self.assertEqual(config.mask("secret-value"), "***")
        self.assertEqual(config.mask(""), "<empty>")


class TestPipeline(unittest.TestCase):
    def test_parse_sample(self):
        text = "CHAPTER: 章一\nCHARACTER: 甲, 乙\n段落一\n\n段落二\n"
        chapters, chars = pipeline.parse_sample(text)
        self.assertEqual(len(chapters), 1)
        self.assertEqual(chapters[0]["title"], "章一")
        self.assertEqual(chars, ["甲", "乙"])

    def test_q_escapes_quotes(self):
        self.assertEqual(pipeline.q("O'Reilly"), "'O''Reilly'")


class TestEval(unittest.TestCase):
    def test_collect_and_pr(self):
        extraction = {"chapters": [{"entities": [{"name": "A"}], "assertions": [{"subject": "A", "object": "B"}]}]}
        ents, triples = eval_mod.collect(extraction, 1)
        self.assertEqual(ents, {"a"})
        self.assertEqual(triples, {("a", "b")})
        result = eval_mod.pr({"a", "c"}, {"a", "b"})
        self.assertEqual(result["hits"], 1)
        self.assertEqual(result["precision"], 0.5)


class TestModelExtract(unittest.TestCase):
    def test_parse_json_fenced(self):
        raw = "```json\n{\"entities\": [], \"events\": [], \"assertions\": []}\n```"
        data = model_extract.parse_json(raw)
        self.assertEqual(data["entities"], [])

    def test_parse_json_no_object(self):
        with self.assertRaises(ValueError):
            model_extract.parse_json("no json here")

    def test_ensure_list(self):
        self.assertEqual(model_extract.ensure_list({"entities": [{"name": "x"}, "bad"]}, "entities"), [{"name": "x"}])
        self.assertEqual(model_extract.ensure_list({"entities": "bad"}, "entities"), [])


if __name__ == "__main__":
    unittest.main()
