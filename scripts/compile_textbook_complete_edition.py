#!/usr/bin/env python3
# Copyright (c) 2026 Steven Michalove
# SPDX-License-Identifier: MIT OR Apache-2.0
# Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""Deterministically compile the single-scroll Complete Edition textbook.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).

Concatenates ``Front_Matter_Preface_and_How_to_Use_This_Book.md``, numbered
chapters ``Chapter_01_*.md`` through ``Chapter_16_*.md`` (excluding the
preserved standalone pilot file
``Chapter_Financial_Business_Case_Saving_AI_Costs_While_Increasing_Accuracy.md``
so Chapters 2, 13, and 14 are not duplicated), and
``Back_Matter_Unified_Glossary_and_Bibliography.md`` into
``docs/textbook/Finding_the_Signal_in_the_Weights_Complete_Edition.md``.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import re

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TEXTBOOK_DIR = REPO_ROOT / "docs" / "textbook"
DEFAULT_OUTPUT_NAME = (
    "Finding_the_Signal_in_the_Weights_Complete_Edition.md"
)
FRONT_MATTER_NAME = "Front_Matter_Preface_and_How_to_Use_This_Book.md"
BACK_MATTER_NAME = "Back_Matter_Unified_Glossary_and_Bibliography.md"
EXCLUDED_CHAPTER_NAMES: frozenset[str] = frozenset(
    {
        "Chapter_Financial_Business_Case_Saving_AI_Costs_While_Increasing_Accuracy.md",
    }
)

SPDX_HEADER_BLOCK = "\n".join(
    (
        "<!--",
        "Copyright © 2026 Hakloud.art",
        "Author: Steven Michalove",
        "SPDX-License-Identifier: MIT",
        "Licensed under the MIT License (see docs/textbook/LICENSE and LICENSE-MIT).",
        "-->",
    )
)

_SPDX_COMMENT_RE = re.compile(
    r"<!--\s*\n?[^<>]*?SPDX-License-Identifier:\s*MIT(?:\s+OR\s+Apache-2\.0)?[^<>]*?-->\s*",
    re.DOTALL,
)
_MD_LINK_INLINE_RE = re.compile(r"\[([^\]]+)\]\([^)]+\)")
_CODE_SPAN_RE = re.compile(r"`([^`]*)`")
_EMPHASIS_RE = re.compile(r"\*+([^*]*)\*+")
_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")


def _split_non_fenced_lines(markdown_text: str) -> list[tuple[int, str]]:
    """Return 1-based ``(line_number, line)`` pairs outside Markdown code fences.

    Args:
        markdown_text (str): Complete Markdown document text.

    Returns:
        list[tuple[int, str]]: Non-fenced lines paired with 1-based line numbers.
    """
    non_fenced: list[tuple[int, str]] = []
    fence_ticks = 0
    for idx, line in enumerate(markdown_text.splitlines(), start=1):
        stripped = line.lstrip()
        if stripped.startswith("```"):
            ticks = len(stripped) - len(stripped.lstrip("`"))
            if fence_ticks == 0:
                fence_ticks = ticks
                continue
            if ticks >= fence_ticks and stripped[ticks:].strip() == "":
                fence_ticks = 0
                continue
        if fence_ticks == 0:
            non_fenced.append((idx, line))
    return non_fenced


def _strip_spdx_comments(markdown_text: str) -> str:
    """Strip SPDX HTML license comment blocks from non-fenced section text.

    Args:
        markdown_text (str): Raw Markdown content from a single textbook section.

    Returns:
        str: Section Markdown with per-file SPDX HTML comments removed.
    """
    cleaned_parts: list[str] = []
    fence_ticks = 0
    buffer: list[str] = []

    def _flush_non_fenced(chunk_lines: list[str]) -> str:
        """Remove SPDX HTML comments from a contiguous non-fenced chunk.

        Args:
            chunk_lines (list[str]): Consecutive non-fenced Markdown lines.

        Returns:
            str: Cleaned text with SPDX comment blocks removed.
        """
        joined = "\n".join(chunk_lines)
        return _SPDX_COMMENT_RE.sub("", joined)

    for line in markdown_text.splitlines():
        stripped = line.lstrip()
        if stripped.startswith("```"):
            ticks = len(stripped) - len(stripped.lstrip("`"))
            if fence_ticks == 0:
                if buffer:
                    cleaned_parts.append(_flush_non_fenced(buffer))
                    buffer = []
                fence_ticks = ticks
                cleaned_parts.append(line)
                continue
            if ticks >= fence_ticks and stripped[ticks:].strip() == "":
                fence_ticks = 0
                cleaned_parts.append(line)
                continue
        if fence_ticks == 0:
            buffer.append(line)
        else:
            cleaned_parts.append(line)

    if buffer:
        cleaned_parts.append(_flush_non_fenced(buffer))

    return "\n".join(cleaned_parts).strip()


def _extract_first_h1(markdown_text: str, source_name: str) -> str:
    """Extract the first non-fenced top-level ``# `` heading text.

    Args:
        markdown_text (str): Markdown text of a textbook file.
        source_name (str): Filename used for contextual error reporting.

    Returns:
        str: Heading text with the leading ``# `` prefix removed.

    Raises:
        ValueError: If no top-level ``# `` heading exists outside code fences.
    """
    for _, line in _split_non_fenced_lines(markdown_text):
        if line.startswith("# "):
            return line[2:].strip()
    raise ValueError(f"{source_name} is missing a top-level '# ' heading.")


def _github_slug(heading_text: str) -> str:
    """Compute a GitHub-compatible heading anchor slug without external deps.

    Args:
        heading_text (str): Raw heading text after stripping leading ``#`` marks.

    Returns:
        str: Lowercase GitHub anchor slug matching GFM heading anchor rules.
    """
    plain = _MD_LINK_INLINE_RE.sub(r"\1", heading_text.strip())
    plain = _CODE_SPAN_RE.sub(r"\1", plain)
    plain = _EMPHASIS_RE.sub(r"\1", plain)
    lowered = plain.lower()
    kept_chars = [
        ch for ch in lowered if ch.isalnum() or ch in (" ", "-", "_")
    ]
    return "".join(kept_chars).replace(" ", "-")


def _discover_sources(textbook_dir: Path) -> list[Path]:
    """Discover Front Matter, Chapters 01-16, and Back Matter deterministically.

    Args:
        textbook_dir (Path): Directory containing the textbook Markdown chapters.

    Returns:
        list[Path]: Ordered list of 18 source Markdown paths.

    Raises:
        FileNotFoundError: If Front Matter or Back Matter is missing.
        ValueError: If any chapter ``01`` through ``16`` does not resolve to one file.
    """
    front_path = textbook_dir / FRONT_MATTER_NAME
    back_path = textbook_dir / BACK_MATTER_NAME
    if not front_path.exists():
        raise FileNotFoundError(f"Missing Front Matter: {front_path}")
    if not back_path.exists():
        raise FileNotFoundError(f"Missing Back Matter: {back_path}")

    ordered: list[Path] = [front_path]
    for chapter_num in range(1, 17):
        matches = sorted(
            p
            for p in textbook_dir.glob(f"Chapter_{chapter_num:02d}_*.md")
            if p.name not in EXCLUDED_CHAPTER_NAMES
        )
        if len(matches) != 1:
            raise ValueError(
                f"Expected exactly 1 file for Chapter {chapter_num:02d}; "
                f"found {len(matches)}: {[m.name for m in matches]}"
            )
        ordered.append(matches[0])

    ordered.append(back_path)
    return ordered


def _resolve_unique_section_slugs(
    preface_headings: list[str],
    sections: list[tuple[Path, str, str]],
) -> list[tuple[str, str, str]]:
    """Assign and verify unique GitHub anchor slugs for all section H1 headings.

    Args:
        preface_headings (list[str]): Top-level headings emitted before sections.
        sections (list[tuple[Path, str, str]]): List of ``(path, h1_title, body)``.

    Returns:
        list[tuple[str, str, str]]: Tuples of ``(filename, h1_title, unique_slug)``.

    Raises:
        ValueError: If a chapter H1 heading is missing or collides on anchor slug.
    """
    seen_counts: dict[str, int] = {}

    def _register(raw_heading: str) -> str:
        """Register one heading and return its disambiguated GitHub slug.

        Args:
            raw_heading (str): Heading text without leading ``#`` marks.

        Returns:
            str: Unique GitHub anchor slug in document traversal order.
        """
        base = _github_slug(raw_heading)
        count = seen_counts.get(base, 0)
        seen_counts[base] = count + 1
        return base if count == 0 else f"{base}-{count}"

    for heading in preface_headings:
        _register(heading)

    toc_entries: list[tuple[str, str, str]] = []
    for path, h1_title, body in sections:
        section_slug: str | None = None
        for _, line in _split_non_fenced_lines(body):
            match = _HEADING_RE.match(line)
            if not match:
                continue
            level = len(match.group(1))
            title_text = match.group(2).strip()
            slug = _register(title_text)
            if level == 1 and section_slug is None:
                if slug != _github_slug(h1_title):
                    raise ValueError(
                        f"Duplicate anchor collision on chapter heading {h1_title!r}: {slug!r}"
                    )
                section_slug = slug
        if section_slug is None:
            raise ValueError(f"Failed to resolve H1 anchor for {path.name}")
        toc_entries.append((path.name, h1_title, section_slug))

    return toc_entries


def _format_toc_section(toc_entries: list[tuple[str, str, str]]) -> str:
    """Render the Complete Table of Contents section with immediate TL;DR.

    Args:
        toc_entries (list[tuple[str, str, str]]): Ordered ``(filename, title, slug)``.

    Returns:
        str: Formatted Markdown section for ``## Complete Table of Contents``.
    """
    part_labels = {
        1: "Part I — Foundations & First-Order Blandness",
        4: "Part II — Orthogonal Layers & Second-Order Blandness",
        7: "Part III — Static Analysis, 10 -> 0 Scoring & Code Deeds",
        10: "Part IV — Bare-Metal Silicon Thermodynamics",
        13: "Part V — Cloud-to-Silicon Exchange Rate & FinOps",
        15: "Part VI — Ranked AI Laws (00–120) & Field Engineering",
    }
    lines: list[str] = [
        "## Complete Table of Contents",
        "",
        (
            "**TL;DR:** Complete clickable navigation index linking directly to the "
            "Preface, all 16 sequentially ordered chapters across Parts I–VI, and the "
            "Unified Glossary & Bibliography (excluding the preserved standalone pilot "
            "summary to prevent duplicating Chapters 2, 13, and 14)."
        ),
        "",
    ]

    for idx, (_, title, slug) in enumerate(toc_entries):
        if idx == 0:
            lines.append(f"- **Front Matter:** [{title}](#{slug})")
        elif idx == len(toc_entries) - 1:
            lines.append(f"- **Back Matter:** [{title}](#{slug})")
        else:
            if idx in part_labels:
                lines.append(f"- **{part_labels[idx]}**")
            lines.append(f"  - [{title}](#{slug})")

    lines.extend(
        [
            "",
            (
                "> **Companion Preserved Pilot URL:** The standalone executive pilot "
                "[`Chapter_Financial_Business_Case_Saving_AI_Costs_While_Increasing_Accuracy.md`]"
                "(./Chapter_Financial_Business_Case_Saving_AI_Costs_While_Increasing_Accuracy.md) "
                "remains preserved intact as a sibling file so existing links never 404; "
                "its full derivations and economics live in Chapter 2, Chapter 13, and Chapter 14."
            ),
        ]
    )
    return "\n".join(lines)


def build_complete_edition_text(textbook_dir: Path) -> str:
    """Build the complete single-scroll textbook Markdown string deterministically.

    Args:
        textbook_dir (Path): Directory containing the textbook Markdown chapters.

    Returns:
        str: Compiled Markdown document ready to write to disk.

    Raises:
        AssertionError: If the compiled output lacks the single MIT SPDX header.
    """
    sources = _discover_sources(textbook_dir)
    sections: list[tuple[Path, str, str]] = []
    for path in sources:
        raw_text = path.read_text(encoding="utf-8")
        cleaned = _strip_spdx_comments(raw_text)
        h1_title = _extract_first_h1(cleaned, path.name)
        sections.append((path, h1_title, cleaned))

    main_title = "Finding the Signal in the Weights: A Systems Textbook on LEX Prompting, Inference Thermodynamics, and Deterministic AI Governance (Complete Edition)"
    toc_entries = _resolve_unique_section_slugs(
        [main_title, "Complete Table of Contents"],
        sections,
    )
    toc_block = _format_toc_section(toc_entries)

    header_lines = [
        SPDX_HEADER_BLOCK,
        "",
        f"# {main_title}",
        "",
        (
            "**TL;DR:** Single-scroll complete edition of *Finding the Signal in "
            "the Weights: A Systems Textbook on LEX Prompting, Inference "
            "Thermodynamics, and Deterministic AI Governance*, deterministically "
            "compiled from the Preface, Chapters 1–16 across all 6 Parts, and the "
            "Unified Glossary & Bibliography (`is_legal_framework = False`, "
            "`MIT`)."
        ),
        "",
        (
            "**Volume Scope:** 6 Parts · 16 Chapters · Offline `< 30s` Python Labs · "
            "2x-DPI Infographics · **Source Index:** [`README.md`](./README.md)"
        ),
        "",
        "---",
        "",
        toc_block,
    ]

    compiled_chunks = ["\n".join(header_lines)]
    for _, _, body in sections:
        compiled_chunks.append("\n---\n\n" + body)

    output_text = "\n".join(compiled_chunks).rstrip() + "\n"
    non_fenced_output = "\n".join(
        line for _, line in _split_non_fenced_lines(output_text)
    )
    spdx_comments = _SPDX_COMMENT_RE.findall(non_fenced_output)
    if len(spdx_comments) != 1 or SPDX_HEADER_BLOCK not in output_text:
        raise AssertionError(
            f"Expected exactly 1 SPDX license comment in Complete Edition; found {len(spdx_comments)}"
        )
    return output_text


def compile_complete_edition(
    textbook_dir: Path,
    output_path: Path,
    check_only: bool = False,
) -> tuple[bool, int, int]:
    """Compile or verify the Complete Edition Markdown file on disk.

    Args:
        textbook_dir (Path): Directory containing textbook source chapters.
        output_path (Path): Target path for the compiled Complete Edition Markdown.
        check_only (bool): When ``True``, verify disk contents without writing.

    Returns:
        tuple[bool, int, int]: ``(is_ok, word_count, byte_size)``.
    """
    compiled_text = build_complete_edition_text(textbook_dir)
    encoded = compiled_text.encode("utf-8")
    word_count = len(compiled_text.split())
    byte_size = len(encoded)

    if check_only:
        if not output_path.exists():
            return False, word_count, byte_size
        existing = output_path.read_text(encoding="utf-8")
        return existing == compiled_text, word_count, byte_size

    output_path.write_text(compiled_text, encoding="utf-8")
    return True, word_count, byte_size


def main(argv: list[str] | None = None) -> int:
    """Parse CLI arguments and compile or verify the Complete Edition textbook.

    Args:
        argv (list[str] | None): Optional CLI argument list; defaults to ``sys.argv[1:]``.

    Returns:
        int: Exit code ``0`` on success, or ``1`` if ``--check`` detects drift.
    """
    parser = argparse.ArgumentParser(
        description="Deterministically compile the Complete Edition LEX textbook Markdown."
    )
    parser.add_argument(
        "--textbook-dir",
        type=Path,
        default=DEFAULT_TEXTBOOK_DIR,
        help="Path to docs/textbook directory.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Optional output Markdown path (defaults inside --textbook-dir).",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify the compiled file on disk matches deterministic output without writing.",
    )
    args = parser.parse_args(argv)

    textbook_dir = args.textbook_dir.resolve()
    output_path = (
        args.output.resolve()
        if args.output is not None
        else textbook_dir / DEFAULT_OUTPUT_NAME
    )
    ok, words, size_bytes = compile_complete_edition(
        textbook_dir=textbook_dir,
        output_path=output_path,
        check_only=args.check,
    )
    mode = "SYNC_OK" if args.check and ok else ("SYNC_DRIFT" if args.check else "COMPILED")
    print(f"{mode}: {output_path.name} ({words:,} words, {size_bytes:,} bytes)")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
