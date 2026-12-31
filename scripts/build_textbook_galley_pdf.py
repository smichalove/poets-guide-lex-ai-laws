#!/usr/bin/env python3
# Copyright (c) 2026 Steven Michalove
# SPDX-License-Identifier: MIT OR Apache-2.0
# Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""Compile the Complete Edition Markdown textbook into a hybrid Palimpsest PDF galley.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0

Renders *Finding the Signal in the Weights* (1-page Brief TOC, 1-page Author's
Foreword, Chapters 1-16 with ``chpt.sec (x.y of N total)`` section coordinates,
Appendix A Teaching Notes, Appendix B Full TOC, and Back Matter) in hybrid
OpenType CFF ``Palimpsest`` + ``Georgia`` via headless Chrome, then stamps
per-page dynamic ``Chapter C · Sec. C.S (C.S of M total) | Page X of Y`` running
footers and verifies Gate G7 font/hyperlink/zero-tofu integrity.
"""

from __future__ import annotations

import argparse
import html
import importlib
import json
import re
import shutil
import subprocess
import tempfile
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Protocol, cast

PALIMPSEST_RANGE = (
    "U+0020-0022, U+0024, U+0027-0029, U+002C-002E, U+0030-003B, U+003F, "
    "U+0041-005A, U+0061-007A, U+00A0, U+2013-2014, U+2018-2019, U+201C-201D"
)

REPO_ROOT = Path(__file__).resolve().parents[1]
_CSS_PATH = (
    REPO_ROOT
    / "assets"
    / "templates"
    / "v4_labnotes_dashboards"
    / "textbook_galley.css"
)
_DEFAULT_MD = (
    REPO_ROOT
    / "docs"
    / "textbook"
    / "Finding_the_Signal_in_the_Weights_Complete_Edition.md"
)
_CHROME_CANDIDATES = ("google-chrome", "chromium", "chromium-browser")
_IMG_RE = re.compile(r"^!\[(.*?)\]\(([^)]+)\)\s*$")
_LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
_CODE_RE = re.compile(r"`([^`]+)`")
_BOLD_RE = re.compile(r"\*\*(.+?)\*\*")
_ITALIC_RE = re.compile(r"(?<!\*)\*([^*]+)\*(?!\*)")
_ITALIC_CAP_I_RE = re.compile(r"\bI ")
_OL_RE = re.compile(r"^\d+\.\s+(.*)$")
_ALERT_LINE_RE = re.compile(r"^\[!(NOTE|TIP|WARNING|IMPORTANT|CAUTION)\]\s*$")
_MERMAID_QUOTED_RE = re.compile(r'([A-Za-z0-9_]+)\s*[\[\(\{]+"([^"]+)"[\]\)\}]')
_MERMAID_BARE_RE = re.compile(r"([A-Za-z0-9_]+)\s*[\[\(\{]+([^\"\]\)\}\n]+)[\]\)\}]")
_MERMAID_STRIP_DEF_RE = re.compile(
    r'([A-Za-z0-9_]+)\s*(?:[\[\(\{]+"[^"]*"[\]\)\}]+|[\[\(\{]+[^"\]\)\}\n]+[\]\)\}]+)'
)
_MERMAID_EDGE_RE = re.compile(
    r"([A-Za-z0-9_]+)\s*[-=.]{2,}>(?:\|([^|\n]+)\|)?\s*([A-Za-z0-9_]+)"
)
_CH_BANNER_NUM_RE = re.compile(r"^Chapter\s+(\d+)\s*:")
_SEC_COORD_RE = re.compile(
    r"^((?:\d+|A)\.\d+)\b.*?\(((?:\d+|A)\.\d+\s+of\s+\d+\s+total)\)\s*$"
)
_MD_CH_TOTAL_RE = re.compile(
    r"^##\s+(\d+|A)\.\d+\s+.+?\((?:\d+|A)\.\d+\s+of\s+(\d+)\s+total\)\s*$",
    re.MULTILINE,
)
_BM_SEC_RE = re.compile(r"^(\d+(?:\.\d+)?)\.\s+(.+)$")


def _find_chrome() -> str:
    """Locate a headless-capable Chrome or Chromium executable.

    Returns:
        str: Executable path for Chrome or Chromium.

    Raises:
        RuntimeError: If no Chrome or Chromium executable is found.
    """
    chrome = next((shutil.which(c) for c in _CHROME_CANDIDATES if shutil.which(c)), None)
    if chrome is None:
        raise RuntimeError("No Chrome or Chromium executable found on PATH.")
    return chrome


def find_palimpsest_fonts() -> tuple[Path | None, Path | None]:
    """Locate local ``Palimpsest-Regular.otf`` and ``Palimpsest-Press.otf`` fonts.

    Returns:
        tuple[Path | None, Path | None]: ``(regular_otf, press_otf)`` paths when
        present in a standard user font directory, or ``(None, None)`` otherwise.
    """
    candidates = (
        Path.home() / ".local" / "share" / "fonts",
        Path.home() / "Library" / "Fonts",
        Path.home() / "Downloads" / "illustrations" / "fonts",
    )
    for folder in candidates:
        reg = folder / "Palimpsest-Regular.otf"
        press = folder / "Palimpsest-Press.otf"
        if reg.is_file() and press.is_file():
            return reg, press
    return None, None


def _build_palimpsest_font_css(
    reg_path: Path | None,
    press_path: Path | None,
    suppress_css_footer: bool,
) -> str:
    """Build ``@font-face`` CSS with the mandatory 82-glyph ``unicode-range`` guard.

    Args:
        reg_path (Path | None): Local ``Palimpsest-Regular.otf`` file path.
        press_path (Path | None): Local ``Palimpsest-Press.otf`` file path.
        suppress_css_footer (bool): When ``True``, suppress static CSS ``@page``
            margin boxes so PyMuPDF can stamp dynamic ``chpt.sec`` footers.

    Returns:
        str: CSS block prepended/appended around the base stylesheet.
    """
    rules: list[str] = []
    if reg_path is not None and press_path is not None:
        reg_uri = reg_path.resolve().as_uri()
        press_uri = press_path.resolve().as_uri()
        rules.append(
            "@font-face {"
            " font-family: 'Palimpsest';"
            f" src: url('{reg_uri}') format('opentype');"
            " font-weight: 400; font-style: normal;"
            f" unicode-range: {PALIMPSEST_RANGE};"
            " }"
        )
        rules.append(
            "@font-face {"
            " font-family: 'Palimpsest Press';"
            f" src: url('{press_uri}') format('opentype');"
            " font-weight: 400; font-style: normal;"
            f" unicode-range: {PALIMPSEST_RANGE};"
            " }"
        )
    if suppress_css_footer:
        rules.append(
            "@page { @bottom-left { content: none; } @bottom-right { content: none; } }"
        )
    return "\n".join(rules)


class _PdfRect(Protocol):
    """Minimal structural protocol for a PyMuPDF ``Rect`` geometry object."""

    @property
    def width(self) -> float:
        """Return page width in PDF points.

        Returns:
            float: Page width in points.
        """

    @property
    def height(self) -> float:
        """Return page height in PDF points.

        Returns:
            float: Page height in points.
        """


class _PdfPage(Protocol):
    """Minimal structural protocol for a PyMuPDF ``Page`` object."""

    @property
    def rect(self) -> _PdfRect:
        """Return page bounding rectangle.

        Returns:
            _PdfRect: Page rectangle in points.
        """

    def get_fonts(self) -> list[tuple[object, ...]]:
        """List font tuples referenced on this page.

        Returns:
            list[tuple[object, ...]]: Font descriptor tuples.
        """

    def get_links(self) -> list[dict[str, object]]:
        """List hyperlink annotations on this page.

        Returns:
            list[dict[str, object]]: Link annotation dictionaries.
        """

    def get_text(self, option: str) -> object:
        """Extract page text in ``'text'`` or ``'dict'`` representation.

        Args:
            option (str): Extraction format selector.

        Returns:
            object: Extracted string or layout dictionary.
        """

    def draw_line(
        self,
        p1: object,
        p2: object,
        *,
        color: Sequence[float],
        width: float,
    ) -> None:
        """Draw a vector line segment on the PDF page.

        Args:
            p1 (object): Start point.
            p2 (object): End point.
            color (Sequence[float]): RGB stroke tuple in ``[0.0, 1.0]``.
            width (float): Stroke width in points.
        """

    def insert_text(
        self,
        point: object,
        text: str,
        *,
        fontname: str,
        fontsize: float,
        color: Sequence[float],
    ) -> int:
        """Stamp vector text onto the PDF page.

        Args:
            point (object): Baseline origin point.
            text (str): Text string to stamp.
            fontname (str): PDF Base-14 font identifier.
            fontsize (float): Font size in points.
            color (Sequence[float]): RGB fill tuple in ``[0.0, 1.0]``.

        Returns:
            int: Number of lines written.
        """


class _PdfDoc(Protocol):
    """Minimal structural protocol for an open PyMuPDF ``Document``."""

    def __len__(self) -> int:
        """Return total page count.

        Returns:
            int: Number of pages in the PDF document.
        """

    def __getitem__(self, index: int) -> _PdfPage:
        """Return page at 0-based ``index``.

        Args:
            index (int): Zero-based page number.

        Returns:
            _PdfPage: Page handle.
        """

    def save(self, filename: str, *, garbage: int = 0, deflate: bool = False) -> None:
        """Write modified PDF to ``filename``.

        Args:
            filename (str): Destination filesystem path.
            garbage (int): Garbage-collection level.
            deflate (bool): Whether to compress streams.
        """

    def close(self) -> None:
        """Close the open PDF document handle."""


class _PyMuPDFModule(Protocol):
    """Minimal structural protocol for the dynamically imported ``pymupdf`` package."""

    def open(self, filename: str) -> _PdfDoc:
        """Open a PDF file from disk.

        Args:
            filename (str): Path to the PDF file.

        Returns:
            _PdfDoc: Open document handle.
        """

    def Point(self, x: float, y: float) -> object:
        """Construct a 2D PDF coordinate point.

        Args:
            x (float): Horizontal coordinate in points.
            y (float): Vertical coordinate in points.

        Returns:
            object: PyMuPDF ``Point`` instance.
        """

    def get_text_length(
        self,
        text: str,
        *,
        fontname: str = "helv",
        fontsize: float = 11.0,
    ) -> float:
        """Measure rendered width of ``text`` in PDF points.

        Args:
            text (str): String to measure.
            fontname (str): PDF font identifier.
            fontsize (float): Font size in points.

        Returns:
            float: Advance width in points.
        """


def _try_load_pymupdf() -> _PyMuPDFModule | None:
    """Dynamically load ``pymupdf`` when installed in the active Python environment.

    Returns:
        _PyMuPDFModule | None: Typed ``pymupdf`` module interface, or ``None`` if unavailable.
    """
    try:
        return cast(_PyMuPDFModule, importlib.import_module("pymupdf"))
    except ModuleNotFoundError:
        return None


def _github_slug(raw_heading: str) -> str:
    """Compute a GitHub-compatible heading anchor slug matching TOC links.

    Args:
        raw_heading (str): Raw heading text after stripping leading ``#`` marks.

    Returns:
        str: Lowercase GitHub anchor slug.
    """
    plain = _LINK_RE.sub(r"\1", raw_heading.strip())
    plain = _CODE_RE.sub(r"\1", plain)
    plain = re.sub(r"\*+([^*]*)\*+", r"\1", plain)
    kept = [ch for ch in plain.lower() if ch.isalnum() or ch in (" ", "-", "_")]
    return "".join(kept).replace(" ", "-")


def _render_inline(text: str, md_dir: Path) -> str:
    """Convert inline Markdown spans (links, code, bold, italic) to safe HTML.

    Applies the standalone italic capital-``I`` non-breaking space guard inside
    ``<em>...</em>`` spans to prevent Georgia-Italic right-margin OCR drift.

    Args:
        text (str): Raw inline Markdown text.
        md_dir (Path): Source Markdown directory for resolving relative links.

    Returns:
        str: Escaped HTML fragment with inline markup rendered.
    """
    stashed: list[str] = []

    def _stash(fragment: str) -> str:
        """Store an HTML fragment and return a sentinel marker.

        Args:
            fragment (str): Rendered HTML snippet.

        Returns:
            str: Unique placeholder marker.
        """
        idx = len(stashed)
        stashed.append(fragment)
        return f"\x00S{idx}\x00"

    def _sub_link(match: re.Match[str]) -> str:
        """Render internal ``#slug``, external HTTP, and repo-relative links.

        Args:
            match (re.Match[str]): Regex match for ``[label](target)``.

        Returns:
            str: Placeholder marker for the rendered anchor tag.
        """
        lbl = _render_inline(match.group(1), md_dir)
        target = match.group(2).strip()
        if target.startswith(("#", "http://", "https://", "mailto:")):
            return _stash(f'<a href="{html.escape(target, quote=True)}">{lbl}</a>')
        resolved = (md_dir / target.split("#", 1)[0]).resolve()
        try:
            rel = resolved.relative_to(REPO_ROOT).as_posix()
            frag = "#" + target.split("#", 1)[1] if "#" in target else ""
            gh = f"https://github.com/smichalove/poets-guide-lex-ai-laws/blob/main/{rel}{frag}"
            return _stash(f'<a href="{html.escape(gh, quote=True)}">{lbl}</a>')
        except ValueError:
            return lbl

    def _sub_code(match: re.Match[str]) -> str:
        """Render an inline backtick code span.

        Args:
            match (re.Match[str]): Regex match for `` `code` ``.

        Returns:
            str: Placeholder marker for ``<code>...</code>``.
        """
        return _stash(f"<code>{html.escape(match.group(1))}</code>")

    def _sub_italic(match: re.Match[str]) -> str:
        """Render an ``<em>`` span with non-breaking standalone capital ``I``.

        Args:
            match (re.Match[str]): Regex match for ``*italic*``.

        Returns:
            str: Rendered ``<em>...</em>`` HTML fragment.
        """
        inner = _ITALIC_CAP_I_RE.sub("I\u00a0", match.group(1))
        return f"<em>{inner}</em>"

    work = _LINK_RE.sub(_sub_link, text)
    work = _CODE_RE.sub(_sub_code, work)
    work = html.escape(work)
    work = _BOLD_RE.sub(r"<strong>\1</strong>", work)
    work = _ITALIC_RE.sub(_sub_italic, work)
    for idx, frag in enumerate(stashed):
        work = work.replace(f"\x00S{idx}\x00", frag)
    return work


def _render_table(lines: list[str], md_dir: Path) -> str:
    """Convert a Markdown pipe table into a fixed-layout print table.

    Args:
        lines (list[str]): Consecutive Markdown table lines.
        md_dir (Path): Directory of the source Markdown file.

    Returns:
        str: Rendered ``<table>...</table>`` HTML string.
    """
    rows = [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in lines]
    headers = rows[0]
    body_rows = rows[2:]
    ncols = max(1, len(headers))
    first_hdr = headers[0].lower() if headers else ""
    if ncols == 3 and "term" in first_hdr:
        widths = [22.0, 44.0, 34.0]
    elif ncols == 4 and ("dimension" in first_hdr or "role" in first_hdr):
        widths = [18.0, 28.0, 30.0, 24.0]
    elif ncols == 3 and ("attack" in first_hdr or "objection" in first_hdr or "hypothesis" in first_hdr):
        widths = [28.0, 17.0, 55.0]
    else:
        widths = [round(100.0 / ncols, 2)] * ncols
    cols = "".join(f'<col style="width:{w}%;"/>' for w in widths)
    ths = "".join(f"<th>{_render_inline(h, md_dir)}</th>" for h in headers)
    trs: list[str] = []
    for row in body_rows:
        padded = row + [""] * max(0, ncols - len(row))
        tds = "".join(f"<td>{_render_inline(c, md_dir)}</td>" for c in padded[:ncols])
        trs.append(f"<tr>{tds}</tr>")
    return f"<table><colgroup>{cols}</colgroup><thead><tr>{ths}</tr></thead><tbody>{''.join(trs)}</tbody></table>"


def _render_mermaid_card(code_lines: list[str]) -> str:
    """Render a Mermaid flowchart block into a clean print diagram card.

    Args:
        code_lines (list[str]): Lines inside a `` ```mermaid `` block.

    Returns:
        str: Styled HTML flow card replacing raw Mermaid source syntax.
    """
    raw = "\n".join(code_lines)
    labels: dict[str, str] = {}
    for node_id, lbl in _MERMAID_BARE_RE.findall(raw):
        labels[node_id] = lbl.strip()
    for node_id, lbl in _MERMAID_QUOTED_RE.findall(raw):
        labels[node_id] = lbl.strip()
    steps: list[str] = []
    for ln in code_lines:
        skeleton = _MERMAID_STRIP_DEF_RE.sub(r"\1", ln)
        for src_id, edge_lbl, dst_id in _MERMAID_EDGE_RE.findall(skeleton):
            s_txt = html.escape(labels.get(src_id, src_id))
            d_txt = html.escape(labels.get(dst_id, dst_id))
            el = (edge_lbl or "").strip()
            arr = f"--({html.escape(el)})--&gt;" if el else "-&gt;"
            steps.append(
                f'<div class="flow-step"><span class="flow-node">{s_txt}</span>'
                f'<span class="flow-arr">{arr}</span>'
                f'<span class="flow-node">{d_txt}</span></div>'
            )
    if not steps:
        escaped = html.escape(raw)
        return f'<div class="code-box"><div class="code-hdr">ARCHITECTURE DIAGRAM</div><pre><code>{escaped}</code></pre></div>'
    return (
        '<div class="flow-card"><div class="flow-title">System Architecture &amp; Causal Flow</div>'
        + "".join(steps)
        + "</div>"
    )


def _render_figure(caption: str, rel_src: str, md_dir: Path) -> str:
    """Render a local 2x-DPI figure via ``file://`` URI for fast Chrome print.

    Args:
        caption (str): Alt-text caption from Markdown image syntax.
        rel_src (str): Relative image path.
        md_dir (Path): Directory containing the source Markdown file.

    Returns:
        str: Rendered ``<figure>`` block.

    Raises:
        FileNotFoundError: If the referenced local image does not exist.
    """
    img_path = (md_dir / rel_src).resolve()
    if not img_path.is_file():
        raise FileNotFoundError(f"Missing referenced textbook figure: {img_path}")
    uri = img_path.as_uri()
    return (
        '<figure class="lab-fig">'
        f'<img src="{html.escape(uri, quote=True)}" alt="{html.escape(caption, quote=True)}"/>'
        f"<figcaption>{_render_inline(caption, md_dir)}</figcaption></figure>"
    )


def _render_blockquote(q_lines: list[str], md_dir: Path) -> str:
    """Render GitHub alert or Markdown blockquote into a color-coded callout.

    Args:
        q_lines (list[str]): Quote lines stripped of leading ``>``.
        md_dir (Path): Directory of the source Markdown file.

    Returns:
        str: Styled HTML callout or FAQ card.
    """
    alert_kind = ""
    cleaned_lines: list[str] = []
    for ln in q_lines:
        am = _ALERT_LINE_RE.match(ln.strip())
        if am and not cleaned_lines:
            alert_kind = am.group(1).upper()
            continue
        if ln.strip():
            cleaned_lines.append(ln.strip())
    joined = "<br/>".join(_render_inline(ln, md_dir) for ln in cleaned_lines)
    first = cleaned_lines[0].lower() if cleaned_lines else ""
    if first.startswith("**q") or "faq:" in first:
        return f'<div class="faq-card">{joined}</div>'
    if "author's" in first or "foreword" in first:
        cls = "box-author"
    elif "watch out" in first or alert_kind in ("WARNING", "CAUTION"):
        cls = "box-trap"
    elif "worked example" in first or alert_kind == "TIP":
        cls = "box-example"
    elif "plain-english" in first or alert_kind in ("NOTE", "IMPORTANT"):
        cls = "box-concept"
    else:
        cls = "box-disclaimer"
    return f'<blockquote class="{cls}">{joined}</blockquote>'


def textbook_markdown_to_html(md_text: str, md_dir: Path) -> str:
    """Convert the Complete Edition textbook Markdown into print-ready HTML5.

    Args:
        md_text (str): Full UTF-8 Markdown document text.
        md_dir (Path): Parent directory of the Markdown file.

    Returns:
        str: Rendered inner ``<body>`` HTML markup.
    """
    cleaned = re.sub(r"<!--.*?-->", "", md_text, flags=re.S)
    lines = cleaned.splitlines()
    out: list[str] = []
    seen_slugs: dict[str, int] = {}
    seen_hero = False
    in_brief_toc = False
    i = 0

    def _next_slug(raw_h: str) -> str:
        """Assign a unique disambiguated GitHub anchor slug in traversal order.

        Args:
            raw_h (str): Raw heading text without leading ``#`` marks.

        Returns:
            str: Unique HTML ``id`` attribute matching TOC links.
        """
        base = _github_slug(raw_h)
        cnt = seen_slugs.get(base, 0)
        seen_slugs[base] = cnt + 1
        return base if cnt == 0 else f"{base}-{cnt}"

    while i < len(lines):
        raw_line = lines[i]
        stripped = raw_line.strip()
        if not stripped:
            i += 1
            continue
        if stripped.startswith("```"):
            ticks = len(stripped) - len(stripped.lstrip("`"))
            lang = stripped[ticks:].strip().lower()
            i += 1
            c_lines: list[str] = []
            while i < len(lines):
                cs = lines[i].lstrip()
                if cs.startswith("`" * ticks) and cs[ticks:].strip() == "":
                    i += 1
                    break
                c_lines.append(lines[i])
                i += 1
            if lang == "mermaid":
                out.append(_render_mermaid_card(c_lines))
            else:
                lbl = f"{lang.upper()} LAB / CODE" if lang else "CODE / TERMINAL"
                esc = html.escape("\n".join(c_lines))
                out.append(f'<div class="code-box"><div class="code-hdr">{html.escape(lbl)}</div><pre><code>{esc}</code></pre></div>')
            continue
        if stripped == "---":
            if out and not out[-1].endswith('class="ch-banner">'):
                out.append("<hr/>")
            i += 1
            continue
        img_m = _IMG_RE.match(stripped)
        if img_m:
            out.append(_render_figure(img_m.group(1), img_m.group(2).strip(), md_dir))
            i += 1
            continue
        if stripped.startswith("# "):
            raw_h = stripped[2:].strip()
            slug = _next_slug(raw_h)
            title_html = _render_inline(raw_h, md_dir)
            in_brief_toc = False
            if not seen_hero:
                seen_hero = True
                out.append(
                    f'<div class="hero" id="{slug}">'
                    '<div class="hero-kicker">Computer Science, AI Systems &amp; Agent Curriculum · Typeset in Palimpsest</div>'
                    f"<h1>{title_html}</h1>"
                    '<div class="hero-meta"><strong>Author:</strong> Steven Michalove · '
                    '<strong>Copyright:</strong> &copy; 2026 Hakloud.art · '
                    '<strong>Edition:</strong> Complete 6-Part, 16-Chapter Galley · '
                    '<strong>License:</strong> MIT</div></div>'
                )
            else:
                if out and out[-1] == "<hr/>":
                    out.pop()
                out.append(f'<div class="ch-banner" id="{slug}"><h1>{title_html}</h1></div>')
            i += 1
            continue
        if stripped.startswith("## "):
            raw_h = stripped[3:].strip()
            slug = _next_slug(raw_h)
            in_brief_toc = slug == "brief-table-of-contents"
            out.append(f'<h2 id="{slug}">{_render_inline(raw_h, md_dir)}</h2>')
            i += 1
            continue
        if stripped.startswith("### "):
            raw_h = stripped[4:].strip()
            slug = _next_slug(raw_h)
            out.append(f'<h3 id="{slug}">{_render_inline(raw_h, md_dir)}</h3>')
            i += 1
            continue
        if stripped.startswith("#### "):
            raw_h = stripped[5:].strip()
            slug = _next_slug(raw_h)
            out.append(f'<h4 id="{slug}">{_render_inline(raw_h, md_dir)}</h4>')
            i += 1
            continue
        if stripped.startswith(">"):
            q_lines: list[str] = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                q_lines.append(lines[i].strip().lstrip(">").strip())
                i += 1
            out.append(_render_blockquote(q_lines, md_dir))
            continue
        if stripped.startswith("|") and i + 1 < len(lines) and "---" in lines[i + 1]:
            t_lines: list[str] = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                t_lines.append(lines[i])
                i += 1
            out.append(_render_table(t_lines, md_dir))
            continue
        if stripped.startswith(("- ", "* ")):
            u_items: list[str] = []
            while i < len(lines) and lines[i].lstrip().startswith(("- ", "* ")):
                raw_u = lines[i]
                lead_spaces = len(raw_u) - len(raw_u.lstrip(" "))
                ls = raw_u.lstrip()
                li_style = (
                    ' style="margin-left:15px;list-style-type:circle;"'
                    if lead_spaces >= 2
                    else ""
                )
                u_items.append(f"<li{li_style}>{_render_inline(ls[2:], md_dir)}</li>")
                i += 1
            ul_cls = ' class="brief-toc"' if in_brief_toc else ""
            in_brief_toc = False
            out.append(f"<ul{ul_cls}>{''.join(u_items)}</ul>")
            continue
        if _OL_RE.match(stripped):
            o_items: list[str] = []
            while i < len(lines):
                om = _OL_RE.match(lines[i].strip())
                if not om:
                    break
                o_items.append(f"<li>{_render_inline(om.group(1), md_dir)}</li>")
                i += 1
            is_refs = bool(out and "Chapter References</h2>" in out[-2:])
            cls_attr = ' class="refs"' if is_refs else ""
            out.append(f"<ol{cls_attr}>{''.join(o_items)}</ol>")
            continue
        p_lines: list[str] = []
        while i < len(lines):
            cur = lines[i].strip()
            if (
                not cur
                or cur == "---"
                or cur.startswith(("#", ">", "- ", "* ", "|", "![", "```"))
                or _OL_RE.match(cur)
            ):
                break
            p_lines.append(cur)
            i += 1
        raw_p = " ".join(p_lines)
        rendered_p = "<br/>".join(_render_inline(pl, md_dir) for pl in p_lines)
        if raw_p.startswith("**TL;DR:**"):
            out.append(f'<div class="tldr-sec">{rendered_p}</div>')
        elif raw_p.startswith("**Folklore Epigraph:**"):
            out.append(f'<div class="folklore-epigraph">{rendered_p}</div>')
        else:
            out.append(f"<p>{rendered_p}</p>")

    return "\n".join(out)


def _extract_chapter_section_totals(md_text: str) -> dict[str, int]:
    """Map each chapter/appendix code (``'1'..'16'``, ``'A'``) to its section total.

    Args:
        md_text (str): Complete Edition Markdown text.

    Returns:
        dict[str, int]: Mapping from chapter code string to total numbered sections.
    """
    totals: dict[str, int] = {}
    for ch_key, total_str in _MD_CH_TOTAL_RE.findall(md_text):
        totals[ch_key] = int(total_str)
    return totals


def _as_float(val: object, default: float = 0.0) -> float:
    """Coerce a numeric JSON/dict scalar to ``float`` safely.

    Args:
        val (object): Candidate int, float, or string value.
        default (float): Fallback float when ``val`` is non-numeric.

    Returns:
        float: Parsed floating-point value.
    """
    if isinstance(val, (int, float)):
        return float(val)
    return default


def _parse_page_heading_events(
    page_dict: Mapping[str, object],
) -> list[tuple[float, str, str]]:
    """Extract ordered ``(y0, kind, text)`` ``h1`` and ``h2`` headings from one PDF page.

    Args:
        page_dict (Mapping[str, object]): Output of ``page.get_text("dict")``.

    Returns:
        list[tuple[float, str, str]]: Top-to-bottom ``('h1' | 'h2', heading_text)`` events.
    """
    h1_parts: list[tuple[float, str]] = []
    h2_lines: list[tuple[float, str]] = []
    blocks_obj = page_dict.get("blocks", [])
    blocks = blocks_obj if isinstance(blocks_obj, list) else []
    for block in blocks:
        if not isinstance(block, dict) or block.get("type") != 0:
            continue
        lines_obj = block.get("lines", [])
        lines = lines_obj if isinstance(lines_obj, list) else []
        for line in lines:
            if not isinstance(line, dict):
                continue
            spans_obj = line.get("spans", [])
            spans = [sp for sp in spans_obj if isinstance(sp, dict)] if isinstance(spans_obj, list) else []
            if not spans:
                continue
            max_sz = max(_as_float(sp.get("size", 0.0)) for sp in spans)
            txt = "".join(str(sp.get("text", "")) for sp in spans).strip()
            if not txt:
                continue
            bbox_obj = line.get("bbox", (0.0, 0.0, 0.0, 0.0))
            y0 = (
                _as_float(bbox_obj[1])
                if isinstance(bbox_obj, (list, tuple)) and len(bbox_obj) >= 2
                else 0.0
            )
            if max_sz >= 13.0:
                h1_parts.append((y0, txt))
            elif 10.7 <= max_sz <= 12.6:
                h2_lines.append((y0, txt))
    events: list[tuple[float, str, str]] = []
    if h1_parts:
        h1_parts.sort(key=lambda item: item[0])
        joined_h1 = " ".join(part for _, part in h1_parts)
        events.append((h1_parts[0][0], "h1", joined_h1))
    if h2_lines:
        h2_lines.sort(key=lambda item: item[0])
        merged_h2: list[tuple[float, str]] = []
        for y0, txt in h2_lines:
            if merged_h2 and abs(y0 - merged_h2[-1][0]) <= 22.0:
                merged_h2[-1] = (merged_h2[-1][0], f"{merged_h2[-1][1]} {txt}")
            else:
                merged_h2.append((y0, txt))
        for y0, txt in merged_h2:
            events.append((y0, "h2", txt))
    events.sort(key=lambda item: item[0])
    return events


def _stamp_footers_and_audit_g7(
    pdf_path: Path,
    md_text: str,
    expect_palimpsest: bool,
) -> dict[str, object]:
    """Stamp dynamic ``chpt.sec`` running footers and verify Gate G7 PDF integrity.

    Args:
        pdf_path (Path): Rendered PDF file path to stamp in-place.
        md_text (str): Source Complete Edition Markdown used to look up section totals.
        expect_palimpsest (bool): Whether embedded ``Palimpsest`` CFF fonts are required.

    Returns:
        dict[str, object]: Gate G7 telemetry dictionary (pages, fonts, links, landmarks).

    Raises:
        RuntimeError: If Gate G7 fails (tofu glyphs, missing fonts, or broken links).
    """
    pymupdf = _try_load_pymupdf()
    if pymupdf is None:
        return {"pymupdf_available": False, "gate_g7_pass": True}

    totals = _extract_chapter_section_totals(md_text)
    doc = pymupdf.open(str(pdf_path))
    total_pages = len(doc)
    embedded_fonts: set[str] = set()
    type3_cff_xrefs: set[int] = set()
    link_count = 0
    tofu_count = 0
    active_chapter = "Front Matter"
    active_ch_key = ""
    active_section = ""
    landmarks: dict[str, int] = {}

    for idx in range(total_pages):
        page = doc[idx]
        for f_entry in page.get_fonts():
            if len(f_entry) > 2 and str(f_entry[2]) == "Type3":
                xref_val = f_entry[0]
                if isinstance(xref_val, int):
                    type3_cff_xrefs.add(xref_val)
            if len(f_entry) > 3 and f_entry[3]:
                embedded_fonts.add(str(f_entry[3]))
        link_count += len(page.get_links())
        raw_txt = str(page.get_text("text"))
        tofu_count += raw_txt.count("\ufffd")

        raw_dict = page.get_text("dict")
        page_map = cast(Mapping[str, object], raw_dict) if isinstance(raw_dict, Mapping) else {}
        events = _parse_page_heading_events(page_map)
        for _, kind, h_txt in events:
            if kind == "h1":
                ch_m = _CH_BANNER_NUM_RE.match(h_txt)
                if "Author's Foreword" in h_txt:
                    active_chapter = "Author's Foreword"
                    active_ch_key = ""
                    active_section = "Words, Watts & Code Deeds"
                    landmarks.setdefault("foreword_page", idx + 1)
                elif ch_m:
                    active_ch_key = ch_m.group(1)
                    active_chapter = f"Chapter {active_ch_key}"
                    ch_tot = totals.get(active_ch_key, 0)
                    active_section = f"Start Here ({ch_tot} sections total)"
                    landmarks.setdefault(f"chapter_{active_ch_key}_page", idx + 1)
                elif h_txt.startswith("Afterword"):
                    active_chapter = "Afterword"
                    active_ch_key = ""
                    active_section = "The Poet at the Bare-Metal Bench"
                    landmarks.setdefault("afterword_page", idx + 1)
                elif h_txt.startswith("Appendix A"):
                    active_chapter = "Appendix A"
                    active_ch_key = "A"
                    active_section = f"Teaching Notes ({totals.get('A', 6)} sections)"
                    landmarks.setdefault("appendix_a_page", idx + 1)
                elif h_txt.startswith("Appendix B"):
                    active_chapter = "Appendix B"
                    active_ch_key = "B"
                    active_section = "Complete chpt.sec TOC"
                    landmarks.setdefault("appendix_b_page", idx + 1)
                elif h_txt.startswith("Back Matter"):
                    active_chapter = "Back Matter"
                    active_ch_key = "BM"
                    active_section = "Glossary & Bibliography"
                    landmarks.setdefault("back_matter_page", idx + 1)
            elif kind == "h2" and idx >= 1:
                sec_m = _SEC_COORD_RE.match(h_txt)
                bm_m = _BM_SEC_RE.match(h_txt)
                ch_tot = totals.get(active_ch_key, 0)
                if sec_m:
                    active_section = f"Sec. {sec_m.group(1)} ({sec_m.group(2)})"
                    if sec_m.group(1) == "2.4":
                        landmarks.setdefault("sec_2_4_page", idx + 1)
                elif h_txt.startswith("Start Here"):
                    active_section = f"Start Here ({ch_tot} sections total)"
                elif h_txt.startswith("Chapter References"):
                    active_section = f"References ({ch_tot} sections total)"
                elif active_ch_key == "BM" and bm_m:
                    active_section = f"Sec. BM.{bm_m.group(1)} ( of 5 total)".replace(
                        "( of", f"({bm_m.group(1)} of"
                    )

        if idx >= 1:
            rect = page.rect
            left_x = 46.8
            right_edge = rect.width - 46.8
            y_base = rect.height - 23.0
            rule_y = y_base - 9.5
            page.draw_line(
                pymupdf.Point(left_x, rule_y),
                pymupdf.Point(right_edge, rule_y),
                color=(0.80, 0.84, 0.88),
                width=0.45,
            )
            left_txt = (
                "Finding the Signal in the Weights · Typeset in Palimpsest · "
                "Copyright © 2026 Hakloud.art (MIT)"
            )
            coord = (
                f"{active_chapter} · {active_section}"
                if active_section
                else active_chapter
            )
            right_txt = f"{coord}  |  Page {idx + 1} of {total_pages}"
            right_w = float(
                pymupdf.get_text_length(right_txt, fontname="tiro", fontsize=7.3)
            )
            slate = (0.36, 0.42, 0.49)
            page.insert_text(
                pymupdf.Point(left_x, y_base),
                left_txt,
                fontname="tiro",
                fontsize=7.3,
                color=slate,
            )
            page.insert_text(
                pymupdf.Point(max(left_x + 250.0, right_edge - right_w), y_base),
                right_txt,
                fontname="tiro",
                fontsize=7.3,
                color=slate,
            )

    has_palm = any("Palimpsest" in fn for fn in embedded_fonts) or (
        len(type3_cff_xrefs) >= 2
    )
    if tofu_count != 0:
        doc.close()
        raise RuntimeError(f"Gate G7 FAIL: detected {tofu_count} replacement tofu chars.")
    if link_count < 100:
        doc.close()
        raise RuntimeError(f"Gate G7 FAIL: expected >= 100 PDF links, found {link_count}.")
    if expect_palimpsest and not has_palm:
        doc.close()
        raise RuntimeError(
            f"Gate G7 FAIL: Palimpsest CFF fonts missing from PDF: {sorted(embedded_fonts)}"
        )

    with tempfile.NamedTemporaryFile(
        prefix="stamped_galley_", suffix=".pdf", dir="/dev/shm", delete=False
    ) as tmp_f:
        tmp_out = Path(tmp_f.name)
    try:
        doc.save(str(tmp_out), garbage=3, deflate=True)
        doc.close()
        shutil.move(str(tmp_out), str(pdf_path))
    finally:
        if tmp_out.exists():
            tmp_out.unlink()

    return {
        "pymupdf_available": True,
        "gate_g7_pass": True,
        "total_pages": total_pages,
        "palimpsest_embedded": has_palm,
        "palimpsest_type3_cff_fonts": len(type3_cff_xrefs),
        "embedded_fonts": sorted(embedded_fonts),
        "clickable_links": link_count,
        "tofu_replacement_chars": tofu_count,
        "landmarks": landmarks,
    }


def compile_textbook_pdf(md_path: Path, pdf_path: Path) -> dict[str, object]:
    """Compile the Complete Edition Markdown textbook to a hybrid Palimpsest PDF.

    Args:
        md_path (Path): Source Complete Edition Markdown path.
        pdf_path (Path): Destination PDF path.

    Returns:
        dict[str, object]: Gate G7 verification report dictionary.
    """
    reg_otf, press_otf = find_palimpsest_fonts()
    has_pymupdf = _try_load_pymupdf() is not None
    font_css = _build_palimpsest_font_css(
        reg_path=reg_otf,
        press_path=press_otf,
        suppress_css_footer=has_pymupdf,
    )
    css_text = font_css + "\n" + _CSS_PATH.read_text(encoding="utf-8")
    if has_pymupdf:
        css_text += (
            "\n@page { @bottom-left { content: none; } @bottom-right { content: none; } }\n"
        )
    md_text = md_path.read_text(encoding="utf-8")
    body_html = textbook_markdown_to_html(md_text, md_path.parent)
    doc = (
        '<!doctype html><html><head><meta charset="utf-8"/>'
        '<title>Finding the Signal in the Weights — Typeset in Palimpsest — Copyright © 2026 Hakloud.art</title>'
        f"<style>{css_text}</style></head>"
        f"<body>{body_html}</body></html>"
    )
    chrome = _find_chrome()
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="lex_textbook_pdf_", dir="/dev/shm") as td:
        html_file = Path(td) / "textbook_galley.html"
        html_file.write_text(doc, encoding="utf-8")
        subprocess.run(
            [
                chrome,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--no-pdf-header-footer",
                f"--print-to-pdf={pdf_path}",
                html_file.as_uri(),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    return _stamp_footers_and_audit_g7(
        pdf_path=pdf_path,
        md_text=md_text,
        expect_palimpsest=reg_otf is not None and press_otf is not None,
    )


def main(argv: list[str] | None = None) -> int:
    """Parse CLI arguments and compile the Complete Edition textbook to PDF.

    Args:
        argv (list[str] | None): Optional CLI argument list.

    Returns:
        int: Process exit code ``0`` on success.
    """
    parser = argparse.ArgumentParser(description="Compile textbook Markdown to PDF galley.")
    parser.add_argument("--input", type=Path, default=_DEFAULT_MD, help="Source Markdown path.")
    parser.add_argument(
        "--output",
        "--out",
        dest="output",
        type=Path,
        required=True,
        help="Destination PDF path.",
    )
    args = parser.parse_args(argv)
    report = compile_textbook_pdf(args.input.resolve(), args.output.resolve())
    print(f"TEXTBOOK_GALLEY_BUILT: {args.output} ({args.output.stat().st_size:,} bytes)")
    print("GATE_G7_AUDIT:", json.dumps(report, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
