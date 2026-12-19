#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Andreas Kucher
"""
Board-package tool dependency check for package_kcomp_index.json.

- Every toolsDependency must exist in its packager's official index. CI never installs kcomp:avr
  from this index, so a typo would otherwise only surface when users install the core.
- avrdude must be >= 8. avrdude 6.3.x talks libusb-0.1 on Windows, so a USBasp needed the
  libusbK/libusb-win32 driver, while direct flashing from k-comp-configurator (WebUSB) needs WinUSB.
  avrdude >= 7 uses libusb-1.0 and works with WinUSB, so one Zadig step covers both.

Usage:
  python3 tools/check_tool_deps.py                 # fetch the Arduino index and check everything
  python3 tools/check_tool_deps.py --offline       # only the avrdude version floor
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_INDEX = REPO_ROOT / "package_kcomp_index.json"
ARDUINO_INDEX_URL = "https://downloads.arduino.cc/packages/package_index.json"
MIN_AVRDUDE_MAJOR = 8


def tool_dependencies(index: dict) -> list[dict]:
    """All toolsDependencies of all platforms in a Boards Manager index."""
    deps: list[dict] = []
    for pkg in index.get("packages", []):
        for platform in pkg.get("platforms", []):
            deps.extend(platform.get("toolsDependencies", []))
    return deps


def available_tools(packager_index: dict) -> dict[str, set[tuple[str, str]]]:
    """Maps packager name -> {(tool name, version)} published in that packager's index."""
    return {
        pkg.get("name", ""): {(t.get("name", ""), t.get("version", "")) for t in pkg.get("tools", [])}
        for pkg in packager_index.get("packages", [])
    }


def major_version(version: str) -> int:
    m = re.match(r"(\d+)", version or "")
    return int(m.group(1)) if m else -1


def check_tool_dependencies(
    index: dict,
    packager_index: dict | None = None,
    min_avrdude_major: int = MIN_AVRDUDE_MAJOR,
) -> list[str]:
    """Returns human-readable errors; an empty list means the index is fine.

    With packager_index=None only the avrdude version floor is checked (offline).
    """
    errors: list[str] = []
    tools = available_tools(packager_index) if packager_index is not None else None
    deps = tool_dependencies(index)
    if not any(d.get("name") == "avrdude" for d in deps):
        errors.append("no avrdude toolsDependency found")
    for dep in deps:
        packager, name, version = dep.get("packager", ""), dep.get("name", ""), dep.get("version", "")
        if tools is not None and (name, version) not in tools.get(packager, set()):
            errors.append(f"toolsDependency {packager}:{name}@{version} does not exist in the {packager} package index")
        if name == "avrdude" and major_version(version) < min_avrdude_major:
            errors.append(
                f"avrdude {version} < {min_avrdude_major}: on Windows a USBasp would need libusbK/libusb-win32 "
                "instead of WinUSB (the driver WebUSB needs)"
            )
    return errors


def load_json(source: str) -> dict:
    if source.startswith(("http://", "https://")):
        with urllib.request.urlopen(source, timeout=60) as res:  # noqa: S310 (fixed https URL or CLI input)
            return json.loads(res.read().decode("utf-8"))
    return json.loads(Path(source).read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(description="Check package_kcomp_index.json tool dependencies")
    parser.add_argument("--index", default=str(DEFAULT_INDEX), help="Boards Manager index to check")
    parser.add_argument("--packager-index", default=ARDUINO_INDEX_URL, help="Official index (URL or path) of the tool packager")
    parser.add_argument("--offline", action="store_true", help="Only check the avrdude version floor")
    args = parser.parse_args()

    index = load_json(args.index)
    packager_index = None if args.offline else load_json(args.packager_index)
    errors = check_tool_dependencies(index, packager_index)
    for dep in tool_dependencies(index):
        print(f"  {dep.get('packager')}:{dep.get('name')}@{dep.get('version')}")
    if errors:
        for e in errors:
            print(f"[ERROR] {e}", file=sys.stderr)
        return 1
    scope = "avrdude floor" if args.offline else f"existence in {args.packager_index} + avrdude floor"
    print(f"[OK] Tool dependencies pass ({scope}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
