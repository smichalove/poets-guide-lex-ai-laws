#!/usr/bin/env python3
"""Compile Markdown teaching lab notes and embedded PNG figures into a PDF monograph.

Converts Markdown prose, color-coded inline teaching callout boxes (Plain-English
Concept, Worked Example, Common Mistake / Watch Out, Author's Note, Disclaimer),
navy-header zebra tables, FAQ cards, lists, links, and ``![caption](path)``
figures into a publication-grade HTML5 document styled after the LEX Teaching
Paper monograph (clean CID TrueType Georgia/Liberation Serif with zero Type-3
glyph splitting) and compiles via headless Chrome.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import argparse
import base64
import html
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

_CSS_PATH = (
    Path(__file__).resolve().parent.parent
    / "assets"
    / "templates"
    / "v4_labnotes_dashboards"
    / "palimpsest_labnotes.css"
)
_CHROME_CANDIDATES = ("google-chrome", "chromium", "chromium-browser")
_IMG_RE = re.compile(r"^!\[(.*?)\]\(([^)]+)\)\s*$")
_LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^)]+)\)")
_CODE_RE = re.compile(r"`([^`]+)`")
_BOLD_RE = re.compile(r"\*\*([^*]+)\*\*")
_ITALIC_RE = re.compile(r"(?<!\*)\*([^*]+)\*(?!\*)")
_OL_RE = re.compile(r"^\d+\.\s+(.*)$")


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


def _render_inline(text: str) -> str:
    """Convert inline Markdown spans (links, code, bold, italic) to safe HTML.

    Args:
        text (str): Raw inline Markdown text.

    Returns:
        str: Escaped HTML fragment with inline markup rendered.
    """
    tokens: list[str] = []

    def _stash(fragment: str) -> str:
        """Store an already-rendered HTML fragment and return a sentinel token.

        Args:
            fragment (str): Safe HTML fragment to protect from escaping.

        Returns:
            str: Unique placeholder token.
        """
        idx = len(tokens)
        tokens.append(fragment)
        return f"\x00TOK{idx}\x00"

    def _sub_link(m: re.Match[str]) -> str:
        """Render a Markdown hyperlink match into an HTML anchor tag.

        Args:
            m (re.Match[str]): Regex match containing link label and URL.

        Returns:
            str: Placeholder token for the rendered ``<a>`` element.
        """
        lbl = _render_inline(m.group(1))
        url = html.escape(m.group(2), quote=True)
        return _stash(f'<a href="{url}">{lbl}</a>')

    def _sub_code(m: re.Match[str]) -> str:
        """Render an inline code span match into an HTML ``<code>`` tag.

        Args:
            m (re.Match[str]): Regex match containing literal code text.

        Returns:
            str: Placeholder token for the rendered ``<code>`` element.
        """
        esc_c = html.escape(m.group(1)).replace(
            "-&gt;", '<span class="arr-nw">-&gt;</span>'
        )
        return _stash(f"<code>{esc_c}</code>")

    work = _LINK_RE.sub(_sub_link, text)
    work = _CODE_RE.sub(_sub_code, work)
    work = html.escape(work)
    work = work.replace("-&gt;", '<span class="arr-nw">-&gt;</span>')
    work = _BOLD_RE.sub(r"<strong>\1</strong>", work)
    work = _ITALIC_RE.sub(r"<em>\1</em>", work)
    for idx, frag in enumerate(tokens):
        work = work.replace(f"\x00TOK{idx}\x00", frag)
    return work


def _colgroup_for_headers(headers: list[str]) -> str:
    """Compute tuned column widths preventing narrow wrapping in dense tables.

    Args:
        headers (list[str]): Header text labels for one Markdown table.

    Returns:
        str: HTML ``<colgroup>...</colgroup>`` declaration.
    """
    n = len(headers)
    joined = " ".join(headers).lower()
    widths: list[float]
    if n == 6 and "silicon family" in joined:
        widths = [24.0, 11.0, 7.0, 8.0, 25.0, 25.0]
    elif n == 9 and "v4 regime" in joined:
        widths = [12.0, 9.5, 6.5, 11.0, 9.5, 10.5, 14.5, 11.0, 15.5]
    elif n == 8 and "model & architecture" in joined:
        widths = [14.5, 12.0, 9.5, 11.5, 10.5, 13.0, 16.0, 13.0]
    elif n == 5 and "predictor" in joined:
        widths = [26.0, 15.0, 7.0, 10.0, 42.0]
    elif n == 7 and "control accuracy" in joined:
        widths = [17.0, 12.0, 11.0, 11.0, 10.0, 19.0, 20.0]
    elif n == 8 and "repository" in joined:
        widths = [6.5, 20.0, 9.0, 7.0, 12.0, 21.5, 13.0, 11.0]
    elif n == 6 and "cohort" in joined and "merged" in joined:
        widths = [16.0, 6.0, 6.0, 8.5, 8.0, 55.5]
    elif n == 6 and "overlap cohort" in joined:
        widths = [25.0, 12.0, 6.5, 16.5, 19.0, 21.0]
    elif n == 2 and "before" in joined and "after" in joined:
        widths = [50.0, 50.0]
    elif n == 3 and "term" in joined:
        widths = [20.0, 45.0, 35.0]
    elif n == 3 and "work in series" in joined:
        widths = [19.0, 52.0, 29.0]
    elif n == 6 and "prompt cohort" in joined and "gemini bpe" in joined:
        widths = [20.0, 5.0, 18.0, 19.0, 19.0, 19.0]
    elif n == 7 and "cache read" in joined and "cache write" in joined:
        widths = [29.0, 11.0, 11.0, 12.0, 9.0, 15.0, 13.0]
    elif n == 7 and "uncached" in joined and "h = 50%" in joined:
        widths = [18.0, 22.0, 16.0, 11.0, 11.0, 11.0, 11.0]
    elif n == 6 and "cache hit h" in joined and "1.25xw" in joined:
        widths = [9.0, 19.0, 20.0, 20.0, 16.0, 16.0]
    elif n == 7 and "dc kwh" in joined and "cloud tier" in joined:
        widths = [22.0, 10.0, 16.0, 13.0, 13.0, 13.0, 13.0]
    else:
        eq = round(100.0 / max(1, n), 2)
        widths = [eq] * n
    cols = "".join(f'<col style="width:{w}%;"/>' for w in widths)
    return f"<colgroup>{cols}</colgroup>"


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
_HDR_SUB_RE = re.compile(r"^(.*?)\s*\(([^()]+)\)\s*$")


def _split_labnotes_header(raw_hdr: str) -> tuple[str, bool]:
    """Render a two-tier scorecard column header and detect winner highlighting.

    Args:
        raw_hdr (str): Raw Markdown header cell text.

    Returns:
        tuple[str, bool]: ``(rendered_th_html, is_winner_column)``.
    """
    clean = raw_hdr.strip()
    is_win = False
    if _WIN_PREFIX_RE.match(clean):
        is_win = True
        clean = _WIN_PREFIX_RE.sub("", clean).strip()
    unbold = re.sub(r"^\*\*(.+)\*\*$", r"\1", clean).strip()
    if " // " in unbold:
        main_p, sub_p = unbold.split(" // ", 1)
        return (
            f'{_render_inline(main_p.strip())}<span class="th-sub">'
            f"{_render_inline(sub_p.strip())}</span>",
            is_win,
        )
    hm = _HDR_SUB_RE.match(unbold)
    if hm:
        return (
            f'{_render_inline(hm.group(1).strip())}<span class="th-sub">'
            f"{_render_inline(hm.group(2).strip())}</span>",
            is_win,
        )
    return _render_inline(unbold), is_win


def _render_labnotes_sc_cell(
    raw_cell: str,
    col_idx: int,
    is_win_col: bool,
    is_target_col: bool,
) -> str:
    """Render a single ``<td>`` inside a lab notes ``Target-Based Scorecard``.

    Args:
        raw_cell (str): Raw Markdown cell text.
        col_idx (int): Zero-based column index.
        is_win_col (bool): Whether this column is highlighted as the winning arm.
        is_target_col (bool): Whether this column is a ``Target Goal`` column.

    Returns:
        str: Styled ``<td>...</td>`` HTML fragment.
    """
    if col_idx == 0:
        return f'<td class="td-metric">{_render_inline(raw_cell)}</td>'
    m = _SC_CELL_RE.match(raw_cell.strip())
    if m:
        kind = m.group(1).upper()
        dir_code = (m.group(2) or "").upper()
        val_raw = m.group(3).strip()
        sub_raw = m.group(4).strip()
        dir_svg = _DIR_SVGS.get(dir_code, "")
        val_html = html.escape(val_raw.strip("`"))
        sub_html = _render_inline(sub_raw) if sub_raw else ""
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
        sub_safe = sub_html.replace("-&gt;", arr_nw) if sub_raw else ""
        s_span = f'<span class="sc-sub">{sub_safe}</span>' if sub_safe else ""
        return (
            f'<td class="{td_cls}"><div class="sc-cell">'
            f'<span class="sc-pill sc-pill-{state}">{v_svg}<span>{val_html}</span>{d_span}</span>'
            f"{s_span}</div></td>"
        )
    if is_target_col:
        return f'<td class="td-target">{_render_inline(raw_cell)}</td>'
    if is_win_col:
        return f'<td class="td-win">{_render_inline(raw_cell)}</td>'
    return f'<td class="td-p">{_render_inline(raw_cell)}</td>'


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


def _render_table(lines: list[str]) -> str:
    """Convert a Markdown pipe table block into a Target-Based Scorecard or framed table.

    Args:
        lines (list[str]): Consecutive Markdown table lines starting at header.

    Returns:
        str: Rendered HTML card wrapping ``<table>...</table>``.
    """
    rows = [_split_md_table_row(ln) for ln in lines]
    headers = rows[0]
    body_rows = rows[2:]
    ncols = max(1, len(headers))
    hdrs_low = [h.lower() for h in headers]
    cg = _colgroup_for_headers(headers)

    has_sc = any(
        _SC_CELL_RE.match(cell.strip()) is not None
        for r in body_rows
        for cell in r[:ncols]
    ) or any("target" in h for h in hdrs_low[1:3])

    if has_sc:
        has_tgt_col = ncols >= 3 and "target" in hdrs_low[1]
        if has_tgt_col:
            mw = 18.0 if ncols <= 6 else 16.0
            tw = 13.0 if ncols <= 6 else 11.5
            ew = round((100.0 - mw - tw) / max(1, ncols - 2), 2)
            cols_s = "".join(f'<col style="width:{w}%;"/>' for w in ([mw, tw] + [ew] * (ncols - 2)))
            cg = f"<colgroup>{cols_s}</colgroup>"
        th_parts: list[str] = []
        win_cols: list[bool] = []
        for idx, h in enumerate(headers):
            h_html, is_win = _split_labnotes_header(h)
            if idx == 0:
                is_win = False
            win_cols.append(is_win)
            cls_attr = ' class="th-final"' if is_win else ""
            th_parts.append(f"<th{cls_attr}>{h_html}</th>")
        tr_parts: list[str] = []
        for row in body_rows:
            padded = row + [""] * max(0, ncols - len(row))
            tds = "".join(
                _render_labnotes_sc_cell(
                    c,
                    c_idx,
                    win_cols[c_idx],
                    has_tgt_col and c_idx == 1,
                )
                for c_idx, c in enumerate(padded[:ncols])
            )
            tr_parts.append(f"<tr>{tds}</tr>")
        legend = (
            '<div class="sc-legend">'
            "<span><strong>Target-Based Scorecard</strong> &middot; Arrows indicate direction vs. baseline</span>"
            '<span class="sc-legend-items">'
            f'<span class="sc-key">{_SVG_ICO_PASS}<span>Target Met</span></span>'
            f'<span class="sc-key">{_SVG_ICO_DRIFT}<span>Partial / Drift</span></span>'
            f'<span class="sc-key">{_SVG_ICO_FAIL}<span>Defect / Regression</span></span>'
            "</span></div>"
        )
        legend_tr = f'<tr><th colspan="{ncols}" class="th-legend">{legend}</th></tr>'
        wrap_cls = "sc-wrap sc-compact" if len(body_rows) <= 8 else "sc-wrap"
        return (
            f'<div class="{wrap_cls}"><table class="scorecard">{cg}'
            f"<thead>{legend_tr}<tr>{''.join(th_parts)}</tr></thead>"
            f"<tbody>{''.join(tr_parts)}</tbody></table></div>"
        )

    if ncols == 2 and "before" in hdrs_low[0] and "after" in hdrs_low[1]:
        h0 = f"{_SVG_ICO_FAIL} {_split_labnotes_header(headers[0])[0]}"
        h1 = f"{_SVG_ICO_PASS} {_split_labnotes_header(headers[1])[0]}"
        trs_ba = [
            f'<tr><td class="td-ba-before">{_render_inline((r + ["", ""])[0])}</td>'
            f'<td class="td-ba-after">{_render_inline((r + ["", ""])[1])}</td></tr>'
            for r in body_rows
        ]
        return (
            f'<div class="sc-wrap"><table class="scorecard">{cg}'
            f'<thead><tr><th class="th-before">{h0}</th><th class="th-after">{h1}</th></tr></thead>'
            f"<tbody>{''.join(trs_ba)}</tbody></table></div>"
        )

    th = "".join(f"<th>{_render_inline(h)}</th>" for h in headers)
    trs = []
    for row in body_rows:
        padded = row + [""] * max(0, len(headers) - len(row))
        tds = "".join(f"<td>{_render_inline(c)}</td>" for c in padded[: len(headers)])
        trs.append(f"<tr>{tds}</tr>")
    return f'<div class="tbl-wrap"><table>{cg}<thead><tr>{th}</tr></thead><tbody>{"".join(trs)}</tbody></table></div>'


def _render_figure(caption: str, rel_src: str, md_dir: Path) -> str:
    """Embed a Markdown image as a base64-inlined archival ``<figure>`` block.

    Args:
        caption (str): Figure caption text from Markdown alt attribute.
        rel_src (str): Relative image path resolved against ``md_dir``.
        md_dir (Path): Directory containing the source Markdown file.

    Returns:
        str: Rendered ``<figure>...</figure>`` HTML string.

    Raises:
        FileNotFoundError: If the referenced image file does not exist.
    """
    img_path = (md_dir / rel_src).resolve()
    if not img_path.is_file():
        raise FileNotFoundError(f"Missing referenced labnotes figure: {img_path}")
    mime = "image/jpeg" if img_path.suffix.lower() in (".jpg", ".jpeg") else "image/png"
    b64 = base64.b64encode(img_path.read_bytes()).decode("ascii")
    return (
        '<figure class="lab-fig">'
        f'<img src="data:{mime};base64,{b64}" alt="{html.escape(caption, quote=True)}"/>'
        f"<figcaption>{_render_inline(caption)}</figcaption></figure>"
    )


def _render_blockquote(q_lines: list[str]) -> str:
    """Classify and render a Markdown blockquote into a color-coded teaching callout.

    Args:
        q_lines (list[str]): Consecutive lines stripped of leading ``> `` markers.

    Returns:
        str: Styled HTML callout box (concept, example, trap, author, or disclaimer).
    """
    joined = "<br/>".join(_render_inline(ln) for ln in q_lines if ln.strip())
    first = q_lines[0].lower() if q_lines else ""
    if "plain-english" in first or "how to read" in first or "concept:" in first:
        cls = "box-concept"
    elif "worked example" in first or "why it matters" in first or "analogy:" in first:
        cls = "box-example"
    elif "watch out" in first or "common mistake" in first or "trap:" in first:
        cls = "box-trap"
    elif "author's note" in first:
        cls = "box-author"
    elif "faq:" in first or first.startswith("**q"):
        return f'<div class="faq-card">{joined}</div>'
    else:
        cls = "box-disclaimer"
    return f'<blockquote class="{cls}">{joined}</blockquote>'


def markdown_to_html(md_text: str, md_dir: Path) -> str:
    """Convert teaching lab notes Markdown into structured monograph HTML.

    Args:
        md_text (str): Full UTF-8 Markdown document text.
        md_dir (Path): Parent directory of the Markdown file for image resolution.

    Returns:
        str: Rendered inner ``<body>`` HTML string.
    """
    cleaned = re.sub(r"<!--.*?-->", "", md_text, flags=re.S)
    lines = cleaned.splitlines()
    out: list[str] = []
    i = 0
    seen_title = False
    while i < len(lines):
        stripped = lines[i].strip()
        if not stripped:
            i += 1
            continue
        if stripped == "---":
            out.append("<hr/>")
            i += 1
            continue
        img_m = _IMG_RE.match(stripped)
        if img_m:
            out.append(_render_figure(img_m.group(1), img_m.group(2), md_dir))
            i += 1
            continue
        if stripped.startswith("# "):
            title_txt = _render_inline(stripped[2:].strip())
            if not seen_title:
                seen_title = True
                i += 1
                meta_lines: list[str] = []
                while i < len(lines) and (not lines[i].strip() or lines[i].strip().startswith("**Author:") or lines[i].strip().startswith("**License:") or lines[i].strip().startswith("**Repository:")):
                    if lines[i].strip():
                        meta_lines.append(_render_inline(lines[i].strip()))
                    i += 1
                meta_html = "<br/>".join(meta_lines)
                out.append(
                    '<div class="hero">'
                    '<div class="hero-kicker">LEX Prompting · Empirical Teaching Paper &amp; Bare-Metal Field Guide</div>'
                    f"<h1>{title_txt}</h1>"
                    f'<div class="hero-meta">{meta_html}</div></div>'
                )
                continue
            out.append(f'<h1 class="mod-head">{title_txt}</h1>')
            i += 1
            continue
        if stripped.startswith("## "):
            out.append(f"<h2>{_render_inline(stripped[3:].strip())}</h2>")
            i += 1
            continue
        if stripped.startswith("### "):
            out.append(f"<h3>{_render_inline(stripped[4:].strip())}</h3>")
            i += 1
            continue
        if stripped.startswith("> "):
            q_lines: list[str] = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                q_lines.append(lines[i].strip().lstrip(">").strip())
                i += 1
            out.append(_render_blockquote(q_lines))
            continue
        if stripped.startswith("|") and i + 1 < len(lines) and "---" in lines[i + 1]:
            t_lines: list[str] = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                t_lines.append(lines[i])
                i += 1
            out.append(_render_table(t_lines))
            continue
        if stripped.startswith("- "):
            items: list[str] = []
            while i < len(lines) and lines[i].strip().startswith("- "):
                items.append(f"<li>{_render_inline(lines[i].strip()[2:])}</li>")
                i += 1
            out.append(f"<ul>{''.join(items)}</ul>")
            continue
        if _OL_RE.match(stripped):
            o_items: list[str] = []
            while i < len(lines):
                om = _OL_RE.match(lines[i].strip())
                if not om:
                    break
                o_items.append(f"<li>{_render_inline(om.group(1))}</li>")
                i += 1
            ol_cls = ' class="refs"' if out and out[-1] == "<h3>References</h3>" else ""
            out.append(f"<ol{ol_cls}>{''.join(o_items)}</ol>")
            continue
        p_lines: list[str] = []
        while i < len(lines):
            cur = lines[i].strip()
            if (
                not cur
                or cur == "---"
                or cur.startswith(("#", ">", "- ", "|", "!["))
                or _OL_RE.match(cur)
            ):
                break
            p_lines.append(cur)
            i += 1
        raw_p = " ".join(p_lines)
        rendered_p = "<br/>".join(_render_inline(pl) for pl in p_lines)
        if raw_p.startswith("**TL;DR:**"):
            out.append(f'<div class="tldr-sec">{rendered_p}</div>')
        elif raw_p.startswith("**Teaching Objective:**"):
            out.append(f'<div class="teach-obj">{rendered_p}</div>')
        else:
            out.append(f"<p>{rendered_p}</p>")
    return "\n".join(out)


def compile_labnotes_pdf(md_path: Path, pdf_path: Path) -> None:
    """Compile a lab notes Markdown file and its embedded figures to PDF.

    Args:
        md_path (Path): Source Markdown manuscript path.
        pdf_path (Path): Destination PDF path.
    """
    base_css = _CSS_PATH.read_text(encoding="utf-8")
    body_html = markdown_to_html(md_path.read_text(encoding="utf-8"), md_path.parent)
    doc = (
        '<!doctype html><html><head><meta charset="utf-8"/>'
        f"<style>{base_css}</style></head>"
        f"<body>{body_html}</body></html>"
    )
    chrome = _find_chrome()
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="lex_lab_pdf_", dir="/dev/shm") as td:
        html_file = Path(td) / "labnotes.html"
        html_file.write_text(doc, encoding="utf-8")
        subprocess.run(
            [
                chrome,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--no-pdf-header-footer",
                f"--print-to-pdf={pdf_path}",
                f"file://{html_file}",
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint compiling Markdown teaching lab notes to PDF.

    Args:
        argv (list[str] | None): Optional CLI argument vector.

    Returns:
        int: Process exit code ``0`` upon successful compilation.
    """
    parser = argparse.ArgumentParser(description="Compile teaching lab notes Markdown to PDF.")
    parser.add_argument("--input", type=Path, required=True, help="Source Markdown file.")
    parser.add_argument("--output", type=Path, required=True, help="Destination PDF file.")
    args = parser.parse_args(argv)
    compile_labnotes_pdf(args.input, args.output)
    print(f"TEACHING_PDF_BUILT: {args.output} ({args.output.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
