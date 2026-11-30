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
import sys
from pathlib import Path
from typing import List

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from build_docs import REQUIRED_LOCALES, count_pdf_pages  # noqa: E402
from generate_manifest import build_driver_pack_v3  # noqa: E402


def validate_repo_pack(
    libraries_root: Path,
    schemas_dir: Path,
    docs_root: Path,
    pack_dir: Path,
    pdf_dir: Path | None = None,
    check_freshness: bool = True,
    source_ref: str | None = None,
) -> List[str]:
    pack_core, l10n_bundles, errors = build_driver_pack_v3(
        search_root=libraries_root,
        schemas_dir=schemas_dir,
        docs_root=docs_root,
        source_ref=source_ref,
    )

    if not pack_core["drivers"]:
        errors.append("No drivers with kcomp.meta.json found")

    if check_freshness:
        core_path = pack_dir / "pack-core.json"
        if not core_path.is_file():
            errors.append(f"[FRESHNESS] Missing generated file: {core_path}")
        else:
            existing_core = json.loads(core_path.read_text(encoding="utf-8"))
            # Compare everything except sourceRef if caller didn't pin source_ref
            expected_core = dict(pack_core)
            if source_ref is None:
                expected_core["sourceRef"] = existing_core.get("sourceRef", expected_core["sourceRef"])
            if existing_core != expected_core:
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
