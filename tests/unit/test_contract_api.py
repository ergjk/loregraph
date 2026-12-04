import json
import pathlib
import sys
import tempfile
import unittest

SRC = pathlib.Path(__file__).resolve().parents[2] / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import loregraph.contract_api as contract_api  # noqa: E402

from loregraph.contract_api import (  # noqa: E402
    decode_cursor,
    encode_cursor,
    find_object,
    metric_path,
    page_objects,
    read_token_file,
)


def env(object_type: str, object_id: str) -> dict:
    return {
        "contract_version": "1.0.0",
        "object_type": object_type,
        "object": {"id": object_id},
    }


class CursorTests(unittest.TestCase):
    def test_cursor_roundtrip(self) -> None:
        cursor = encode_cursor("Evidence", "evd_abc")
        self.assertEqual(decode_cursor(cursor), ("Evidence", "evd_abc"))
        self.assertNotIn("=", cursor)

    def test_invalid_cursor(self) -> None:
        for value in ("", "!!!", "bm9wZQ", "a" * 600):
            with self.assertRaises(ValueError, msg=value[:20]):
                decode_cursor(value)


class PageTests(unittest.TestCase):
    def setUp(self) -> None:
        self.rows = [
            env("Work", "wrk_b"),
            env("Work", "wrk_a"),
            env("Evidence", "evd_b"),
            env("Evidence", "evd_a"),
            env("Document", "doc_a"),
        ]

    def test_stable_order_and_type_filter(self) -> None:
        page, cursor = page_objects(self.rows, "Work", 1, None)
        self.assertEqual([e["object"]["id"] for e in page], ["wrk_a"])
        self.assertIsNotNone(cursor)
        page2, cursor2 = page_objects(self.rows, "Work", 1, cursor)
        self.assertEqual([e["object"]["id"] for e in page2], ["wrk_b"])
        self.assertIsNone(cursor2)

    def test_cursor_across_types(self) -> None:
        page1, cursor = page_objects(self.rows, None, 2, None)
        self.assertEqual(
            [(e["object_type"], e["object"]["id"]) for e in page1],
            [("Document", "doc_a"), ("Evidence", "evd_a")],
        )
        page2, _ = page_objects(self.rows, None, 2, cursor)
        self.assertEqual(
            [(e["object_type"], e["object"]["id"]) for e in page2],
            [("Evidence", "evd_b"), ("Work", "wrk_a")],
        )

    def test_limit_bounds(self) -> None:
        with self.assertRaises(ValueError):
            page_objects(self.rows, None, 0)
        with self.assertRaises(ValueError):
            page_objects(self.rows, None, 201)

    def test_find_object(self) -> None:
        self.assertEqual(find_object(self.rows, "evd_b")["object_type"], "Evidence")
        self.assertIsNone(find_object(self.rows, "nope"))


class TokenFileTests(unittest.TestCase):
    def test_reads_first_line(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "token.txt"
            path.write_text("secret-token\nignored\n", encoding="utf-8")
            self.assertEqual(read_token_file(path), "secret-token")

    def test_empty_file_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "token.txt"
            path.write_text("\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_token_file(path)

    def test_missing_file_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            read_token_file(pathlib.Path(tempfile.gettempdir()) / "no-such-loregraph-token")

    def test_empty_token_is_rejected(self):
        import contextlib
        import io
        err = io.StringIO()
        with contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as ctx:
            contract_api.main(["--token", "   ", "--database", "x"])
        self.assertEqual(ctx.exception.code, 2)
        self.assertIn("non-empty", err.getvalue())
    def test_non_ascii_token_is_rejected(self):
        import contextlib
        import io
        err = io.StringIO()
        with contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as ctx:
            contract_api.main(["--token", "令牌", "--database", "x"])
        self.assertEqual(ctx.exception.code, 2)
        self.assertIn("ASCII", err.getvalue())
    def test_metric_path_bounds_object_details(self):
        self.assertEqual(metric_path("/objects/evd_1"), "/objects/:id")
        self.assertEqual(metric_path("/objects/evd_1/extra"), "/other")
        self.assertEqual(metric_path("/quality"), "/quality")
        self.assertEqual(metric_path("/nope"), "/other")

if __name__ == "__main__":
    unittest.main()
