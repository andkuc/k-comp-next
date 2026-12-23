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

from build_docs import (  # noqa: E402
    DRIVER_FUNC_REF_RE,
    DRIVER_SAMPLE_RE,
    REQUIRED_LOCALES,
    SIGNAL_FLOW_FACT_LABELS,
    count_pdf_pages,
    parse_simple_yaml_fallback,
)
from generate_manifest import UNRELEASED_SOURCE_REF, build_driver_pack_v3, write_driver_pack_v3  # noqa: E402
from hygiene import (  # noqa: E402
    audit_html_fragment,
    sanitize_html_fragment,
    scan_json_for_forbidden_terms,
    validate_signal_flow_mcu,
)
from validate_pack import validate_code_templates_and_examples_contract, validate_repo_pack  # noqa: E402
from verify_examples import collect_compile_targets, render_code_template_sketch  # noqa: E402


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

            self.assertEqual(len(bundle["physics"]), 43)
            for comp_id, phys in bundle["physics"].items():
                self.assertNotIn("guideHtml", phys, comp_id)
                self.assertTrue(phys.get("summary"), comp_id)
                self.assertEqual(validate_signal_flow_mcu(phys["flow"], phys["flowDir"]), [], comp_id)
                self.assertTrue(phys.get("electricalSections"), comp_id)
                for sec in phys["electricalSections"]:
                    self.assertTrue(sec.get("id"), comp_id)
                    self.assertTrue(sec.get("title"), comp_id)
                    self.assertEqual(audit_html_fragment(sec["bodyHtml"], allow_svg=False), [], f"{comp_id}.{sec['id']}")
                    self.assertNotIn("<svg", sec["bodyHtml"].lower(), comp_id)
                    self.assertNotIn("kcomp-signal-flow", sec["bodyHtml"], comp_id)
                    self.assertNotIn("TOK0", sec["bodyHtml"], comp_id)

            self.assertEqual(len(bundle["drivers"]), 39)
            for drv_id, drv in bundle["drivers"].items():
                self.assertNotIn("guideHtml", drv, drv_id)
                self.assertNotIn("labTasksHtml", drv, drv_id)
                self.assertTrue(drv.get("exampleTitle"), f"{drv_id}[{loc}] missing exampleTitle")
                self.assertTrue(drv.get("exampleNote"), f"{drv_id}[{loc}] missing exampleNote")
                for sec in drv.get("sections", []):
                    self.assertTrue(sec.get("id"), drv_id)
                    self.assertTrue(sec.get("title"), drv_id)
                    self.assertIsNone(DRIVER_FUNC_REF_RE.search(sec["title"]), f"{drv_id}: Function Reference leaked")
                    self.assertIsNone(DRIVER_SAMPLE_RE.search(sec["title"]), f"{drv_id}: Sample Program leaked")
                    self.assertEqual(audit_html_fragment(sec["bodyHtml"], allow_svg=False), [], f"{drv_id}.{sec['id']}")
                    self.assertNotIn("TOK0", sec["bodyHtml"], drv_id)

    def test_structured_physics_special_cases_and_no_redundant_signal_flow(self) -> None:
        two_subsection_cids = {
            "drv2605l": ["electrical", "rom_constraints"],
            "sg90-180": ["electrical", "servo_types"],
            "sg90-360": ["electrical", "servo_types"],
            "hcsr04-sg90": ["electrical", "servo_types"],
            "onboard_joystick": ["electrical", "coordinates"],
            "onboard_led": ["electrical", "pwm_dimming"],
            "onboard_pot": ["electrical", "adc"],
            "oled_grid": ["memory_architecture", "coordinate_system"],
        }
        for loc in REQUIRED_LOCALES:
            physics = self.l10n_bundles[loc]["physics"]
            for cid, expected_ids in two_subsection_cids.items():
                actual_ids = [s["id"] for s in physics[cid]["electricalSections"]]
                self.assertEqual(actual_ids, expected_ids, f"{cid}[{loc}] electricalSections mismatch")

            # Potentiometer ADC value table merged cleanly into electricalSections[1] ('adc')
            adc_html = physics["onboard_pot"]["electricalSections"][1]["bodyHtml"]
            self.assertIn("<table>", adc_html, f"onboard_pot[{loc}] missing ADC table")
            self.assertIn("1023", adc_html, f"onboard_pot[{loc}] ADC table missing 1023 row")

            # Zero redundant primary Signal-Flow bullets across all modules
            for cid, phys in physics.items():
                for fact in phys.get("facts", []):
                    self.assertNotIn(
                        fact["label"].strip().lower(),
                        SIGNAL_FLOW_FACT_LABELS,
                        f"{cid}[{loc}] still has redundant signal-flow bullet: {fact}",
                    )

            # Secondary Audio-Mode flow fact on drv2605l & transistor note on onboard_buzzer preserved
            drv2605_labels = [f["label"] for f in physics["drv2605l"]["facts"]]
            self.assertTrue(any("Audio" in lbl for lbl in drv2605_labels), f"drv2605l[{loc}] missing Audio-Mode fact")
            buzzer_facts = physics["onboard_buzzer"]["facts"]
            self.assertTrue(any("T1_Z" in f["value"] for f in buzzer_facts), f"onboard_buzzer[{loc}] missing transistor note fact")

    def test_structured_driver_sections_and_complex_intros(self) -> None:
        expected_driver_sections = {
            "as7343": ["data_structure"],
            "bmi160": ["data_structure"],
            "button_select": ["reading_methods", "using_events"],
            "button_start": ["reading_methods", "using_events"],
            "buzzer": ["musical_notes"],
            "ch9329_hid": ["hidden_key_map"],
            "drv2605l": ["predefined_macros"],
            "ds18b20": ["data_structure"],
            "joystick": ["joystick_directions"],
            "ky039": ["data_structure"],
            "motor_i2c": ["motor_channels"],
            "neo6m_gps": ["data_structure"],
            "oled": ["framebuffer", "layout_macros"],
            "oled_grid": ["setup_steps"],
            "oled_paged": ["paging_concept"],
            "paj7620": ["gesture_constants"],
            "pn532": ["tag_types_slots"],
            "sps30": ["data_structure", "enums"],
            "tcs34725": ["color_constants"],
            "tof400c": ["data_structure"],
        }
        for loc in REQUIRED_LOCALES:
            drivers = self.l10n_bundles[loc]["drivers"]
            actual_with_sections = {
                did: [s["id"] for s in d["sections"]]
                for did, d in drivers.items()
                if d.get("sections")
            }
            self.assertEqual(actual_with_sections, expected_driver_sections, f"Driver sections mismatch for {loc}")

            # Verify rich intro blocks were promoted cleanly and intro stays concise
            self.assertNotIn("intro", drivers["button_start"])
            self.assertNotIn("intro", drivers["button_select"])
            self.assertNotIn("intro", drivers["oled_grid"])
            self.assertIn("<ol>", drivers["oled_grid"]["sections"][0]["bodyHtml"])
            self.assertIn("<h4>", drivers["button_start"]["sections"][0]["bodyHtml"])
            self.assertIn("PAJ7620_GESTURE_UP", drivers["paj7620"]["sections"][0]["bodyHtml"])
            self.assertNotIn("PAJ7620_GESTURE_UP", drivers["paj7620"]["intro"])
            self.assertIn("COLOR_DARK_RED", drivers["tcs34725"]["sections"][0]["bodyHtml"])
            self.assertNotIn("COLOR_DARK_RED", drivers["tcs34725"]["intro"])
            self.assertIn("setMotorBSpeed", drivers["motor_i2c"]["sections"][0]["bodyHtml"])
            self.assertNotIn("setMotorBSpeed", drivers["motor_i2c"]["intro"])

    def test_physics_ideas_exported_per_component_including_multi_component_slugs(self) -> None:
        for loc in REQUIRED_LOCALES:
            physics = self.l10n_bundles[loc]["physics"]
            for cid, phys in physics.items():
                ideas = phys.get("ideas")
                self.assertIsInstance(ideas, list, f"{cid}[{loc}] missing ideas[]")
                self.assertGreaterEqual(len(ideas), 2, f"{cid}[{loc}] too few ideas")

            # Multi-component slugs must have distinct per-componentId ideas
            mq_sets = [tuple(physics[cid]["ideas"]) for cid in ("mq2", "mq3", "mq7", "mq135")]
            self.assertEqual(len(set(mq_sets)), 4, f"MQ sensors[{loc}] ideas must be distinct per componentId")
            servo_sets = [tuple(physics[cid]["ideas"]) for cid in ("sg90-180", "sg90-360", "hcsr04-sg90")]
            self.assertEqual(len(set(servo_sets)), 3, f"SG90 servos[{loc}] ideas must be distinct per componentId")

    def test_parse_simple_yaml_fallback_handles_ideas_by_component(self) -> None:
        sample_yaml = (
            'slug: mq_sensors\n'
            'ideas:\n'
            '  - "Idea A"\n'
            '  - "Idea B"\n'
            'ideasByComponent:\n'
            '  mq2:\n'
            '    - "Smoke alarm"\n'
            '    - "Gas bar graph"\n'
            '  mq135:\n'
            '    - "Classroom \\"open the window!\\" alert"\n'
        )
        parsed = parse_simple_yaml_fallback(sample_yaml)
        self.assertEqual(parsed["slug"], "mq_sensors")
        self.assertEqual(parsed["ideas"], ["Idea A", "Idea B"])
        self.assertEqual(parsed["ideasByComponent"]["mq2"], ["Smoke alarm", "Gas bar graph"])
        self.assertEqual(parsed["ideasByComponent"]["mq135"], ['Classroom "open the window!" alert'])

    def test_meta_i18n_overrides_for_intro_and_example(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            libs, docs = self._copy_pilot_fixture(Path(td))
            meta_p = libs / "kcomp_bmp280" / "kcomp.meta.json"
            meta = json.loads(meta_p.read_text(encoding="utf-8"))
            meta["i18n"]["en"]["intro"] = "Custom meta intro override for BMP280."
            meta["i18n"]["en"]["exampleTitle"] = "Custom Example Title"
            meta["i18n"]["en"]["exampleNote"] = "Custom meta example note."
            meta_p.write_text(json.dumps(meta, indent=2), encoding="utf-8")

            _, l10n, errs = build_driver_pack_v3(libs, self.schemas_dir, docs, source_ref="test")
            self.assertEqual(errs, [], f"Unexpected errors with meta overrides: {errs}")
            bmp_en = l10n["en"]["drivers"]["bmp280"]
            self.assertEqual(bmp_en["intro"], "Custom meta intro override for BMP280.")
            self.assertEqual(bmp_en["exampleTitle"], "Custom Example Title")
            self.assertEqual(bmp_en["exampleNote"], "Custom meta example note.")

    def test_structured_hygiene_blocks_svg_and_forbidden_terms_in_ideas(self) -> None:
        self.assertTrue(audit_html_fragment('<svg viewBox="0 0 10 10"></svg>', allow_svg=False))
        self.assertTrue(audit_html_fragment('<div class="kcomp-signal-flow"></div>', allow_svg=False))
        with tempfile.TemporaryDirectory() as td:
            libs, docs = self._copy_pilot_fixture(Path(td))
            md = docs / "bmp280" / "en.md"
            md.write_text(
                md.read_text(encoding="utf-8").replace(
                    '  - "Classroom weather station"',
                    '  - "Arduino Uno classroom weather station"',
                ),
                encoding="utf-8",
            )
            _, _, errs = build_driver_pack_v3(libs, self.schemas_dir, docs, source_ref="test")
            self.assertTrue(
                any("Arduino" in e or "Uno" in e for e in errs),
                f"Expected forbidden-term error for ideas, got: {errs}",
            )

    def test_part_a_code_templates_and_examples_contract(self) -> None:
        self.assertEqual(validate_code_templates_and_examples_contract(self.pack_core), [])

        # Multi-component & variant keys
        mq_keys = set(self.drivers_by_id["mq_sensors"]["codeTemplates"].keys())
        self.assertEqual(mq_keys, {"default", "mq2", "mq3", "mq7", "mq135"})
        servo_keys = set(self.drivers_by_id["servo_sg90"]["codeTemplates"].keys())
        self.assertEqual(servo_keys, {"default", "sg90-180", "sg90-360", "hcsr04-sg90"})
        motor_keys = set(self.drivers_by_id["motor_i2c"]["codeTemplates"].keys())
        self.assertEqual(motor_keys, {"default", "dual"})

        # Parameterized placeholders preserved
        ds_tpl = self.drivers_by_id["ds18b20"]["codeTemplates"]["default"]
        self.assertIn("{{PIN_DQ}}", "\n".join(ds_tpl["defines"]))
        self.assertIn("{{SUFFIX}}", "\n".join(ds_tpl["defines"]))
        servo_tpl = self.drivers_by_id["servo_sg90"]["codeTemplates"]["hcsr04-sg90"]
        self.assertIn("{{SERVO_SLOT}}", "\n".join(servo_tpl["setup"]))
        self.assertIn("{{PIN_TRIG}}", "\n".join(servo_tpl["defines"]))
        self.assertIn("{{PIN_ECHO}}", "\n".join(servo_tpl["defines"]))
        self.assertIn("{{PIN_PWM}}", "\n".join(servo_tpl["defines"]))

        # Fail-fast setup on bool init*() drivers
        bmp_setup = "\n".join(self.drivers_by_id["bmp280"]["codeTemplates"]["default"]["setup"])
        self.assertIn("if (!initBMP280())", bmp_setup)
        self.assertIn("while (1);", bmp_setup)

        # Standalone example.code present on all 39 drivers
        targets = collect_compile_targets(self.pack_core)
        example_targets = [t for t in targets if t[0].startswith("example:")]
        template_targets = [t for t in targets if t[0].startswith("template:")]
        self.assertEqual(len(example_targets), 39)
        self.assertEqual(len(template_targets), 47)

        # Rendered template sketch leaves zero unresolved placeholders
        rendered = render_code_template_sketch(servo_tpl)
        self.assertNotIn("{{", rendered)
        self.assertIn("initServo(0, RADAR_SERVO_PIN, SERVO_TYPE_180);", rendered)

    def test_meta_example_override_takes_precedence(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            libs, docs = self._copy_pilot_fixture(Path(td))
            meta_p = libs / "kcomp_bmp280" / "kcomp.meta.json"
            meta = json.loads(meta_p.read_text(encoding="utf-8"))
            custom_code = "#include <kcomp_bmp280.h>\nvoid setup() { initBMP280(); }\nvoid loop() {}\n"
            meta["example"] = {
                "code": custom_code,
                "sourceFile": "custom/BMP280_Minimal.ino",
                "ciCompiled": True,
            }
            meta_p.write_text(json.dumps(meta, indent=2), encoding="utf-8")

            core, _, errs = build_driver_pack_v3(libs, self.schemas_dir, docs, source_ref="test")
            self.assertEqual(errs, [], f"Unexpected errors with example override: {errs}")
            bmp = next(d for d in core["drivers"] if d["driverId"] == "bmp280")
            self.assertEqual(bmp["example"]["code"], custom_code)
            self.assertEqual(bmp["example"]["sourceFile"], "custom/BMP280_Minimal.ino")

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

    def test_checked_in_pack_is_stamped_unreleased_not_a_guessed_commit(self) -> None:
        # The checked-in dist/ is generated before it is committed, so a git-HEAD
        # stamp always names the previous commit. Only release builds stamp a tag.
        core, l10n, errs = build_driver_pack_v3(self.libraries_root, self.schemas_dir, self.docs_root)
        self.assertEqual(errs, [])
        self.assertEqual(core["sourceRef"], UNRELEASED_SOURCE_REF)

        with tempfile.TemporaryDirectory() as td:
            pack_dir = Path(td) / "kcomp-avr-v2"
            write_driver_pack_v3(core, l10n, pack_dir)
            args = dict(
                libraries_root=self.libraries_root,
                schemas_dir=self.schemas_dir,
                docs_root=self.docs_root,
                pack_dir=pack_dir,
                check_freshness=True,
            )
            self.assertEqual([e for e in validate_repo_pack(**args) if "[FRESHNESS]" in e], [])

            stamped = {**core, "sourceRef": "5be5665"}
            write_driver_pack_v3(stamped, l10n, pack_dir)
            freshness = [e for e in validate_repo_pack(**args) if "[FRESHNESS]" in e]
            self.assertEqual(len(freshness), 1, freshness)
            self.assertIn("sourceRef is '5be5665', expected 'unreleased'", freshness[0])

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

    def test_bus_names_are_allowed_but_brands_in_pitfalls_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            libs, docs = self._copy_pilot_fixture(Path(td))
            meta_p = libs / "kcomp_bmp280" / "kcomp.meta.json"
            meta = json.loads(meta_p.read_text(encoding="utf-8"))
            pitfall = meta["i18n"]["en"]["pitfalls"][0]
            original = pitfall["text"]

            # I2C is only the preferred bus (README, "Bus Guideline"): naming SPI is no error
            pitfall["text"] = original + " Do not wire in SPI mode."
            meta_p.write_text(json.dumps(meta, indent=2), encoding="utf-8")
            _, _, errs = build_driver_pack_v3(libs, self.schemas_dir, docs, source_ref="test")
            self.assertFalse(
                [e for e in errs if "SPI" in e or "forbidden term" in e],
                f"SPI must not be a hygiene error, got: {errs}",
            )

            pitfall["text"] = original + " Works with Qwiic cables."
            meta_p.write_text(json.dumps(meta, indent=2), encoding="utf-8")
            _, _, errs = build_driver_pack_v3(libs, self.schemas_dir, docs, source_ref="test")
            self.assertTrue(
                any("pitfalls[0].text" in e and "Qwiic" in e for e in errs),
                f"Expected pitfalls hygiene error for a brand, got: {errs}",
            )


if __name__ == "__main__":
    unittest.main()
