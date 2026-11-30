#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Andreas Kucher
"""
K-Comp Structured Module Documentation Builder (Ticket #23).

Reads docs/modules/<slug>/{en,de,sq}.md (YAML frontmatter + 4 required sections:
  ## Hardware & Physics
  ## Driver & API
  ## Pitfalls
  ## Lab Tasks
) and builds from one shared HTML/CSS template:
  1. Sanitized HTML fragments for pack-l10n.<lang>.json:
     - physics[componentId].guideHtml  (includes neutral 'MCU' inline SVG flow)
     - drivers[driverId].guideHtml
     - drivers[driverId].labTasksHtml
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


def _unquote(val: str) -> str:
    val = val.strip()
    if len(val) >= 2 and ((val[0] == '"' and val[-1] == '"') or (val[0] == "'" and val[-1] == "'")):
        inner = val[1:-1]
        if val[0] == '"':
            return inner.replace('\\"', '"').replace("\\n", "\n").replace("\\\\", "\\")
        return inner.replace("''", "'")
    return val


def parse_simple_yaml(raw: str) -> dict:
    """Zero-dependency parser for the structured YAML frontmatter subset."""
    try:
        import yaml  # type: ignore
        loaded = yaml.safe_load(raw)
        if isinstance(loaded, dict):
            return loaded
    except ImportError:
        pass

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

    raw_hits = find_forbidden_terms(raw)
    if raw_hits:
        raise ValueError(f"{md_path}: forbidden term(s) in Markdown: {', '.join(raw_hits)}")

    slug = str(meta["slug"])
    driver_id = str(meta["driverId"])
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
                "electrical": doc.meta["electrical"],
                "flowDir": doc.meta["flowDir"],
                "flow": doc.meta["flow"],
                "flowNote": doc.meta.get("flowNote", ""),
                "hardwarePitfalls": doc.meta.get("hardwarePitfalls", []),
                "physicsGuideHtml": doc.physics_html,
                "driverGuideHtml": doc.driver_html,
                "labTasksHtml": doc.lab_tasks_html,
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
