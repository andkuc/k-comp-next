#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Andreas Kucher
"""
K-Comp Web Configurator & Documentation Manifest Generator.

Scans all kcomp_* libraries and extracts:
- Domain & display metadata from library.properties
- Structured @module / @title / @targets / @bus / @timers / @sram_bytes tags
- Public C/C++ function signatures from src/kcomp_<id>.h
- Available example sketches

Outputs a deterministic kcomp-manifest.json for the K-Comp Web Configurator
and automated documentation pipelines.
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path


def discover_libraries(search_root: Path):
    libs = []
    for root, dirs, files in os.walk(search_root):
        dirs.sort()
        base = os.path.basename(root)
        if base.startswith("kcomp_") and "library.properties" in files:
            libs.append(Path(root))
            dirs[:] = []
    return sorted(libs, key=lambda p: p.name)


def parse_properties(path: Path) -> dict:
    props = {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        props[k.strip()] = v.strip()
    return props


def parse_header_metadata(header_path: Path) -> dict:
    txt = header_path.read_text(encoding="utf-8", errors="replace")
    meta = {}
    for tag in ("module", "title", "targets", "bus", "timers", "sram_bytes"):
        m = re.search(rf"//\s*@{tag}\s+(.+)", txt)
        if m:
            meta[tag] = m.group(1).strip()

    # Extract top-level public function prototypes
    functions = []
    for line in txt.splitlines():
        s = line.strip()
        if not s or s.startswith(("/", "*", "#", "typedef", "struct", "enum", "class", "extern", "}")):
            continue
        if "(" in s and s.endswith(";") and not s.startswith(("if", "for", "while", "return", "switch")):
            functions.append(re.sub(r"\s+", " ", s))

    meta["functions"] = functions
    return meta


def parse_domain(display_name: str):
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
    libs = discover_libraries(search_root)
    modules = []

    for lib_dir in libs:
        lib_id = lib_dir.name
        props = parse_properties(lib_dir / "library.properties")
        display_name = props.get("name", lib_id)
        domain = parse_domain(display_name)

        header_path = lib_dir / "src" / f"{lib_id}.h"
        hmeta = parse_header_metadata(header_path) if header_path.is_file() else {"functions": []}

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


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate kcomp-manifest.json from library headers")
    parser.add_argument("root", nargs="?", default=".", help="Root directory containing kcomp_* libraries")
    parser.add_argument("-o", "--output", default="kcomp-manifest.json", help="Output JSON file path")
    parser.add_argument("--version", default="2.0.0", help="Fallback library version")
    args = parser.parse_args()

    manifest = build_manifest(Path(args.root).resolve(), args.version)
    out_path = Path(args.output)
    out_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"[OK] Wrote {out_path} ({manifest['module_count']} modules)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
