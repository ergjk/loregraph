"""Unit tests for contract_export (P2 read-only export)."""
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

SRC = Path(__file__).resolve().parents[2] / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from loregraph.contract_export import _normalise, _psql_json, ExportError, assertion_readiness, build_envelopes, coverage, filter_envelopes, validate_envelopes


class ContractExportTests(unittest.TestCase):
    def test_coverage_declares_supported_and_unsupported_types(self):
        cov = coverage()
        self.assertEqual(cov["contract_version"], "1.0.0")
        self.assertIn("Work", cov["supported"])
        self.assertIn("Span", cov["supported"])
        self.assertIn("Evidence", cov["supported"])
        self.assertIn("ExtractionRun", cov["supported"])
        self.assertIn("ChangeRequest", cov["supported"])
        self.assertIn("Interpretation", cov["supported"])
        self.assertIn("Entity", cov["supported"])
        self.assertIn("Assertion", cov["supported"])
        self.assertNotIn("Work", cov["unsupported"])
        self.assertNotIn("Span", cov["unsupported"])
        self.assertNotIn("ExtractionRun", cov["unsupported"])
        self.assertNotIn("ChangeRequest", cov["unsupported"])
        self.assertNotIn("Interpretation", cov["unsupported"])
        self.assertNotIn("Entity", cov["unsupported"])
        self.assertNotIn("Assertion", cov["unsupported"])
    @patch("loregraph.contract_export._psql_json")
    def test_assertion_readiness_does_not_fabricate(self, fake):
        fake.return_value = [{
            "assertions_total": 4, "subject_resolved": 0, "subject_ambiguous": 0,
            "literal_objects": 2, "entity_objects_resolved": 0, "entity_objects_ambiguous": 0,
            "with_evidence": 4, "with_valid_evidence": 4,
            "with_single_work": 4, "exportable": 0,
        }]
        report = assertion_readiness(database="demo")
        self.assertFalse(report["ok"])
        self.assertEqual(report["blocked"], 4)
        self.assertEqual(report["exportable"], 0)
        self.assertEqual(report["with_valid_evidence"], 4)
        self.assertIn("subject not exactly one knowledge.entity", report["reasons"])

    def test_build_envelopes_drops_none_and_orders(self):
        rows = {
            "Work": [
                {"id": "wrk_z", "title": "Z", "recorded_at": "2026-01-01T00:00:00Z"},
                {"id": "wrk_demo", "title": "T", "recorded_at": "2026-01-01T00:00:00Z", "author": None},
            ],
            "Document": [{"id": "doc_demo", "work_id": "wrk_demo", "source_type": "original_txt", "language": "zh"}],
            "SourceVersion": [{
                "id": "ver_demo", "document_id": "doc_demo", "content_hash": "sha256:" + "a" * 64,
                "normalization_version": "v1", "char_count": 2, "status": "active",
                "created_at": "2026-01-01T00:00:00Z", "content": "ab", "content_policy": "stored_authorized",
            }],
            "Chapter": [{"id": "chp_demo", "version_id": "ver_demo", "ordinal": 0, "title": "c", "start": 0, "end": 2}],
            "Evidence": [{
                "id": "evd_demo", "version_id": "ver_demo", "span_id": "spn_demo",
                "span": {"start": 0, "end": 2}, "quote": "ab",
                "quote_hash": "sha256:fb8e20fc2e4c3f248c60c39bd652f3c1347298bb977b8b4d5903b85055620603",
            }],
            "Alignment": [{
                "id": "aln_demo", "from_version": "ver_demo", "to_version": "ver_demo",
                "kind": "chapter", "mapping": [{"from": {"start": 0, "end": 2}, "to": {"start": 0, "end": 2}, "status": "mapped"}],
                "created_at": "2026-01-01T00:00:00Z",
            }],
            "ChangeSet": [],
        }
        envelopes = build_envelopes(rows)
        self.assertEqual([e["object_type"] for e in envelopes], ["Work", "Work", "Document", "SourceVersion", "Chapter", "Evidence", "Alignment"])
        self.assertEqual([e["object"]["id"] for e in envelopes[:2]], ["wrk_demo", "wrk_z"])
        self.assertNotIn("author", envelopes[0]["object"])
        self.assertEqual(validate_envelopes(envelopes), [])

    def test_normalise_keeps_false_and_zero(self):
        row = {"a": 0, "b": False, "c": None, "d": [{"e": None, "f": 1}]}
        self.assertEqual(_normalise(row), {"a": 0, "b": False, "d": [{"f": 1}]})

    def test_span_fingerprint_is_hashed(self):
        rows = {"Span": [{
            "id": "spn_demo", "version_id": "ver_demo",
            "start": 0, "end": 2, "fingerprint": "legacy-fingerprint",
        }]}
        envelope = build_envelopes(rows)[0]
        self.assertEqual(envelope["object_type"], "Span")
        self.assertRegex(envelope["object"]["fingerprint"], r"^sha256:[0-9a-f]{64}$")
        self.assertEqual(validate_envelopes([envelope]), [])

    def test_extraction_run_is_exported(self):
        rows = {"ExtractionRun": [{
            "id": "run_demo", "version_id": "ver_demo",
            "model": "test-model", "prompt_hash": "sha256:" + "b" * 64,
            "schema_version": "1.0.0", "params": {"temperature": 0},
            "token_usage": {"input": 1, "output": 1}, "status": "done",
            "failures": [], "started_at": "2026-01-01T00:00:00.000000Z",
            "finished_at": "2026-01-01T00:00:01.000000Z",
        }]}
        envelope = build_envelopes(rows)[0]
        self.assertEqual(envelope["object_type"], "ExtractionRun")
        self.assertEqual(validate_envelopes([envelope]), [])


    def test_change_request_is_exported(self):
        rows = {"ChangeRequest": [{
            "id": "crq_demo", "target_kind": "assertion",
            "target_refs": ["asr_demo"], "kind": "correct",
            "proposed": {"op": "replace_field", "field": "state", "value": "accepted"},
            "reason": "demo", "evidence_ids": [], "submitted_by": "tester",
            "status": "open", "created_at": "2026-01-01T00:00:00.000000Z",
        }]}
        envelope = build_envelopes(rows)[0]
        self.assertEqual(envelope["object_type"], "ChangeRequest")
        self.assertEqual(validate_envelopes([envelope]), [])

    def test_interpretation_is_exported(self):
        rows = {"Interpretation": [{
            "id": "int_demo", "work_id": "wrk_demo", "claim": "probe",
            "about_refs": ["ver_demo"], "evidence_ids": [],
            "confidence": "medium", "provenance": "human", "status": "candidate",
        }]}
        envelopes = build_envelopes(rows)
        self.assertEqual(len(envelopes), 1)
        envelope = envelopes[0]
        self.assertEqual(envelope["object_type"], "Interpretation")
        self.assertEqual(envelope["object"]["work_id"], "wrk_demo")
        self.assertEqual(validate_envelopes([envelope]), [])

    def test_invalid_envelope_reports_error(self):
        rows = {"Work": [{"id": "bad_id", "title": "T", "recorded_at": "2026-01-01T00:00:00Z"}]}
        errors = validate_envelopes(build_envelopes(rows))
        self.assertTrue(errors)
        self.assertIn("line 0", errors[0])

    def test_entity_is_exported(self):
        rows = {"Entity": [{
            "id": "ent_demo", "work_id": "wrk_demo", "type": "person",
            "canonical_name": "林舟", "aliases": ["林"], "status": "candidate", "revision": 1,
        }]}
        envelope = build_envelopes(rows)[0]
        self.assertEqual(envelope["object_type"], "Entity")
        self.assertEqual(envelope["object"]["work_id"], "wrk_demo")
        self.assertEqual(validate_envelopes([envelope]), [])

    def test_assertion_is_exported(self):
        rows = {
            "Assertion": [{
                "id": "asr_demo",
                "work_id": "wrk_demo",
                "subject": {"kind": "entity", "entity_id": "ent_demo"},
                "predicate": "located_at",
                "object": {"kind": "entity", "entity_id": "ent_demo2"},
                "modality": "world_fact",
                "truth_status": "UNDECIDED",
                "evidence_ids": ["evd_demo"],
                "evidence_status": "valid",
                "status": "candidate",
                "revision": 1,
            }],
        }
        envelopes = build_envelopes(rows)
        self.assertEqual([e["object_type"] for e in envelopes], ["Assertion"])
        self.assertEqual(envelopes[0]["object"]["id"], "asr_demo")
        self.assertEqual(validate_envelopes(envelopes), [])

    def test_filter_envelopes_by_type(self):
        envelopes = [
            {"object_type": "Work", "object": {"id": "wrk_a"}},
            {"object_type": "Evidence", "object": {"id": "evd_b"}},
            {"object_type": "Evidence", "object": {"id": "evd_c"}},
        ]
        self.assertEqual(
            [e["object"]["id"] for e in filter_envelopes(envelopes, ["Evidence"])],
            ["evd_b", "evd_c"],
        )
        self.assertEqual(filter_envelopes(envelopes, None), envelopes)
        self.assertEqual(filter_envelopes(envelopes, []), envelopes)


    def test_psql_timeout_is_export_error(self):
        import subprocess as sp
        with patch("loregraph.contract_export.subprocess.run", side_effect=sp.TimeoutExpired(cmd="psql", timeout=1)):
            with self.assertRaises(ExportError):
                _psql_json(psql="psql", host="h", port=1, user="u", database="d", sql="SELECT 1")

if __name__ == "__main__":
    unittest.main()
