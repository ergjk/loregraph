import pathlib
import sys
import unittest

SRC = pathlib.Path(__file__).resolve().parents[2] / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from loregraph.quality_scan import critical_issues, gate_status, warning_issues  # noqa: E402


class QualityScanTests(unittest.TestCase):
    def test_clean_metrics(self) -> None:
        metrics = {
            "duplicate_active_versions": 0,
            "missing_contract_ids": 0,
            "evidence_invalid": 0,
            "alignments_invalid": 0,
            "accepted_assertions_without_valid_evidence": 0,
            "orphan_assertions": 0,
            "orphan_evidence": 0,
            "versions_ref_only": 0,
            "assertions_subject_unresolved": 0,
            "assertions_object_unresolved": 0,
            "duplicate_entity_names": 0,
            "cross_type_duplicate_entity_names": 0,
        }
        self.assertEqual(critical_issues(metrics), [])
        self.assertEqual(warning_issues(metrics), [])

    def test_critical_and_warnings(self) -> None:
        metrics = {
            "duplicate_active_versions": 1,
            "missing_contract_ids": 2,
            "evidence_invalid": 3,
            "alignments_invalid": 4,
            "accepted_assertions_without_valid_evidence": 1,
            "orphan_assertions": 5,
            "orphan_evidence": 6,
            "versions_ref_only": 7,
            "assertions_subject_unresolved": 8,
            "assertions_object_unresolved": 9,
            "duplicate_entity_names": 10,
            "cross_type_duplicate_entity_names": 2,
        }
        self.assertEqual(len(critical_issues(metrics)), 5)
        self.assertEqual(len(warning_issues(metrics)), 7)
        self.assertIn("duplicate active versions: 1", critical_issues(metrics)[0])
        self.assertIn("accepted assertions without valid evidence: 1", critical_issues(metrics)[-1])
        self.assertIn("assertions without evidence links: 5", warning_issues(metrics)[0])

    def test_empty_entity_table_is_warning(self) -> None:
        metrics = {"assertions_total": 4, "entities_total": 0}
        self.assertIn("entity table is empty", warning_issues(metrics)[0])
        metrics["entities_total"] = 2
        self.assertEqual(warning_issues(metrics), [])

    def test_gate_status(self) -> None:
        clean = {"critical": [], "warnings": []}
        warn = {"critical": [], "warnings": ["w1", "w2"]}
        crit = {"critical": ["c1"], "warnings": []}
        self.assertEqual(gate_status(clean), 0)
        self.assertEqual(gate_status(warn), 0)
        self.assertEqual(gate_status(warn, strict=True), 1)
        self.assertEqual(gate_status(warn, max_warnings=1), 1)
        self.assertEqual(gate_status(warn, max_warnings=2), 0)
        self.assertEqual(gate_status(crit, max_warnings=99), 1)


if __name__ == "__main__":
    unittest.main()
