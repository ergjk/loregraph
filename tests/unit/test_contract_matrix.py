#!/usr/bin/env python3
"""Keep the human contract matrix in sync with the schema/export surface."""
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src", "loregraph"))

import contract  # noqa: E402
import contract_export  # noqa: E402

MATRIX = os.path.join(ROOT, "docs", "contracts", "CONTRACT_TEST_MATRIX.md")


class TestContractMatrix(unittest.TestCase):
    def setUp(self):
        with open(MATRIX, "r", encoding="utf-8") as handle:
            self.text = handle.read()

    def test_every_object_type_has_a_matrix_row(self):
        rows = set(re.findall(r"^\|\s*`([A-Za-z]+)`\s*\|", self.text, re.MULTILINE))
        self.assertEqual(rows, set(contract.PREFIX_BY_TYPE))

    def test_export_surface_matches_coverage(self):
        exported = {name for name, _ in contract_export._QUERIES}
        coverage = contract_export.coverage()
        self.assertEqual(set(coverage["supported"]), exported)
        self.assertEqual(set(coverage["unsupported"]) | exported, set(contract.PREFIX_BY_TYPE))
        self.assertTrue(exported)


if __name__ == "__main__":
    unittest.main()
