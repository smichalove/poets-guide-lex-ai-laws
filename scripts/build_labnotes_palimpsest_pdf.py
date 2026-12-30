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
        return _stash(f"<code>{html.escape(m.group(1))}</code>")

    work = _LINK_RE.sub(_sub_link, text)
    work = _CODE_RE.sub(_sub_code, work)
    work = html.escape(work)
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


def _render_table(lines: list[str]) -> str:
    """Convert a Markdown pipe table block into a fixed-layout HTML table.

    Args:
        lines (list[str]): Consecutive Markdown table lines starting at header.

    Returns:
        str: Rendered ``<table>...</table>`` HTML string.
    """
    rows = [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in lines]
    headers = rows[0]
    body_rows = rows[2:]
    cg = _colgroup_for_headers(headers)
    th = "".join(f"<th>{_render_inline(h)}</th>" for h in headers)
    trs = []
    for row in body_rows:
        padded = row + [""] * max(0, len(headers) - len(row))
        tds = "".join(f"<td>{_render_inline(c)}</td>" for c in padded[: len(headers)])
        trs.append(f"<tr>{tds}</tr>")
    return f"<table>{cg}<thead><tr>{th}</tr></thead><tbody>{''.join(trs)}</tbody></table>"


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
    with tempfile.TemporaryDirectory(prefix="lex_lab_pdf_") as td:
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
