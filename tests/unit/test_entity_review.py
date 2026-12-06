"""Unit tests for entity_review (read-only review queue)."""
import sys
import unittest
from pathlib import Path

SRC = Path(__file__).resolve().parents[2] / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from loregraph.entity_review import SQL, filter_rows, needs_review, page_rows, reason_counts, review_rows


class EntityReviewTests(unittest.TestCase):
    def test_reasons(self):
        self.assertEqual(needs_review({"subject_entity_id": None, "object_kind": "literal"}), ["subject_unresolved"])
        self.assertEqual(needs_review({"subject_entity_id": "e1", "subject_accepted": 1, "object_kind": "entity", "object_entity_id": None}), ["object_unresolved"])
        self.assertEqual(needs_review({"subject_entity_id": "e1", "subject_accepted": 1, "object_kind": "entity", "object_entity_id": "e2", "object_accepted": 1}), [])
        self.assertEqual(needs_review({"subject_entity_id": "e1", "subject_matches": 2, "subject_accepted": 2, "object_kind": "literal"}), ["subject_ambiguous"])
        self.assertEqual(needs_review({"subject_entity_id": "e1", "subject_accepted": 1, "object_kind": "entity", "object_entity_id": "e2", "object_matches": 2, "object_accepted": 2}), ["object_ambiguous"])
        self.assertEqual(needs_review({"subject_entity_id": None, "subject_matches": 1, "subject_accepted": 0, "object_kind": "literal"}), ["subject_unapproved"])
        self.assertEqual(needs_review({"subject_entity_id": "e1", "subject_accepted": 1, "object_kind": "literal", "object_ref": ""}), ["object_literal_empty"])
        self.assertEqual(needs_review({"subject_entity_id": "e1", "subject_accepted": 1, "object_kind": "literal", "object_ref": "   "}), ["object_literal_empty"])
        self.assertEqual(needs_review({"subject_entity_id": "e1", "subject_accepted": 1, "object_kind": "event", "object_ref": "evt_missing"}), ["object_event_unsupported"])

    def test_review_rows_filters_resolved(self):
        rows = [
            {"assertion_id": "a", "subject_entity_id": None, "object_kind": "literal"},
            {"assertion_id": "b", "subject_entity_id": "e1", "subject_accepted": 1, "object_kind": "entity", "object_entity_id": "e2", "object_accepted": 1},
        ]
        self.assertEqual([r["assertion_id"] for r in review_rows(rows)], ["a"])
        self.assertEqual([r["assertion_id"] for r in review_rows(rows, unresolved_only=False)], ["a", "b"])

    def test_ambiguous_ids_are_not_exposed(self):
        rows = [{
            "assertion_id": "a",
            "subject_entity_id": "e1",
            "subject_matches": 2,
            "subject_accepted": 2,
            "object_kind": "entity",
            "object_entity_id": "e2",
            "object_matches": 3,
            "object_accepted": 3,
        }]
        row = review_rows(rows, unresolved_only=False)[0]
        self.assertIsNone(row["subject_entity_id"])
        self.assertIsNone(row["object_entity_id"])
        self.assertEqual(row["reasons"], ["subject_ambiguous", "object_ambiguous"])

    def test_filter_rows_by_reason_and_work(self):
        rows = [
            {"assertion_id": "a", "reasons": ["subject_unresolved"], "work_ids": ["wrk_1"]},
            {"assertion_id": "b", "reasons": ["object_unresolved"], "work_ids": ["wrk_2"]},
            {"assertion_id": "c", "reasons": [], "work_ids": ["wrk_1"]},
        ]
        self.assertEqual([r["assertion_id"] for r in filter_rows(rows, reason="subject_unresolved")], ["a"])
        self.assertEqual([r["assertion_id"] for r in filter_rows(rows, work_id="wrk_1")], ["a", "c"])
        self.assertEqual([r["assertion_id"] for r in filter_rows(rows, reason="object_unresolved", work_id="wrk_1")], [])

    def test_reason_counts(self):
        rows = [{"reasons": ["subject_unresolved", "object_unresolved"]}, {"reasons": ["subject_unresolved"]}]
        counts = reason_counts(rows)
        self.assertEqual(counts["subject_unresolved"], 2)
        self.assertEqual(counts["object_unresolved"], 1)
        self.assertEqual(counts["object_ambiguous"], 0)

    def test_page_rows(self):
        rows = [{"assertion_id": x} for x in "abcd"]
        page, more = page_rows(rows, limit=2)
        self.assertEqual([r["assertion_id"] for r in page], ["a", "b"])
        self.assertTrue(more)
        page, more = page_rows(rows, limit=2, offset=2)
        self.assertEqual([r["assertion_id"] for r in page], ["c", "d"])
        self.assertFalse(more)
        page, more = page_rows(rows, limit=2, offset=3)
        self.assertEqual([r["assertion_id"] for r in page], ["d"])
        self.assertFalse(more)
        self.assertEqual(page_rows(rows, limit=0, offset=1), (rows[1:], False))
        self.assertEqual(page_rows(rows, limit=2, offset=9), ([], False))
        with self.assertRaises(ValueError):
            page_rows(rows, limit=2, offset=-1)

    def test_sql_has_stable_order(self):
        self.assertIn("ORDER BY a.assertion_id", SQL)


    def test_candidate_query_is_read_only_and_ranked(self) -> None:
        from loregraph.entity_review import CANDIDATE_SQL
        self.assertIn("status = 'candidate'", CANDIDATE_SQL)
        self.assertIn("work_id IS NOT NULL", CANDIDATE_SQL)
        self.assertIn("subject_mentions", CANDIDATE_SQL)
        self.assertIn("object_mentions", CANDIDATE_SQL)
        self.assertIn("a.work_id = e.work_id", CANDIDATE_SQL)
        self.assertIn("a.state IN ('candidate', 'accepted')", CANDIDATE_SQL)
        self.assertNotIn("UPDATE knowledge.entity", CANDIDATE_SQL)
        self.assertNotIn("DELETE FROM", CANDIDATE_SQL)


if __name__ == "__main__":
    unittest.main()
