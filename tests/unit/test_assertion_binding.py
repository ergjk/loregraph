import pathlib
import sys
import unittest

SRC = pathlib.Path(__file__).resolve().parents[2] / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from loregraph.assertion_binding import analyze  # noqa: E402


def row(**overrides):
    base = {
        "assertion_id": "a1",
        "state": "candidate",
        "subject_ref": "S",
        "object_kind": "literal",
        "object_ref": "v",
        "evidence_count": 1,
        "valid_evidence_count": 1,
        "work_ids": ["w1"],
        "subject_matches": 1,
        "object_matches": 0,
    }
    base.update(overrides)
    return base


class AnalyzeTests(unittest.TestCase):
    def test_fully_bound_literal(self) -> None:
        out = analyze([row()])
        self.assertEqual(out["counts"]["fully_bound"], 1)
        self.assertEqual(out["blockers"], {})

    def test_missing_subject_and_entity_object(self) -> None:
        out = analyze([row(subject_matches=0, object_kind="entity", object_matches=0)])
        self.assertEqual(out["counts"]["fully_bound"], 0)
        self.assertEqual(out["counts"]["subject_missing"], 1)
        self.assertEqual(out["counts"]["object_missing"], 1)

    def test_multi_work_and_ambiguous(self) -> None:
        out = analyze([row(work_ids=["w1", "w2"], subject_matches=2, object_kind="entity", object_matches=2)])
        self.assertEqual(out["counts"]["multi_work"], 1)
        self.assertEqual(out["counts"]["subject_ambiguous"], 1)
        self.assertEqual(out["counts"]["object_ambiguous"], 1)
        self.assertIn("multiple_works", out["blockers"])

    def test_empty_literal_is_blocked(self) -> None:
        out = analyze([row(object_ref="   ")])
        self.assertEqual(out["counts"]["object_missing"], 1)
        self.assertEqual(out["counts"]["fully_bound"], 0)
        self.assertIn("object_missing", out["blockers"])

    def test_event_object_reason_is_specific(self) -> None:
        out = analyze([row(object_kind="event", object_ref='{"x":1}')])
        self.assertEqual(out["counts"]["object_missing"], 1)
        self.assertIn("object_event_unsupported", out["blockers"])

    def test_no_evidence(self) -> None:
        out = analyze([row(evidence_count=0, valid_evidence_count=0, work_ids=[])])
        self.assertEqual(out["counts"]["no_work"], 1)
        self.assertEqual(out["counts"]["with_evidence"], 0)

    def test_pending_evidence_blocks_binding(self) -> None:
        out = analyze([row(valid_evidence_count=0)], with_details=True)
        self.assertEqual(out["counts"]["fully_bound"], 0)
        self.assertIn("no_valid_evidence", out["blockers"])
        self.assertIn("no_valid_evidence", out["details"][0]["reasons"])

    def test_details_only_for_blocked_rows(self) -> None:
        out = analyze([row(), row(assertion_id="a2", subject_matches=0)], with_details=True)
        self.assertEqual(len(out["details"]), 1)
        self.assertEqual(out["details"][0]["assertion_id"], "a2")
        self.assertIn("subject_missing", out["details"][0]["reasons"])

    def test_unapproved_subject_is_blocked(self) -> None:
        out = analyze([row(subject_matches=1, subject_accepted=0)], with_details=True)
        self.assertEqual(out["counts"]["fully_bound"], 0)
        self.assertEqual(out["counts"]["subject_unapproved"], 1)
        self.assertIn("subject_unapproved", out["blockers"])
        self.assertIn("subject_unapproved", out["details"][0]["reasons"])

    def test_unapproved_entity_object_is_blocked(self) -> None:
        out = analyze([row(object_kind="entity", object_matches=1, object_accepted=0)])
        self.assertEqual(out["counts"]["fully_bound"], 0)
        self.assertEqual(out["counts"]["object_unapproved"], 1)
        self.assertIn("object_unapproved", out["blockers"])

    def test_one_accepted_entity_binds(self) -> None:
        out = analyze([row(subject_matches=2, subject_accepted=1, object_kind="entity", object_matches=1, object_accepted=1)])
        self.assertEqual(out["counts"]["fully_bound"], 1)
        self.assertEqual(out["counts"]["subject_ambiguous"], 0)


    def test_no_details_by_default(self) -> None:
        out = analyze([row(subject_matches=0)])
        self.assertNotIn("details", out)


if __name__ == "__main__":
    unittest.main()
