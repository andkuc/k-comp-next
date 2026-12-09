#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Andreas Kucher
"""
K-Comp Structured Module Documentation Builder (Tickets #23, #45 Part B).

Reads docs/modules/<slug>/{en,de,sq}.md (YAML frontmatter + 4 required sections:
  ## Hardware & Physics
  ## Driver & API
  ## Pitfalls
  ## Lab Tasks
) and builds from one shared Markdown SSOT:
  1. Structured, sanitized documentation fields for pack-l10n.<lang>.json:
     - physics[componentId]: summary, ideas, electrical, electricalSections[],
       facts[], flowDir, flow, flowNote, hardwarePitfalls
     - drivers[driverId]: intro, sections[], exampleTitle, exampleNote
  2. Print-ready 2-page A4 PDFs under dist/docs/<slug>/<slug>.<lang>.pdf
     faithful to the original K-Comp DOCX layout & section order
     (Hardware Overview -> Software & Programming -> Pitfalls -> Sample Program)
     using WeasyPrint (preferred) or headless Chromium/Edge fallback.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from hygiene import (  # noqa: E402
    audit_html_fragment,
    find_forbidden_terms,
    sanitize_html_fragment,
    validate_signal_flow_mcu,
)

REQUIRED_SECTIONS = (
    "Hardware & Physics",
    "Driver & API",
    "Pitfalls",
    "Lab Tasks",
)

REQUIRED_LOCALES = ("en", "de", "sq")

LOCALIZED_SECTION_HEADINGS: Dict[str, Dict[str, str]] = {
    "en": {
        "Hardware & Physics": "Hardware Overview",
        "Driver & API": "Software & Programming",
        "Pitfalls": "⚠️ Pitfalls & Troubleshooting",
    },
    "de": {
        "Hardware & Physics": "Hardware-Überblick",
        "Driver & API": "Software & Programmierung",
        "Pitfalls": "⚠️ Typische Fehler & Fehlerbehebung",
    },
    "sq": {
        "Hardware & Physics": "Përmbledhje Harduerike",
        "Driver & API": "Softueri & Programimi",
        "Pitfalls": "⚠️ Gabime të Zakonshme & Zgjidhje",
    },
}

MODULE_ICONS: Dict[str, str] = {
    "bmp280": "☁️",
    "ds18b20": "🌡️",
    "button_start": "🔘",
    "servo_sg90": "⚙️",
}

ALLOWED_SPAN_CLASSES = frozenset({
    "wire-black", "wire-red", "wire-yellow", "wire-brown", "wire-orange", "note-accent", "u",
})

C_CONTROL_KW = frozenset({
    "if", "else", "for", "while", "do", "switch", "case", "break", "continue", "return", "true", "false", "NULL",
})
C_TYPE_KW = frozenset({
    "void", "bool", "char", "int", "float", "double", "long", "short", "unsigned", "signed",
    "uint8_t", "int8_t", "uint16_t", "int16_t", "uint32_t", "int32_t", "const", "static", "struct",
    "DS18B20Data", "ButtonCallback",
})
C_TOKEN_RE = re.compile(
    r"(?P<cm>//[^\n]*|/\*.*?\*/)"
    r"|(?P<pp>^\s*#\s*(?:include|define|ifdef|ifndef|endif|pragma)[^\n]*)"
    r"|(?P<str>\"(?:\\.|[^\"\\])*\")"
    r"|(?P<num>\b(?:0x[0-9A-Fa-f]+|\d+(?:\.\d+)?[uUlLfF]*)\b)"
    r"|(?P<id>\b[A-Za-z_]\w*\b)"
    r"|(?P<br>[{}])",
    re.MULTILINE | re.DOTALL,
)


@dataclass(frozen=True)
class ParsedModuleDoc:
    path: Path
    meta: dict
    sections: Dict[str, str]
    physics_html: str
    driver_html: str
    pitfalls_html: str
    lab_tasks_html: str
    standalone_html: str
    physics_summary: str
    physics_electrical_sections: List[dict]
    physics_facts: List[dict]
    driver_intro: Optional[str]
    driver_sections: List[dict]
    driver_example_title: Optional[str]
    driver_example_note: Optional[str]
    driver_example_code: Optional[str]


def _unquote(val: str) -> str:
    val = val.strip()
    if len(val) >= 2 and ((val[0] == '"' and val[-1] == '"') or (val[0] == "'" and val[-1] == "'")):
        inner = val[1:-1]
        if val[0] == '"':
            return inner.replace('\\"', '"').replace("\\n", "\n").replace("\\\\", "\\")
        return inner.replace("''", "'")
    return val


def parse_simple_yaml_fallback(raw: str) -> dict:
    """Zero-dependency parser for the structured YAML frontmatter subset."""
    data: dict = {}
    lines = raw.splitlines()
    idx = 0
    while idx < len(lines):
        line = lines[idx]
        if not line.strip() or line.lstrip().startswith("#"):
            idx += 1
            continue
        m = re.match(r"^([A-Za-z0-9_]+):\s*(.*)$", line)
        if not m:
            raise ValueError(f"Invalid YAML frontmatter line: {line!r}")
        key, rest = m.group(1), m.group(2).strip()
        if rest:
            data[key] = _unquote(rest)
            idx += 1
            continue

        idx += 1
        # Peek first non-blank indented line to distinguish sequence vs nested mapping
        peek = idx
        while peek < len(lines) and (not lines[peek].strip() or lines[peek].lstrip().startswith("#")):
            peek += 1
        if peek < len(lines) and re.match(r"^  ([A-Za-z0-9_-]+):\s*$", lines[peek]):
            mapping: dict = {}
            idx = peek
            while idx < len(lines):
                cur = lines[idx]
                if not cur.strip() or cur.lstrip().startswith("#"):
                    idx += 1
                    continue
                if not cur.startswith("  "):
                    break
                sub_key_m = re.match(r"^  ([A-Za-z0-9_-]+):\s*(.*)$", cur)
                if not sub_key_m:
                    raise ValueError(f"Unexpected indentation in frontmatter mapping '{key}': {cur!r}")
                sub_key, sub_rest = sub_key_m.group(1), sub_key_m.group(2).strip()
                idx += 1
                if sub_rest:
                    mapping[sub_key] = _unquote(sub_rest)
                    continue
                sub_items: list = []
                while idx < len(lines):
                    sub = lines[idx]
                    if not sub.strip() or sub.lstrip().startswith("#"):
                        idx += 1
                        continue
                    sub_item_m = re.match(r"^    -\s*(.*)$", sub)
                    if not sub_item_m:
                        break
                    sub_items.append(_unquote(sub_item_m.group(1)))
                    idx += 1
                mapping[sub_key] = sub_items
            data[key] = mapping
            continue

        items: list = []
        while idx < len(lines):
            cur = lines[idx]
            if not cur.strip() or cur.lstrip().startswith("#"):
                idx += 1
                continue
            if not cur.startswith("  "):
                break
            item_m = re.match(r"^  -\s*(.*)$", cur)
            if not item_m:
                raise ValueError(f"Unexpected indentation in frontmatter list '{key}': {cur!r}")
            item_rest = item_m.group(1).strip()
            kv_m = re.match(r"^([A-Za-z0-9_]+):\s*(.*)$", item_rest)
            if kv_m:
                obj = {kv_m.group(1): _unquote(kv_m.group(2))}
                idx += 1
                while idx < len(lines):
                    sub = lines[idx]
                    if not sub.strip():
                        idx += 1
                        continue
                    sub_m = re.match(r"^    ([A-Za-z0-9_]+):\s*(.*)$", sub)
                    if not sub_m:
                        break
                    obj[sub_m.group(1)] = _unquote(sub_m.group(2))
                    idx += 1
                items.append(obj)
            else:
                items.append(_unquote(item_rest))
                idx += 1
        data[key] = items
    return data


def parse_simple_yaml(raw: str) -> dict:
    """Parse structured YAML frontmatter via PyYAML if installed, else zero-dependency fallback."""
    try:
        import yaml  # type: ignore
        loaded = yaml.safe_load(raw)
        if isinstance(loaded, dict):
            return loaded
    except ImportError:
        pass
    return parse_simple_yaml_fallback(raw)


def split_frontmatter_and_sections(md_text: str, path: Path) -> Tuple[dict, Dict[str, str]]:
    """Split YAML frontmatter and extract the 4 required H2 sections."""
    norm = md_text.replace("\r\n", "\n")
    if not norm.startswith("---\n"):
        raise ValueError(f"{path}: missing opening '---' YAML frontmatter")
    end_idx = norm.find("\n---\n", 4)
    if end_idx == -1:
        raise ValueError(f"{path}: missing closing '---' YAML frontmatter")
    fm_raw = norm[4:end_idx]
    body = norm[end_idx + 5:]
    meta = parse_simple_yaml(fm_raw)

    sections: Dict[str, str] = {}
    current_heading: Optional[str] = None
    buf: List[str] = []
    in_code = False

    for line in body.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
        if not in_code and line.startswith("## "):
            if current_heading is not None:
                sections[current_heading] = "\n".join(buf).strip()
            current_heading = line[3:].strip()
            buf = []
        else:
            if current_heading is not None:
                buf.append(line)

    if current_heading is not None:
        sections[current_heading] = "\n".join(buf).strip()

    for req in REQUIRED_SECTIONS:
        if req not in sections or not sections[req].strip():
            raise ValueError(f"{path}: missing or empty required section '## {req}'")

    return meta, sections


def _split_driver_section_for_pdf(driver_md: str) -> Tuple[str, str]:
    """
    Split '## Driver & API' at the first Implementation Guide ('### 🚀') or
    Sample Program ('### 📝') heading so the PDF matches the exact original order:
      Hardware Overview -> Software & Programming (API) -> Pitfalls -> [Guide] -> Sample Program
    """
    lines = driver_md.splitlines()
    in_code = False
    for idx, line in enumerate(lines):
        if line.strip().startswith("```"):
            in_code = not in_code
        if not in_code and (line.startswith("### 🚀") or line.startswith("### 📝")):
            return "\n".join(lines[:idx]).strip(), "\n".join(lines[idx:]).strip()
    return driver_md, ""


PHYSICS_INTRO_RE = re.compile(
    r"(?:what is it|what are they|was ist das|was sind sie|çfarë është|çfarë janë)",
    re.IGNORECASE,
)
PHYSICS_FACTS_RE = re.compile(
    r"(?:hardware facts|hardware-fakten|fakte kryesore harduerike)",
    re.IGNORECASE,
)
SIGNAL_FLOW_FACT_LABELS = frozenset({
    "signal flow",
    "signalfluss",
    "rrjedha e sinjalit",
})
DRIVER_FUNC_REF_RE = re.compile(
    r"(?:function reference|funktionsreferenz|referenca e funksioneve)",
    re.IGNORECASE,
)
DRIVER_SAMPLE_RE = re.compile(
    r"(?:sample program|example program|beispielprogramm|program shembull|📝)",
    re.IGNORECASE,
)
USAGE_LINE_RE = re.compile(
    r"^\s*\*\*(?:Usage|How to use it|Verwendung|Përdorimi)\s*:?\*\*\s*.*$",
    re.IGNORECASE,
)
USAGE_INLINE_RE = re.compile(
    r"\s*\*\*(?:Usage|How to use it|Verwendung|Përdorimi)\s*:?\*\*.*$",
    re.IGNORECASE,
)

PHYSICS_SECTION_IDS_BY_SLUG: Dict[str, Tuple[str, ...]] = {
    "drv2605l": ("electrical", "rom_constraints"),
    "servo_sg90": ("electrical", "servo_types"),
    "joystick": ("electrical", "coordinates"),
    "led": ("electrical", "pwm_dimming"),
    "potentiometer": ("electrical", "adc"),
    "oled_grid": ("memory_architecture", "coordinate_system"),
}

DRIVER_INTRO_SECTION_TITLES: Dict[str, Dict[str, str]] = {
    "reading_methods": {
        "en": "🔘 Polling vs. Event-Driven",
        "de": "🔘 Polling vs. Event-gesteuert",
        "sq": "🔘 Polling kundrejt Event-Driven",
    },
    "setup_steps": {
        "en": "🧩 Setup Steps",
        "de": "🧩 Einrichtungsschritte",
        "sq": "🧩 Hapat e Konfigurimit",
    },
    "gesture_constants": {
        "en": "👋 Gesture Constants",
        "de": "👋 Gesten-Konstanten",
        "sq": "👋 Konstantet e Gjesteve",
    },
    "color_constants": {
        "en": "🎨 Color Constants",
        "de": "🎨 Farb-Konstanten",
        "sq": "🎨 Konstantet e Ngjyrave",
    },
    "motor_channels": {
        "en": "⚙️ Motors A–D Channel Symmetry",
        "de": "⚙️ Motoren A–D (Kanalsymmetrie)",
        "sq": "⚙️ Motorët A–D (Simetria e Kanaleve)",
    },
}


def _split_h3_subsections(md: str) -> Tuple[str, List[Tuple[str, str]]]:
    """Split a Markdown H2 section into preamble + ordered (heading, body) H3 subsections."""
    lines = md.replace("\r\n", "\n").splitlines()
    in_code = False
    preamble: List[str] = []
    subs: List[Tuple[str, str]] = []
    cur_heading: Optional[str] = None
    cur_buf: List[str] = []
    for line in lines:
        if line.strip().startswith("```"):
            in_code = not in_code
        if not in_code and line.startswith("### "):
            if cur_heading is None:
                preamble = cur_buf
            else:
                subs.append((cur_heading, "\n".join(cur_buf).strip()))
            cur_heading = line[4:].strip()
            cur_buf = []
        else:
            cur_buf.append(line)
    if cur_heading is None:
        preamble = cur_buf
    else:
        subs.append((cur_heading, "\n".join(cur_buf).strip()))
    return "\n".join(preamble).strip(), subs


def _md_inline_to_plain(text: str) -> str:
    """Convert inline Markdown formatting into clean plain text (no tags or syntax markers)."""
    s = text.replace("\r\n", "\n").strip()
    # Unwrap [inner]{.class} spans (repeat to handle nested spans if any)
    prev = None
    while prev != s:
        prev = s
        s = re.sub(r"\[([^\]]+)\]\{\.[a-z0-9_-]+\}", r"\1", s)
    s = re.sub(r"`([^`]+)`", r"\1", s)
    s = re.sub(r"<br\s*/?>", " ", s, flags=re.IGNORECASE)
    s = re.sub(r"\*\*([^*]+)\*\*", r"\1", s)
    s = re.sub(r"__([^_]+)__", r"\1", s)
    s = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"\1", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def _slugify_section_id(text: str, fallback: str) -> str:
    cleaned = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
    cleaned = cleaned[:64].strip("_")
    if not cleaned or not re.match(r"^[a-z0-9]", cleaned):
        return fallback
    return cleaned


def _classify_physics_section_id(slug: str, idx: int, heading: str) -> str:
    mapped = PHYSICS_SECTION_IDS_BY_SLUG.get(slug)
    if mapped and idx < len(mapped):
        return mapped[idx]
    if idx == 0:
        return "electrical"
    return _slugify_section_id(_md_inline_to_plain(heading), f"section_{idx + 1}")


def _classify_driver_section_id(slug: str, heading: str, idx: int) -> str:
    plain = _md_inline_to_plain(heading)
    low = plain.lower()
    if slug == "pn532" and "📦" in heading:
        return "tag_types_slots"
    if "📦" in heading:
        return "data_structure"
    if "🔠" in heading:
        return "enums"
    if "🚀" in heading:
        return "using_events"
    if "🎵" in heading:
        return "musical_notes"
    if "💡" in heading:
        return "hidden_key_map"
    if slug == "drv2605l" and ("effectid" in low or "macro" in low or "makro" in low):
        return "predefined_macros"
    if "🧭" in heading:
        return "joystick_directions"
    if "🧠" in heading:
        return "framebuffer"
    if "✨" in heading:
        return "layout_macros"
    if "📉" in heading:
        return "paging_concept"
    return _slugify_section_id(plain, f"ref_section_{idx + 1}")


def _extract_physics_summary(intro_md: str) -> str:
    """Convert the 'What is it?' subsection into a clean plain-text overview."""
    blocks = re.split(r"\n\s*\n", intro_md.replace("\r\n", "\n").strip())
    parts: List[str] = []
    for block in blocks:
        stripped = block.strip()
        if not stripped:
            continue
        # Drop standalone PDF cross-reference notes like [(Note: ...)]{.note-accent}
        if re.fullmatch(r"\[[^\]]+\]\{\.note-accent\}", stripped):
            continue
        lines = [ln.strip() for ln in stripped.splitlines() if ln.strip()]
        if all(re.match(r"^[-*]\s+", ln) for ln in lines):
            for ln in lines:
                parts.append(_md_inline_to_plain(re.sub(r"^[-*]\s+", "", ln)))
        else:
            parts.append(_md_inline_to_plain(" ".join(lines)))
    return re.sub(r"\s+", " ", " ".join(p for p in parts if p)).strip()


def _extract_physics_facts_and_table(facts_md: str) -> Tuple[List[dict], str]:
    """
    Parse 'Key Hardware Facts' bullets into [{label, value}] (omitting redundant
    primary Signal Flow bullets) and separate any embedded Markdown pipe table
    (e.g. potentiometer ADC value table) so it can be merged into electricalSections[].
    """
    facts: List[dict] = []
    table_lines: List[str] = []
    for raw_line in facts_md.replace("\r\n", "\n").splitlines():
        s = raw_line.strip()
        if not s:
            continue
        if s.startswith("|"):
            table_lines.append(s)
            continue
        # Standard bold key-value bullet: - **Label:** Value
        m = re.match(r"^[-*]\s+\*\*([^*]+)\*\*\s*(.*)$", s)
        if m:
            label = _md_inline_to_plain(m.group(1)).rstrip(":").strip()
            value = _md_inline_to_plain(m.group(2)).lstrip(":").strip()
            if label.lower() in SIGNAL_FLOW_FACT_LABELS:
                continue
            if label and value:
                facts.append({"label": label, "value": value})
            continue
        # Italicized parenthetical note bullet: - *(Note: ...)* / *(Hinweis: ...)* / *(Shënim: ...)*
        note_m = re.match(r"^[-*]\s+\*\(\s*([^:]+?):\s*(.+?)\)\*$", s)
        if note_m:
            label = _md_inline_to_plain(note_m.group(1)).rstrip(":").strip()
            value = _md_inline_to_plain(note_m.group(2)).strip()
            if label and value:
                facts.append({"label": label, "value": value})
            continue
        # Fallback bullet with plain colon separator
        plain_m = re.match(r"^[-*]\s+([^:]+?):\s*(.+)$", s)
        if plain_m:
            label = _md_inline_to_plain(plain_m.group(1)).rstrip(":").strip()
            value = _md_inline_to_plain(plain_m.group(2)).strip()
            if label.lower() in SIGNAL_FLOW_FACT_LABELS:
                continue
            if label and value:
                facts.append({"label": label, "value": value})
    return facts, "\n".join(table_lines).strip()


def extract_structured_physics(physics_md: str, slug: str, locale: str) -> Tuple[str, List[dict], List[dict]]:
    """Extract (summary, electricalSections[], facts[]) from '## Hardware & Physics'."""
    preamble, subs = _split_h3_subsections(physics_md)
    summary = _extract_physics_summary(preamble) if preamble else ""
    electrical_raw: List[Tuple[str, str]] = []
    facts: List[dict] = []
    embedded_table_md = ""

    for idx, (heading, body) in enumerate(subs):
        plain_heading = _md_inline_to_plain(heading)
        if not summary and (PHYSICS_INTRO_RE.search(plain_heading) or (idx == 0 and "⚡" not in heading)):
            summary = _extract_physics_summary(body)
            continue
        if PHYSICS_FACTS_RE.search(plain_heading):
            facts, embedded_table_md = _extract_physics_facts_and_table(body)
            continue
        if body.strip():
            electrical_raw.append((heading, body))

    electrical_sections: List[dict] = []
    for idx, (heading, body) in enumerate(electrical_raw):
        sec_id = _classify_physics_section_id(slug, idx, heading)
        body_md = body
        if embedded_table_md and sec_id == "adc":
            body_md = f"{body_md}\n\n{embedded_table_md}"
            embedded_table_md = ""
        body_html = sanitize_html_fragment(markdown_to_html(body_md))
        electrical_sections.append({
            "id": sec_id,
            "title": _md_inline_to_plain(heading),
            "bodyHtml": body_html,
        })

    if embedded_table_md and electrical_sections:
        table_html = sanitize_html_fragment(markdown_to_html(embedded_table_md))
        electrical_sections[-1]["bodyHtml"] = f"{electrical_sections[-1]['bodyHtml']}\n{table_html}".strip()

    return summary, electrical_sections, facts


def _extract_driver_intro_and_promoted_section(
    intro_body_md: str,
    slug: str,
    locale: str,
) -> Tuple[Optional[str], Optional[dict]]:
    """
    Extract a concise plain-text intro from the first '### 📚 kcomp_*.h' block
    and promote rich multi-part blocks (Method A/B, 3-step setup list, constant
    lists, Motor B/C/D note) into a structured docSection for drivers.*.sections[].
    """
    # Remove standalone Usage / Verwendung / Përdorimi paragraphs
    raw_blocks = re.split(r"\n\s*\n", intro_body_md.replace("\r\n", "\n").strip())
    kept_blocks: List[str] = []
    for block in raw_blocks:
        lines = [ln for ln in block.splitlines() if ln.strip() and not USAGE_LINE_RE.match(ln)]
        if not lines:
            continue
        cleaned_block = "\n".join(lines).strip()
        if not cleaned_block:
            continue
        kept_blocks.append(cleaned_block)

    if not kept_blocks:
        return None, None

    full_md = "\n\n".join(kept_blocks)

    # Case 1: Rich subheadings (button_start / button_select Method A & Method B)
    if any(ln.lstrip().startswith("#### ") for ln in full_md.splitlines()):
        body_html = sanitize_html_fragment(markdown_to_html(full_md))
        sec_id = "reading_methods"
        title = DRIVER_INTRO_SECTION_TITLES[sec_id].get(locale, DRIVER_INTRO_SECTION_TITLES[sec_id]["en"])
        return None, {"id": sec_id, "title": title, "bodyHtml": body_html}

    # Case 2: Ordered setup checklist (oled_grid 3-step list)
    if any(re.match(r"^\d+\.\s+", ln) for ln in full_md.splitlines()):
        body_html = sanitize_html_fragment(markdown_to_html(full_md))
        sec_id = "setup_steps"
        title = DRIVER_INTRO_SECTION_TITLES[sec_id].get(locale, DRIVER_INTRO_SECTION_TITLES[sec_id]["en"])
        return None, {"id": sec_id, "title": title, "bodyHtml": body_html}

    # Case 3: Concise overview paragraph + extra rich block (paj7620, tcs34725, motor_i2c)
    first_para = USAGE_INLINE_RE.sub("", kept_blocks[0]).strip()
    intro_text = _md_inline_to_plain(first_para) if first_para else None

    if len(kept_blocks) > 1:
        extra_md = "\n\n".join(kept_blocks[1:])
        if slug == "paj7620":
            sec_id = "gesture_constants"
        elif slug == "tcs34725":
            sec_id = "color_constants"
        elif slug == "motor_i2c":
            sec_id = "motor_channels"
        else:
            sec_id = "driver_notes"
        title = DRIVER_INTRO_SECTION_TITLES.get(sec_id, {}).get(
            locale,
            DRIVER_INTRO_SECTION_TITLES.get(sec_id, {}).get("en", "Notes"),
        )
        body_html = sanitize_html_fragment(markdown_to_html(extra_md))
        return intro_text, {"id": sec_id, "title": title, "bodyHtml": body_html}

    return intro_text, None


def extract_structured_driver(
    driver_md: str,
    slug: str,
    locale: str,
) -> Tuple[Optional[str], List[dict], Optional[str], Optional[str], Optional[str]]:
    """Extract (intro, sections[], exampleTitle, exampleNote, exampleCode) from '## Driver & API'."""
    _, subs = _split_h3_subsections(driver_md)
    intro: Optional[str] = None
    sections: List[dict] = []
    example_title: Optional[str] = None
    example_note: Optional[str] = None
    example_code: Optional[str] = None

    for idx, (heading, body) in enumerate(subs):
        plain_heading = _md_inline_to_plain(heading)
        if idx == 0 and ("kcomp_" in heading or heading.startswith(("📚", "🗂"))):
            intro, promoted = _extract_driver_intro_and_promoted_section(body, slug, locale)
            if promoted is not None:
                sections.append(promoted)
            continue
        if DRIVER_FUNC_REF_RE.search(plain_heading):
            continue
        if DRIVER_SAMPLE_RE.search(heading):
            example_title = plain_heading
            pre_code = body.split("```", 1)[0].strip()
            if pre_code:
                example_note = _md_inline_to_plain(pre_code)
            code_m = re.search(r"```[a-zA-Z0-9_-]*\n([\s\S]*?)```", body)
            if code_m:
                extracted_code = code_m.group(1).strip("\n")
                if extracted_code.strip():
                    example_code = extracted_code + "\n"
            continue
        if body.strip():
            sec_id = _classify_driver_section_id(slug, heading, len(sections))
            sections.append({
                "id": sec_id,
                "title": plain_heading,
                "bodyHtml": sanitize_html_fragment(markdown_to_html(body)),
            })

    return intro, sections, example_title, example_note, example_code


def _highlight_c_code(code: str) -> str:
    """Deterministic C syntax highlighter matching the exact original DOCX palette."""
    out: List[str] = []
    pos = 0
    for m in C_TOKEN_RE.finditer(code):
        if m.start() > pos:
            out.append(html.escape(code[pos:m.start()]))
        tok = m.group(0)
        kind = m.lastgroup
        if kind == "cm":
            out.append(f'<span class="tok-cm">{html.escape(tok)}</span>')
        elif kind == "pp":
            out.append(f'<span class="tok-pp">{html.escape(tok)}</span>')
        elif kind == "str":
            out.append(f'<span class="tok-str">{html.escape(tok)}</span>')
        elif kind == "num":
            out.append(f'<span class="tok-num">{html.escape(tok)}</span>')
        elif kind == "br":
            out.append(f'<span class="tok-br">{html.escape(tok)}</span>')
        elif kind == "id":
            if tok in C_CONTROL_KW:
                out.append(f'<span class="tok-kw">{html.escape(tok)}</span>')
            elif tok in C_TYPE_KW:
                out.append(f'<span class="tok-ty">{html.escape(tok)}</span>')
            else:
                out.append(html.escape(tok))
        pos = m.end()
    if pos < len(code):
        out.append(html.escape(code[pos:]))
    return "".join(out)


def _render_inline(text: str) -> str:
    """Render inline Markdown ([span]{.cls}, `code`, **bold**, __underline__, *italic*, <br>) safely."""
    tokens: List[str] = []

    def _stash(raw_html: str) -> str:
        idx = len(tokens)
        tokens.append(raw_html)
        return f"\x00TOK{idx}\x00"

    def _stash_code(match: re.Match[str]) -> str:
        return _stash(f"<code>{html.escape(match.group(1))}</code>")

    def _stash_span(match: re.Match[str]) -> str:
        inner_txt = match.group(1)
        cls = match.group(2)
        if cls in ALLOWED_SPAN_CLASSES:
            return _stash(f'<span class="{cls}">{_render_inline(inner_txt)}</span>')
        return _render_inline(inner_txt)

    def _stash_br(_match: re.Match[str]) -> str:
        return _stash("<br />")

    work = re.sub(r"\[([^\]]+)\]\{\.([a-z0-9_-]+)\}", _stash_span, text)
    work = re.sub(r"`([^`]+)`", _stash_code, work)
    work = re.sub(r"<br\s*/?>", _stash_br, work, flags=re.IGNORECASE)

    escaped = html.escape(work, quote=False)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"__([^_]+)__", r'<span class="u">\1</span>', escaped)
    escaped = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", escaped)

    for idx, tok in enumerate(tokens):
        escaped = escaped.replace(f"\x00TOK{idx}\x00", tok)
    return escaped


def _split_table_row(line: str) -> List[str]:
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return [cell.strip() for cell in stripped.split("|")]


def markdown_to_html(md: str) -> str:
    """Zero-dependency Markdown-to-HTML converter supporting nested bullets, tables, code blocks & snippets."""
    lines = md.replace("\r\n", "\n").splitlines()
    out: List[str] = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Fenced code block
        if stripped.startswith("```"):
            lang = re.sub(r"[^a-zA-Z0-9_-]", "", stripped[3:].strip()).lower()
            code_lines: List[str] = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            raw_code = "\n".join(code_lines)
            code_html = _highlight_c_code(raw_code) if lang in ("c", "cpp", "ino") else html.escape(raw_code)
            cls = f' class="language-{lang}"' if lang else ""
            out.append(f"<pre><code{cls}>{code_html}</code></pre>")
            continue

        # Headings H3 / H4
        if stripped.startswith("### "):
            out.append(f"<h3>{_render_inline(stripped[4:].strip())}</h3>")
            i += 1
            continue
        if stripped.startswith("#### "):
            out.append(f"<h4>{_render_inline(stripped[5:].strip())}</h4>")
            i += 1
            continue

        # Markdown pipe table
        if (
            "|" in stripped
            and i + 1 < n
            and re.match(r"^\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?$", lines[i + 1].strip())
        ):
            headers = _split_table_row(lines[i])
            i += 2
            rows: List[List[str]] = []
            while i < n and "|" in lines[i].strip() and lines[i].strip():
                rows.append(_split_table_row(lines[i]))
                i += 1
            thead = "<thead><tr>" + "".join(f"<th>{_render_inline(c)}</th>" for c in headers) + "</tr></thead>"
            tbody_rows = []
            for row in rows:
                cells = row + [""] * max(0, len(headers) - len(row))
                tbody_rows.append("<tr>" + "".join(f"<td>{_render_inline(c)}</td>" for c in cells[:len(headers)]) + "</tr>")
            tbody = "<tbody>" + "".join(tbody_rows) + "</tbody>"
            out.append(f"<table>{thead}{tbody}</table>")
            continue

        # Unordered list (supports 2-space nested bullets AND indented fenced code blocks!)
        if re.match(r"^[-*]\s+", line):
            items_html: List[str] = []
            while i < n and re.match(r"^[-*]\s+", lines[i]):
                item_text = re.sub(r"^[-*]\s+", "", lines[i]).strip()
                i += 1
                sub_parts: List[str] = []
                sub_bullets: List[str] = []

                def _flush_bullets() -> None:
                    nonlocal sub_bullets
                    if sub_bullets:
                        sub_parts.append("<ul>" + "".join(sub_bullets) + "</ul>")
                        sub_bullets = []

                while i < n:
                    nxt = lines[i]
                    if re.match(r"^  +```", nxt):
                        _flush_bullets()
                        lang = re.sub(r"[^a-zA-Z0-9_-]", "", nxt.strip()[3:].strip()).lower()
                        code_lines = []
                        i += 1
                        while i < n and not lines[i].strip().startswith("```"):
                            code_lines.append(lines[i][2:] if lines[i].startswith("  ") else lines[i])
                            i += 1
                        i += 1
                        raw_code = "\n".join(code_lines)
                        code_html = _highlight_c_code(raw_code) if lang in ("c", "cpp", "ino") else html.escape(raw_code)
                        cls = f' class="language-{lang}"' if lang else ""
                        sub_parts.append(f"<pre><code{cls}>{code_html}</code></pre>")
                    elif re.match(r"^  +[-*]\s+", nxt):
                        sub_bullets.append(f"<li>{_render_inline(re.sub(r'^  +[-*]\s+', '', nxt).strip())}</li>")
                        i += 1
                    elif nxt.startswith("  ") and nxt.strip():
                        _flush_bullets()
                        sub_parts.append(f"<br />{_render_inline(nxt.strip())}")
                        i += 1
                    else:
                        break
                _flush_bullets()
                items_html.append(f"<li>{_render_inline(item_text)}{''.join(sub_parts)}</li>")
            out.append("<ul>" + "".join(items_html) + "</ul>")
            continue

        # Ordered list
        if re.match(r"^\d+\.\s+", line):
            items_html = []
            while i < n and re.match(r"^\d+\.\s+", lines[i]):
                item_text = re.sub(r"^\d+\.\s+", "", lines[i]).strip()
                i += 1
                extra_lines: List[str] = []
                while i < n and lines[i].startswith("  ") and lines[i].strip() and not lines[i].strip().startswith("```"):
                    extra_lines.append(lines[i].strip())
                    i += 1
                body = _render_inline(item_text)
                if extra_lines:
                    body += "<br />" + "<br />".join(_render_inline(el) for el in extra_lines)
                items_html.append(f"<li>{body}</li>")
            out.append("<ol>" + "".join(items_html) + "</ol>")
            continue

        # Paragraph
        para_lines: List[str] = []
        while i < n:
            cur_line = lines[i]
            cur = cur_line.strip()
            if (
                not cur
                or cur.startswith(("```", "### ", "#### "))
                or re.match(r"^[-*]\s+", cur_line)
                or re.match(r"^\d+\.\s+", cur_line)
            ):
                break
            para_lines.append(cur)
            i += 1
        out.append(f"<p>{_render_inline(' '.join(para_lines))}</p>")

    return "\n".join(out)


def _wrap_svg_label(label: str, max_chars: int = 16) -> List[str]:
    words = label.split()
    lines: List[str] = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        if len(cand) <= max_chars or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines[:3]


def render_signal_flow_svg(flow: List[str], flow_dir: str) -> str:
    """Render a clean, filter-free inline SVG signal-flow diagram for Web Configurator Layer-1."""
    count = len(flow)
    box_w = 130
    box_h = 46
    gap = 24
    pad_x = 8
    pad_y = 8
    total_w = pad_x * 2 + count * box_w + max(0, count - 1) * gap
    total_h = pad_y * 2 + box_h

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total_w} {total_h}" role="img" aria-label="Signal flow diagram">'
    ]

    for idx, node in enumerate(flow):
        x = pad_x + idx * (box_w + gap)
        y = pad_y
        is_mcu = node.strip() == "MCU"
        fill = "#FFFFCC" if is_mcu else "#ffffff"
        stroke = "#000000" if is_mcu else "#808080"
        text_fill = "#000000"
        font_w = "700" if is_mcu else "600"

        parts.append(
            f'<rect x="{x}" y="{y}" width="{box_w}" height="{box_h}" rx="4" ry="4" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.3" />'
        )
        wrapped = _wrap_svg_label(node, max_chars=17)
        line_h = 12
        start_y = y + (box_h / 2) - ((len(wrapped) - 1) * line_h / 2) + 3.5
        for li, line in enumerate(wrapped):
            ty = round(start_y + li * line_h, 1)
            parts.append(
                f'<text x="{x + box_w / 2}" y="{ty}" text-anchor="middle" '
                f'fill="{text_fill}" font-size="10" font-weight="{font_w}" '
                f'font-family="Calibri, Segoe UI, Arial, sans-serif">{html.escape(line)}</text>'
            )

        if idx < count - 1:
            ax1 = x + box_w + 3
            ax2 = x + box_w + gap - 3
            ay = y + box_h / 2
            parts.append(
                f'<line x1="{ax1}" y1="{ay}" x2="{ax2}" y2="{ay}" stroke="#333333" stroke-width="1.6" />'
            )
            parts.append(
                f'<polygon points="{ax2},{ay} {ax2 - 6},{ay - 3.5} {ax2 - 6},{ay + 3.5}" fill="#333333" />'
            )
            if flow_dir == "bi":
                parts.append(
                    f'<polygon points="{ax1},{ay} {ax1 + 6},{ay - 3.5} {ax1 + 6},{ay + 3.5}" fill="#333333" />'
                )

    parts.append("</svg>")
    return "".join(parts)


def build_module_doc(
    md_path: Path,
    template_html: str,
    template_css: str,
    pack_id: str = "kcomp-avr-v2",
) -> ParsedModuleDoc:
    raw = md_path.read_text(encoding="utf-8")
    meta, sections = split_frontmatter_and_sections(raw, md_path)

    for req_key in ("slug", "driverId", "componentId", "locale", "title", "electrical", "flowDir", "flow"):
        if req_key not in meta or not meta[req_key]:
            raise ValueError(f"{md_path}: missing required frontmatter key '{req_key}'")

    locale = str(meta["locale"])
    if locale not in REQUIRED_LOCALES:
        raise ValueError(f"{md_path}: unsupported locale '{locale}'")

    flow = [str(x) for x in meta["flow"]]
    flow_dir = str(meta["flowDir"])
    flow_issues = validate_signal_flow_mcu(flow, flow_dir)
    if flow_issues:
        raise ValueError(f"{md_path}: invalid Layer-1 signal flow: {'; '.join(flow_issues)}")

    headings = LOCALIZED_SECTION_HEADINGS[locale]
    signal_svg = render_signal_flow_svg(flow, flow_dir)
    flow_box = f'<div class="kcomp-signal-flow">{signal_svg}</div>'

    physics_body_html = markdown_to_html(sections["Hardware & Physics"])
    physics_pdf_html = sanitize_html_fragment(
        f'<div class="kcomp-doc-fragment kcomp-physics-guide">{physics_body_html}</div>'
    )
    # Layer-1 web fragment includes the sanitized inline SVG diagram
    physics_html = sanitize_html_fragment(
        f'<div class="kcomp-doc-fragment kcomp-physics-guide">{physics_body_html}{flow_box}</div>'
    )

    driver_api_md, guide_and_sample_md = _split_driver_section_for_pdf(sections["Driver & API"])
    driver_api_html = sanitize_html_fragment(
        f'<div class="kcomp-doc-fragment kcomp-driver-guide">{markdown_to_html(driver_api_md)}</div>'
    )
    guide_and_sample_html = (
        sanitize_html_fragment(
            f'<section class="doc-section"><div class="kcomp-doc-fragment kcomp-sample-section">'
            f"{markdown_to_html(guide_and_sample_md)}</div></section>"
        )
        if guide_and_sample_md
        else ""
    )

    # Full Layer-3 web fragment combines API + Implementation Guide + Sample Program
    driver_html = sanitize_html_fragment(
        f'<div class="kcomp-doc-fragment kcomp-driver-guide">'
        f"{markdown_to_html(sections['Driver & API'])}</div>"
    )
    pitfalls_html = sanitize_html_fragment(
        f'<div class="kcomp-doc-fragment kcomp-pitfalls-box">'
        f"{markdown_to_html(sections['Pitfalls'])}</div>"
    )
    lab_tasks_html = sanitize_html_fragment(
        f'<div class="kcomp-doc-fragment kcomp-lab-tasks">'
        f"{markdown_to_html(sections['Lab Tasks'])}</div>"
    )

    for label, frag in (
        ("physics.guideHtml", physics_html),
        ("driver.guideHtml", driver_html),
        ("pitfalls", pitfalls_html),
        ("driver.labTasksHtml", lab_tasks_html),
    ):
        issues = audit_html_fragment(frag)
        if issues:
            raise ValueError(f"{md_path} [{label}]: failed HTML hygiene audit: {'; '.join(issues)}")

    slug = str(meta["slug"])
    driver_id = str(meta["driverId"])

    physics_summary, physics_electrical_sections, physics_facts = extract_structured_physics(
        sections["Hardware & Physics"], slug=slug, locale=locale
    )
    driver_intro, driver_sections, driver_example_title, driver_example_note, driver_example_code = (
        extract_structured_driver(sections["Driver & API"], slug=slug, locale=locale)
    )

    for sec in physics_electrical_sections:
        issues = audit_html_fragment(sec["bodyHtml"], allow_svg=False)
        if issues:
            raise ValueError(
                f"{md_path} [physics.electricalSections.{sec['id']}]: failed HTML hygiene audit: {'; '.join(issues)}"
            )
    for sec in driver_sections:
        issues = audit_html_fragment(sec["bodyHtml"], allow_svg=False)
        if issues:
            raise ValueError(
                f"{md_path} [drivers.{driver_id}.sections.{sec['id']}]: failed HTML hygiene audit: {'; '.join(issues)}"
            )

    raw_hits = find_forbidden_terms(raw)
    if raw_hits:
        raise ValueError(f"{md_path}: forbidden term(s) in Markdown: {', '.join(raw_hits)}")

    icon = str(meta.get("icon") or MODULE_ICONS.get(slug, "📘"))
    running_header = str(meta.get("runningHeader") or f"K-Comp V2 – {meta['title']} and kcomp_{driver_id}.h")
    running_header_css = running_header.replace("\\", "\\\\").replace('"', '\\"')
    rendered_css = template_css.replace("{{RUNNING_HEADER_CSS}}", running_header_css)

    standalone = (
        template_html
        .replace("{{LANG}}", html.escape(locale))
        .replace("{{TITLE}}", html.escape(str(meta["title"])))
        .replace("{{ICON}}", html.escape(icon))
        .replace("{{CSS}}", rendered_css)
        .replace("{{HEADING_PHYSICS}}", html.escape(headings["Hardware & Physics"]))
        .replace("{{HEADING_DRIVER}}", html.escape(headings["Driver & API"]))
        .replace("{{HEADING_PITFALLS}}", html.escape(str(meta.get("pitfallsHeading") or headings["Pitfalls"])))
        .replace("{{PHYSICS_PDF_HTML}}", physics_pdf_html)
        .replace("{{DRIVER_API_HTML}}", driver_api_html)
        .replace("{{PITFALLS_HTML}}", pitfalls_html)
        .replace("{{GUIDE_AND_SAMPLE_HTML}}", guide_and_sample_html)
    )

    return ParsedModuleDoc(
        path=md_path,
        meta=meta,
        sections=sections,
        physics_html=physics_html,
        driver_html=driver_html,
        pitfalls_html=pitfalls_html,
        lab_tasks_html=lab_tasks_html,
        standalone_html=standalone,
        physics_summary=physics_summary,
        physics_electrical_sections=physics_electrical_sections,
        physics_facts=physics_facts,
        driver_intro=driver_intro,
        driver_sections=driver_sections,
        driver_example_title=driver_example_title,
        driver_example_note=driver_example_note,
        driver_example_code=driver_example_code,
    )


def discover_module_docs(docs_root: Path) -> Dict[str, Dict[str, Path]]:
    """Return {slug: {locale: Path}} for all folders under docs/modules/."""
    result: Dict[str, Dict[str, Path]] = {}
    if not docs_root.is_dir():
        return result
    for slug_dir in sorted(p for p in docs_root.iterdir() if p.is_dir()):
        locales: Dict[str, Path] = {}
        for md_file in sorted(slug_dir.glob("*.md")):
            locales[md_file.stem] = md_file
        if locales:
            result[slug_dir.name] = locales
    return result


def collect_docs_bundle(
    docs_root: Path,
    template_dir: Optional[Path] = None,
    pack_id: str = "kcomp-avr-v2",
) -> Tuple[Dict[str, Dict[str, ParsedModuleDoc]], List[str]]:
    """Parse and sanitize all docs under docs_root, verifying all 3 locales exist per slug."""
    tpl_dir = template_dir or (TOOLS_DIR / "templates")
    template_html = (tpl_dir / "module_doc.html").read_text(encoding="utf-8")
    template_css = (tpl_dir / "module_doc.css").read_text(encoding="utf-8")

    discovered = discover_module_docs(docs_root)
    parsed: Dict[str, Dict[str, ParsedModuleDoc]] = {}
    errors: List[str] = []

    for slug, locale_map in discovered.items():
        parsed[slug] = {}
        for loc in REQUIRED_LOCALES:
            if loc not in locale_map:
                errors.append(f"docs/modules/{slug}: missing required locale '{loc}.md'")
                continue
            try:
                doc = build_module_doc(locale_map[loc], template_html, template_css, pack_id=pack_id)
                if doc.meta["slug"] != slug:
                    errors.append(f"{locale_map[loc]}: frontmatter slug '{doc.meta['slug']}' != folder '{slug}'")
                if doc.meta["locale"] != loc:
                    errors.append(f"{locale_map[loc]}: frontmatter locale '{doc.meta['locale']}' != filename '{loc}'")
                parsed[slug][loc] = doc
            except Exception as exc:
                errors.append(str(exc))

    return parsed, errors


def _find_chromium_binary() -> Optional[str]:
    candidates = [
        os.environ.get("KCOMP_CHROMIUM_BIN", ""),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
        shutil.which("google-chrome"),
        shutil.which("chrome"),
        shutil.which("msedge"),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ]
    for cand in candidates:
        if cand and Path(cand).is_file():
            return str(cand)
    return None


def count_pdf_pages(pdf_path: Path) -> int:
    """Count pages in a PDF file using zero-dependency byte inspection."""
    raw = pdf_path.read_bytes()
    return len(re.findall(rb"/Type\s*/Page\b(?!s)", raw))


def render_pdf(html_content: str, output_pdf: Path, engine: str = "auto") -> str:
    """Render standalone HTML to an A4 PDF using WeasyPrint or headless Chromium/Edge."""
    output_pdf.parent.mkdir(parents=True, exist_ok=True)

    if engine in ("auto", "weasyprint"):
        try:
            import weasyprint  # type: ignore
            weasyprint.HTML(string=html_content).write_pdf(str(output_pdf))
            return "weasyprint"
        except ImportError:
            if engine == "weasyprint":
                raise RuntimeError("WeasyPrint is not installed in this Python environment")

    if engine in ("auto", "chromium"):
        browser = _find_chromium_binary()
        if not browser:
            raise RuntimeError(
                "No PDF renderer available (neither WeasyPrint nor Chromium/Chrome/Edge found)"
            )
        with tempfile.TemporaryDirectory(prefix="kcomp_doc_pdf_") as tmpdir:
            tmp_html = Path(tmpdir) / "doc.html"
            tmp_profile = Path(tmpdir) / "profile"
            tmp_html.write_text(html_content, encoding="utf-8")
            cmd = [
                browser,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                f"--user-data-dir={tmp_profile}",
                "--no-pdf-header-footer",
                f"--print-to-pdf={output_pdf.resolve()}",
                tmp_html.resolve().as_uri(),
            ]
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            if proc.returncode != 0 or not output_pdf.is_file() or output_pdf.stat().st_size == 0:
                cmd[1] = "--headless"
                proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
                if proc.returncode != 0 or not output_pdf.is_file() or output_pdf.stat().st_size == 0:
                    raise RuntimeError(
                        f"Chromium PDF render failed (exit {proc.returncode}): {proc.stderr.strip()}"
                    )
            return Path(browser).name

    raise ValueError(f"Unsupported PDF engine: {engine}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build K-Comp structured module HTML fragments and A4 PDFs")
    parser.add_argument("--docs-root", default="docs/modules", help="Directory containing <slug>/{en,de,sq}.md")
    parser.add_argument("--pdf-out", default="dist/docs", help="Output directory for A4 PDFs")
    parser.add_argument("--fragments-out", default="", help="Optional JSON file dumping sanitized fragments")
    parser.add_argument("--pack-id", default="kcomp-avr-v2", help="Pack ID stamped in metadata")
    parser.add_argument(
        "--pdf-engine",
        choices=("auto", "weasyprint", "chromium", "none"),
        default="auto",
        help="PDF rendering backend",
    )
    parser.add_argument("--check-pages", action="store_true", help="Verify every rendered PDF is within allowed A4 page bounds")
    parser.add_argument("--max-pages", type=int, default=3, help="Maximum allowed A4 pages per PDF when --check-pages is set")
    parser.add_argument("--workers", type=int, default=4, help="Parallel PDF rendering workers")
    args = parser.parse_args()

    docs_root = Path(args.docs_root).resolve()
    parsed, errors = collect_docs_bundle(docs_root, pack_id=args.pack_id)
    if errors:
        print(f"[FAIL] Found {len(errors)} documentation error(s):")
        for err in errors:
            print(f"  - {err}")
        return 1

    if not parsed:
        print(f"[FAIL] No module docs found under {docs_root}")
        return 1

    fragments_dump: Dict[str, dict] = {}
    pdf_out = Path(args.pdf_out).resolve()
    render_jobs: List[Tuple[str, str, str, Path]] = []

    for slug in sorted(parsed):
        fragments_dump[slug] = {}
        for loc in REQUIRED_LOCALES:
            doc = parsed[slug][loc]
            fragments_dump[slug][loc] = {
                "driverId": doc.meta["driverId"],
                "componentId": doc.meta["componentId"],
                "summary": doc.physics_summary,
                "ideas": doc.meta.get("ideas"),
                "ideasByComponent": doc.meta.get("ideasByComponent"),
                "electrical": doc.meta["electrical"],
                "electricalSections": doc.physics_electrical_sections,
                "facts": doc.physics_facts,
                "flowDir": doc.meta["flowDir"],
                "flow": doc.meta["flow"],
                "flowNote": doc.meta.get("flowNote", ""),
                "hardwarePitfalls": doc.meta.get("hardwarePitfalls", []),
                "driverIntro": doc.driver_intro,
                "driverSections": doc.driver_sections,
                "exampleTitle": doc.driver_example_title,
                "exampleNote": doc.driver_example_note,
            }
            if args.pdf_engine != "none":
                pdf_path = pdf_out / slug / f"{slug}.{loc}.pdf"
                render_jobs.append((slug, loc, doc.standalone_html, pdf_path))

    rendered_count = 0
    page_failures: List[str] = []
    if render_jobs:
        def _run_job(job: Tuple[str, str, str, Path]) -> Tuple[Path, int, str]:
            _, _, html_src, out_pdf = job
            used = render_pdf(html_src, out_pdf, engine=args.pdf_engine)
            return out_pdf, count_pdf_pages(out_pdf), used

        workers = max(1, min(args.workers, len(render_jobs)))
        if workers == 1:
            results = [_run_job(j) for j in render_jobs]
        else:
            with ThreadPoolExecutor(max_workers=workers) as pool:
                results = list(pool.map(_run_job, render_jobs))

        for pdf_path, pages, used_engine in results:
            rendered_count += 1
            try:
                display_path = pdf_path.relative_to(Path.cwd())
            except ValueError:
                display_path = pdf_path
            print(f"[PDF]  {display_path} ({pages} pages via {used_engine})")
            if args.check_pages and not (2 <= pages <= args.max_pages):
                page_failures.append(f"{pdf_path}: expected 2-{args.max_pages} A4 pages, got {pages}")

    if page_failures:
        for msg in page_failures:
            print(f"[FAIL] {msg}")
        return 1

    if args.fragments_out:
        out_file = Path(args.fragments_out)
        out_file.parent.mkdir(parents=True, exist_ok=True)
        out_file.write_text(json.dumps(fragments_dump, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"[OK] Wrote sanitized fragments to {out_file}")

    print(
        f"[OK] Built docs for {len(parsed)} module(s) x {len(REQUIRED_LOCALES)} locales "
        f"({rendered_count} PDFs rendered)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
