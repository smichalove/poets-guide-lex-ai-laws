#!/usr/bin/env python3
"""Build the publication-grade AI Guardianship Declaration PDF supplement.

Compiles *AI Guardianship: A Declaration of Human Agency* with three embedded
SVG infographics and 31 academic references by loading external HTML/CSS and
SVG template assets from ``assets/templates/declaration_of_human_agency/`` and
rendering them to PDF via headless Chrome or Chromium.

Usage:
    python3 scripts/build_declaration_of_human_agency_pdf.py [--out path/to/output.pdf]

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import argparse
import os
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
    / "declaration_of_human_agency"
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
        raise FileNotFoundError(f"Missing Declaration template asset: {asset_path}")
    return asset_path.read_text(encoding="utf-8")


def _render_template(template: str, substitutions: dict[str, str]) -> str:
    """Substitute sentinel placeholders in an HTML document template fail-closed.

    Args:
        template (str): Raw HTML template containing explicit sentinel markers.
        substitutions (dict[str, str]): Mapping from exact sentinel marker
            strings to replacement HTML, CSS, or SVG fragments.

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
    """Locate optional local Palimpsest OTF fonts for serif typesetting.

    Searches standard user font directories for both ``Palimpsest-Regular.otf``
    and ``Palimpsest-Press.otf``, falling back to ``(None, None)`` so the
    stylesheet degrades cleanly to Georgia.

    Returns:
        tuple[Path | None, Path | None]: Pair of ``(regular_path, press_path)``
        when both OTF files exist in the same font directory, otherwise
        ``(None, None)``.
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


def build_html(font_reg: Path | None, font_press: Path | None) -> str:
    """Assemble the complete standalone HTML document from external templates.

    Loads ``document.html`` and the three SVG infographic files from
    ``TEMPLATE_DIR`` and injects optional ``@font-face`` rules for local
    Palimpsest OTF fonts when both paths are provided.

    Args:
        font_reg (Path | None): Optional path to ``Palimpsest-Regular.otf``.
        font_press (Path | None): Optional path to ``Palimpsest-Press.otf``.

    Returns:
        str: Complete UTF-8 HTML document ready for headless Chrome PDF export.
    """
    font_css = ""
    if font_reg and font_press:
        font_css = f"""
  @font-face {{
    font-family: 'Palimpsest';
    src: url('file://{font_reg}') format('opentype');
    font-weight: 400;
    font-style: normal;
    unicode-range: {PALIMPSEST_RANGE};
  }}
  @font-face {{
    font-family: 'Palimpsest';
    src: url('file://{font_press}') format('opentype');
    font-weight: 700;
    font-style: normal;
    unicode-range: {PALIMPSEST_RANGE};
  }}
"""
    document_template = _load_template_asset("document.html")
    svg_lattice = _load_template_asset("fig1_lex_lattice.svg")
    svg_mpa = _load_template_asset("fig2_mpa_gate.svg")
    svg_energy = _load_template_asset("fig3_energy.svg")
    return _render_template(
        document_template,
        {
            "/* __FONT_CSS__ */": font_css,
            "<!-- __SVG_LATTICE__ -->": f"\n{svg_lattice}",
            "<!-- __SVG_MPA__ -->": f"\n{svg_mpa}",
            "<!-- __SVG_TELEMETRY__ -->": f"\n{svg_energy}",
        },
    )


def find_chrome() -> str:
    """Locate a headless-capable Chrome or Chromium binary on ``PATH``.

    Returns:
        str: Resolved filesystem path to the first discovered Chrome or
        Chromium executable.

    Raises:
        FileNotFoundError: If no Chrome or Chromium executable is available.
    """
    for candidate in ("google-chrome", "chromium", "chromium-browser", "/usr/bin/google-chrome"):
        found = shutil.which(candidate)
        if found:
            return found
    raise FileNotFoundError("Chrome/Chromium executable not found on PATH.")


def main() -> None:
    """Parse CLI arguments and render the AI Guardianship Declaration PDF.

    Builds the HTML document in a temporary directory, invokes headless Chrome
    with ``--print-to-pdf`` to write the destination PDF, and logs the compiled
    file path and size in kilobytes.

    Raises:
        FileNotFoundError: If a required template asset or Chrome binary cannot
            be located.
        subprocess.CalledProcessError: If headless Chrome exits non-zero during
            PDF rendering.
    """
    parser = argparse.ArgumentParser(description="Build AI Guardianship Declaration PDF supplement.")
    parser.add_argument(
        "--out",
        type=Path,
        default=Path.cwd() / "AI_Guardianship_A_Declaration_of_Human_Agency_LEX_Paper.pdf",
        help="Destination path for compiled PDF.",
    )
    args = parser.parse_args()

    font_reg, font_press = find_palimpsest_fonts()
    html = build_html(font_reg, font_press)

    with tempfile.TemporaryDirectory() as tmpdir:
        html_path = Path(tmpdir) / "declaration_of_human_agency.html"
        html_path.write_text(html, encoding="utf-8")

        env = os.environ.copy()
        env.pop("LD_LIBRARY_PATH", None)
        cmd = [
            find_chrome(),
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--no-pdf-header-footer",
            f"--print-to-pdf={args.out.resolve()}",
            f"file://{html_path}",
        ]
        subprocess.run(cmd, check=True, env=env)
        print(f"RENDERED PDF: {args.out.resolve()} ({args.out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
