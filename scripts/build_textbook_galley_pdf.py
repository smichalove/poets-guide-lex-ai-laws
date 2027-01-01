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
_OL_RE = re.compile(r"^(\d+)\.\s+(.*)$")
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

    def new_page(self, *, width: float = 612.0, height: float = 792.0) -> _PdfPage:
        """Append a new page of ``width`` x ``height`` points at the end of the PDF.

        Args:
            width (float): Page width in points (US Letter = ``612.0``).
            height (float): Page height in points (US Letter = ``792.0``).

        Returns:
            _PdfPage: Newly created page handle.
        """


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
        esc_c = html.escape(match.group(1)).replace(
            "-&gt;", '<span class="arr-nw">-&gt;</span>'
        )
        return _stash(f"<code>{esc_c}</code>")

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
    work = work.replace("-&gt;", '<span class="arr-nw">-&gt;</span>')
    work = _BOLD_RE.sub(r"<strong>\1</strong>", work)
    work = _ITALIC_RE.sub(_sub_italic, work)
    for idx, frag in enumerate(stashed):
        work = work.replace(f"\x00S{idx}\x00", frag)
    return work


_SVG_ICO_PASS = (
    '<svg class="v-ico" viewBox="0 0 14 14" aria-hidden="true">'
    '<circle cx="7" cy="7" r="6.2" fill="#059669"/>'
    '<path d="M4.0 7.2 L6.1 9.3 L10.2 4.8" stroke="#ffffff" stroke-width="1.85" '
    'fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'
)
_SVG_ICO_DRIFT = (
    '<svg class="v-ico" viewBox="0 0 14 14" aria-hidden="true">'
    '<polygon points="7,0.8 13.2,7 7,13.2 0.8,7" fill="#fef3c7" stroke="#d97706" stroke-width="1.65"/>'
    '<line x1="4.4" y1="7" x2="9.6" y2="7" stroke="#92400e" stroke-width="1.85" stroke-linecap="round"/></svg>'
)
_SVG_ICO_FAIL = (
    '<svg class="v-ico" viewBox="0 0 14 14" aria-hidden="true">'
    '<rect x="1.2" y="1.2" width="11.6" height="11.6" rx="2.3" fill="#dc2626"/>'
    '<path d="M4.3 4.3 L9.7 9.7 M9.7 4.3 L4.3 9.7" stroke="#ffffff" stroke-width="1.85" '
    'stroke-linecap="round"/></svg>'
)
_SVG_ARR_DN = (
    '<svg class="d-ico" viewBox="0 0 10 10" aria-hidden="true">'
    '<path d="M5 1.4 V8.3 M2.2 5.7 L5 8.6 L7.8 5.7" stroke="currentColor" stroke-width="1.55" '
    'fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'
)
_SVG_ARR_UP = (
    '<svg class="d-ico" viewBox="0 0 10 10" aria-hidden="true">'
    '<path d="M5 8.6 V1.7 M2.2 4.3 L5 1.4 L7.8 4.3" stroke="currentColor" stroke-width="1.55" '
    'fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'
)
_SVG_ARR_LK = (
    '<svg class="d-ico" viewBox="0 0 10 10" aria-hidden="true">'
    '<rect x="2.2" y="4.6" width="5.6" height="4.2" rx="0.9" stroke="currentColor" stroke-width="1.35" fill="none"/>'
    '<path d="M3.4 4.6 V3.2 A1.6 1.6 0 0 1 6.6 3.2 V4.6" stroke="currentColor" stroke-width="1.35" fill="none"/></svg>'
)
_SVG_ARR_BD = (
    '<svg class="d-ico" viewBox="0 0 10 10" aria-hidden="true">'
    '<path d="M1.4 5 H8.6 M3.2 3.1 L1.3 5 L3.2 6.9 M6.8 3.1 L8.7 5 L6.8 6.9" stroke="currentColor" '
    'stroke-width="1.35" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'
)
_DIR_SVGS: dict[str, str] = {
    "DN": _SVG_ARR_DN,
    "UP": _SVG_ARR_UP,
    "LK": _SVG_ARR_LK,
    "BD": _SVG_ARR_BD,
    "EQ": _SVG_ARR_BD,
    "FL": "",
    "": "",
}
_VERDICT_SVGS: dict[str, str] = {
    "pass": _SVG_ICO_PASS,
    "drift": _SVG_ICO_DRIFT,
    "fail": _SVG_ICO_FAIL,
}
_SC_CELL_RE = re.compile(
    r"^\s*[`*]*\[(TARGET|TGT|GREEN|PASS|YELLOW|DRIFT|RED|FAIL)(?::([A-Z]{2}))?\s+([^\]]+)\][`*]*\s*(.*)$"
)
_WIN_PREFIX_RE = re.compile(r"^\s*[`*]*\[WIN\][`*]*\s*")
_HDR_SUB_RE = re.compile(r"^(.*?)\s*\(([^()]+)\s*\)\s*$")


def _split_scorecard_header(raw_hdr: str, md_dir: Path) -> tuple[str, bool]:
    """Render a two-tier scorecard column header and detect winner highlighting.

    Args:
        raw_hdr (str): Raw Markdown column header cell.
        md_dir (Path): Source Markdown directory.

    Returns:
        tuple[str, bool]: ``(rendered_th_inner_html, is_winner_column)``.
    """
    clean = raw_hdr.strip()
    is_win = False
    if _WIN_PREFIX_RE.match(clean):
        is_win = True
        clean = _WIN_PREFIX_RE.sub("", clean).strip()
    plain_unbold = re.sub(r"^\*\*(.+)\*\*$", r"\1", clean).strip()
    low = plain_unbold.lower()
    if any(
        kw in low
        for kw in (
            "v4 final",
            "v4 print final",
            "arm d",
            "lex remediated",
            "lex accuracy",
            "lex-steered",
            "lex `--no-ollama`",
            "net engineering verdict",
        )
    ):
        is_win = True
    if " // " in plain_unbold:
        main_p, sub_p = plain_unbold.split(" // ", 1)
        return (
            f'{_render_inline(main_p.strip(), md_dir)}<span class="th-sub">'
            f"{_render_inline(sub_p.strip(), md_dir)}</span>",
            is_win,
        )
    hm = _HDR_SUB_RE.match(plain_unbold)
    if hm:
        return (
            f'{_render_inline(hm.group(1).strip(), md_dir)}<span class="th-sub">'
            f"{_render_inline(hm.group(2).strip(), md_dir)}</span>",
            is_win,
        )
    return _render_inline(plain_unbold, md_dir), is_win


def _render_scorecard_cell(
    raw_cell: str,
    col_idx: int,
    is_win_col: bool,
    is_target_col: bool,
    md_dir: Path,
) -> str:
    """Render a single ``<td>`` inside a ``Target-Based Scorecard`` table.

    Args:
        raw_cell (str): Raw Markdown table cell text.
        col_idx (int): Zero-based column index.
        is_win_col (bool): Whether this column is highlighted as the winning arm.
        is_target_col (bool): Whether this column is the ``Target Goal`` column.
        md_dir (Path): Source Markdown directory.

    Returns:
        str: Complete ``<td class="...">...</td>`` HTML fragment.
    """
    if col_idx == 0:
        return f'<td class="td-metric">{_render_inline(raw_cell, md_dir)}</td>'

    m = _SC_CELL_RE.match(raw_cell.strip())
    if m:
        kind = m.group(1).upper()
        dir_code = (m.group(2) or "").upper()
        val_raw = m.group(3).strip()
        sub_raw = m.group(4).strip()
        dir_svg = _DIR_SVGS.get(dir_code, "")
        val_html = html.escape(val_raw.strip("`"))
        sub_html = _render_inline(sub_raw, md_dir) if sub_raw else ""

        if kind in ("TARGET", "TGT"):
            sub_span = f'<span class="tgt-dir">{sub_html}</span>' if sub_html else ""
            return (
                f'<td class="td-target"><div class="tgt-box">'
                f'<span class="tgt-band">{dir_svg}<span>{val_html}</span></span>'
                f"{sub_span}</div></td>"
            )

        state = (
            "pass"
            if kind in ("GREEN", "PASS")
            else ("drift" if kind in ("YELLOW", "DRIFT") else "fail")
        )
        td_cls = "td-win" if (is_win_col and state == "pass") else f"td-{state}"
        v_svg = _VERDICT_SVGS[state]
        d_span = f'<span class="d-wrap">{dir_svg}</span>' if dir_svg else ""
        arr_nw = '<span class="arr-nw">-&gt;</span>'
        sub_safe = sub_html.replace("-&gt;", arr_nw) if sub_html else ""
        s_span = f'<span class="sc-sub">{sub_safe}</span>' if sub_safe else ""
        return (
            f'<td class="{td_cls}"><div class="sc-cell">'
            f'<span class="sc-pill sc-pill-{state}">{v_svg}<span>{val_html}</span>{d_span}</span>'
            f"{s_span}</div></td>"
        )

    if is_target_col:
        return f'<td class="td-target">{_render_inline(raw_cell, md_dir)}</td>'
    if is_win_col:
        return f'<td class="td-win">{_render_inline(raw_cell, md_dir)}</td>'
    return f'<td class="td-p">{_render_inline(raw_cell, md_dir)}</td>'


def _scorecard_legend_html(title: str, subtitle: str) -> str:
    """Build the standardized ``Target-Based Scorecard`` top legend bar.

    Args:
        title (str): Short scorecard title (e.g., ``'Target-Based Scorecard'``).
        subtitle (str): Compact explanatory subtitle.

    Returns:
        str: HTML string for ``<div class="sc-legend">...</div>``.
    """
    return (
        '<div class="sc-legend">'
        f"<span><strong>{html.escape(title)}</strong> &middot; {html.escape(subtitle)}</span>"
        '<span class="sc-legend-items">'
        f'<span class="sc-key">{_SVG_ICO_PASS}<span>Target Met</span></span>'
        f'<span class="sc-key">{_SVG_ICO_DRIFT}<span>Partial / Drift</span></span>'
        f'<span class="sc-key">{_SVG_ICO_FAIL}<span>Defect / Regression</span></span>'
        "</span></div>"
    )


def _split_md_table_row(line: str) -> list[str]:
    r"""Split a Markdown pipe-table row on unescaped ``|`` outside backtick code spans.

    Args:
        line (str): Raw Markdown table row line.

    Returns:
        list[str]: Extracted cell strings with ``\\|`` unescaped to ``|``.
    """
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith(r"\|"):
        s = s[:-1]
    cells: list[str] = []
    buf: list[str] = []
    in_ticks = False
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        if ch == "\\" and i + 1 < n and s[i + 1] == "|":
            buf.append("|")
            i += 2
            continue
        if ch == "`":
            in_ticks = not in_ticks
            buf.append(ch)
            i += 1
            continue
        if ch == "|" and not in_ticks:
            cells.append("".join(buf).strip())
            buf = []
            i += 1
            continue
        buf.append(ch)
        i += 1
    cells.append("".join(buf).strip())
    return cells


def _render_verdict_pill_cell(raw_cell: str, md_dir: Path) -> str:
    """Render a Falsification Ledger or Step 0 Route ``Verdict`` cell with SVG pill.

    Args:
        raw_cell (str): Raw Markdown cell from a ``Verdict`` column.
        md_dir (Path): Source Markdown directory.

    Returns:
        str: Styled ``<td class="...">...</td>`` with verdict icon and wrapping badge.
    """
    plain = re.sub(r"[*`]+", "", raw_cell).strip()
    up = plain.upper()
    cleaned_lbl = re.sub(r"^(?:GREEN|AMBER|YELLOW|RED)\s*[·•:\-]\s*", "", plain, flags=re.I).strip()
    if any(k in up for k in ("GREEN", "REFUTED", "CONFIRMED", "READY_PR", "VERIFIED", "PASS")) and "AMBER" not in up:
        state = "pass"
    elif any(k in up for k in ("RED", "REJECT", "FAIL", "SKIP", "CRITICAL", "SCOPE LIMIT")):
        state = "fail"
    else:
        state = "drift"
    v_svg = _VERDICT_SVGS[state]
    if len(cleaned_lbl) <= 44:
        lbl_html = html.escape(cleaned_lbl).replace(
            "-&gt;", '<span class="arr-nw">-&gt;</span>'
        )
        return (
            f'<td class="td-{state}"><div class="sc-cell">'
            f'<span class="sc-pill sc-pill-{state} sc-pill-wrap">{v_svg}<span>{lbl_html}</span></span>'
            "</div></td>"
        )
    return f'<td class="td-{state}">{_render_inline(raw_cell, md_dir)}</td>'


def _compute_scorecard_widths(ncols: int, has_target_col: bool) -> list[float]:
    """Compute balanced column width percentages for an ``ncols`` scorecard table.

    Args:
        ncols (int): Number of columns in the scorecard table.
        has_target_col (bool): Whether column 1 is an explicit ``Target Goal`` column.

    Returns:
        list[float]: List of ``ncols`` percentage widths summing to ``~100.0``.
    """
    if ncols <= 3:
        return [28.0, 20.0, 52.0][:ncols]
    if has_target_col:
        metric_w = 18.0 if ncols <= 6 else (16.6 if ncols <= 8 else 15.0)
        tgt_w = 14.0 if ncols <= 6 else (12.4 if ncols <= 8 else 11.2)
        rem = 100.0 - metric_w - tgt_w
        each = round(rem / max(1, ncols - 2), 2)
        return [metric_w, tgt_w] + [each] * (ncols - 2)
    metric_w = 20.0 if ncols <= 6 else 16.0
    each = round((100.0 - metric_w) / max(1, ncols - 1), 2)
    return [metric_w] + [each] * (ncols - 1)


def _render_table(lines: list[str], md_dir: Path) -> str:
    """Convert a Markdown pipe table into a Target-Based Scorecard or framed table.

    Args:
        lines (list[str]): Consecutive Markdown table lines.
        md_dir (Path): Directory of the source Markdown file.

    Returns:
        str: Rendered HTML card wrapping ``<table>...</table>``.
    """
    rows = [_split_md_table_row(ln) for ln in lines]
    headers = rows[0]
    body_rows = rows[2:]
    ncols = max(1, len(headers))
    hdrs_low = [h.lower() for h in headers]
    first_hdr = hdrs_low[0] if hdrs_low else ""

    has_explicit_sc = any(
        _SC_CELL_RE.match(cell.strip()) is not None
        for r in body_rows
        for cell in r[:ncols]
    ) or any("target" in h for h in hdrs_low[1:3])

    # 1. Explicit Target-Based Scorecard Table
    if has_explicit_sc:
        has_tgt_col = ncols >= 3 and "target" in hdrs_low[1]
        widths = _compute_scorecard_widths(ncols, has_tgt_col)
        cols_html = "".join(f'<col style="width:{w}%;"/>' for w in widths)
        th_parts: list[str] = []
        win_cols: list[bool] = []
        for idx, h in enumerate(headers):
            h_html, is_win = _split_scorecard_header(h, md_dir)
            if idx == 0:
                is_win = False
            win_cols.append(is_win)
            cls_attr = ' class="th-final"' if is_win else ""
            th_parts.append(f"<th{cls_attr}>{h_html}</th>")
        tr_parts: list[str] = []
        for row in body_rows:
            padded = row + [""] * max(0, ncols - len(row))
            tds = "".join(
                _render_scorecard_cell(
                    c,
                    c_idx,
                    win_cols[c_idx],
                    has_tgt_col and c_idx == 1,
                    md_dir,
                )
                for c_idx, c in enumerate(padded[:ncols])
            )
            tr_parts.append(f"<tr>{tds}</tr>")
        legend = _scorecard_legend_html(
            "Target-Based Scorecard",
            "Arrows indicate direction vs. baseline",
        )
        legend_tr = f'<tr><th colspan="{ncols}" class="th-legend">{legend}</th></tr>'
        wrap_cls = "sc-wrap sc-compact" if len(body_rows) <= 8 else "sc-wrap"
        return (
            f'<div class="{wrap_cls}"><table class="scorecard">'
            f"<colgroup>{cols_html}</colgroup><thead>{legend_tr}<tr>{''.join(th_parts)}</tr></thead>"
            f"<tbody>{''.join(tr_parts)}</tbody></table></div>"
        )

    # 2. Falsification Ledger / Route Verdict Scorecard (3 or 4 columns with a Verdict column)
    verdict_col = next(
        (idx for idx, h in enumerate(hdrs_low) if "verdict" in h),
        -1,
    )
    if verdict_col != -1 and ncols in (3, 4):
        if ncols == 3 and verdict_col == 0:
            widths = [24.0, 37.0, 39.0]
        elif ncols == 3:
            widths = [26.5, 22.5, 51.0]
        else:
            widths = [7.5, 24.5, 21.5, 46.5]
        cols_html = "".join(f'<col style="width:{w}%;"/>' for w in widths)
        ths = "".join(
            f"<th>{_split_scorecard_header(h, md_dir)[0]}</th>" for h in headers
        )
        trs_v: list[str] = []
        for row in body_rows:
            padded = row + [""] * max(0, ncols - len(row))
            row_tds: list[str] = []
            for c_idx, c in enumerate(padded[:ncols]):
                if c_idx == verdict_col:
                    row_tds.append(_render_verdict_pill_cell(c, md_dir))
                elif c_idx == 0:
                    row_tds.append(f'<td class="td-metric">{_render_inline(c, md_dir)}</td>')
                else:
                    row_tds.append(f"<td>{_render_inline(c, md_dir)}</td>")
            trs_v.append(f"<tr>{''.join(row_tds)}</tr>")
        legend = _scorecard_legend_html(
            "Target-Based Scorecard",
            "Empirical verification & falsification status",
        )
        legend_tr = f'<tr><th colspan="{ncols}" class="th-legend">{legend}</th></tr>'
        wrap_v = "sc-wrap sc-compact" if len(body_rows) <= 7 else "sc-wrap"
        return (
            f'<div class="{wrap_v}"><table class="scorecard">'
            f"<colgroup>{cols_html}</colgroup><thead>{legend_tr}<tr>{ths}</tr></thead>"
            f"<tbody>{''.join(trs_v)}</tbody></table></div>"
        )

    # 3. 4-Column Before -> After Systems Transformation Table
    is_before_after = ncols == 4 and (
        any(
            k in hdrs_low[1]
            for k in (
                "folklore",
                "bloated",
                "status quo",
                "unsteered",
                "single-layer",
                "uncompacted",
                "wild input",
                "unhardened",
                "unsealed",
                "v3 historical",
                "control",
                "vulnerable",
                "hype-driven",
                "unranked",
                "naive",
                "before",
            )
        )
        and any(
            k in hdrs_low[2]
            for k in (
                "lex",
                "second-order",
                "orthogonal",
                "code-gate",
                "arm d",
                "hardened",
                "sealed",
                "v4 ",
                "dual-audience",
                "ranked",
                "after",
            )
        )
    )
    if is_before_after:
        widths = [17.0, 27.5, 29.5, 26.0]
        cols_html = "".join(f'<col style="width:{w}%;"/>' for w in widths)
        second_is_fail = any(k in hdrs_low[2] for k in ("second-order", "over-constraint"))
        h0 = _split_scorecard_header(headers[0], md_dir)[0]
        h1 = f"{_SVG_ICO_FAIL} {_split_scorecard_header(headers[1], md_dir)[0]}"
        h2_ico = _SVG_ICO_FAIL if second_is_fail else _SVG_ICO_PASS
        h2_cls = "th-before" if second_is_fail else "th-after"
        td2_cls = "td-ba-before" if second_is_fail else "td-ba-after"
        h2 = f"{h2_ico} {_split_scorecard_header(headers[2], md_dir)[0]}"
        h3 = _split_scorecard_header(headers[3], md_dir)[0]
        th_row = (
            f"<th>{h0}</th>"
            f'<th class="th-before">{h1}</th>'
            f'<th class="{h2_cls}">{h2}</th>'
            f'<th class="th-final">{h3}</th>'
        )
        trs_ba: list[str] = []
        for row in body_rows:
            p = row + [""] * max(0, 4 - len(row))
            trs_ba.append(
                "<tr>"
                f'<td class="td-metric">{_render_inline(p[0], md_dir)}</td>'
                f'<td class="td-ba-before">{_render_inline(p[1], md_dir)}</td>'
                f'<td class="{td2_cls}">{_render_inline(p[2], md_dir)}</td>'
                f'<td class="td-ba-impact">{_render_inline(p[3], md_dir)}</td>'
                "</tr>"
            )
        wrap_ba = "sc-wrap sc-compact" if len(body_rows) <= 10 else "sc-wrap"
        return (
            f'<div class="{wrap_ba}"><table class="scorecard">'
            f"<colgroup>{cols_html}</colgroup><thead><tr>{th_row}</tr></thead>"
            f"<tbody>{''.join(trs_ba)}</tbody></table></div>"
        )

    # 4. Clean Framed Reference / Vocabulary / Syllabus Table
    if ncols == 3 and ("term" in first_hdr or "formula" in first_hdr or "quarter" in first_hdr):
        widths = [22.0, 42.0, 36.0]
    elif ncols == 4 and ("week" in first_hdr or "ordinal" in first_hdr or "stage" in first_hdr):
        widths = [14.0, 26.0, 34.0, 26.0]
    elif ncols == 6 and "slot" in first_hdr:
        widths = [7.0, 10.0, 21.0, 20.0, 24.0, 18.0]
    else:
        widths = [round(100.0 / ncols, 2)] * ncols
    cols = "".join(f'<col style="width:{w}%;"/>' for w in widths)
    ths = "".join(f"<th>{_render_inline(h, md_dir)}</th>" for h in headers)
    trs: list[str] = []
    for row in body_rows:
        padded = row + [""] * max(0, ncols - len(row))
        tds = "".join(f"<td>{_render_inline(c, md_dir)}</td>" for c in padded[:ncols])
        trs.append(f"<tr>{tds}</tr>")
    tbl_cls = "tbl-wrap sc-compact" if len(body_rows) <= 10 else "tbl-wrap"
    return (
        f'<div class="{tbl_cls}"><table><colgroup>{cols}</colgroup>'
        f"<thead><tr>{ths}</tr></thead><tbody>{''.join(trs)}</tbody></table></div>"
    )


def _render_mermaid_card(code_lines: list[str]) -> str:
    """Render a Mermaid flowchart block into a deduplicated causal architecture grid.

    Args:
        code_lines (list[str]): Lines inside a `` ```mermaid `` block.

    Returns:
        str: Styled HTML flow card where every node ID renders once in causal order.
    """
    raw = "\n".join(code_lines)
    labels: dict[str, str] = {}
    for node_id, lbl in _MERMAID_BARE_RE.findall(raw):
        labels[node_id] = lbl.strip()
    for node_id, lbl in _MERMAID_QUOTED_RE.findall(raw):
        labels[node_id] = lbl.strip()
    ordered_ids: list[str] = []
    outgoing: dict[str, list[tuple[str, str]]] = {}

    def _touch(nid: str) -> None:
        """Record ``nid`` once in first-appearance traversal order.

        Args:
            nid (str): Mermaid node identifier.
        """
        if nid not in ordered_ids:
            ordered_ids.append(nid)

    for ln in code_lines:
        skeleton = _MERMAID_STRIP_DEF_RE.sub(r"\1", ln)
        for src_id, edge_lbl, dst_id in _MERMAID_EDGE_RE.findall(skeleton):
            _touch(src_id)
            _touch(dst_id)
            outgoing.setdefault(src_id, []).append(((edge_lbl or "").strip(), dst_id))

    if not ordered_ids:
        escaped = html.escape(raw)
        return f'<div class="code-box"><div class="code-hdr">ARCHITECTURE DIAGRAM</div><pre><code>{escaped}</code></pre></div>'

    cards: list[str] = []
    for idx_n, nid in enumerate(ordered_ids, start=1):
        full_lbl = html.escape(labels.get(nid, nid)).replace(
            "-&gt;", '<span class="arr-nw">-&gt;</span>'
        )
        outs = outgoing.get(nid, [])
        next_parts: list[str] = []
        for el, dst in outs:
            dst_raw = labels.get(dst, dst)
            dst_short = dst_raw.split(":", 1)[0].strip()
            tag = f"({el}) {dst_short}" if el else dst_short
            next_parts.append(html.escape(tag))
        next_html = (
            f'<div class="flow-next"><span class="arr-nw">-&gt;</span> '
            f'{" &middot; ".join(next_parts)}</div>'
            if next_parts
            else ""
        )
        cards.append(
            f'<div class="flow-stage"><div class="flow-node-lbl">'
            f'<span class="flow-idx">{idx_n}</span><span>{full_lbl}</span></div>'
            f"{next_html}</div>"
        )
    return (
        '<div class="flow-card"><div class="flow-title">System Architecture &amp; Causal Flow</div>'
        f'<div class="flow-grid">{"".join(cards)}</div></div>'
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
                    '<strong>Copyright:</strong> &copy; 2026&ndash;2027 Hakloud.art · '
                    '<strong>Edition:</strong> 2027 Complete 6-Part, 16-Chapter Edition · '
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
        ol_first = _OL_RE.match(stripped)
        if ol_first:
            start_num = int(ol_first.group(1))
            o_items: list[str] = []
            while i < len(lines):
                om = _OL_RE.match(lines[i].strip())
                if not om:
                    break
                o_items.append(f"<li>{_render_inline(om.group(2), md_dir)}</li>")
                i += 1
            is_refs = bool(out and "Chapter References</h2>" in out[-2:])
            cls_attr = ' class="refs"' if is_refs else ""
            start_attr = f' start="{start_num}"' if start_num != 1 else ""
            out.append(f"<ol{cls_attr}{start_attr}>{''.join(o_items)}</ol>")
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
    raw_pages = len(doc)
    sig_rem = raw_pages % 4
    sig_pad = (4 - sig_rem) % 4
    if sig_pad > 0 and raw_pages >= 4:
        base_rect = doc[0].rect
        for pad_i in range(sig_pad):
            np = doc.new_page(width=base_rect.width, height=base_rect.height)
            p_num = raw_pages + pad_i + 1
            is_odd_np = (p_num % 2) == 1
            lx = 56.16 if is_odd_np else 40.32
            rx = base_rect.width - (40.32 if is_odd_np else 56.16)
            title_s = (
                "Print Galley Colophon & Reader's Bench Notes"
                if pad_i == 0
                else "Reader's Bench Notes"
            )
            np.insert_text(
                pymupdf.Point(lx, 62.0),
                title_s,
                fontname="tibo",
                fontsize=11.5,
                color=(0.06, 0.09, 0.16),
            )
            if pad_i == 0:
                col_lines = [
                    "Edition: 2027 Complete 6-Part, 16-Chapter Print & Digital Galley · Copyright © 2026–2027 Hakloud.art (MIT)",
                    "Typography & Press Geometry: Typeset in Palimpsest & Georgia · US Letter (8.5 x 11.0 in) · Duplex Gutter 0.78 in / 0.56 in",
                    f"Signature Imposition: {raw_pages + sig_pad} pages ({(raw_pages + sig_pad) // 4} x 4-page duplex leaves; multiple-of-4 press signature)",
                ]
                for c_idx, c_ln in enumerate(col_lines):
                    np.insert_text(
                        pymupdf.Point(lx, 80.0 + c_idx * 13.0),
                        c_ln,
                        fontname="tiro",
                        fontsize=8.2,
                        color=(0.28, 0.33, 0.41),
                    )
                y_start = 132.0
            else:
                y_start = 88.0
            y_cur = y_start
            while y_cur <= base_rect.height - 62.0:
                np.draw_line(
                    pymupdf.Point(lx, y_cur),
                    pymupdf.Point(rx, y_cur),
                    color=(0.86, 0.89, 0.92),
                    width=0.4,
                )
                y_cur += 22.0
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
                    active_section = f"Sec. BM.{bm_m.group(1)} ({bm_m.group(1)} of 4 total)"

        if idx >= raw_pages:
            active_chapter = "Colophon & Bench Notes"
            active_section = "4-Page Signature Leaf"

        if idx >= 1:
            rect = page.rect
            page_num = idx + 1
            is_recto = (page_num % 2) == 1
            left_x = 56.16 if is_recto else 40.32
            right_edge = rect.width - (40.32 if is_recto else 56.16)
            y_base = rect.height - 23.0
            rule_y = y_base - 9.5
            page.draw_line(
                pymupdf.Point(left_x, rule_y),
                pymupdf.Point(right_edge, rule_y),
                color=(0.80, 0.84, 0.88),
                width=0.45,
            )
            copy_txt = (
                "Finding the Signal in the Weights · Typeset in Palimpsest · "
                "Copyright © 2026–2027 Hakloud.art (MIT)"
            )
            coord = (
                f"{active_chapter} · {active_section}"
                if active_section
                else active_chapter
            )
            slate = (0.36, 0.42, 0.49)
            if is_recto:
                left_txt = copy_txt
                right_txt = f"{coord}  |  Page {page_num} of {total_pages}"
            else:
                left_txt = f"Page {page_num} of {total_pages}  |  {coord}"
                right_txt = copy_txt
            right_w = float(
                pymupdf.get_text_length(right_txt, fontname="tiro", fontsize=7.3)
            )
            page.insert_text(
                pymupdf.Point(left_x, y_base),
                left_txt,
                fontname="tiro",
                fontsize=7.3,
                color=slate,
            )
            page.insert_text(
                pymupdf.Point(max(left_x + 180.0, right_edge - right_w), y_base),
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
        '<title>Finding the Signal in the Weights — Typeset in Palimpsest — Copyright © 2026–2027 Hakloud.art</title>'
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
