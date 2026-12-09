#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Andreas Kucher
"""
K-Comp Web Configurator & SSOT Driver-Pack v3 Generator (Ticket #22).

Scans all kcomp_* libraries and:
1. Emits backwards-compatible legacy kcomp-manifest.json (schema_version 2.0.0).
2. Merges parsed C header SSOT (macros, structs, enums, typedefs, function
   signatures & parameters) with per-library kcomp.meta.json (kcomp-meta/3) and
   sanitized docs fragments (docs/modules/<slug>/{en,de,sq}.md) to emit the
   two-part v3 Driver Pack:
     - dist/packs/kcomp-avr-v2/pack-core.json           (kcomp-driver-pack/3)
     - dist/packs/kcomp-avr-v2/pack-l10n.{en,de,sq}.json (kcomp-driver-pack-l10n/3)
3. Enforces strict header <-> meta drift checks, localization completeness,
   hygiene guardrails, and Draft 2020-12 JSON Schema validation.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from build_docs import REQUIRED_LOCALES, ParsedModuleDoc, collect_docs_bundle  # noqa: E402
from hygiene import (  # noqa: E402
    audit_html_fragment,
    scan_json_for_forbidden_terms,
    validate_signal_flow_mcu,
)
from schema_validator import load_schema, validate_against_schema  # noqa: E402

DEFAULT_PACK_ID = "kcomp-avr-v2"
DEFAULT_CODE_PROFILE_ID = "kcomp-avr"
DEFAULT_LANGUAGE = "c"
DEFAULT_SOURCE_REPO = "https://github.com/andkuc/k-comp-next"


def discover_libraries(search_root: Path) -> List[Path]:
    libs: List[Path] = []
    for root, dirs, files in os.walk(search_root):
        dirs.sort()
        base = os.path.basename(root)
        if base.startswith("kcomp_") and "library.properties" in files:
            libs.append(Path(root))
            dirs[:] = []
    return sorted(libs, key=lambda p: p.name)


def parse_properties(path: Path) -> dict:
    props: dict = {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        props[k.strip()] = v.strip()
    return props


def _strip_c_comments(src: str) -> str:
    no_block = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
    return re.sub(r"//.*", "", no_block)


def _split_top_level_commas(text: str) -> List[str]:
    parts: List[str] = []
    depth = 0
    cur: List[str] = []
    for ch in text:
        if ch in "([<":
            depth += 1
        elif ch in ")]>":
            depth = max(0, depth - 1)
        if ch == "," and depth == 0:
            part = "".join(cur).strip()
            if part:
                parts.append(part)
            cur = []
        else:
            cur.append(ch)
    tail = "".join(cur).strip()
    if tail:
        parts.append(tail)
    return parts


def _parse_c_param(raw_param: str) -> Optional[dict]:
    p = re.sub(r"\s+", " ", raw_param.strip())
    if not p or p == "void":
        return None
    default_val: Optional[str] = None
    if "=" in p:
        left, right = p.split("=", 1)
        p = left.strip()
        default_val = right.strip()

    # Function pointer parameter e.g. void (*cb)(void)
    fp_m = re.match(r"^(.+?)\(\s*\*\s*([A-Za-z_]\w*)\s*\)\s*(\(.*\))$", p)
    if fp_m:
        param_name = fp_m.group(2)
        param_type = f"{fp_m.group(1).strip()} (*){fp_m.group(3).strip()}"
    else:
        # Standard C/C++ parameter: type + optional pointer/ref + identifier + optional array suffix
        m = re.match(r"^(.+?)([A-Za-z_]\w*)(\s*\[[^\]]*\])?$", p)
        if not m:
            return {"name": "arg", "type": p}
        param_type = m.group(1).strip()
        param_name = m.group(2).strip()
        if m.group(3):
            param_type = f"{param_type}{m.group(3).strip()}"

    res: dict = {"name": param_name, "type": param_type}
    if default_val is not None:
        res["defaultValue"] = default_val
        res["optional"] = True
    return res


def _parse_macros_and_types_from_text(raw_txt: str, include_guard_name: Optional[str] = None) -> Tuple[List[str], List[dict]]:
    macros: List[str] = []
    types: List[dict] = []

    for line in raw_txt.splitlines():
        s = line.strip()
        m = re.match(r"^#\s*define\s+([A-Za-z_]\w*)(?:\s+(.+))?$", s)
        if m:
            name = m.group(1)
            val = (m.group(2) or "").strip()
            if include_guard_name and name == include_guard_name:
                continue
            if name.startswith("KCOMP_") and name.endswith("_H") and not val:
                continue
            if name not in macros:
                macros.append(name)

    clean = _strip_c_comments(raw_txt)

    # Struct definitions: struct Foo { ... };
    for m in re.finditer(r"\bstruct\s+([A-Za-z_]\w*)\s*\{([^}]*)\}\s*;", clean, flags=re.S):
        name = m.group(1)
        body = m.group(2)
        fields = [
            re.sub(r"\s+", " ", f.strip()) + ";"
            for f in body.split(";")
            if f.strip()
        ]
        types.append({"kind": "struct", "name": name, "fields": fields})

    # Enum definitions: enum [class] Foo [: type] { ... };
    for m in re.finditer(r"\benum(?:\s+class)?\s+([A-Za-z_]\w*)(?:\s*:\s*[^\{]+)?\s*\{([^}]*)\}\s*;", clean, flags=re.S):
        name = m.group(1)
        body = m.group(2)
        values = [re.sub(r"\s+", " ", v.strip()) for v in body.split(",") if v.strip()]
        types.append({"kind": "enum", "name": name, "values": values})

    # Typedef declarations (single-line, including function pointers)
    for m in re.finditer(r"\btypedef\s+([^;{}]+);", clean):
        stmt = re.sub(r"\s+", " ", m.group(1).strip())
        fp_m = re.search(r"\(\s*\*\s*([A-Za-z_]\w*)\s*\)", stmt)
        if fp_m:
            tname = fp_m.group(1)
        else:
            id_m = re.search(r"([A-Za-z_]\w*)\s*(?:\[[^\]]*\])?$", stmt)
            if not id_m:
                continue
            tname = id_m.group(1)
        types.append({"kind": "typedef", "name": tname, "definition": f"typedef {stmt};"})

    return macros, types


def parse_header_api(header_path: Path, libraries_root: Optional[Path] = None) -> dict:
    """Parse complete public C API (tags, macros, types, function signatures & params) from a header."""
    raw_txt = header_path.read_text(encoding="utf-8", errors="replace")
    meta: dict = {}
    for tag in ("module", "title", "targets", "bus", "timers", "sram_bytes"):
        m = re.search(rf"//\s*@{tag}\s+(.+)", raw_txt)
        if m:
            meta[tag] = m.group(1).strip()

    guard_m = re.search(r"#\s*ifndef\s+([A-Za-z_]\w*)", raw_txt)
    guard_name = guard_m.group(1) if guard_m else None

    macros, types = _parse_macros_and_types_from_text(raw_txt, include_guard_name=guard_name)

    # Also pull shared typedefs from local #include "kcomp_*.h" headers (e.g. kcomp_button.h)
    if libraries_root is not None:
        seen_type_names = {t["name"] for t in types}
        for inc_m in re.finditer(r'#\s*include\s+"(kcomp_[a-z0-9_]+\.h)"', raw_txt):
            inc_name = inc_m.group(1)
            inc_lib = inc_name[:-2]
            inc_path = libraries_root / inc_lib / "src" / inc_name
            if inc_path.is_file() and inc_path.resolve() != header_path.resolve():
                inc_raw = inc_path.read_text(encoding="utf-8", errors="replace")
                _, inc_types = _parse_macros_and_types_from_text(inc_raw)
                for t in inc_types:
                    if t["name"] not in seen_type_names:
                        types.append(t)
                        seen_type_names.add(t["name"])

    # Remove struct/enum/class/inline blocks before scanning top-level function prototypes
    clean = _strip_c_comments(raw_txt)
    clean_no_pp = "\n".join(
        line for line in clean.splitlines() if not line.lstrip().startswith("#")
    )
    # Strip brace bodies (handles non-nested struct/enum/inline blocks cleanly)
    stripped_blocks = re.sub(r"\{[^{}]*\}", ";", clean_no_pp)

    functions: List[dict] = []
    legacy_sigs: List[str] = []

    for stmt_raw in stripped_blocks.split(";"):
        stmt = re.sub(r"\s+", " ", stmt_raw.strip())
        if not stmt:
            continue
        if stmt.startswith(("typedef ", "struct ", "enum ", "class ", "extern ", "using ", "namespace ")):
            continue
        if "(" not in stmt or not stmt.endswith(")"):
            continue
        if re.match(r"^(if|for|while|switch|return)\b", stmt):
            continue

        # Parse: <return_type> <fn_name>(<params>)
        fn_m = re.match(r"^(.+?)\b([A-Za-z_]\w*)\s*\((.*)\)$", stmt)
        if not fn_m:
            continue
        ret_type = fn_m.group(1).strip()
        fn_name = fn_m.group(2).strip()
        params_raw = fn_m.group(3).strip()

        parsed_params: List[dict] = []
        if params_raw and params_raw != "void":
            for raw_p in _split_top_level_commas(params_raw):
                pobj = _parse_c_param(raw_p)
                if pobj is not None:
                    parsed_params.append(pobj)

        sig = f"{ret_type} {fn_name}({params_raw});"
        legacy_sigs.append(sig)
        functions.append({
            "name": fn_name,
            "sig": sig,
            "returns": ret_type,
            "params": parsed_params,
        })

    meta["macros"] = macros
    meta["types"] = types
    meta["parsed_functions"] = functions
    meta["functions"] = legacy_sigs
    return meta


def parse_header_metadata(header_path: Path) -> dict:
    """Backwards-compatible wrapper used by legacy callers."""
    return parse_header_api(header_path)


def parse_domain(display_name: str) -> dict:
    """Extract numeric domain prefix and label from 'K-Comp 02 Environment - BMP280'."""
    m = re.match(r"^K-Comp\s+(\d{2})\s+([^-]+?)\s*-\s*(.+)$", display_name)
    if m:
        return {
            "code": m.group(1),
            "label": m.group(2).strip(),
            "short_name": m.group(3).strip(),
        }
    return {"code": "99", "label": "Other", "short_name": display_name}


def build_manifest(search_root: Path, version: str) -> dict:
    """Build legacy kcomp-manifest.json (schema_version 2.0.0)."""
    libs = discover_libraries(search_root)
    modules = []

    for lib_dir in libs:
        lib_id = lib_dir.name
        props = parse_properties(lib_dir / "library.properties")
        display_name = props.get("name", lib_id)
        domain = parse_domain(display_name)

        header_path = lib_dir / "src" / f"{lib_id}.h"
        hmeta = parse_header_api(header_path, search_root) if header_path.is_file() else {"functions": []}

        targets = [t.strip() for t in hmeta.get("targets", props.get("architectures", "avr")).split(",") if t.strip()]
        depends = [d.strip() for d in props.get("depends", "").split(",") if d.strip()]

        examples = []
        ex_dir = lib_dir / "examples"
        if ex_dir.is_dir():
            for ino in sorted(ex_dir.rglob("*.ino")):
                examples.append({
                    "name": ino.stem,
                    "path": ino.relative_to(lib_dir).as_posix(),
                })

        modules.append({
            "id": hmeta.get("module", lib_id.replace("kcomp_", "", 1)),
            "library": lib_id,
            "header": f"{lib_id}.h",
            "display_name": display_name,
            "domain_code": domain["code"],
            "domain": domain["label"],
            "title": hmeta.get("title", domain["short_name"]),
            "version": props.get("version", version),
            "category": props.get("category", "Uncategorized"),
            "sentence": props.get("sentence", ""),
            "targets": targets,
            "bus": hmeta.get("bus", ""),
            "timers": hmeta.get("timers", "none"),
            "sram_bytes": hmeta.get("sram_bytes", "unknown"),
            "depends": depends,
            "functions": hmeta.get("functions", []),
            "examples": examples,
        })

    modules.sort(key=lambda m: (m["domain_code"], m["library"]))

    return {
        "schema_version": "2.0.0",
        "ecosystem": "K-Comp",
        "license": "MIT",
        "repository": "https://github.com/andkuc/k-comp",
        "module_count": len(modules),
        "modules": modules,
    }


def _detect_git_ref(repo_root: Path) -> str:
    try:
        out = subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=str(repo_root),
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        if out:
            return out
    except Exception:
        pass
    return "main"


def _default_call_expr(fn: dict) -> str:
    arg_list = ", ".join(p["name"] for p in fn["params"] if not p.get("optional"))
    return f"{fn['name']}({arg_list})"


def build_driver_pack_v3(
    search_root: Path,
    schemas_dir: Path,
    docs_root: Optional[Path] = None,
    pack_id: str = DEFAULT_PACK_ID,
    pack_version: str = "2.0.0",
    code_profile_id: str = DEFAULT_CODE_PROFILE_ID,
    language: str = DEFAULT_LANGUAGE,
    source_repo: str = DEFAULT_SOURCE_REPO,
    source_ref: Optional[str] = None,
) -> Tuple[dict, Dict[str, dict], List[str]]:
    """
    Build pack-core.json (kcomp-driver-pack/3) and pack-l10n.<lang>.json
    (kcomp-driver-pack-l10n/3) from all libraries containing kcomp.meta.json.

    Returns (pack_core, l10n_by_locale, errors).
    """
    meta_schema = load_schema(schemas_dir / "kcomp-meta-v3.schema.json")
    core_schema = load_schema(schemas_dir / "kcomp-driver-pack-v3.schema.json")
    l10n_schema = load_schema(schemas_dir / "kcomp-driver-pack-l10n-v3.schema.json")

    errors: List[str] = []
    libs = discover_libraries(search_root)

    docs_by_slug: Dict[str, Dict[str, ParsedModuleDoc]] = {}
    if docs_root is not None and docs_root.is_dir():
        docs_by_slug, doc_errors = collect_docs_bundle(docs_root, pack_id=pack_id)
        errors.extend(doc_errors)

    drivers: List[dict] = []
    supported_mcus: List[str] = []
    l10n_bundles: Dict[str, dict] = {
        loc: {
            "schema": "kcomp-driver-pack-l10n/3",
            "packId": pack_id,
            "locale": loc,
            "physics": {},
            "drivers": {},
        }
        for loc in REQUIRED_LOCALES
    }

    seen_driver_ids = set()

    for lib_dir in libs:
        meta_path = lib_dir / "kcomp.meta.json"
        if not meta_path.is_file():
            continue

        lib_id = lib_dir.name
        props = parse_properties(lib_dir / "library.properties")
        domain = parse_domain(props.get("name", lib_id))

        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{meta_path}: invalid JSON ({exc})")
            continue

        # 1. Schema validation for kcomp.meta.json
        for err in validate_against_schema(meta, meta_schema):
            errors.append(f"{lib_id}/kcomp.meta.json {err}")

        # 2. Hygiene check on kcomp.meta.json
        for err in scan_json_for_forbidden_terms(meta):
            errors.append(f"{lib_id}/kcomp.meta.json {err}")

        driver_id = meta.get("driverId", "")
        if driver_id in seen_driver_ids:
            errors.append(f"{lib_id}/kcomp.meta.json: duplicate driverId '{driver_id}'")
        seen_driver_ids.add(driver_id)

        # 3. Parse primary header SSOT
        header_path = lib_dir / "src" / f"{lib_id}.h"
        if not header_path.is_file():
            errors.append(f"{lib_id}: missing primary header src/{lib_id}.h")
            continue
        hapi = parse_header_api(header_path, search_root)
        header_fns = hapi["parsed_functions"]
        header_fn_names = [fn["name"] for fn in header_fns]
        header_fn_set = set(header_fn_names)

        meta_fns: dict = meta.get("functions", {})
        meta_fn_set = set(meta_fns.keys())

        # 4. Strict Header <-> Meta drift checks
        missing_in_meta = sorted(header_fn_set - meta_fn_set)
        stale_in_meta = sorted(meta_fn_set - header_fn_set)
        for fn_name in missing_in_meta:
            errors.append(f"[DRIFT] {lib_id}: public C function '{fn_name}' in {header_path.name} missing from kcomp.meta.json.functions")
        for fn_name in stale_in_meta:
            errors.append(f"[DRIFT] {lib_id}: stale function '{fn_name}' in kcomp.meta.json.functions not found in {header_path.name}")

        # Merge parsed header functions with behavioral annotations
        merged_functions: List[dict] = []
        for fn in header_fns:
            ann = meta_fns.get(fn["name"], {})
            entry: dict = {
                "name": fn["name"],
                "sig": fn["sig"],
                "call": ann.get("call") or _default_call_expr(fn),
                "phase": ann.get("phase", "read"),
                "returns": fn["returns"],
                "params": fn["params"],
            }
            if "blocking" in ann:
                entry["blocking"] = ann["blocking"]
            if "maxBlockingMs" in ann:
                entry["maxBlockingMs"] = ann["maxBlockingMs"]
            if "variant" in ann:
                entry["variant"] = ann["variant"]
            merged_functions.append(entry)

        api_spec: dict = {"functions": merged_functions}
        if hapi["macros"]:
            api_spec["macros"] = hapi["macros"]
        if hapi["types"]:
            api_spec["types"] = hapi["types"]

        for t in meta.get("targets", []):
            if t not in supported_mcus:
                supported_mcus.append(t)

        driver_spec: dict = {
            "driverId": driver_id,
            "library": lib_id,
            "entrypoint": f"{lib_id}.h",
            "domainCode": domain["code"],
            "componentIds": meta["componentIds"],
            "targets": meta["targets"],
            "compatByMcu": meta["compatByMcu"],
            "cardinality": meta["cardinality"],
            "sramBytes": meta["sramBytes"],
            "mcuResources": meta["mcuResources"],
            "conflictsWith": meta["conflictsWith"],
            "pinConstraints": meta["pinConstraints"],
            "loopContract": meta["loopContract"],
            "depends": meta.get("depends", []),
            "api": api_spec,
        }
        if "variants" in meta:
            driver_spec["variants"] = meta["variants"]
        if "flashBytes" in meta:
            driver_spec["flashBytes"] = meta["flashBytes"]
        if "codeTemplates" in meta:
            driver_spec["codeTemplates"] = meta["codeTemplates"]
        doc_slug = meta.get("docRef", {}).get("slug")
        if "example" in meta:
            driver_spec["example"] = meta["example"]
        elif doc_slug and doc_slug in docs_by_slug and "en" in docs_by_slug[doc_slug]:
            en_doc = docs_by_slug[doc_slug]["en"]
            if en_doc.driver_example_code:
                driver_spec["example"] = {
                    "code": en_doc.driver_example_code,
                    "sourceFile": f"docs/modules/{doc_slug}/en.md",
                    "ciCompiled": True,
                }
        if "docRef" in meta:
            driver_spec["docRef"] = meta["docRef"]

        drivers.append(driver_spec)

        # 5. Localization completeness & drift checks (en, de, sq)
        i18n = meta.get("i18n", {})

        for loc in REQUIRED_LOCALES:
            if loc not in i18n:
                errors.append(f"[L10N] {lib_id}/kcomp.meta.json: missing required locale '{loc}'")
                continue
            loc_block = i18n[loc]
            api_docs = loc_block.get("apiDocs", {})
            api_doc_keys = set(api_docs.keys())

            for fn_name in sorted(header_fn_set - api_doc_keys):
                errors.append(f"[DRIFT] {lib_id} [{loc}]: function '{fn_name}' missing from i18n.{loc}.apiDocs")
            for fn_name in sorted(api_doc_keys - header_fn_set):
                errors.append(f"[DRIFT] {lib_id} [{loc}]: stale key '{fn_name}' in i18n.{loc}.apiDocs")

            # Verify documented param names exist on the C function prototype
            header_params_by_fn = {
                fn["name"]: {p["name"] for p in fn["params"]} for fn in header_fns
            }
            for fn_name, fdoc in api_docs.items():
                if fn_name in header_params_by_fn and "params" in fdoc:
                    for pname in fdoc["params"]:
                        if pname not in header_params_by_fn[fn_name]:
                            errors.append(
                                f"[DRIFT] {lib_id} [{loc}]: apiDocs.{fn_name}.params.{pname} "
                                f"does not match any C parameter ({sorted(header_params_by_fn[fn_name])})"
                            )

            driver_l10n: dict = {
                "title": loc_block["title"],
                "summary": loc_block["summary"],
            }

            doc: Optional[ParsedModuleDoc] = None
            if doc_slug:
                if doc_slug not in docs_by_slug or loc not in docs_by_slug[doc_slug]:
                    errors.append(f"[DOCS] {lib_id} [{loc}]: missing Markdown doc docs/modules/{doc_slug}/{loc}.md")
                else:
                    doc = docs_by_slug[doc_slug][loc]
                    if doc.meta["driverId"] != driver_id:
                        errors.append(
                            f"[DOCS] {doc.path}: frontmatter driverId '{doc.meta['driverId']}' != '{driver_id}'"
                        )
                    comp_id = doc.meta["componentId"]
                    if comp_id not in meta["componentIds"]:
                        errors.append(
                            f"[DOCS] {doc.path}: frontmatter componentId '{comp_id}' not in {meta['componentIds']}"
                        )

            resolved_intro = loc_block.get("intro") or (doc.driver_intro if doc is not None else None)
            if resolved_intro:
                driver_l10n["intro"] = resolved_intro
            if "cardinalityNote" in loc_block:
                driver_l10n["cardinalityNote"] = loc_block["cardinalityNote"]
            if "loopHint" in loc_block:
                driver_l10n["loopHint"] = loc_block["loopHint"]

            driver_l10n["apiDocs"] = api_docs
            driver_l10n["pitfalls"] = loc_block["pitfalls"]

            if doc is not None:
                if doc.driver_sections:
                    driver_l10n["sections"] = [dict(sec) for sec in doc.driver_sections]
                    for sec in driver_l10n["sections"]:
                        for h_err in audit_html_fragment(sec["bodyHtml"], allow_svg=False):
                            errors.append(f"[HTML] {doc.path} driver.sections.{sec.get('id', '?')}: {h_err}")

            resolved_example_title = loc_block.get("exampleTitle") or (
                doc.driver_example_title if doc is not None else None
            )
            if resolved_example_title:
                driver_l10n["exampleTitle"] = resolved_example_title
            resolved_example_note = loc_block.get("exampleNote") or (
                doc.driver_example_note if doc is not None else None
            )
            if resolved_example_note:
                driver_l10n["exampleNote"] = resolved_example_note

            if doc is not None:
                for f_err in validate_signal_flow_mcu(doc.meta["flow"], doc.meta["flowDir"]):
                    errors.append(f"[DOCS] {doc.path}: {f_err}")
                for sec in doc.physics_electrical_sections:
                    for h_err in audit_html_fragment(sec["bodyHtml"], allow_svg=False):
                        errors.append(f"[HTML] {doc.path} physics.electricalSections.{sec.get('id', '?')}: {h_err}")

                physics_cids = meta["componentIds"]
                if "componentIds" in doc.meta and isinstance(doc.meta["componentIds"], list):
                    if set(doc.meta["componentIds"]) != set(meta["componentIds"]):
                        errors.append(
                            f"[DOCS] {doc.path}: frontmatter componentIds {doc.meta['componentIds']} != {meta['componentIds']}"
                        )
                    physics_cids = doc.meta["componentIds"]

                ideas_by_comp = doc.meta.get("ideasByComponent")
                if ideas_by_comp is not None and not isinstance(ideas_by_comp, dict):
                    errors.append(f"[DOCS] {doc.path}: frontmatter ideasByComponent must be a mapping")
                    ideas_by_comp = None

                for cid in physics_cids:
                    physics_entry: dict = {}
                    if doc.physics_summary:
                        physics_entry["summary"] = doc.physics_summary
                    comp_ideas = None
                    if isinstance(ideas_by_comp, dict) and cid in ideas_by_comp:
                        comp_ideas = ideas_by_comp[cid]
                    elif isinstance(doc.meta.get("ideas"), list):
                        comp_ideas = doc.meta["ideas"]
                    if comp_ideas:
                        physics_entry["ideas"] = [str(x) for x in comp_ideas]
                    physics_entry["electrical"] = doc.meta["electrical"]
                    if doc.physics_electrical_sections:
                        physics_entry["electricalSections"] = [dict(sec) for sec in doc.physics_electrical_sections]
                    if doc.physics_facts:
                        physics_entry["facts"] = [dict(f) for f in doc.physics_facts]
                    physics_entry["flowDir"] = doc.meta["flowDir"]
                    physics_entry["flow"] = doc.meta["flow"]
                    if doc.meta.get("flowNote"):
                        physics_entry["flowNote"] = doc.meta["flowNote"]
                    if doc.meta.get("hardwarePitfalls"):
                        physics_entry["hardwarePitfalls"] = doc.meta["hardwarePitfalls"]

                    l10n_bundles[loc]["physics"][cid] = physics_entry

            l10n_bundles[loc]["drivers"][driver_id] = driver_l10n

    drivers.sort(key=lambda d: (d.get("domainCode", "99"), d["driverId"]))
    supported_mcus = sorted(supported_mcus) or ["atmega328p"]

    for loc in REQUIRED_LOCALES:
        l10n_bundles[loc]["physics"] = dict(sorted(l10n_bundles[loc]["physics"].items()))
        l10n_bundles[loc]["drivers"] = dict(sorted(l10n_bundles[loc]["drivers"].items()))

    repo_root = schemas_dir.parent
    pack_core: dict = {
        "schema": "kcomp-driver-pack/3",
        "packId": pack_id,
        "packVersion": pack_version,
        "codeProfileId": code_profile_id,
        "language": language,
        "ecosystem": "K-Comp",
        "license": "MIT",
        "sourceRepo": source_repo,
        "sourceRef": source_ref or _detect_git_ref(repo_root),
        "locales": list(REQUIRED_LOCALES),
        "supportedMcus": supported_mcus,
        "drivers": drivers,
    }

    # Final schema + hygiene validation on generated outputs
    for err in validate_against_schema(pack_core, core_schema):
        errors.append(f"[SCHEMA] pack-core.json {err}")
    for err in scan_json_for_forbidden_terms(pack_core):
        errors.append(f"[HYGIENE] pack-core.json {err}")

    for loc in REQUIRED_LOCALES:
        bundle = l10n_bundles[loc]
        for err in validate_against_schema(bundle, l10n_schema):
            errors.append(f"[SCHEMA] pack-l10n.{loc}.json {err}")
        for err in scan_json_for_forbidden_terms(bundle):
            errors.append(f"[HYGIENE] pack-l10n.{loc}.json {err}")

    return pack_core, l10n_bundles, errors


def write_driver_pack_v3(pack_core: dict, l10n_bundles: Dict[str, dict], pack_dir: Path) -> None:
    pack_dir.mkdir(parents=True, exist_ok=True)
    core_path = pack_dir / "pack-core.json"
    core_path.write_text(json.dumps(pack_core, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    for loc, bundle in l10n_bundles.items():
        l10n_path = pack_dir / f"pack-l10n.{loc}.json"
        l10n_path.write_text(json.dumps(bundle, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate K-Comp legacy manifest and v3 SSOT driver pack")
    parser.add_argument("root", nargs="?", default="avr/libraries", help="Root directory containing kcomp_* libraries")
    parser.add_argument("-o", "--output", default="kcomp-manifest.json", help="Legacy v2 manifest JSON path")
    parser.add_argument("--version", default="2.0.0", help="Pack / fallback library semantic version")
    parser.add_argument("--skip-legacy", action="store_true", help="Skip writing legacy kcomp-manifest.json")
    parser.add_argument("--pack-dir", default="dist/packs/kcomp-avr-v2", help="Output directory for v3 pack JSONs")
    parser.add_argument("--pack-id", default=DEFAULT_PACK_ID, help="Driver pack identifier")
    parser.add_argument("--code-profile-id", default=DEFAULT_CODE_PROFILE_ID, help="Code profile identifier")
    parser.add_argument("--language", default=DEFAULT_LANGUAGE, help="Driver pack target language")
    parser.add_argument("--source-repo", default=DEFAULT_SOURCE_REPO, help="Canonical source repository URL")
    parser.add_argument("--source-ref", default=None, help="Git ref / commit SHA override")
    parser.add_argument("--schemas-dir", default="schemas", help="Directory containing v3 JSON schemas")
    parser.add_argument("--docs-root", default="docs/modules", help="Directory containing structured Markdown docs")
    args = parser.parse_args()

    search_root = Path(args.root).resolve()
    schemas_dir = Path(args.schemas_dir).resolve()
    docs_root = Path(args.docs_root).resolve()

    if not args.skip_legacy:
        manifest = build_manifest(search_root, args.version)
        out_path = Path(args.output)
        out_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        print(f"[OK] Wrote {out_path} ({manifest['module_count']} modules)")

    pack_core, l10n_bundles, errors = build_driver_pack_v3(
        search_root=search_root,
        schemas_dir=schemas_dir,
        docs_root=docs_root if docs_root.is_dir() else None,
        pack_id=args.pack_id,
        pack_version=args.version,
        code_profile_id=args.code_profile_id,
        language=args.language,
        source_repo=args.source_repo,
        source_ref=args.source_ref,
    )

    if errors:
        print(f"[FAIL] Driver Pack v3 validation failed with {len(errors)} error(s):")
        for err in errors:
            print(f"  - {err}")
        return 1

    pack_dir = Path(args.pack_dir)
    write_driver_pack_v3(pack_core, l10n_bundles, pack_dir)
    print(
        f"[OK] Wrote {pack_dir}/pack-core.json + pack-l10n.{{en,de,sq}}.json "
        f"({len(pack_core['drivers'])} drivers, {len(l10n_bundles['en']['physics'])} physics guides)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
