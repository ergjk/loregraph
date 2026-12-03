import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "harness"))
import check_file_hashes as cfh  # noqa: E402


def row(number: int, path: str, digest: str) -> str:
    return f"| {number} | `{path}` | demo | `docs/` | 同 | ready | SHA256 `{digest}`（1 B / 1 行） |"


class CheckFileHashesTests(unittest.TestCase):
    def test_detects_and_rewrites_stale_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.txt").write_text("hello", encoding="utf-8")
            actual = hashlib.sha256(b"hello").hexdigest().upper()
            text = "\n".join([row(1, "a.txt", "A" * 64), row(2, "missing.txt", "B" * 64)]) + "\n"
            mismatches, missing = cfh.inspect(root, text)
            self.assertEqual([m["number"] for m in mismatches], [1])
            self.assertEqual([m["number"] for m in missing], [2])
            updated = cfh.rewrite(text, {1: actual})
            self.assertIn(f"SHA256 `{actual}`", updated)
            self.assertNotIn("A" * 64, updated)
            self.assertTrue(updated.endswith("\n"))

    def test_rewrite_preserves_crlf(self):
        text = row(1, "a.txt", "A" * 64) + "\r\n"
        updated = cfh.rewrite(text, {1: "C" * 64})
        self.assertIn("\r\n", updated)
        self.assertNotIn("\n\n", updated.replace("\r\n", "\n"))

    def test_check_and_update_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.txt").write_text("hello", encoding="utf-8")
            map_path = root / "FILE_MAP.md"
            map_path.write_text(row(1, "a.txt", "A" * 64) + "\n", encoding="utf-8")
            self.assertEqual(cfh.main(["--check", "--map", str(map_path), "--root", str(root)]), 1)
            self.assertEqual(cfh.main(["--update", "--map", str(map_path), "--root", str(root)]), 0)
            self.assertEqual(cfh.main(["--check", "--map", str(map_path), "--root", str(root)]), 0)


if __name__ == "__main__":
    unittest.main()
