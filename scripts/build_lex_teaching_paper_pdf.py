#!/usr/bin/env python3
"""Build a publication-grade academic teaching paper PDF on LEX Prompting Pub/Sub.

Produces a multi-page teaching monograph with three vector SVG figures, formal
mathematical derivations, exact statistical significance tests, bare-metal CUDA
energy telemetry, postulate-to-observation proofs, and peer-reviewed references
by loading external HTML/CSS and SVG templates from
``assets/templates/lex_teaching_paper/``. Strictly sanitized for public
distribution (no local hostnames, IPs, or personal OS paths).

Usage:
    python3 scripts/build_lex_teaching_paper_pdf.py [--out path/to/output.pdf]

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import argparse
import html as htmllib
import shutil
import subprocess
import tempfile
from pathlib import Path

PALIMPSEST_RANGE = (
    "U+0020-0022, U+0024, U+0027-0029, U+002C-002E, U+0030-003B, U+003F, "
    "U+0041-005A, U+0061-007A, U+00A0, U+2013-2014, U+2018-2019, U+201C-201D"
)

TEMPLATE_DIR = (
    Path(__file__).resolve().parent.parent
    / "assets"
    / "templates"
    / "lex_teaching_paper"
)

DIFY_CONTROL_EXCERPT = (
    "You are an expert Python programmer. Please write a Python function that "
    "fulfills the following instruction.\n\n"
    "Instruction:\n{{INSTRUCTION}}\n\n"
    "Code Example:\n{{CODE_EXAMPLE}}\n\n"
    "Requirements:\n"
    "1. Follow Python best practices, including clear variable names and type hints.\n"
    "2. Include error handling and docstrings.\n"
    "3. Output only valid Python code inside a markdown code block without extra prose."
)

DIFY_LEX_EXCERPT = (
    "Generate strict, idiomatic Python implementing {{INSTRUCTION}} matching the "
    "structure of {{CODE_EXAMPLE}}.\n"
    "Constraints:\n"
    "- Enforce type hints, explicit error handling, and concise docstrings.\n"
    "- Emit ONLY valid Python inside a single fenced code block; zero commentary."
)


def _load_template_asset(filename: str) -> str:
    """Read a UTF-8 HTML or SVG template asset from ``TEMPLATE_DIR``.

    Args:
        filename (str): Relative filename located inside ``TEMPLATE_DIR``.

    Returns:
        str: Raw UTF-8 text contents of the requested template asset.

    Raises:
        FileNotFoundError: If the target asset file does not exist.
    """
    asset_path = TEMPLATE_DIR / filename
    if not asset_path.is_file():
        raise FileNotFoundError(f"Missing teaching paper template asset: {asset_path}")
    return asset_path.read_text(encoding="utf-8")


def _render_template(template: str, substitutions: dict[str, str]) -> str:
    """Substitute sentinel placeholders in an HTML document template fail-closed.

    Args:
        template (str): Raw HTML template containing explicit sentinel markers.
        substitutions (dict[str, str]): Mapping from exact sentinel marker
            strings to replacement HTML, CSS, SVG, or formatted scalar values.

    Returns:
        str: Rendered HTML document with all sentinel markers substituted.

    Raises:
        KeyError: If any expected sentinel marker is missing from ``template``.
    """
    rendered = template
    for marker, replacement in substitutions.items():
        if marker not in rendered:
            raise KeyError(f"Expected template placeholder missing: {marker}")
        rendered = rendered.replace(marker, replacement)
    return rendered


def find_palimpsest_fonts() -> tuple[Path | None, Path | None]:
    """Locate optional local Palimpsest OTF fonts in user font directories.

    Returns:
        tuple[Path | None, Path | None]: Pair of ``(regular_path, press_path)``
        when both ``Palimpsest-Regular.otf`` and ``Palimpsest-Press.otf`` exist
        in the same search directory, otherwise ``(None, None)``.
    """
    candidates = [
        Path.home() / ".local/share/fonts",
        Path.home() / "Library/Fonts",
    ]
    for base in candidates:
        reg = base / "Palimpsest-Regular.otf"
        press = base / "Palimpsest-Press.otf"
        if reg.exists() and press.exists():
            return reg, press
    return None, None


def find_chrome() -> str:
    """Locate a headless-capable Chrome or Chromium executable on ``PATH``.

    Returns:
        str: Resolved executable path for Chrome or Chromium.

    Raises:
        FileNotFoundError: If no Chrome or Chromium binary is found on ``PATH``.
    """
    for candidate in ("google-chrome", "chromium", "chromium-browser", "/usr/bin/google-chrome"):
        found = shutil.which(candidate)
        if found:
            return found
    raise FileNotFoundError("Chrome/Chromium executable not found on PATH.")


def build_html(
    font_reg: Path | None,
    font_press: Path | None,
    dify_ctrl: str,
    dify_lex: str,
) -> str:
    """Construct complete publication-grade HTML for headless PDF compilation.

    Loads ``document.html`` and the three SVG figure assets from
    ``TEMPLATE_DIR``, computes exact two-sided McNemar binomial p-values, HTML-
    escapes the side-by-side Control vs. LEX prompt excerpts, and renders the
    final document using clean system TrueType serif fonts for reliable PDF text
    extraction.

    Args:
        font_reg (Path | None): Optional regular Palimpsest font path (retained
            for API compatibility; system CID TrueType serifs are used to avoid
            Type 3 glyph splitting).
        font_press (Path | None): Optional bold Palimpsest font path (retained
            for API compatibility).
        dify_ctrl (str): Verbatim uncompacted Control prompt excerpt.
        dify_lex (str): Verbatim LEX-compacted prompt excerpt.

    Returns:
        str: Complete UTF-8 HTML document ready for headless Chrome PDF export.
    """
    # Use clean CID TrueType system serifs so PDF viewers preserve exact word copy-paste
    # without Type 3 custom glyph splitting (e.g. broken 'o' runs on macOS Preview).
    _ = (font_reg, font_press)
    font_css = ""
    p_law = 2.0 * (0.5 ** 314)
    p_adj = 2.0 * (0.5 ** 331)
    ctrl_esc = htmllib.escape(dify_ctrl.strip())
    lex_esc = htmllib.escape(dify_lex.strip())

    document_template = _load_template_asset("document.html")
    svg_traffic_and_map = _load_template_asset("fig1_traffic_and_map.svg")
    svg_layers_pubsub = _load_template_asset("fig2_layers_pubsub.svg")
    svg_joules_chart = _load_template_asset("fig3_joules_chart.svg")

    return _render_template(
        document_template,
        {
            "/* __FONT_CSS__ */": font_css,
            "__P_LAW__": f"{p_law:.2e}",
            "__P_ADJ__": f"{p_adj:.2e}",
            "<!-- __SVG_TRAFFIC_AND_MAP__ -->": f"\n{svg_traffic_and_map}",
            "<!-- __SVG_LAYERS_PUBSUB__ -->": f"\n{svg_layers_pubsub}",
            "<!-- __SVG_JOULES_CHART__ -->": f"\n{svg_joules_chart}",
            "__CTRL_ESC__": ctrl_esc,
            "__LEX_ESC__": lex_esc,
        },
    )


def main(argv: list[str] | None = None) -> int:
    """Parse CLI arguments and compile the LEX Academic Teaching Paper PDF.

    Args:
        argv (list[str] | None): Optional CLI argument vector; defaults to
            ``sys.argv[1:]`` when ``None``.

    Returns:
        int: Process exit code ``0`` upon successful PDF compilation.

    Raises:
        FileNotFoundError: If a required template asset or Chrome executable
            cannot be found.
        subprocess.CalledProcessError: If headless Chrome fails while rendering
            the PDF.
    """
    parser = argparse.ArgumentParser(description="Build LEX Academic Teaching Paper PDF.")
    parser.add_argument(
        "--out",
        type=Path,
        default=Path.cwd() / "LEX_Teaching_Paper_PubSub_20261227.pdf",
        help="Destination PDF output path.",
    )
    parser.add_argument(
        "--dify-ctrl-file",
        type=Path,
        default=None,
        help="Optional path to file containing verbatim Control prompt text.",
    )
    parser.add_argument(
        "--dify-lex-file",
        type=Path,
        default=None,
        help="Optional path to file containing verbatim LEX-compacted prompt text.",
    )
    args = parser.parse_args(argv)

    dify_ctrl = (
        args.dify_ctrl_file.read_text(encoding="utf-8")
        if args.dify_ctrl_file and args.dify_ctrl_file.is_file()
        else DIFY_CONTROL_EXCERPT
    )
    dify_lex = (
        args.dify_lex_file.read_text(encoding="utf-8")
        if args.dify_lex_file and args.dify_lex_file.is_file()
        else DIFY_LEX_EXCERPT
    )

    font_reg, font_press = find_palimpsest_fonts()
    html_str = build_html(font_reg, font_press, dify_ctrl, dify_lex)
    chrome = find_chrome()

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmpdir:
        html_path = Path(tmpdir) / "lex_teaching_paper.html"
        html_path.write_text(html_str, encoding="utf-8")
        subprocess.run(
            [
                chrome,
                "--headless",
                "--disable-gpu",
                "--no-sandbox",
                "--no-pdf-header-footer",
                f"--print-to-pdf={args.out}",
                str(html_path),
            ],
            check=True,
            capture_output=True,
        )
    print(f"PDF_COMPILED: {args.out} ({args.out.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
