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
     - physics[componentId].guideHtml
     - drivers[driverId].guideHtml
     - drivers[driverId].labTasksHtml
  2. Print-ready 2-3 page A4 PDFs under dist/docs/<slug>/<slug>.<lang>.pdf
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
        "Hardware & Physics": "Hardware & Physics",
        "Driver & API": "Driver & API",
        "Pitfalls": "Pitfalls & Guardrails",
        "Lab Tasks": "Lab Tasks",
        "electricalLabel": "Electrical interface",
    },
    "de": {
        "Hardware & Physics": "Hardware & Physik",
        "Driver & API": "Treiber & API",
        "Pitfalls": "Typische Fehler & Hinweise",
        "Lab Tasks": "Laboraufgaben",
        "electricalLabel": "Elektrische Schnittstelle",
    },
    "sq": {
        "Hardware & Physics": "Hardueri & Fizika",
        "Driver & API": "Drejtuesi & API",
        "Pitfalls": "Gabime të Zakonshme & Kujdes",
        "Lab Tasks": "Detyra Laboratorike",
        "electricalLabel": "Ndërfaqja elektrike",
    },
}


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

        # Parse list block (either scalar items or list of flat dicts)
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


def _render_inline(text: str) -> str:
    """Render inline Markdown (`code`, **bold**, *italic*) safely with HTML escaping."""
    tokens: List[str] = []

    def _stash_code(match: re.Match[str]) -> str:
        idx = len(tokens)
        tokens.append(f"<code>{html.escape(match.group(1))}</code>")
        return f"\x00CODE{idx}\x00"

    escaped = re.sub(r"`([^`]+)`", _stash_code, text)
    escaped = html.escape(escaped, quote=False)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", escaped)

    for idx, tok in enumerate(tokens):
        escaped = escaped.replace(f"\x00CODE{idx}\x00", tok)
    return escaped


def _split_table_row(line: str) -> List[str]:
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return [cell.strip() for cell in stripped.split("|")]


def markdown_to_html(md: str) -> str:
    """Zero-dependency Markdown-to-HTML converter supporting headings, lists, tables, and code fences."""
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
            lang = re.sub(r"[^a-zA-Z0-9_-]", "", stripped[3:].strip())
            code_lines: List[str] = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1  # consume closing fence
            cls = f' class="language-{lang}"' if lang else ""
            out.append(f"<pre><code{cls}>{html.escape(chr(10).join(code_lines))}</code></pre>")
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

        # Unordered list
        if re.match(r"^[-*]\s+", stripped):
            items: List[str] = []
            while i < n and re.match(r"^[-*]\s+", lines[i].strip()):
                items.append(f"<li>{_render_inline(re.sub(r'^[-*]\s+', '', lines[i].strip()))}</li>")
                i += 1
            out.append("<ul>" + "".join(items) + "</ul>")
            continue

        # Ordered list
        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < n and re.match(r"^\d+\.\s+", lines[i].strip()):
                items.append(f"<li>{_render_inline(re.sub(r'^\d+\.\s+', '', lines[i].strip()))}</li>")
                i += 1
            out.append("<ol>" + "".join(items) + "</ol>")
            continue

        # Paragraph
        para_lines: List[str] = []
        while i < n:
            cur = lines[i].strip()
            if (
                not cur
                or cur.startswith(("```", "### ", "#### "))
                or re.match(r"^[-*]\s+", cur)
                or re.match(r"^\d+\.\s+", cur)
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
    """Render a clean, filter-free inline SVG signal-flow diagram."""
    count = len(flow)
    box_w = 132
    box_h = 54
    gap = 28
    pad_x = 12
    pad_y = 12
    total_w = pad_x * 2 + count * box_w + max(0, count - 1) * gap
    total_h = pad_y * 2 + box_h

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total_w} {total_h}" role="img" aria-label="Signal flow diagram">'
    ]

    for idx, node in enumerate(flow):
        x = pad_x + idx * (box_w + gap)
        y = pad_y
        is_mcu = node.strip() == "MCU"
        fill = "#0f766e" if is_mcu else "#ffffff"
        stroke = "#0f766e" if is_mcu else "#64748b"
        text_fill = "#ffffff" if is_mcu else "#0f172a"
        font_w = "700" if is_mcu else "600"

        parts.append(
            f'<rect x="{x}" y="{y}" width="{box_w}" height="{box_h}" rx="7" ry="7" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.6" />'
        )
        wrapped = _wrap_svg_label(node, max_chars=17)
        line_h = 13
        start_y = y + (box_h / 2) - ((len(wrapped) - 1) * line_h / 2) + 4
        for li, line in enumerate(wrapped):
            ty = round(start_y + li * line_h, 1)
            parts.append(
                f'<text x="{x + box_w / 2}" y="{ty}" text-anchor="middle" '
                f'fill="{text_fill}" font-size="10.5" font-weight="{font_w}" '
                f'font-family="Segoe UI, Arial, sans-serif">{html.escape(line)}</text>'
            )

        if idx < count - 1:
            ax1 = x + box_w + 3
            ax2 = x + box_w + gap - 4
            ay = y + box_h / 2
            parts.append(
                f'<line x1="{ax1}" y1="{ay}" x2="{ax2}" y2="{ay}" stroke="#0f766e" stroke-width="2" />'
            )
            # Right arrowhead
            parts.append(
                f'<polygon points="{ax2},{ay} {ax2 - 6},{ay - 4} {ax2 - 6},{ay + 4}" fill="#0f766e" />'
            )
            if flow_dir == "bi":
                parts.append(
                    f'<polygon points="{ax1},{ay} {ax1 + 6},{ay - 4} {ax1 + 6},{ay + 4}" fill="#0f766e" />'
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
    flow_note_html = (
        f'<p class="kcomp-signal-note">{html.escape(str(meta["flowNote"]))}</p>'
        if meta.get("flowNote")
        else ""
    )
    elec_box = (
        f'<div class="kcomp-electrical-summary"><strong>{html.escape(headings["electricalLabel"])}:</strong> '
        f'{html.escape(str(meta["electrical"]))}</div>'
    )
    flow_box = f'<div class="kcomp-signal-flow">{signal_svg}{flow_note_html}</div>'

    physics_raw = (
        f'<div class="kcomp-doc-fragment kcomp-physics-guide">'
        f"{elec_box}{flow_box}{markdown_to_html(sections['Hardware & Physics'])}</div>"
    )
    driver_raw = (
        f'<div class="kcomp-doc-fragment kcomp-driver-guide">'
        f"{markdown_to_html(sections['Driver & API'])}</div>"
    )
    pitfalls_raw = (
        f'<div class="kcomp-doc-fragment kcomp-pitfalls-box">'
        f"{markdown_to_html(sections['Pitfalls'])}</div>"
    )
    lab_raw = (
        f'<div class="kcomp-doc-fragment kcomp-lab-tasks">'
        f"{markdown_to_html(sections['Lab Tasks'])}</div>"
    )

    physics_html = sanitize_html_fragment(physics_raw)
    driver_html = sanitize_html_fragment(driver_raw)
    pitfalls_html = sanitize_html_fragment(pitfalls_raw)
    lab_tasks_html = sanitize_html_fragment(lab_raw)

    # Hygiene and safety audit on every generated fragment and raw markdown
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

    standalone = (
        template_html
        .replace("{{LANG}}", html.escape(locale))
        .replace("{{TITLE}}", html.escape(str(meta["title"])))
        .replace("{{SUBTITLE}}", html.escape(str(meta.get("subtitle", ""))))
        .replace("{{CSS}}", template_css)
        .replace("{{COMPONENT_ID}}", html.escape(str(meta["componentId"])))
        .replace("{{DRIVER_ID}}", html.escape(str(meta["driverId"])))
        .replace("{{LOCALE_UPPER}}", html.escape(locale.upper()))
        .replace("{{SLUG}}", html.escape(str(meta["slug"])))
        .replace("{{PACK_ID}}", html.escape(pack_id))
        .replace("{{HEADING_PHYSICS}}", html.escape(headings["Hardware & Physics"]))
        .replace("{{HEADING_DRIVER}}", html.escape(headings["Driver & API"]))
        .replace("{{HEADING_PITFALLS}}", html.escape(headings["Pitfalls"]))
        .replace("{{HEADING_LABS}}", html.escape(headings["Lab Tasks"]))
        .replace("{{PHYSICS_HTML}}", physics_html)
        .replace("{{DRIVER_HTML}}", driver_html)
        .replace("{{PITFALLS_HTML}}", pitfalls_html)
        .replace("{{LAB_TASKS_HTML}}", lab_tasks_html)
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
    # Match individual page dictionary objects (/Type /Page not followed by 's')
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
                # Fallback to legacy --headless flag for older builds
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
    parser.add_argument("--pack-id", default="kcomp-avr-v2", help="Pack ID stamped in PDF footer")
    parser.add_argument(
        "--pdf-engine",
        choices=("auto", "weasyprint", "chromium", "none"),
        default="auto",
        help="PDF rendering backend",
    )
    parser.add_argument("--check-pages", action="store_true", help="Verify every rendered PDF is 2-3 A4 pages")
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
    rendered_count = 0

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
                used_engine = render_pdf(doc.standalone_html, pdf_path, engine=args.pdf_engine)
                pages = count_pdf_pages(pdf_path)
                rendered_count += 1
                try:
                    display_path = pdf_path.relative_to(Path.cwd())
                except ValueError:
                    display_path = pdf_path
                print(f"[PDF]  {display_path} ({pages} pages via {used_engine})")
                if args.check_pages and not (2 <= pages <= 3):
                    print(f"[FAIL] {pdf_path}: expected 2-3 A4 pages, got {pages}")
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
