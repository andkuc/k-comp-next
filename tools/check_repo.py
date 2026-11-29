#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Andreas Kucher
"""
K-Comp Repository & Library Compliance Checker.

Validates all kcomp_* libraries against STYLEGUIDE.md:
- Strict lowercase snake_case folder and source filenames
- Valid library.properties (version, real descriptions, matching depends=)
- Valid PlatformIO library.json (MIT license, required fields)
- MIT SPDX header, include guard without leading underscore, and @module docblock
- Unix LF line endings (no Windows CRLF)
- Zero-heap discipline in library src/ (no String, malloc, or heap 'new')
- Example folder name == .ino filename for every example sketch

Supports both flat layouts (avr/libraries/kcomp_*) and domain-grouped layouts
(libraries/01_onboard/kcomp_*).
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path


def discover_libraries(search_root: Path):
    """Find all kcomp_* library directories under search_root."""
    libs = []
    for root, dirs, files in os.walk(search_root):
        dirs.sort()
        base = os.path.basename(root)
        if base.startswith("kcomp_") and ("library.properties" in files or "src" in dirs):
            libs.append(Path(root))
            # Do not descend into examples/ or src/ looking for nested libraries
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


def check_libraries(search_root: Path) -> int:
    libs = discover_libraries(search_root)
    if not libs:
        print(f"[ERROR] No kcomp_* libraries found under {search_root}")
        return 1

    issues = []
    display_names = set()
    parsed_props = {}

    # First pass: collect all library display names for depends= cross-checking
    for lib_dir in libs:
        props_path = lib_dir / "library.properties"
        if props_path.is_file():
            props = parse_properties(props_path)
            parsed_props[lib_dir] = props
            if "name" in props:
                display_names.add(props["name"])

    # Second pass: validate every library in detail
    for lib_dir in libs:
        lib_name = lib_dir.name

        # 1. Strict lowercase folder name
        if lib_name != lib_name.lower():
            issues.append(f"[CASE] {lib_dir}: library folder must be strictly lowercase")

        # 2. library.properties checks
        props_path = lib_dir / "library.properties"
        if not props_path.is_file():
            issues.append(f"[META] {lib_name}: missing library.properties")
        else:
            props = parsed_props[lib_dir]
            for req in ("name", "version", "author", "sentence", "paragraph", "architectures"):
                if not props.get(req):
                    issues.append(f"[META] {lib_name}/library.properties: missing '{req}'")
            if props.get("sentence", "").lower() in ("foo", "bar", "todo"):
                issues.append(f"[META] {lib_name}/library.properties: placeholder sentence")
            if props.get("paragraph", "").lower() in ("foo", "bar", "todo"):
                issues.append(f"[META] {lib_name}/library.properties: placeholder paragraph")
            if "depends" in props:
                for dep in [d.strip() for d in props["depends"].split(",") if d.strip()]:
                    if dep not in display_names:
                        issues.append(
                            f"[DEP]  {lib_name}/library.properties: depends='{dep}' "
                            f"does not match any library 'name=' field"
                        )

        # 3. library.json checks (PlatformIO)
        ljson_path = lib_dir / "library.json"
        if not ljson_path.is_file():
            issues.append(f"[META] {lib_name}: missing library.json")
        else:
            try:
                ljson = json.loads(ljson_path.read_text(encoding="utf-8"))
                if ljson.get("license") != "MIT":
                    issues.append(f"[META] {lib_name}/library.json: license must be 'MIT'")
                if ljson.get("name") != lib_name:
                    issues.append(f"[META] {lib_name}/library.json: name must be '{lib_name}'")
            except json.JSONDecodeError as exc:
                issues.append(f"[META] {lib_name}/library.json: invalid JSON ({exc})")

        # 4. src/ checks
        src_dir = lib_dir / "src"
        if not src_dir.is_dir():
            issues.append(f"[SRC]  {lib_name}: missing src/ directory")
        else:
            headers = sorted(src_dir.glob("*.h"))
            if not headers:
                issues.append(f"[SRC]  {lib_name}: no .h file in src/ (breaks Arduino IDE discovery)")

            main_header = src_dir / f"{lib_name}.h"
            if not main_header.is_file():
                issues.append(f"[SRC]  {lib_name}: expected primary header src/{lib_name}.h")

            for src_file in sorted(src_dir.iterdir()):
                if not src_file.is_file() or src_file.suffix not in (".h", ".cpp", ".c"):
                    continue
                if src_file.name != src_file.name.lower():
                    issues.append(f"[CASE] {lib_name}/src/{src_file.name}: filename must be lowercase")

                raw = src_file.read_bytes()
                txt = raw.decode("utf-8", errors="replace")

                if b"\r\n" in raw:
                    issues.append(f"[CRLF] {lib_name}/src/{src_file.name}: contains CRLF line endings")
                if "SPDX-License-Identifier: MIT" not in txt:
                    issues.append(f"[SPDX] {lib_name}/src/{src_file.name}: missing MIT SPDX header")

                # Strip single-line and block comments before scanning for forbidden heap usage
                code_only = re.sub(r"/\*.*?\*/", "", txt, flags=re.S)
                code_only = re.sub(r"//.*", "", code_only)
                if re.search(r"\bnew\s+(?!\()", code_only):
                    issues.append(f"[HEAP] {lib_name}/src/{src_file.name}: uses heap 'new' (use placement new)")
                if re.search(r"\b(malloc|calloc|realloc)\s*\(", code_only):
                    issues.append(f"[HEAP] {lib_name}/src/{src_file.name}: uses dynamic heap allocation")
                if re.search(r"\bString\b", code_only):
                    issues.append(f"[HEAP] {lib_name}/src/{src_file.name}: uses Arduino String")

                if src_file == main_header:
                    if re.search(r"#ifndef\s+_", txt):
                        issues.append(f"[GUARD] {lib_name}/src/{src_file.name}: include guard starts with '_'")
                    for tag in ("@module", "@title", "@targets", "@bus", "@timers", "@sram_bytes"):
                        if tag not in txt:
                            issues.append(f"[META] {lib_name}/src/{src_file.name}: missing {tag} tag")

        # 5. examples/ checks
        ex_dir = lib_dir / "examples"
        if ex_dir.is_dir():
            for ino in sorted(ex_dir.rglob("*.ino")):
                if ino.stem != ino.parent.name:
                    issues.append(
                        f"[EX]   {lib_name}: example '{ino.name}' must match folder '{ino.parent.name}'"
                    )

    if issues:
        print(f"[FAIL] Found {len(issues)} issue(s) across {len(libs)} libraries:")
        for item in issues:
            print("  " + item)
        return 1

    print(f"[OK] Checked {len(libs)} kcomp_* libraries under '{search_root}': 0 issues found.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate K-Comp libraries against STYLEGUIDE.md")
    parser.add_argument(
        "root",
        nargs="?",
        default=".",
        help="Repository root or libraries directory to scan (default: current directory)",
    )
    args = parser.parse_args()
    return check_libraries(Path(args.root).resolve())


if __name__ == "__main__":
    sys.exit(main())
