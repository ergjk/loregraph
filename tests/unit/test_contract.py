#!/usr/bin/env python3
"""Contract schema/validator tests (stdlib only, no DB/network)."""
import copy
import json
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src", "loregraph"))

import contract  # noqa: E402

FIXTURES = os.path.join(ROOT, "tests", "fixtures", "contracts")


def load_fixture(name):
    with open(os.path.join(FIXTURES, name), "r", encoding="utf-8") as handle:
        return json.load(handle)


class TestContract(unittest.TestCase):
    def test_schema_is_loadable(self):
        schema = contract.load_schema()
        self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertIn("Assertion", schema["$defs"])
        self.assertIn("Envelope", schema["$defs"])

    def test_valid_assertion(self):
        self.assertEqual(contract.validate_document(load_fixture("valid_assertion.json")), [])

    def test_valid_evidence(self):
        self.assertEqual(contract.validate_document(load_fixture("valid_evidence.json")), [])

    def test_accepted_assertion_rejects_pending_evidence(self):
        errors = contract.validate_document(load_fixture("invalid_accepted_pending.json"))
        self.assertTrue(any("evidence_status=valid" in error for error in errors), errors)

    def test_missing_quote_is_rejected(self):
        doc = load_fixture("valid_evidence.json")
        del doc["object"]["quote"]
        errors = contract.validate_document(doc)
        self.assertTrue(any("quote" in error for error in errors), errors)

    def test_bad_object_prefix_is_rejected(self):
        doc = load_fixture("valid_assertion.json")
        doc["object"]["id"] = "ent_0001"
        errors = contract.validate_document(doc)
        self.assertTrue(any("must start with 'asr_'" in error for error in errors), errors)

    def test_reversed_span_is_rejected(self):
        doc = load_fixture("valid_evidence.json")
        doc["object"]["span"] = {"start": 5, "end": 3}
        errors = contract.validate_document(doc)
        self.assertTrue(any("span end must be greater" in error for error in errors), errors)

    def test_quote_hash_mismatch_is_rejected(self):
        doc = load_fixture("valid_evidence.json")
        doc["object"]["quote"] = "abd"
        errors = contract.validate_document(doc)
        self.assertTrue(any("quote_hash" in error for error in errors), errors)

    def test_evidence_text_slice_match(self):
        doc = load_fixture("valid_evidence.json")
        self.assertEqual(contract.validate_document(doc, text="abcdef"), [])
        errors = contract.validate_document(doc, text="abXdef")
        self.assertTrue(any("text[start:end]" in error for error in errors), errors)

    def test_cursor_monotonic_and_next_cursor(self):
        doc = contract.make_envelope(
            "ChangeCursor",
            {
                "cursor": 1,
                "changes": [
                    {"seq": 2, "kind": "changeset", "id": "chg_0001", "revision": 1},
                    {"seq": 3, "kind": "source_version", "id": "ver_0002"},
                ],
                "next_cursor": 4,
            },
        )
        self.assertEqual(contract.validate_document(doc), [])
        bad = copy.deepcopy(doc)
        bad["object"]["changes"][1]["seq"] = 2
        errors = contract.validate_document(bad)
        self.assertTrue(any("strictly increasing" in error for error in errors), errors)
        bad_next = copy.deepcopy(doc)
        bad_next["object"]["next_cursor"] = 3
        errors = contract.validate_document(bad_next)
        self.assertTrue(any("max(seq)+1" in error for error in errors), errors)

    def test_empty_cursor(self):
        doc = contract.make_envelope("ChangeCursor", {"cursor": 7, "changes": [], "next_cursor": 7})
        self.assertEqual(contract.validate_document(doc), [])

    def test_interpretation_needs_evidence_when_accepted(self):
        doc = contract.make_envelope(
            "Interpretation",
            {
                "id": "int_0001",
                "work_id": "wrk_mojiao",
                "claim": "林昭与苏晚的关系是解读，而非原文事实。",
                "about_refs": ["asr_0001"],
                "evidence_ids": [],
                "confidence": "medium",
                "provenance": "human",
                "status": "accepted",
            },
        )
        errors = contract.validate_document(doc)
        self.assertTrue(any("Interpretation requires" in error for error in errors), errors)

    def test_cli_validate(self):
        fixture = os.path.join(FIXTURES, "valid_evidence.json")
        self.assertEqual(contract.main(["validate", fixture]), 0)
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as handle:
            handle.write("abcdef")
            text_path = handle.name
        try:
            self.assertEqual(contract.main(["validate", fixture, "--text", text_path]), 0)
        finally:
            os.unlink(text_path)

    def test_schema_integrity(self):
        self.assertEqual(contract.schema_integrity_errors(), [])
        schema = copy.deepcopy(contract.load_schema())
        schema["$defs"]["Envelope"]["properties"]["object"]["oneOf"].pop()
        errors = contract.schema_integrity_errors(schema)
        self.assertTrue(any("oneOf" in error for error in errors), errors)

    def test_jsonl_batch(self):
        assertion = json.dumps(load_fixture("valid_assertion.json"), ensure_ascii=False)
        evidence = json.dumps(load_fixture("valid_evidence.json"), ensure_ascii=False)
        checked, errors = contract.validate_jsonl(assertion + "\n\n" + evidence + "\n")
        self.assertEqual((checked, errors), (2, []))
        checked, errors = contract.validate_jsonl(assertion + "\n{bad json\n" + evidence)
        self.assertEqual(checked, 3)
        self.assertTrue(any(error.startswith("line 2: invalid JSON") for error in errors), errors)

    def test_cli_jsonl(self):
        assertion = load_fixture("valid_assertion.json")
        evidence = load_fixture("valid_evidence.json")
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False, encoding="utf-8") as handle:
            handle.write(json.dumps(assertion, ensure_ascii=False) + "\n")
            handle.write(json.dumps(evidence, ensure_ascii=False) + "\n")
            path = handle.name
        try:
            self.assertEqual(contract.main(["validate", path, "--jsonl"]), 0)
            with open(path, "a", encoding="utf-8") as handle:
                handle.write("{bad json\n")
            self.assertEqual(contract.main(["validate", path, "--jsonl"]), 1)
        finally:
            os.unlink(path)

    def test_cli_jsonl_rejects_text(self):
        fixture = os.path.join(FIXTURES, "valid_evidence.json")
        self.assertEqual(contract.main(["validate", fixture, "--jsonl", "--text", fixture]), 2)

    def test_contract_version_is_frozen(self):
        schema = contract.load_schema()
        self.assertEqual(contract.CONTRACT_VERSION, "1.0.0")
        self.assertEqual(
            schema["$defs"]["Envelope"]["properties"]["contract_version"]["const"], "1.0.0"
        )

    def test_source_version_content_policy(self):
        base = {
            "id": "ver_0001",
            "document_id": "doc_0001",
            "content_hash": "sha256:" + "a" * 64,
            "normalization_version": "raw-v1",
            "char_count": 3,
            "status": "active",
            "created_at": "2026-12-02T00:00:00Z",
            "content_policy": "stored_authorized",
            "content": "abc",
        }
        self.assertEqual(contract.validate_document(contract.make_envelope("SourceVersion", base)), [])
        base["content"] = ""
        errors = contract.validate_document(contract.make_envelope("SourceVersion", base))
        self.assertTrue(any("requires non-empty content" in error for error in errors))

    def test_source_version_content_requires_authorized_policy(self):
        doc = {
            "id": "ver_0001",
            "document_id": "doc_0001",
            "content_hash": "sha256:" + "a" * 64,
            "normalization_version": "raw-v1",
            "char_count": 3,
            "status": "active",
            "created_at": "2026-12-02T00:00:00Z",
            "content": "abc",
        }
        errors = contract.validate_document(contract.make_envelope("SourceVersion", doc))
        self.assertTrue(any("only allowed when content_policy" in error for error in errors))

    def test_cli_check_schema(self):
        self.assertEqual(contract.main(["check-schema"]), 0)

    def test_schema_integrity_rejects_bad_pattern_and_required(self):
        schema = copy.deepcopy(contract.load_schema())
        schema["$defs"]["Work"]["properties"]["title"]["pattern"] = "("
        errors = contract.schema_integrity_errors(schema)
        self.assertTrue(any("invalid regex" in error for error in errors), errors)

        schema = copy.deepcopy(contract.load_schema())
        schema["$defs"]["Work"]["required"].append("not_a_property")
        errors = contract.schema_integrity_errors(schema)
        self.assertTrue(any("not in properties" in error for error in errors), errors)

    def test_schema_integrity_rejects_duplicate_enum(self):
        schema = copy.deepcopy(contract.load_schema())
        schema["$defs"]["Envelope"]["properties"]["object_type"]["enum"].append("Work")
        errors = contract.schema_integrity_errors(schema)
        self.assertTrue(any("duplicate values" in error for error in errors), errors)

    def test_id_max_length_is_enforced(self):
        doc = load_fixture("valid_assertion.json")
        doc["object"]["id"] = "wrk_" + "a" * 130
        errors = contract.validate_document(doc)
        self.assertTrue(any("maxLength 128" in e for e in errors), errors)

    def test_schema_integrity_rejects_unsupported_keyword_and_type(self):
        schema = copy.deepcopy(contract.load_schema())
        schema["$defs"]["ID"]["format"] = "uuid"
        schema["$defs"]["ID"]["type"] = "uuid"
        schema["$defs"]["Envelope"]["properties"]["object"]["oneOf"] = []
        errors = contract.schema_integrity_errors(schema)
        self.assertTrue(any("unsupported schema keyword 'format'" in e for e in errors), errors)
        self.assertTrue(any("unsupported type names" in e for e in errors), errors)
        self.assertTrue(any("oneOf: must be a non-empty list" in e for e in errors), errors)

    def test_unicode_evidence_uses_codepoint_offsets(self):
        import hashlib

        quote = "\U0001f642e\u0301中"
        text = "x" + quote + "y"
        doc = contract.make_envelope(
            "Evidence",
            {
                "id": "evd_unicode",
                "version_id": "ver_unicode",
                "span_id": "spn_unicode",
                "span": {"start": 1, "end": 1 + len(quote)},
                "quote": quote,
                "quote_hash": "sha256:" + hashlib.sha256(quote.encode("utf-8")).hexdigest(),
                "created_at": "2026-12-04T00:00:00Z",
            },
        )
        self.assertEqual(contract.validate_document(doc, text=text), [])
        bad = copy.deepcopy(doc)
        bad["object"]["span"]["end"] = 1 + len(quote) - 1
        errors = contract.validate_document(bad, text=text)
        self.assertTrue(any("text[start:end]" in error for error in errors), errors)


if __name__ == "__main__":
    unittest.main()
