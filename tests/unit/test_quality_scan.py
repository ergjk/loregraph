import pathlib
import sys
import unittest

SRC = pathlib.Path(__file__).resolve().parents[2] / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from loregraph.quality_scan import critical_issues, warning_issues  # noqa: E402


class QualityScanTests(unittest.TestCase):
    def test_clean_metrics(self) -> None:
        metrics = {
            "duplicate_active_versions": 0,
            "missing_contract_ids": 0,
            "evidence_invalid": 0,
            "alignments_invalid": 0,
            "orphan_assertions": 0,
            "orphan_evidence": 0,
            "versions_ref_only": 0,
            "assertions_subject_unresolved": 0,
            "assertions_object_unresolved": 0,
            "duplicate_entity_names": 0,
        }
        self.assertEqual(critical_issues(metrics), [])
        self.assertEqual(warning_issues(metrics), [])

    def test_critical_and_warnings(self) -> None:
        metrics = {
            "duplicate_active_versions": 1,
            "missing_contract_ids": 2,
            "evidence_invalid": 3,
            "alignments_invalid": 4,
            "orphan_assertions": 5,
            "orphan_evidence": 6,
            "versions_ref_only": 7,
            "assertions_subject_unresolved": 8,
            "assertions_object_unresolved": 9,
            "duplicate_entity_names": 10,
        }
        self.assertEqual(len(critical_issues(metrics)), 4)
        self.assertEqual(len(warning_issues(metrics)), 6)
        self.assertIn("duplicate active versions: 1", critical_issues(metrics)[0])
        self.assertIn("assertions without evidence links: 5", warning_issues(metrics)[0])


if __name__ == "__main__":
    unittest.main()
