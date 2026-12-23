#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Andreas Kucher
"""
Shared hygiene, HTML sanitization, and safety guardrails for K-Comp v3 packs & docs.
"""

from __future__ import annotations

import html
import re
from html.parser import HTMLParser
from typing import Iterable, List, Tuple

# Bus choice is a guideline, not a hygiene rule: prefer I2C for new modules; if a module needs
# another bus (e.g. SPI), ask the maintainer first. See "Bus Guideline" in README.md.
FORBIDDEN_TERM_PATTERNS: Tuple[Tuple[str, re.Pattern[str]], ...] = (
    ("HTL", re.compile(r"\bHTL\b", re.IGNORECASE)),
    ("Kaindorf", re.compile(r"\bKaindorf\b", re.IGNORECASE)),
    ("Arduino", re.compile(r"\bArduino\b", re.IGNORECASE)),
    ("Grove", re.compile(r"\bGrove\b", re.IGNORECASE)),
    ("Qwiic", re.compile(r"\bQwiic\b", re.IGNORECASE)),
    ("STEMMA", re.compile(r"\bSTEMMA\b", re.IGNORECASE)),
    ("Uno", re.compile(r"\bUno\b", re.IGNORECASE)),
    ("Nano", re.compile(r"\bNano\b", re.IGNORECASE)),
    ("Raspberry Pi", re.compile(r"\bRaspberry\s+Pi\b", re.IGNORECASE)),
    ("Adafruit", re.compile(r"\bAdafruit\b", re.IGNORECASE)),
    ("SparkFun", re.compile(r"\bSparkFun\b", re.IGNORECASE)),
)

ALLOWED_HTML_TAGS = frozenset({
    "section", "div", "span", "p", "h1", "h2", "h3", "h4",
    "ul", "ol", "li", "table", "thead", "tbody", "tr", "th", "td",
    "pre", "code", "strong", "em", "br", "hr", "blockquote", "a",
})

ALLOWED_SVG_TAGS = frozenset({
    "svg", "g", "rect", "text", "tspan", "line", "path",
    "polygon", "polyline", "circle", "title",
})

ALLOWED_TAGS = ALLOWED_HTML_TAGS | ALLOWED_SVG_TAGS
VOID_TAGS = frozenset({"br", "hr"})
DROP_CONTENT_TAGS = frozenset({"script", "style", "filter", "iframe", "object", "embed", "foreignobject"})

SVG_ATTR_CASE = {
    "viewbox": "viewBox",
    "preserveaspectratio": "preserveAspectRatio",
}

ALLOWED_COMMON_ATTRS = frozenset({"class", "role", "aria-label"})
ALLOWED_HTML_ATTRS = ALLOWED_COMMON_ATTRS | frozenset({"colspan", "rowspan", "href"})
ALLOWED_SVG_ATTRS = ALLOWED_COMMON_ATTRS | frozenset({
    "xmlns", "viewbox", "preserveaspectratio", "width", "height",
    "x", "y", "rx", "ry", "x1", "y1", "x2", "y2", "cx", "cy", "r",
    "d", "points", "fill", "stroke", "stroke-width", "stroke-linecap",
    "stroke-linejoin", "text-anchor", "dominant-baseline",
    "font-size", "font-weight", "font-family",
})


def find_forbidden_terms(text: str) -> List[str]:
    """Return all forbidden brand/school terms found in text."""
    hits: List[str] = []
    for label, pattern in FORBIDDEN_TERM_PATTERNS:
        if pattern.search(text):
            hits.append(label)
    return hits


def scan_json_for_forbidden_terms(obj, path: str = "$") -> List[str]:
    """Recursively scan all string values in a JSON-compatible object."""
    issues: List[str] = []
    if isinstance(obj, str):
        hits = find_forbidden_terms(obj)
        if hits:
            issues.append(f"{path}: forbidden term(s) {', '.join(hits)}")
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            issues.extend(scan_json_for_forbidden_terms(item, f"{path}[{idx}]"))
    elif isinstance(obj, dict):
        for key, val in obj.items():
            issues.extend(scan_json_for_forbidden_terms(val, f"{path}.{key}"))
    return issues


def _is_safe_href(val: str) -> bool:
    v = val.strip().lower()
    return v.startswith(("https://", "http://", "#"))


class _AllowlistSanitizer(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.out: List[str] = []
        self._drop_depth = 0

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, str | None]]) -> None:
        t = tag.lower()
        if t in DROP_CONTENT_TAGS:
            self._drop_depth += 1
            return
        if self._drop_depth > 0 or t not in ALLOWED_TAGS:
            return
        allowed = ALLOWED_SVG_ATTRS if t in ALLOWED_SVG_TAGS else ALLOWED_HTML_ATTRS
        rendered_attrs: List[str] = []
        for raw_name, raw_val in attrs:
            aname = raw_name.lower()
            if aname.startswith("on") or aname not in allowed:
                continue
            val = "" if raw_val is None else raw_val
            if aname == "href" and not _is_safe_href(val):
                continue
            if "javascript:" in val.lower() or "vbscript:" in val.lower():
                continue
            out_name = SVG_ATTR_CASE.get(aname, aname)
            rendered_attrs.append(f'{out_name}="{html.escape(val, quote=True)}"')
        attr_str = (" " + " ".join(rendered_attrs)) if rendered_attrs else ""
        if t in VOID_TAGS:
            self.out.append(f"<{t}{attr_str} />")
        else:
            self.out.append(f"<{t}{attr_str}>")

    def handle_startendtag(self, tag: str, attrs: List[Tuple[str, str | None]]) -> None:
        t = tag.lower()
        if t in DROP_CONTENT_TAGS or self._drop_depth > 0 or t not in ALLOWED_TAGS:
            return
        allowed = ALLOWED_SVG_ATTRS if t in ALLOWED_SVG_TAGS else ALLOWED_HTML_ATTRS
        rendered_attrs: List[str] = []
        for raw_name, raw_val in attrs:
            aname = raw_name.lower()
            if aname.startswith("on") or aname not in allowed:
                continue
            val = "" if raw_val is None else raw_val
            if aname == "href" and not _is_safe_href(val):
                continue
            if "javascript:" in val.lower() or "vbscript:" in val.lower():
                continue
            out_name = SVG_ATTR_CASE.get(aname, aname)
            rendered_attrs.append(f'{out_name}="{html.escape(val, quote=True)}"')
        attr_str = (" " + " ".join(rendered_attrs)) if rendered_attrs else ""
        self.out.append(f"<{t}{attr_str} />")

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t in DROP_CONTENT_TAGS:
            if self._drop_depth > 0:
                self._drop_depth -= 1
            return
        if self._drop_depth > 0 or t not in ALLOWED_TAGS or t in VOID_TAGS:
            return
        self.out.append(f"</{t}>")

    def handle_data(self, data: str) -> None:
        if self._drop_depth > 0:
            return
        self.out.append(html.escape(data, quote=False))

    def handle_entityref(self, name: str) -> None:
        if self._drop_depth > 0:
            return
        self.out.append(f"&{name};")

    def handle_charref(self, name: str) -> None:
        if self._drop_depth > 0:
            return
        self.out.append(f"&#{name};")


def sanitize_html_fragment(fragment: str) -> str:
    """Sanitize an HTML/SVG fragment using a strict allowlist."""
    parser = _AllowlistSanitizer()
    parser.feed(fragment)
    parser.close()
    return "".join(parser.out).strip()


def audit_html_fragment(fragment: str, allow_svg: bool = True) -> List[str]:
    """Verify an HTML fragment contains no forbidden tags, handlers, SVG filters, or brands."""
    issues: List[str] = []
    lower = fragment.lower()
    for bad in ("<script", "<iframe", "<object", "<embed", "<filter", "<style", "javascript:", "vbscript:"):
        if bad in lower:
            issues.append(f"forbidden HTML construct '{bad}'")
    if not allow_svg:
        if "<svg" in lower:
            issues.append("embedded <svg> is forbidden in structured pack-l10n HTML")
        if "kcomp-signal-flow" in lower:
            issues.append("static PDF signal-flow wrapper 'kcomp-signal-flow' is forbidden in structured pack-l10n HTML")
    if re.search(r"\bon[a-z]+\s*=", lower):
        issues.append("inline event handler attribute detected")
    hits = find_forbidden_terms(fragment)
    if hits:
        issues.append(f"forbidden term(s): {', '.join(hits)}")
    return issues


def validate_signal_flow_mcu(flow: Iterable[str], flow_dir: str) -> List[str]:
    """Ensure Layer-1 signal flow uses neutral 'MCU' as its terminal node."""
    nodes = [str(n).strip() for n in flow]
    issues: List[str] = []
    if len(nodes) < 2:
        issues.append("signal flow must contain at least 2 nodes")
        return issues
    if flow_dir == "out":
        if nodes[0] != "MCU":
            issues.append(f"flowDir='out' must start at 'MCU' (got '{nodes[0]}')")
    else:
        if nodes[-1] != "MCU":
            issues.append(f"flowDir='{flow_dir}' must end at 'MCU' (got '{nodes[-1]}')")
    return issues
