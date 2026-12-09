#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Andreas Kucher
"""
K-Comp Driver Pack v3 Compile Gate (Ticket #45 Part A).

Compiles every driver's standalone `example.code` (39 drivers) AND every
parameterized `codeTemplates.*` entry (with canonical dummy pin/slot/suffix
substitutions) against `kcomp:avr:kcomp_v2` using `arduino-cli` and the
repository's local `avr/libraries` headers.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Dict, List, Optional, Tuple

DUMMY_PIN_BY_KEY: Dict[str, str] = {
    "SIG": "A0",
    "DQ": "4",
    "DT": "2",
    "SCK": "3",
    "RX": "2",
    "TX": "3",
    "PWM": "9",
    "TRIG": "11",
    "ECHO": "10",
    "OUT": "2",
    "DAT": "3",
}


def substitute_template_placeholders(line: str) -> str:
    """Substitute canonical configurator placeholders with valid ATmega328P test values."""
    out = line.replace("{{SUFFIX}}", "").replace("{{SERVO_SLOT}}", "0").replace("{{I2C_ADDR}}", "0x76")

    def _pin_repl(match: re.Match[str]) -> str:
        key = match.group(1)
        return DUMMY_PIN_BY_KEY.get(key, "2")

    return re.sub(r"\{\{PIN_([A-Z0-9_]+)\}\}", _pin_repl, out)


def render_code_template_sketch(template: dict) -> str:
    """Instantiate a DriverSpec.codeTemplates entry into a standalone compilable .ino sketch."""
    includes = [substitute_template_placeholders(s) for s in template.get("includes", [])]
    defines = [substitute_template_placeholders(s) for s in template.get("defines", [])]
    globals_ = [substitute_template_placeholders(s) for s in template.get("globals", [])]
    helpers = [substitute_template_placeholders(s) for s in template.get("helpers", [])]
    setup = [substitute_template_placeholders(s) for s in template.get("setup", [])]
    loop = [substitute_template_placeholders(s) for s in template.get("loop", [])]

    parts: List[str] = []
    if includes:
        parts.append("\n".join(includes))
    if defines:
        parts.append("\n".join(defines))
    if globals_:
        parts.append("\n".join(globals_))
    if helpers:
        parts.append("\n".join(helpers))

    setup_body = ["  Serial.begin(115200);"] + [f"  {ln}" for ln in setup]
    parts.append("void setup() {\n" + "\n".join(setup_body) + "\n}")

    loop_body = [f"  {ln}" for ln in loop] if loop else ["  // no-op"]
    parts.append("void loop() {\n" + "\n".join(loop_body) + "\n}")

    return "\n\n".join(parts) + "\n"


def find_arduino_cli(explicit: Optional[str] = None) -> Optional[str]:
    candidates = [
        explicit or "",
        os.environ.get("KCOMP_ARDUINO_CLI", ""),
        shutil.which("arduino-cli") or "",
        str(Path.home() / "AppData" / "Local" / "Programs" / "Arduino IDE" / "resources" / "app" / "lib" / "backend" / "resources" / "arduino-cli.exe"),
        r"C:\Program Files\Arduino IDE\resources\app\lib\backend\resources\arduino-cli.exe",
    ]
    for cand in candidates:
        if cand and Path(cand).is_file():
            return str(Path(cand))
    return None


def find_arduino_data_dir(explicit: Optional[str] = None) -> Optional[str]:
    candidates = [
        explicit or "",
        os.environ.get("ARDUINO_DIRECTORIES_DATA", ""),
        str(Path.home() / "AppData" / "Local" / "Arduino15"),
        str(Path.home() / ".arduino15"),
    ]
    for cand in candidates:
        if cand and Path(cand).is_dir():
            return str(Path(cand))
    return None


def collect_compile_targets(pack_core: dict) -> List[Tuple[str, str]]:
    """Return ordered list of (label, ino_source) for all examples and codeTemplates."""
    targets: List[Tuple[str, str]] = []
    for drv in pack_core.get("drivers", []):
        did = drv["driverId"]
        example = drv.get("example")
        if example and example.get("code"):
            targets.append((f"example:{did}", example["code"]))
        else:
            raise ValueError(f"Driver '{did}' is missing example.code in pack-core.json")

        templates = drv.get("codeTemplates", {})
        if not templates:
            raise ValueError(f"Driver '{did}' is missing codeTemplates in pack-core.json")
        for key in sorted(templates):
            sketch = render_code_template_sketch(templates[key])
            unresolved = re.findall(r"\{\{[^}]+\}\}", sketch)
            if unresolved:
                raise ValueError(f"Driver '{did}' codeTemplates.{key} has unresolved placeholder(s): {unresolved}")
            targets.append((f"template:{did}:{key}", sketch))
    return targets


def _compile_one(
    cli_bin: str,
    fqbn: str,
    libraries_dir: Path,
    work_root: Path,
    env: Dict[str, str],
    label: str,
    code: str,
) -> Tuple[str, bool, str]:
    safe_name = re.sub(r"[^A-Za-z0-9_]", "_", label)
    sketch_dir = work_root / "sketches" / safe_name
    build_dir = work_root / "build" / safe_name
    sketch_dir.mkdir(parents=True, exist_ok=True)
    build_dir.mkdir(parents=True, exist_ok=True)
    ino_path = sketch_dir / f"{safe_name}.ino"
    ino_path.write_text(code, encoding="utf-8", newline="\n")

    cmd = [
        cli_bin,
        "compile",
        "--fqbn",
        fqbn,
        "--libraries",
        str(libraries_dir),
        "--build-path",
        str(build_dir),
        "--warnings",
        "none",
        str(sketch_dir),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=120)
    if proc.returncode != 0:
        err = (proc.stderr or proc.stdout or "").strip()
        return label, False, err
    return label, True, ""


def main() -> int:
    parser = argparse.ArgumentParser(description="Compile-verify all K-Comp v3 examples and codeTemplates")
    parser.add_argument("--pack-core", default="dist/packs/kcomp-avr-v2/pack-core.json")
    parser.add_argument("--libraries-dir", default="avr/libraries")
    parser.add_argument("--fqbn", default="kcomp:avr:kcomp_v2")
    parser.add_argument("--arduino-cli", default=None)
    parser.add_argument("--data-dir", default=None)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--work-dir", default=None, help="Optional parent directory for temporary build folders")
    parser.add_argument("--dry-run", action="store_true", help="Validate sketch generation without invoking arduino-cli")
    args = parser.parse_args()

    pack_path = Path(args.pack_core).resolve()
    libraries_dir = Path(args.libraries_dir).resolve()
    pack_core = json.loads(pack_path.read_text(encoding="utf-8"))
    targets = collect_compile_targets(pack_core)

    if args.dry_run:
        print(f"[OK] Dry-run validated {len(targets)} compile targets ({len(pack_core['drivers'])} examples + templates).")
        return 0

    cli_bin = find_arduino_cli(args.arduino_cli)
    if not cli_bin:
        print("[FAIL] arduino-cli binary not found (set --arduino-cli or KCOMP_ARDUINO_CLI)")
        return 1

    data_dir = find_arduino_data_dir(args.data_dir)

    tmp_parent = str(Path(args.work_dir).resolve()) if args.work_dir else None
    if tmp_parent:
        Path(tmp_parent).mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="kcomp_verify_", dir=tmp_parent) as td:
        work_root = Path(td)
        (work_root / "sketches").mkdir(parents=True, exist_ok=True)
        (work_root / "build").mkdir(parents=True, exist_ok=True)
        user_dir = work_root / "user"
        user_dir.mkdir(parents=True, exist_ok=True)
        env = dict(os.environ)
        env["ARDUINO_DIRECTORIES_USER"] = str(user_dir)
        if data_dir:
            env["ARDUINO_DIRECTORIES_DATA"] = data_dir
            downloads = Path(data_dir) / "staging"
            if downloads.is_dir():
                env["ARDUINO_DIRECTORIES_DOWNLOADS"] = str(downloads)

        workers = max(1, min(args.workers, len(targets)))
        failures: List[Tuple[str, str]] = []

        def _job(item: Tuple[str, str]) -> Tuple[str, bool, str]:
            return _compile_one(cli_bin, args.fqbn, libraries_dir, work_root, env, item[0], item[1])

        if workers == 1:
            results = [_job(t) for t in targets]
        else:
            with ThreadPoolExecutor(max_workers=workers) as pool:
                results = list(pool.map(_job, targets))

        for label, ok, err in results:
            if ok:
                print(f"[PASS] {label}")
            else:
                print(f"[FAIL] {label}")
                failures.append((label, err))

        if failures:
            print(f"\n[FAIL] {len(failures)} / {len(targets)} compile target(s) failed:")
            for label, err in failures:
                print(f"\n--- {label} ---\n{err}")
            return 1

        print(f"\n[OK] Compiled {len(targets)} / {len(targets)} targets cleanly for {args.fqbn}.")
        return 0


if __name__ == "__main__":
    sys.exit(main())
