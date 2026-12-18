#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Andreas Kucher
"""
CI Drift, Schema, Hygiene, and Artifact Freshness Validator for K-Comp Driver Pack v3.

Exits non-zero if:
- Any kcomp.meta.json, pack-core.json, or pack-l10n.<lang>.json violates its Draft 2020-12 schema
- Any public C function in src/kcomp_<id>.h is undocumented or stale in kcomp.meta.json / i18n.*.apiDocs
- Any required locale (en, de, sq) is missing in kcomp.meta.json or docs/modules/<slug>/
- Any forbidden brand/school term or unsafe HTML/SVG construct appears
- Generated dist/packs/kcomp-avr-v2/*.json files are out of date relative to sources
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import List

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from build_docs import (  # noqa: E402
    DRIVER_FUNC_REF_RE,
    DRIVER_SAMPLE_RE,
    REQUIRED_LOCALES,
    SIGNAL_FLOW_FACT_LABELS,
    count_pdf_pages,
)
from generate_manifest import UNRELEASED_SOURCE_REF, build_driver_pack_v3  # noqa: E402
from hygiene import audit_html_fragment, scan_json_for_forbidden_terms  # noqa: E402
from verify_examples import collect_compile_targets  # noqa: E402

ALLOWED_PLACEHOLDER_RE = re.compile(r"^\{\{(?:PIN_[A-Z0-9_]+|SUFFIX|SERVO_SLOT|I2C_ADDR)\}\}$")


def validate_code_templates_and_examples_contract(pack_core: dict) -> List[str]:
    """Verify Part A contract: parameterized non-blocking codeTemplates + standalone example.code."""
    issues: List[str] = []
    drivers = pack_core.get("drivers", [])
    for drv in drivers:
        did = drv.get("driverId", "?")
        lib = drv.get("library", "")
        templates = drv.get("codeTemplates")
        if not isinstance(templates, dict) or "default" not in templates:
            issues.append(f"[PART-A] {did}: missing codeTemplates.default")
        else:
            if len(drv.get("componentIds", [])) > 1:
                for cid in drv["componentIds"]:
                    if cid not in templates:
                        issues.append(f"[PART-A] {did}: missing per-component codeTemplates['{cid}']")
            if did == "motor_i2c" and "dual" not in templates:
                issues.append(f"[PART-A] {did}: missing variant codeTemplates['dual']")
            for key, tpl in templates.items():
                if not tpl.get("includes"):
                    issues.append(f"[PART-A] {did}.codeTemplates.{key}: empty includes")
                if tpl.get("helpers"):
                    issues.append(f"[PART-A] {did}.codeTemplates.{key}: demo helpers must not be in configurator codeTemplates")
                for section in ("includes", "defines", "globals", "setup", "loop"):
                    for line in tpl.get(section, []):
                        for ph in re.findall(r"\{\{[^}]+\}\}", line):
                            if not ALLOWED_PLACEHOLDER_RE.match(ph):
                                issues.append(f"[PART-A] {did}.codeTemplates.{key}.{section}: unsupported placeholder {ph}")
                        code_part = line.split("//", 1)[0]
                        if section in ("setup", "loop") and re.search(r"\bdelay\s*\(", code_part):
                            issues.append(f"[PART-A] {did}.codeTemplates.{key}.{section}: blocking delay() forbidden")
                        if section == "loop" and re.search(r"\bSerial\.print", code_part):
                            issues.append(f"[PART-A] {did}.codeTemplates.{key}.loop: demo Serial.print forbidden")

        example = drv.get("example")
        if not isinstance(example, dict) or not example.get("code"):
            issues.append(f"[PART-A] {did}: missing DriverSpec.example.code")
        else:
            code = example["code"]
            if "void setup()" not in code or "void loop()" not in code:
                issues.append(f"[PART-A] {did}: example.code must define void setup() and void loop()")
            if lib and f"#include <{lib}.h>" not in code:
                issues.append(f"[PART-A] {did}: example.code must include <{lib}.h>")

    try:
        collect_compile_targets(pack_core)
    except Exception as exc:
        issues.append(f"[PART-A] compile target generation failed: {exc}")

    return issues


def validate_structured_l10n_contract(l10n_bundles: dict) -> List[str]:
    """Verify Part B structured pack-l10n contract (no legacy guideHtml/labTasksHtml, clean HTML, cross-locale parity)."""
    issues: List[str] = []
    for loc in REQUIRED_LOCALES:
        bundle = l10n_bundles.get(loc)
        if not isinstance(bundle, dict):
            issues.append(f"[L10N] Missing bundle for locale '{loc}'")
            continue
        for err in scan_json_for_forbidden_terms(bundle):
            issues.append(f"[HYGIENE] pack-l10n.{loc}.json {err}")

        for cid, phys in bundle.get("physics", {}).items():
            if "guideHtml" in phys:
                issues.append(f"[L10N] pack-l10n.{loc}.json physics.{cid}: legacy 'guideHtml' must be omitted")
            if not phys.get("summary"):
                issues.append(f"[L10N] pack-l10n.{loc}.json physics.{cid}: missing structured 'summary'")
            elec_secs = phys.get("electricalSections", [])
            if not elec_secs:
                issues.append(f"[L10N] pack-l10n.{loc}.json physics.{cid}: missing 'electricalSections'")
            for sec in elec_secs:
                body = sec.get("bodyHtml", "")
                if "TOK0" in body:
                    issues.append(f"[HTML] pack-l10n.{loc}.json physics.{cid}.electricalSections.{sec.get('id')}: leaked TOK0")
                for h_err in audit_html_fragment(body, allow_svg=False):
                    issues.append(f"[HTML] pack-l10n.{loc}.json physics.{cid}.electricalSections.{sec.get('id')}: {h_err}")
            for fact in phys.get("facts", []):
                if fact.get("label", "").strip().lower() in SIGNAL_FLOW_FACT_LABELS:
                    issues.append(f"[L10N] pack-l10n.{loc}.json physics.{cid}.facts: redundant signal-flow bullet '{fact['label']}'")

        for did, drv in bundle.get("drivers", {}).items():
            if "guideHtml" in drv:
                issues.append(f"[L10N] pack-l10n.{loc}.json drivers.{did}: legacy 'guideHtml' must be omitted")
            if "labTasksHtml" in drv:
                issues.append(f"[L10N] pack-l10n.{loc}.json drivers.{did}: legacy 'labTasksHtml' must be omitted")
            for sec in drv.get("sections", []):
                title = sec.get("title", "")
                body = sec.get("bodyHtml", "")
                if DRIVER_FUNC_REF_RE.search(title):
                    issues.append(f"[L10N] pack-l10n.{loc}.json drivers.{did}.sections: Function Reference must be omitted ('{title}')")
                if DRIVER_SAMPLE_RE.search(title):
                    issues.append(f"[L10N] pack-l10n.{loc}.json drivers.{did}.sections: Sample Program must be omitted ('{title}')")
                if "TOK0" in body:
                    issues.append(f"[HTML] pack-l10n.{loc}.json drivers.{did}.sections.{sec.get('id')}: leaked TOK0")
                for h_err in audit_html_fragment(body, allow_svg=False):
                    issues.append(f"[HTML] pack-l10n.{loc}.json drivers.{did}.sections.{sec.get('id')}: {h_err}")

    # Cross-locale section ID parity
    en_bundle = l10n_bundles.get("en", {})
    for loc in ("de", "sq"):
        other = l10n_bundles.get(loc, {})
        for cid, en_phys in en_bundle.get("physics", {}).items():
            en_ids = [s.get("id") for s in en_phys.get("electricalSections", [])]
            ot_ids = [s.get("id") for s in other.get("physics", {}).get(cid, {}).get("electricalSections", [])]
            if en_ids != ot_ids:
                issues.append(f"[L10N] physics.{cid}.electricalSections IDs differ en={en_ids} vs {loc}={ot_ids}")
        for did, en_drv in en_bundle.get("drivers", {}).items():
            en_ids = [s.get("id") for s in en_drv.get("sections", [])]
            ot_ids = [s.get("id") for s in other.get("drivers", {}).get(did, {}).get("sections", [])]
            if en_ids != ot_ids:
                issues.append(f"[L10N] drivers.{did}.sections IDs differ en={en_ids} vs {loc}={ot_ids}")

    return issues


def validate_repo_pack(
    libraries_root: Path,
    schemas_dir: Path,
    docs_root: Path,
    pack_dir: Path,
    pdf_dir: Path | None = None,
    check_freshness: bool = True,
    source_ref: str = UNRELEASED_SOURCE_REF,
) -> List[str]:
    pack_core, l10n_bundles, errors = build_driver_pack_v3(
        search_root=libraries_root,
        schemas_dir=schemas_dir,
        docs_root=docs_root,
        source_ref=source_ref,
    )

    if not pack_core["drivers"]:
        errors.append("No drivers with kcomp.meta.json found")

    errors.extend(validate_code_templates_and_examples_contract(pack_core))
    errors.extend(validate_structured_l10n_contract(l10n_bundles))

    if check_freshness:
        core_path = pack_dir / "pack-core.json"
        if not core_path.is_file():
            errors.append(f"[FRESHNESS] Missing generated file: {core_path}")
        else:
            existing_core = json.loads(core_path.read_text(encoding="utf-8"))
            existing_ref = existing_core.get("sourceRef")
            if existing_ref != source_ref:
                # The checked-in pack must not carry a commit or tag stamp: only release
                # builds stamp one (generate_manifest.py --source-ref <tag>).
                errors.append(
                    f"[FRESHNESS] {core_path}: sourceRef is {existing_ref!r}, expected {source_ref!r}; "
                    "re-run tools/generate_manifest.py without --source-ref"
                )
            if {**existing_core, "sourceRef": source_ref} != pack_core:
                errors.append(f"[FRESHNESS] {core_path} is out of date; re-run tools/generate_manifest.py")

        for loc in REQUIRED_LOCALES:
            l10n_path = pack_dir / f"pack-l10n.{loc}.json"
            if not l10n_path.is_file():
                errors.append(f"[FRESHNESS] Missing generated file: {l10n_path}")
            else:
                existing_l10n = json.loads(l10n_path.read_text(encoding="utf-8"))
                if existing_l10n != l10n_bundles[loc]:
                    errors.append(f"[FRESHNESS] {l10n_path} is out of date; re-run tools/generate_manifest.py")

    if pdf_dir is not None:
        for drv in pack_core["drivers"]:
            slug = drv.get("docRef", {}).get("slug")
            if not slug:
                continue
            for loc in REQUIRED_LOCALES:
                pdf_path = pdf_dir / slug / f"{slug}.{loc}.pdf"
                if not pdf_path.is_file():
                    errors.append(f"[PDF] Missing rendered PDF: {pdf_path}")
                else:
                    pages = count_pdf_pages(pdf_path)
                    if not (2 <= pages <= 3):
                        errors.append(f"[PDF] {pdf_path}: expected 2-3 A4 pages, got {pages}")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate K-Comp Driver Pack v3 SSOT & docs")
    parser.add_argument("--libraries-root", default="avr/libraries")
    parser.add_argument("--schemas-dir", default="schemas")
    parser.add_argument("--docs-root", default="docs/modules")
    parser.add_argument("--pack-dir", default="dist/packs/kcomp-avr-v2")
    parser.add_argument("--pdf-dir", default="dist/docs")
    parser.add_argument("--skip-freshness", action="store_true")
    parser.add_argument("--skip-pdf-check", action="store_true")
    args = parser.parse_args()

    errors = validate_repo_pack(
        libraries_root=Path(args.libraries_root).resolve(),
        schemas_dir=Path(args.schemas_dir).resolve(),
        docs_root=Path(args.docs_root).resolve(),
        pack_dir=Path(args.pack_dir).resolve(),
        pdf_dir=None if args.skip_pdf_check else Path(args.pdf_dir).resolve(),
        check_freshness=not args.skip_freshness,
    )

    if errors:
        print(f"[FAIL] Validation found {len(errors)} issue(s):")
        for err in errors:
            print(f"  - {err}")
        return 1

    print("[OK] K-Comp Driver Pack v3 validation passed with 0 issues.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
