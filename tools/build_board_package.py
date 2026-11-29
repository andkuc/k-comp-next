#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Andreas Kucher
"""
K-Comp AVR Board Package Builder.

Creates a reproducible Arduino Board Manager archive (kcomp-avr-<version>.zip)
and updates package_kcomp_index.json with the exact byte size and SHA-256 checksum.

Supports:
- Standard AVR core under <avr-dir> (boards.txt, platform.txt, cores/, variants/, tools/, ...)
- Optional external domain-grouped libraries directory (--libraries-dir libraries/),
  which is automatically flattened into avr/libraries/kcomp_* inside the ZIP.
"""

import argparse
import hashlib
import json
import os
import sys
import zipfile
from pathlib import Path

# Deterministic ZIP timestamp (2026-01-01 00:00:00) for reproducible SHA-256 hashes
FIXED_ZIP_TIME = (2026, 1, 1, 0, 0, 0)


def discover_kcomp_libs(libraries_dir: Path):
    libs = []
    for root, dirs, files in os.walk(libraries_dir):
        dirs.sort()
        base = os.path.basename(root)
        if base.startswith("kcomp_") and "library.properties" in files:
            libs.append(Path(root))
            dirs[:] = []
    return sorted(libs, key=lambda p: p.name)


def add_file_to_zip(zout: zipfile.ZipFile, src_path: Path, arcname: str):
    data = src_path.read_bytes()
    info = zipfile.ZipInfo(arcname, date_time=FIXED_ZIP_TIME)
    info.compress_type = zipfile.ZIP_DEFLATED
    # Preserve executable bit for shell/python helper scripts
    mode = 0o755 if (src_path.suffix in (".sh", ".py") or os.access(src_path, os.X_OK)) else 0o644
    info.external_attr = mode << 16
    zout.writestr(info, data)


def build_package(avr_dir: Path, libraries_dir: Path, out_zip: Path, index_json: Path, version: str, base_url: str):
    external_libs = {}
    if libraries_dir and libraries_dir.is_dir():
        for lib in discover_kcomp_libs(libraries_dir):
            external_libs[lib.name] = lib

    out_zip.parent.mkdir(parents=True, exist_ok=True)
    added_count = 0

    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zout:
        # 1. Pack avr/ core, variants, tools, and bundled standard libraries
        for dp, dn, fn in os.walk(avr_dir):
            dn.sort()
            for f in sorted(fn):
                if f in (".DS_Store", "Thumbs.db"):
                    continue
                full = Path(dp) / f
                rel = full.relative_to(avr_dir).as_posix()
                # Skip avr/libraries/kcomp_* if overridden by --libraries-dir
                parts = rel.split("/")
                if external_libs and len(parts) >= 2 and parts[0] == "libraries" and parts[1] in external_libs:
                    continue
                add_file_to_zip(zout, full, f"avr/{rel}")
                added_count += 1

        # 2. Pack domain-grouped libraries flattened into avr/libraries/kcomp_*
        for lib_name in sorted(external_libs):
            lib_path = external_libs[lib_name]
            for dp, dn, fn in os.walk(lib_path):
                dn.sort()
                for f in sorted(fn):
                    if f in (".DS_Store", "Thumbs.db"):
                        continue
                    full = Path(dp) / f
                    rel = full.relative_to(lib_path).as_posix()
                    add_file_to_zip(zout, full, f"avr/libraries/{lib_name}/{rel}")
                    added_count += 1

    zip_bytes = out_zip.read_bytes()
    zip_size = len(zip_bytes)
    zip_sha256 = hashlib.sha256(zip_bytes).hexdigest()

    # 3. Update package_kcomp_index.json if present
    if index_json and index_json.is_file():
        idx = json.loads(index_json.read_text(encoding="utf-8"))
        platform = idx["packages"][0]["platforms"][0]
        platform["version"] = version
        platform["archiveFileName"] = out_zip.name
        platform["url"] = f"{base_url.rstrip('/')}/v{version}/{out_zip.name}"
        platform["size"] = str(zip_size)
        platform["checksum"] = f"SHA-256:{zip_sha256}"
        index_json.write_text(json.dumps(idx, indent=2) + "\n", encoding="utf-8")
        print(f"[OK] Updated {index_json}")

    print(f"[OK] Built {out_zip} ({added_count} files, {zip_size:,} bytes)")
    print(f"[OK] SHA-256: {zip_sha256}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build K-Comp AVR board ZIP and update package_kcomp_index.json")
    parser.add_argument("--avr-dir", default="avr", help="Path to avr/ board core directory")
    parser.add_argument("--libraries-dir", default=None, help="Optional domain-grouped libraries/ directory")
    parser.add_argument("--version", default="2.0.0", help="Release version (default: 2.0.0)")
    parser.add_argument("--output", default=None, help="Output ZIP path (default: kcomp-avr-<version>.zip)")
    parser.add_argument("--index", default="package_kcomp_index.json", help="Path to package_kcomp_index.json")
    parser.add_argument(
        "--base-url",
        default="https://github.com/andkuc/k-comp/releases/download",
        help="Release download base URL",
    )
    args = parser.parse_args()

    avr_dir = Path(args.avr_dir).resolve()
    if not avr_dir.is_dir():
        print(f"[ERROR] avr directory not found: {avr_dir}")
        return 1

    libraries_dir = Path(args.libraries_dir).resolve() if args.libraries_dir else None
    out_zip = Path(args.output) if args.output else Path(f"kcomp-avr-{args.version}.zip")
    index_json = Path(args.index) if args.index else None

    build_package(avr_dir, libraries_dir, out_zip, index_json, args.version, args.base_url)
    return 0


if __name__ == "__main__":
    sys.exit(main())
