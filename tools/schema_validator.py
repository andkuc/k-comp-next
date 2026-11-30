#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Andreas Kucher
"""
Zero-dependency Draft 2020-12 JSON Schema validator for K-Comp v3 schemas.
Also delegates to the third-party `jsonschema` package if installed.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, List
from urllib.parse import urlparse


def _matches_type(value: Any, expected: str) -> bool:
    if expected == "object":
        return isinstance(value, dict)
    if expected == "array":
        return isinstance(value, list)
    if expected == "string":
        return isinstance(value, str)
    if expected == "boolean":
        return isinstance(value, bool)
    if expected == "null":
        return value is None
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    return True


def _resolve_ref(ref: str, root_schema: dict) -> dict:
    if not ref.startswith("#/"):
        raise ValueError(f"Unsupported external $ref: {ref}")
    cur: Any = root_schema
    for part in ref[2:].split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        cur = cur[part]
    return cur


def _canonical_key(val: Any) -> str:
    return json.dumps(val, sort_keys=True, ensure_ascii=False)


def _validate_node(instance: Any, schema: dict, root: dict, path: str) -> List[str]:
    errors: List[str] = []

    if "$ref" in schema:
        target = _resolve_ref(schema["$ref"], root)
        errors.extend(_validate_node(instance, target, root, path))

    if "const" in schema:
        if instance != schema["const"] or type(instance) is not type(schema["const"]):
            errors.append(f"{path}: expected const {schema['const']!r}, got {instance!r}")

    if "enum" in schema:
        if not any(instance == opt and type(instance) is type(opt) for opt in schema["enum"]):
            errors.append(f"{path}: value {instance!r} not in enum {schema['enum']!r}")

    if "type" in schema:
        expected_types = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
        if not any(_matches_type(instance, t) for t in expected_types):
            errors.append(f"{path}: expected type {expected_types}, got {type(instance).__name__}")
            return errors

    if isinstance(instance, str):
        if "minLength" in schema and len(instance) < schema["minLength"]:
            errors.append(f"{path}: string shorter than minLength {schema['minLength']}")
        if "pattern" in schema and re.search(schema["pattern"], instance) is None:
            errors.append(f"{path}: string {instance!r} does not match pattern {schema['pattern']!r}")
        if schema.get("format") == "uri":
            parsed = urlparse(instance)
            if not (parsed.scheme and parsed.netloc):
                errors.append(f"{path}: invalid URI {instance!r}")

    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"{path}: value {instance} < minimum {schema['minimum']}")
        if "exclusiveMinimum" in schema and instance <= schema["exclusiveMinimum"]:
            errors.append(f"{path}: value {instance} <= exclusiveMinimum {schema['exclusiveMinimum']}")

    if isinstance(instance, list):
        if "minItems" in schema and len(instance) < schema["minItems"]:
            errors.append(f"{path}: array has {len(instance)} items, minItems is {schema['minItems']}")
        if schema.get("uniqueItems"):
            seen = set()
            for item in instance:
                ck = _canonical_key(item)
                if ck in seen:
                    errors.append(f"{path}: duplicate item {item!r} violates uniqueItems")
                    break
                seen.add(ck)
        if "contains" in schema:
            if not any(len(_validate_node(item, schema["contains"], root, path)) == 0 for item in instance):
                errors.append(f"{path}: array does not contain an item matching 'contains'")
        if "items" in schema and isinstance(schema["items"], dict):
            for idx, item in enumerate(instance):
                errors.extend(_validate_node(item, schema["items"], root, f"{path}[{idx}]"))

    if isinstance(instance, dict):
        for req_key in schema.get("required", []):
            if req_key not in instance:
                errors.append(f"{path}: missing required property '{req_key}'")

        props = schema.get("properties", {})
        addl = schema.get("additionalProperties", True)
        for key, val in instance.items():
            child_path = f"{path}.{key}"
            if key in props:
                errors.extend(_validate_node(val, props[key], root, child_path))
            elif addl is False:
                errors.append(f"{path}: unexpected additional property '{key}'")
            elif isinstance(addl, dict):
                errors.extend(_validate_node(val, addl, root, child_path))

    for sub in schema.get("allOf", []):
        errors.extend(_validate_node(instance, sub, root, path))

    if "if" in schema:
        cond_ok = len(_validate_node(instance, schema["if"], root, path)) == 0
        if cond_ok and "then" in schema:
            errors.extend(_validate_node(instance, schema["then"], root, path))
        elif not cond_ok and "else" in schema:
            errors.extend(_validate_node(instance, schema["else"], root, path))

    return errors


def validate_against_schema(instance: Any, schema: dict) -> List[str]:
    """Validate JSON data against a Draft 2020-12 schema dict; returns list of error strings."""
    errors = _validate_node(instance, schema, schema, "$")

    # Cross-check with third-party jsonschema if available in the environment
    try:
        import jsonschema  # type: ignore
        validator = jsonschema.Draft202012Validator(schema, format_checker=jsonschema.FormatChecker())
        for err in sorted(validator.iter_errors(instance), key=lambda e: list(e.path)):
            loc = "$" + "".join(f"[{p}]" if isinstance(p, int) else f".{p}" for p in err.path)
            msg = f"{loc}: {err.message}"
            if msg not in errors:
                errors.append(msg)
    except ImportError:
        pass

    return errors


def load_schema(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))
