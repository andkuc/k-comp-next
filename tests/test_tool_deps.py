#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Andreas Kucher
"""
Offline tests for tools/check_tool_deps.py (board-package toolsDependencies, avrdude >= 8 floor).
"""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR = REPO_ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from check_tool_deps import check_tool_dependencies  # noqa: E402


def board_index(*deps: tuple[str, str]) -> dict:
    return {
        "packages": [
            {
                "name": "kcomp",
                "platforms": [
                    {"toolsDependencies": [{"packager": "arduino", "name": n, "version": v} for n, v in deps]}
                ],
            }
        ]
    }


ARDUINO_INDEX = {
    "packages": [
        {
            "name": "arduino",
            "tools": [
                {"name": "avr-gcc", "version": "7.3.0-atmel3.6.1-arduino7"},
                {"name": "avrdude", "version": "6.3.0-arduino17"},
                {"name": "avrdude", "version": "8.0.0-arduino1"},
            ],
        }
    ]
}


class TestToolDeps(unittest.TestCase):
    def test_repo_index_requires_avrdude_8_offline(self) -> None:
        real = json.loads((REPO_ROOT / "package_kcomp_index.json").read_text(encoding="utf-8"))
        self.assertEqual(check_tool_dependencies(real), [])

    def test_existing_tools_with_avrdude_8_pass(self) -> None:
        idx = board_index(("avr-gcc", "7.3.0-atmel3.6.1-arduino7"), ("avrdude", "8.0.0-arduino1"))
        self.assertEqual(check_tool_dependencies(idx, ARDUINO_INDEX), [])

    def test_avrdude_6_is_rejected_with_winusb_hint(self) -> None:
        idx = board_index(("avr-gcc", "7.3.0-atmel3.6.1-arduino7"), ("avrdude", "6.3.0-arduino17"))
        errors = check_tool_dependencies(idx, ARDUINO_INDEX)
        self.assertEqual(len(errors), 1)
        self.assertIn("WinUSB", errors[0])

    def test_unpublished_tool_version_is_rejected(self) -> None:
        idx = board_index(("avr-gcc", "7.3.0-atmel3.6.1-arduino7"), ("avrdude", "8.0.0-arduino9"))
        errors = check_tool_dependencies(idx, ARDUINO_INDEX)
        self.assertEqual(errors, ["toolsDependency arduino:avrdude@8.0.0-arduino9 does not exist in the arduino package index"])

    def test_missing_avrdude_is_rejected(self) -> None:
        errors = check_tool_dependencies(board_index(("avr-gcc", "7.3.0-atmel3.6.1-arduino7")), ARDUINO_INDEX)
        self.assertEqual(errors, ["no avrdude toolsDependency found"])


if __name__ == "__main__":
    unittest.main()
