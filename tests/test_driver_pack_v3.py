#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Andreas Kucher
"""
Unit, Schema, CI-Drift, Hygiene, HTML-Sanitizer, and Determinism Tests
for K-Comp SSOT Driver Pack v3 (Tickets #21, #22, #23).
"""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR = REPO_ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from build_docs import REQUIRED_LOCALES, count_pdf_pages  # noqa: E402
from generate_manifest import build_driver_pack_v3  # noqa: E402
from hygiene import (  # noqa: E402
    audit_html_fragment,
    sanitize_html_fragment,
    scan_json_for_forbidden_terms,
    validate_signal_flow_mcu,
)
from validate_pack import validate_repo_pack  # noqa: E402


class TestDriverPackV3(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.libraries_root = REPO_ROOT / "avr" / "libraries"
        cls.schemas_dir = REPO_ROOT / "schemas"
        cls.docs_root = REPO_ROOT / "docs" / "modules"
        cls.pack_dir = REPO_ROOT / "dist" / "packs" / "kcomp-avr-v2"
        cls.pdf_dir = REPO_ROOT / "dist" / "docs"

        cls.pack_core, cls.l10n_bundles, cls.build_errors = build_driver_pack_v3(
            search_root=cls.libraries_root,
            schemas_dir=cls.schemas_dir,
            docs_root=cls.docs_root,
            source_ref="test-ref",
        )
        cls.drivers_by_id = {d["driverId"]: d for d in cls.pack_core["drivers"]}

    def test_build_has_zero_errors(self) -> None:
        self.assertEqual(self.build_errors, [], f"Unexpected build errors: {self.build_errors}")

    def test_repo_freshness_and_pdfs(self) -> None:
        errors = validate_repo_pack(
            libraries_root=self.libraries_root,
            schemas_dir=self.schemas_dir,
            docs_root=self.docs_root,
            pack_dir=self.pack_dir,
            pdf_dir=self.pdf_dir,
            check_freshness=True,
        )
        self.assertEqual(errors, [], f"Repo validation errors: {errors}")

        self.assertEqual(len(self.pack_core["drivers"]), 39)
        for drv in self.pack_core["drivers"]:
            slug = drv["docRef"]["slug"]
            for loc in REQUIRED_LOCALES:
                pdf_path = self.pdf_dir / slug / f"{slug}.{loc}.pdf"
                self.assertTrue(pdf_path.is_file(), f"Missing PDF {pdf_path}")
                pages = count_pdf_pages(pdf_path)
                self.assertIn(pages, (2, 3), f"{pdf_path} should be 2-3 A4 pages, got {pages}")

    def test_pack_contract_and_pilot_ids(self) -> None:
        self.assertEqual(self.pack_core["schema"], "kcomp-driver-pack/3")
        self.assertEqual(self.pack_core["packId"], "kcomp-avr-v2")
        self.assertEqual(self.pack_core["codeProfileId"], "kcomp-avr")
        self.assertEqual(self.pack_core["language"], "c")
        self.assertEqual(self.pack_core["locales"], ["en", "de", "sq"])
        self.assertEqual(len(self.drivers_by_id), 39)

        # Verify canonical componentIds alignment with k-comp-configurator
        expected_components = {
            "bmp280": ["bmp280"],
            "ds18b20": ["ds18b20"],
            "button_start": ["onboard_start"],
            "distance": ["onboard_distance"],
            "joystick": ["onboard_joystick"],
            "paj7620": ["paj7620u2"],
            "ld2410": ["ld2410c"],
            "tof400c": ["vl53l1x"],
            "motor_i2c": ["tb6612fng"],
            "vibration_motor": ["vib-motor"],
            "ch9329_hid": ["ch9329"],
            "ir_receiver_21_button": ["ir-rx"],
            "neo6m_gps": ["gy-neo6m"],
            "servo_sg90": ["sg90-180", "sg90-360", "hcsr04-sg90"],
            "mq_sensors": ["mq2", "mq3", "mq7", "mq135"],
        }
        for drv_id, comp_ids in expected_components.items():
            self.assertIn(drv_id, self.drivers_by_id)
            self.assertEqual(self.drivers_by_id[drv_id]["componentIds"], comp_ids)
            for loc in REQUIRED_LOCALES:
                for cid in comp_ids:
                    self.assertIn(
                        cid,
                        self.l10n_bundles[loc]["physics"],
                        f"Missing physics entry '{cid}' in pack-l10n.{loc}.json",
                    )

    def test_real_audit_cardinality_resources_and_loop_contracts(self) -> None:
        # Singleton static-state modules
        for drv_id in ("bmp280", "ds18b20", "button_start"):
            card = self.drivers_by_id[drv_id]["cardinality"]
            self.assertEqual(card["maxInstances"], 1, drv_id)
            self.assertEqual(card["multiInstanceMode"], "singleton", drv_id)

        # SG90 multi-instance + Timer1 resources & RF433 conflict keys
        servo = self.drivers_by_id["servo_sg90"]
        self.assertEqual(servo["cardinality"]["maxInstances"], 4)
        self.assertEqual(servo["cardinality"]["multiInstanceMode"], "multi-pin")
        self.assertEqual(servo["mcuResources"]["timers"], ["timer1"])
        self.assertEqual(servo["mcuResources"]["disablesPwmOnTimers"], ["timer1"])
        self.assertEqual(servo["mcuResources"]["exclusiveGroups"], ["avr-timer1-isr"])
        self.assertEqual(servo["conflictsWith"], ["rf433-tx", "rf433-rx"])

        # Button Start loop contract & fixed pin/DIP
        btn = self.drivers_by_id["button_start"]
        self.assertTrue(btn["loopContract"]["required"])
        self.assertEqual(btn["loopContract"]["updateFn"], "updateButtonStart()")
        self.assertLessEqual(btn["loopContract"]["maxPeriodMs"], 20)
        self.assertTrue(btn["loopContract"]["delaySensitive"])
        self.assertEqual(btn["mcuResources"]["dips"], [4])
        self.assertEqual(btn["mcuResources"]["fixedPinsByMcu"]["atmega328p"], ["D3"])

    def test_header_ssot_macros_types_and_default_params(self) -> None:
        bmp_api = self.drivers_by_id["bmp280"]["api"]
        self.assertIn("BMP280_ADDR_DEFAULT", bmp_api["macros"])
        self.assertIn("BMP280_ADDR_ALT", bmp_api["macros"])
        init_fn = next(f for f in bmp_api["functions"] if f["name"] == "initBMP280")
        self.assertEqual(init_fn["params"][0]["name"], "address")
        self.assertEqual(init_fn["params"][0]["defaultValue"], "BMP280_ADDR_DEFAULT")
        self.assertTrue(init_fn["params"][0]["optional"])

        ds_api = self.drivers_by_id["ds18b20"]["api"]
        ds_struct = next(t for t in ds_api["types"] if t["name"] == "DS18B20Data")
        self.assertEqual(ds_struct["kind"], "struct")
        self.assertEqual(len(ds_struct["fields"]), 2)

        btn_api = self.drivers_by_id["button_start"]["api"]
        cb_type = next(t for t in btn_api["types"] if t["name"] == "ButtonCallback")
        self.assertEqual(cb_type["kind"], "typedef")
        self.assertEqual(len(btn_api["functions"]), 7)

        servo_api = self.drivers_by_id["servo_sg90"]["api"]
        self.assertIn("SERVO_TYPE_180", servo_api["macros"])
        self.assertIn("SERVO_MAX_COUNT", servo_api["macros"])
        self.assertEqual(len(servo_api["functions"]), 4)

    def test_l10n_fragments_hygiene_and_mcu_flow(self) -> None:
        for loc in REQUIRED_LOCALES:
            bundle = self.l10n_bundles[loc]
            self.assertEqual(bundle["schema"], "kcomp-driver-pack-l10n/3")
            self.assertEqual(bundle["locale"], loc)
            self.assertEqual(scan_json_for_forbidden_terms(bundle), [])

            for comp_id, phys in bundle["physics"].items():
                self.assertEqual(validate_signal_flow_mcu(phys["flow"], phys["flowDir"]), [], comp_id)
                self.assertIn("<svg", phys["guideHtml"], comp_id)
                self.assertEqual(audit_html_fragment(phys["guideHtml"]), [], comp_id)
                self.assertNotIn("TOK0", phys["guideHtml"], comp_id)

            self.assertEqual(len(bundle["drivers"]), 39)
            for drv_id, drv in bundle["drivers"].items():
                self.assertTrue(drv.get("guideHtml"), drv_id)
                self.assertTrue(drv.get("labTasksHtml"), drv_id)
                self.assertEqual(audit_html_fragment(drv["guideHtml"]), [], drv_id)
                self.assertEqual(audit_html_fragment(drv["labTasksHtml"]), [], drv_id)
                self.assertNotIn("TOK0", drv["guideHtml"], drv_id)
                self.assertNotIn("TOK0", drv["labTasksHtml"], drv_id)

    def test_determinism(self) -> None:
        core_a, l10n_a, err_a = build_driver_pack_v3(
            self.libraries_root, self.schemas_dir, self.docs_root, source_ref="fixed-sha"
        )
        core_b, l10n_b, err_b = build_driver_pack_v3(
            self.libraries_root, self.schemas_dir, self.docs_root, source_ref="fixed-sha"
        )
        self.assertEqual(err_a, [])
        self.assertEqual(err_b, [])
        self.assertEqual(json.dumps(core_a, indent=2), json.dumps(core_b, indent=2))
        for loc in REQUIRED_LOCALES:
            self.assertEqual(json.dumps(l10n_a[loc], indent=2), json.dumps(l10n_b[loc], indent=2))

    def test_html_sanitizer_blocks_scripts_handlers_and_svg_filters(self) -> None:
        dirty = (
            '<div onclick="alert(1)"><script>alert("xss")</script>'
            '<svg viewBox="0 0 100 50"><filter id="blur"><feGaussianBlur stdDeviation="2"/></filter>'
            '<rect x="0" y="0" width="20" height="20" onload="evil()"/></svg>'
            '<a href="javascript:alert(1)">bad</a><p>Safe text</p></div>'
        )
        cleaned = sanitize_html_fragment(dirty)
        self.assertNotIn("<script", cleaned.lower())
        self.assertNotIn("<filter", cleaned.lower())
        self.assertNotIn("onclick", cleaned.lower())
        self.assertNotIn("onload", cleaned.lower())
        self.assertNotIn("javascript:", cleaned.lower())
        self.assertIn("Safe text", cleaned)
        self.assertEqual(audit_html_fragment(cleaned), [])

    def _copy_pilot_fixture(self, tmp: Path) -> tuple[Path, Path]:
        libs = tmp / "libraries"
        docs = tmp / "docs"
        for name in ("kcomp_bmp280", "kcomp_button", "kcomp_button_start"):
            shutil.copytree(self.libraries_root / name, libs / name)
        for slug in ("bmp280", "button_start"):
            shutil.copytree(self.docs_root / slug, docs / slug)
        return libs, docs

    def test_ci_drift_fails_on_undocumented_c_function(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            libs, docs = self._copy_pilot_fixture(Path(td))
            hdr = libs / "kcomp_bmp280" / "src" / "kcomp_bmp280.h"
            hdr.write_text(
                hdr.read_text(encoding="utf-8").replace("#endif", "void undocumentedHelper();\n#endif"),
                encoding="utf-8",
            )
            _, _, errs = build_driver_pack_v3(libs, self.schemas_dir, docs, source_ref="test")
            self.assertTrue(
                any("undocumentedHelper" in e and "[DRIFT]" in e for e in errs),
                f"Expected drift error for undocumentedHelper, got: {errs}",
            )

    def test_ci_drift_fails_on_stale_meta_entry(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            libs, docs = self._copy_pilot_fixture(Path(td))
            meta_p = libs / "kcomp_bmp280" / "kcomp.meta.json"
            meta = json.loads(meta_p.read_text(encoding="utf-8"))
            meta["functions"]["staleFunction"] = {"phase": "read"}
            meta_p.write_text(json.dumps(meta, indent=2), encoding="utf-8")
            _, _, errs = build_driver_pack_v3(libs, self.schemas_dir, docs, source_ref="test")
            self.assertTrue(
                any("staleFunction" in e and "[DRIFT]" in e for e in errs),
                f"Expected drift error for staleFunction, got: {errs}",
            )

    def test_ci_fails_on_missing_locale(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            libs, docs = self._copy_pilot_fixture(Path(td))
            (docs / "bmp280" / "sq.md").unlink()
            _, _, errs = build_driver_pack_v3(libs, self.schemas_dir, docs, source_ref="test")
            self.assertTrue(
                any("sq.md" in e for e in errs),
                f"Expected missing locale error for sq.md, got: {errs}",
            )

    def test_ci_fails_on_forbidden_brand_and_school_terms(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            libs, docs = self._copy_pilot_fixture(Path(td))
            md = docs / "bmp280" / "en.md"
            md.write_text(
                md.read_text(encoding="utf-8") + "\nTested on Arduino Uno at HTL.\n",
                encoding="utf-8",
            )
            _, _, errs = build_driver_pack_v3(libs, self.schemas_dir, docs, source_ref="test")
            self.assertTrue(
                any("Arduino" in e or "HTL" in e for e in errs),
                f"Expected hygiene error, got: {errs}",
            )

    def test_ci_fails_on_forbidden_bus_term_in_pitfalls(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            libs, docs = self._copy_pilot_fixture(Path(td))
            meta_p = libs / "kcomp_bmp280" / "kcomp.meta.json"
            meta = json.loads(meta_p.read_text(encoding="utf-8"))
            meta["i18n"]["en"]["pitfalls"][0]["text"] += " Do not wire in SPI mode."
            meta_p.write_text(json.dumps(meta, indent=2), encoding="utf-8")
            _, _, errs = build_driver_pack_v3(libs, self.schemas_dir, docs, source_ref="test")
            self.assertTrue(
                any("pitfalls[0].text" in e and "SPI" in e for e in errs),
                f"Expected pitfalls hygiene error for SPI, got: {errs}",
            )


if __name__ == "__main__":
    unittest.main()
