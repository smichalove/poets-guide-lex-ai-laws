#!/usr/bin/env python3
# Copyright (c) 2026 Steven Michalove
# SPDX-License-Identifier: MIT OR Apache-2.0
# Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""Compile the Complete Edition Markdown textbook into a print-ready PDF galley.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0

Renders *Finding the Signal in the Weights* (Front Matter, Chapters 1-16, and
Back Matter) with clickable internal TOC anchors, chapter page breaks, styled
Python lab boxes, visual flowchart cards for Mermaid blocks, color-coded
teaching callouts, fixed-layout zebra tables, and 2x-DPI vector/PNG figures
via headless Chrome.
"""

from __future__ import annotations

import argparse
import html
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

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
            gh = f"https://github.com/smichalove/poets-guide-lex-ai-laws/blob/research/{rel}{frag}"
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

    work = _LINK_RE.sub(_sub_link, text)
    work = _CODE_RE.sub(_sub_code, work)
    work = html.escape(work)
    work = _BOLD_RE.sub(r"<strong>\1</strong>", work)
    work = _ITALIC_RE.sub(r"<em>\1</em>", work)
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
            if not seen_hero:
                seen_hero = True
                out.append(
                    f'<div class="hero" id="{slug}">'
                    '<div class="hero-kicker">Computer Science, AI Systems &amp; Agent Curriculum · Clean Unicode Serif Edition (Georgia / Liberation Serif)</div>'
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
                ls = lines[i].lstrip()
                u_items.append(f"<li>{_render_inline(ls[2:], md_dir)}</li>")
                i += 1
            out.append(f"<ul>{''.join(u_items)}</ul>")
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


def compile_textbook_pdf(md_path: Path, pdf_path: Path) -> None:
    """Compile the Complete Edition Markdown textbook to a print-ready PDF.

    Args:
        md_path (Path): Source Complete Edition Markdown path.
        pdf_path (Path): Destination PDF path.
    """
    css_text = _CSS_PATH.read_text(encoding="utf-8")
    body_html = textbook_markdown_to_html(md_path.read_text(encoding="utf-8"), md_path.parent)
    doc = (
        '<!doctype html><html><head><meta charset="utf-8"/>'
        '<title>Finding the Signal in the Weights — Copyright © 2026 Hakloud.art</title>'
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


def main(argv: list[str] | None = None) -> int:
    """Parse CLI arguments and compile the Complete Edition textbook to PDF.

    Args:
        argv (list[str] | None): Optional CLI argument list.

    Returns:
        int: Process exit code ``0`` on success.
    """
    parser = argparse.ArgumentParser(description="Compile textbook Markdown to PDF galley.")
    parser.add_argument("--input", type=Path, default=_DEFAULT_MD, help="Source Markdown path.")
    parser.add_argument("--output", type=Path, required=True, help="Destination PDF path.")
    args = parser.parse_args(argv)
    compile_textbook_pdf(args.input.resolve(), args.output.resolve())
    print(f"TEXTBOOK_GALLEY_BUILT: {args.output} ({args.output.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
