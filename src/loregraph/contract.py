"""LoreGraph KB contract validator (P0, standard library only).

Validates an envelope against ``docs/contracts/KB_CONTRACT_SCHEMA.json``
(JSON Schema 2020-12 subset used by the contract) plus a small set of
domain invariants that JSON Schema cannot express:

* envelope.object_type must match the object's ID prefix;
* spans are half-open and end > start;
* Evidence.quote_hash equals sha256(quote);
* accepted Assertions/Events need evidence; accepted Interpretations too;
* ChangeCursor seqs are strictly increasing and next_cursor is consistent.

This is a P0 tool, not the final database constraint layer. It is deliberately
dependency-free and covers only the keywords used by our schema.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SCHEMA_PATH = ROOT / "docs" / "contracts" / "KB_CONTRACT_SCHEMA.json"
CONTRACT_VERSION = "1.0.0"

SCHEMA_KEYWORDS = {
    "$defs", "$id", "$ref", "$schema", "additionalProperties", "const",
    "description", "enum", "items", "maxLength", "maximum", "minItems",
    "minLength", "minimum", "oneOf", "pattern", "properties", "required",
    "title", "type",
}
TYPE_NAMES = {"array", "boolean", "integer", "null", "number", "object", "string"}

PREFIX_BY_TYPE = {
    "Work": "wrk_",
    "Collection": "col_",
    "Document": "doc_",
    "SourceVersion": "ver_",
    "Chapter": "chp_",
    "Span": "spn_",
    "Evidence": "evd_",
    "Entity": "ent_",
    "Assertion": "asr_",
    "Event": "evt_",
    "Interpretation": "int_",
    "Alignment": "aln_",
    "ChangeRequest": "crq_",
    "ChangeSet": "chg_",
    "ExtractionRun": "run_",
    "ChangeCursor": "cur_",
}

# The contract calls the span object ``Span``; the schema names its definition
# ``SpanRecord`` to avoid clashing with the reusable ``Span`` value object.
OBJECT_TYPE_TO_DEF = {"Span": "SpanRecord"}

TIMESTAMP_KEYS = {
    "recorded_at",
    "created_at",
    "started_at",
    "finished_at",
    "applied_at",
}

# ChangeCursor is a value object (no stable object id); every other envelope
# object carries a prefixed id.
NO_ID_TYPES = {"ChangeCursor"}

_SCHEMA_CACHE: dict[str, Any] = {}


def load_schema(path: str | Path | None = None) -> dict[str, Any]:
    """Load and cache the contract schema."""
    target = Path(path) if path else DEFAULT_SCHEMA_PATH
    key = str(target.resolve())
    if key not in _SCHEMA_CACHE:
        with target.open("r", encoding="utf-8") as handle:
            _SCHEMA_CACHE[key] = json.load(handle)
    return _SCHEMA_CACHE[key]


def _resolve_ref(ref: str, root: dict[str, Any]) -> dict[str, Any]:
    if not ref.startswith("#/$defs/"):
        raise ValueError(f"unsupported $ref: {ref}")
    name = ref[len("#/$defs/"):]
    try:
        return root["$defs"][name]
    except KeyError as exc:
        raise ValueError(f"unresolved $ref: {ref}") from exc


def _type_ok(value: Any, expected: str) -> bool:
    if expected == "object":
        return isinstance(value, dict)
    if expected == "array":
        return isinstance(value, list)
    if expected == "string":
        return isinstance(value, str)
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if expected == "boolean":
        return isinstance(value, bool)
    if expected == "null":
        return value is None
    return True


def _validate(
    instance: Any,
    schema: dict[str, Any],
    path: str,
    root: dict[str, Any],
    errors: list[str],
) -> None:
    if not isinstance(schema, dict):
        return
    if "$ref" in schema:
        _validate(instance, _resolve_ref(schema["$ref"], root), path, root, errors)
        return

    if "oneOf" in schema:
        matches: list[int] = []
        branch_errors: list[list[str]] = []
        for index, branch in enumerate(schema["oneOf"]):
            branch_result: list[str] = []
            _validate(instance, branch, path, root, branch_result)
            branch_errors.append(branch_result)
            if not branch_result:
                matches.append(index)
        if len(matches) != 1:
            errors.append(f"{path}: oneOf matched {len(matches)} variants (expected 1)")
            if not matches:
                best = min(branch_errors, key=len) if branch_errors else []
                errors.extend(best[:3])
            return

    expected_type = schema.get("type")
    if expected_type is not None:
        allowed = expected_type if isinstance(expected_type, list) else [expected_type]
        if not any(_type_ok(instance, candidate) for candidate in allowed):
            errors.append(f"{path}: expected type {expected_type}, got {type(instance).__name__}")
            return

    if "const" in schema and instance != schema["const"]:
        errors.append(f"{path}: expected const {schema['const']!r}, got {instance!r}")

    if "enum" in schema and instance not in schema["enum"]:
        errors.append(f"{path}: value {instance!r} not in enum")

    if isinstance(instance, str):
        if "minLength" in schema and len(instance) < schema["minLength"]:
            errors.append(f"{path}: shorter than minLength {schema['minLength']}")
        if "maxLength" in schema and len(instance) > schema["maxLength"]:
            errors.append(f"{path}: longer than maxLength {schema['maxLength']}")
        if "pattern" in schema:
            try:
                if re.search(schema["pattern"], instance) is None:
                    errors.append(f"{path}: does not match pattern {schema['pattern']}")
            except re.error as exc:  # pragma: no cover - schema authoring error
                errors.append(f"{path}: invalid schema pattern: {exc}")

    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"{path}: below minimum {schema['minimum']}")
        if "maximum" in schema and instance > schema["maximum"]:
            errors.append(f"{path}: above maximum {schema['maximum']}")

    if isinstance(instance, list):
        if "minItems" in schema and len(instance) < schema["minItems"]:
            errors.append(f"{path}: fewer than minItems {schema['minItems']}")
        if "items" in schema:
            for index, item in enumerate(instance):
                _validate(item, schema["items"], f"{path}[{index}]", root, errors)

    if isinstance(instance, dict):
        for required in schema.get("required", []):
            if required not in instance:
                errors.append(f"{path}: missing required property {required!r}")
        properties = schema.get("properties", {})
        for key, value in instance.items():
            if key in properties:
                _validate(value, properties[key], f"{path}.{key}", root, errors)
            elif schema.get("additionalProperties") is False:
                errors.append(f"{path}: unexpected property {key!r}")
            elif isinstance(schema.get("additionalProperties"), dict):
                _validate(value, schema["additionalProperties"], f"{path}.{key}", root, errors)


def _iter_dicts(value: Any):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from _iter_dicts(child)
    elif isinstance(value, list):
        for child in value:
            yield from _iter_dicts(child)


def _check_spans(value: Any, errors: list[str]) -> None:
    for item in _iter_dicts(value):
        start = item.get("start")
        end = item.get("end")
        if isinstance(start, int) and isinstance(end, int):
            if end <= start:
                errors.append(f"[domain] span end must be greater than start: {item!r}")


def _check_timestamps(value: Any, errors: list[str]) -> None:
    for item in _iter_dicts(value):
        for key in TIMESTAMP_KEYS:
            raw = item.get(key)
            if not isinstance(raw, str):
                continue
            try:
                datetime.fromisoformat(raw.replace("Z", "+00:00"))
            except ValueError:
                errors.append(f"[domain] invalid timestamp in {key}: {raw!r}")


def _check_envelope(doc: Any, text: str | None, errors: list[str]) -> None:
    if not isinstance(doc, dict):
        errors.append("[domain] document must be an object")
        return
    object_type = doc.get("object_type")
    obj = doc.get("object")
    if not isinstance(obj, dict):
        errors.append("[domain] envelope.object must be an object")
        return
    prefix = PREFIX_BY_TYPE.get(str(object_type))
    if prefix is None:
        errors.append(f"[domain] unknown object_type: {object_type!r}")
        return
    if object_type not in NO_ID_TYPES:
        obj_id = obj.get("id")
        if not isinstance(obj_id, str) or not obj_id.startswith(prefix):
            errors.append(f"[domain] {object_type} id must start with {prefix!r}, got {obj_id!r}")

    _check_spans(obj, errors)
    _check_timestamps(obj, errors)

    if object_type == "SourceVersion":
        policy = obj.get("content_policy", "ref_only")
        content = obj.get("content")
        if policy == "stored_authorized" and not (isinstance(content, str) and content):
            errors.append("[domain] stored_authorized SourceVersion requires non-empty content")
        if content is not None and policy != "stored_authorized":
            errors.append("[domain] SourceVersion.content is only allowed when content_policy=stored_authorized")

    if object_type == "Evidence":
        quote = obj.get("quote")
        quote_hash = obj.get("quote_hash")
        if isinstance(quote, str) and isinstance(quote_hash, str):
            digest = "sha256:" + hashlib.sha256(quote.encode("utf-8")).hexdigest()
            if digest != quote_hash:
                errors.append("[domain] Evidence.quote_hash does not match sha256(quote)")
        if text is not None:
            if not isinstance(quote, str):
                errors.append("[domain] Evidence.quote missing for --text check")
            else:
                span = obj.get("span", {})
                start, end = span.get("start"), span.get("end")
                if not isinstance(start, int) or not isinstance(end, int):
                    errors.append("[domain] Evidence.span missing for --text check")
                elif end > len(text):
                    errors.append(f"[domain] Evidence.span end {end} exceeds text length {len(text)}")
                elif text[start:end] != quote:
                    errors.append("[domain] Evidence.quote does not equal text[start:end]")

    if object_type == "Assertion":
        if obj.get("status") == "accepted":
            if obj.get("evidence_status") != "valid":
                errors.append("[domain] accepted Assertion requires evidence_status=valid")
            if not obj.get("evidence_ids"):
                errors.append("[domain] accepted Assertion requires at least one evidence_id")

    if object_type == "Event" and obj.get("status") == "accepted":
        if not obj.get("evidence_ids"):
            errors.append("[domain] accepted Event requires at least one evidence_id")

    if object_type == "Interpretation" and obj.get("status") == "accepted":
        if not obj.get("evidence_ids"):
            errors.append("[domain] accepted Interpretation requires at least one evidence_id")

    if object_type == "ChangeCursor":
        changes = obj.get("changes")
        if isinstance(changes, list):
            seqs = [item.get("seq") for item in changes if isinstance(item, dict)]
            if all(isinstance(seq, int) for seq in seqs):
                if seqs != sorted(seqs) or len(set(seqs)) != len(seqs):
                    errors.append("[domain] ChangeCursor.changes seq must be strictly increasing")
                if seqs:
                    if obj.get("next_cursor") != seqs[-1] + 1:
                        errors.append("[domain] next_cursor must be max(seq)+1")
                elif obj.get("next_cursor") != obj.get("cursor"):
                    errors.append("[domain] empty changes require next_cursor == cursor")
            for item in changes:
                if not isinstance(item, dict):
                    continue
                expected = "chg_" if item.get("kind") == "changeset" else "ver_"
                change_id = item.get("id")
                if not isinstance(change_id, str) or not change_id.startswith(expected):
                    errors.append(f"[domain] cursor change id must start with {expected!r}")


def validate_document(
    doc: Any,
    schema: dict[str, Any] | None = None,
    text: str | None = None,
) -> list[str]:
    """Return a list of error strings; an empty list means valid."""
    root = schema or load_schema()
    errors: list[str] = []
    _validate(doc, root, "$", root, errors)
    if not errors:
        _check_envelope(doc, text, errors)
    return errors


def schema_integrity_errors(schema: dict[str, Any] | None = None) -> list[str]:
    """Check the schema's own wiring: refs resolve and Envelope covers every type.

    This is not a meta-schema validation. It catches the mistakes this small
    subset is most likely to make: dangling ``$ref``, an object type without a
    definition, a definition absent from ``Envelope.object.oneOf``, and a
    version mismatch with the validator.
    """
    root = schema or load_schema()
    errors: list[str] = []

    def walk(node: Any, path: str) -> None:
        if isinstance(node, dict):
            ref = node.get("$ref")
            if isinstance(ref, str):
                try:
                    _resolve_ref(ref, root)
                except ValueError as exc:
                    errors.append(f"{path}: {exc}")
            for key, child in node.items():
                walk(child, f"{path}.{key}")
        elif isinstance(node, list):
            for index, child in enumerate(node):
                walk(child, f"{path}[{index}]")

    walk(root, "$")

    def check_meta(node: Any, path: str) -> None:
        if isinstance(node, dict):
            pattern = node.get("pattern")
            if isinstance(pattern, str):
                try:
                    re.compile(pattern)
                except re.error as exc:
                    errors.append(f"{path}.pattern: invalid regex: {exc}")
            required = node.get("required")
            if required is not None:
                if not isinstance(required, list) or not all(isinstance(item, str) for item in required):
                    errors.append(f"{path}.required: must be a list of strings")
                else:
                    properties = node.get("properties")
                    if isinstance(properties, dict):
                        missing = [name for name in required if name not in properties]
                        if missing:
                            errors.append(f"{path}.required: names not in properties: {missing}")
            enum = node.get("enum")
            if enum is not None:
                if not isinstance(enum, list) or not enum:
                    errors.append(f"{path}.enum: must be a non-empty list")
                else:
                    seen = {json.dumps(value, sort_keys=True) for value in enum}
                    if len(seen) != len(enum):
                        errors.append(f"{path}.enum: duplicate values")
            min_items = node.get("minItems")
            if min_items is not None and (not isinstance(min_items, int) or isinstance(min_items, bool) or min_items < 0):
                errors.append(f"{path}.minItems: must be a non-negative integer")
            max_length = node.get("maxLength")
            if max_length is not None and (not isinstance(max_length, int) or isinstance(max_length, bool) or max_length < 0):
                errors.append(f"{path}.maxLength: must be a non-negative integer")
            minimum = node.get("minimum")
            if minimum is not None and (not isinstance(minimum, (int, float)) or isinstance(minimum, bool)):
                errors.append(f"{path}.minimum: must be a number")
            for key, child in node.items():
                check_meta(child, f"{path}.{key}")
        elif isinstance(node, list):
            for index, child in enumerate(node):
                check_meta(child, f"{path}[{index}]")

    check_meta(root, "$")

    if root.get("contract_version") is not None:
        errors.append("$: contract_version must live in Envelope, not at schema root")
    defs = root.get("$defs", {})
    if not isinstance(defs, dict):
        return errors + ["$defs: missing or not an object"]
    envelope = defs.get("Envelope", {})
    properties = envelope.get("properties", {}) if isinstance(envelope, dict) else {}
    type_enum = properties.get("object_type", {}).get("enum", [])
    actual_types = set(type_enum) if isinstance(type_enum, list) else set()
    expected_types = set(PREFIX_BY_TYPE)
    if actual_types != expected_types:
        errors.append(
            "Envelope.object_type enum does not match PREFIX_BY_TYPE: "
            f"missing={sorted(expected_types - actual_types)} extra={sorted(actual_types - expected_types)}"
        )

    version = properties.get("contract_version", {}).get("const")
    if version != CONTRACT_VERSION:
        errors.append(f"Envelope.contract_version const {version!r} != validator {CONTRACT_VERSION!r}")

    one_of = properties.get("object", {}).get("oneOf", [])
    refs: list[str] = []
    if isinstance(one_of, list):
        for branch in one_of:
            if isinstance(branch, dict) and isinstance(branch.get("$ref"), str):
                refs.append(branch["$ref"])
    expected_refs = {
        "#/$defs/" + OBJECT_TYPE_TO_DEF.get(object_type, object_type)
        for object_type in PREFIX_BY_TYPE
    }
    actual_refs = set(refs)
    if actual_refs != expected_refs:
        errors.append(
            "Envelope.object.oneOf does not cover every object type: "
            f"missing={sorted(expected_refs - actual_refs)} extra={sorted(actual_refs - expected_refs)}"
        )
    for object_type, def_name in [(name, OBJECT_TYPE_TO_DEF.get(name, name)) for name in PREFIX_BY_TYPE]:
        if def_name not in defs:
            errors.append(f"$defs: missing definition {def_name!r} for object_type {object_type!r}")

    def audit(node: Any, path: str) -> None:
        if not isinstance(node, dict):
            return
        for key, child in node.items():
            if key in ("properties", "$defs"):
                if not isinstance(child, dict):
                    errors.append(f"{path}.{key}: must be an object")
                    continue
                for name, sub in child.items():
                    audit(sub, f"{path}.{key}.{name}")
                continue
            if key in ("items", "additionalProperties"):
                audit(child, f"{path}.{key}")
                continue
            if key == "oneOf":
                if not isinstance(child, list) or not child:
                    errors.append(f"{path}.oneOf: must be a non-empty list")
                    continue
                for index, sub in enumerate(child):
                    audit(sub, f"{path}.oneOf[{index}]")
                continue
            if key in ("required", "enum"):
                continue
            if key not in SCHEMA_KEYWORDS:
                errors.append(f"{path}: unsupported schema keyword {key!r}")
                continue
            if key == "type":
                names = child if isinstance(child, list) else [child]
                bad = [name for name in names if not isinstance(name, str) or name not in TYPE_NAMES]
                if bad:
                    errors.append(f"{path}.type: unsupported type names {bad!r}")

    audit(root, "$")
    return errors


def validate_jsonl(text: str, schema: dict[str, Any] | None = None) -> tuple[int, list[str]]:
    """Validate one envelope per non-empty line. Returns (checked, errors)."""
    root = schema or load_schema()
    checked = 0
    errors: list[str] = []
    for line_no, raw in enumerate(text.splitlines(), 1):
        if not raw.strip():
            continue
        checked += 1
        try:
            doc = json.loads(raw)
        except json.JSONDecodeError as exc:
            errors.append(f"line {line_no}: invalid JSON: {exc}")
            continue
        for error in validate_document(doc, root):
            errors.append(f"line {line_no}: {error}")
    return checked, errors


def make_envelope(object_type: str, obj: dict[str, Any]) -> dict[str, Any]:
    return {
        "contract_version": CONTRACT_VERSION,
        "object_type": object_type,
        "object": obj,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="loregraph.contract", description="Validate KB contract envelopes")
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("validate", help="validate one envelope JSON file or a JSONL batch")
    check.add_argument("file", help="envelope JSON (default) or JSONL file (--jsonl)")
    check.add_argument("--text", help="optional UTF-8 source text for Evidence quote verification")
    check.add_argument("--jsonl", action="store_true", help="validate one envelope per line")
    sub.add_parser("check-schema", help="check schema $ref wiring and object-type coverage")
    args = parser.parse_args(argv)

    if args.command == "check-schema":
        errors = schema_integrity_errors()
        print(json.dumps({"ok": not errors, "errors": errors}, ensure_ascii=False, indent=2))
        return 0 if not errors else 1

    if args.jsonl and args.text:
        print(json.dumps({"ok": False, "errors": ["--jsonl and --text cannot be combined"]}, ensure_ascii=False, indent=2))
        return 2

    try:
        if args.jsonl:
            text = Path(args.file).read_text(encoding="utf-8")
            checked, errors = validate_jsonl(text)
            print(json.dumps({"ok": not errors, "checked": checked, "errors": errors}, ensure_ascii=False, indent=2))
            return 0 if not errors else 1
        with open(args.file, "r", encoding="utf-8") as handle:
            doc = json.load(handle)
        source_text = Path(args.text).read_text(encoding="utf-8") if args.text else None
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "errors": [f"input error: {exc}"]}, ensure_ascii=False, indent=2))
        return 2

    errors = validate_document(doc, text=source_text)
    print(json.dumps({"ok": not errors, "errors": errors}, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
