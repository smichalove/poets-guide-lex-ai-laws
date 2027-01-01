#!/usr/bin/env python3
# Copyright (c) 2026 Steven Michalove
# SPDX-License-Identifier: MIT OR Apache-2.0
# Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""Deterministically compile the single-scroll Complete Edition textbook.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).

Concatenates ``Front_Matter_Preface_and_How_to_Use_This_Book.md`` (Author's
Foreword), numbered chapters ``Chapter_01_*.md`` through ``Chapter_16_*.md``,
``Appendix_Teaching_Notes_Syllabi_and_Lab_Setup.md`` (Appendix A), an
auto-generated ``Appendix B: Complete Detailed Table of Contents``, and
``Back_Matter_Unified_Glossary_and_Bibliography.md`` into
``docs/textbook/Finding_the_Signal_in_the_Weights_Complete_Edition.md``, with a
concise 1-page Brief Table of Contents up front so readers enter Chapter 1
immediately after the Foreword without opening-page attention drift.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
import re

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TEXTBOOK_DIR = REPO_ROOT / "docs" / "textbook"
DEFAULT_OUTPUT_NAME = "Finding_the_Signal_in_the_Weights_Complete_Edition.md"
FRONT_MATTER_NAME = "Front_Matter_Preface_and_How_to_Use_This_Book.md"
AFTERWORD_NAME = "Afterword_The_Poet_at_the_Bare_Metal_Bench.md"
APPENDIX_A_NAME = "Appendix_Teaching_Notes_Syllabi_and_Lab_Setup.md"
BACK_MATTER_NAME = "Back_Matter_Unified_Glossary_and_Bibliography.md"
APPENDIX_B_TITLE = "Appendix B: Complete Detailed Table of Contents"
EXCLUDED_CHAPTER_NAMES: frozenset[str] = frozenset(
    {
        "Chapter_Financial_Business_Case_Saving_AI_Costs_While_Increasing_Accuracy.md",
    }
)

SPDX_HEADER_BLOCK = "\n".join(
    (
        "<!--",
        "Copyright © 2026–2027 Hakloud.art",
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
_PART_OVERVIEW_IMG_RE = re.compile(
    r"^\s*!\[[^\]]*\]\((\./figures/Part_0[1-6]_[^)]+\.png)\)\s*$"
)


def _deduplicate_part_infographics(
    body: str,
    seen_part_imgs: set[str],
) -> str:
    """Omit redundant duplicate Part-overview PNG embeds after their first Part appearance.

    Args:
        body (str): Cleaned Markdown body of one chapter.
        seen_part_imgs (set[str]): Mutable set of Part-overview relative image paths seen so far.

    Returns:
        str: Chapter Markdown with duplicate Part-overview full-width PNG lines omitted.
    """
    out_lines: list[str] = []
    fence_ticks = 0
    for line in body.splitlines():
        stripped = line.lstrip()
        if stripped.startswith("```"):
            ticks = len(stripped) - len(stripped.lstrip("`"))
            if fence_ticks == 0:
                fence_ticks = ticks
            elif ticks >= fence_ticks and stripped[ticks:].strip() == "":
                fence_ticks = 0
            out_lines.append(line)
            continue
        if fence_ticks == 0:
            m = _PART_OVERVIEW_IMG_RE.match(line)
            if m:
                img_rel = m.group(1)
                if img_rel in seen_part_imgs:
                    continue
                seen_part_imgs.add(img_rel)
        out_lines.append(line)
    return "\n".join(out_lines)


@dataclass(frozen=True, slots=True)
class SectionTocEntry:
    """Resolved heading and subheading anchor metadata for one textbook file."""

    filename: str
    h1_title: str
    h1_slug: str
    h2_entries: tuple[tuple[str, str], ...]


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


def _github_slug(heading_text: str) -> str:
    """Compute a GitHub-compatible Markdown heading anchor slug.

    Args:
        heading_text (str): Raw Markdown heading text without leading ``#`` marks.

    Returns:
        str: Lowercase hyphen-separated anchor identifier matching GitHub rules.
    """
    plain = _MD_LINK_INLINE_RE.sub(r"\1", heading_text)
    plain = _CODE_SPAN_RE.sub(r"\1", plain)
    plain = _EMPHASIS_RE.sub(r"\1", plain)
    plain = plain.strip().lower()
    chars: list[str] = []
    for ch in plain:
        if ch.isalnum() or ch in ("-", "_"):
            chars.append(ch)
        elif ch.isspace():
            chars.append("-")
    return "".join(chars)


def _extract_first_h1(markdown_text: str, source_name: str) -> str:
    """Extract the first top-level ``# `` heading outside code fences.

    Args:
        markdown_text (str): Cleaned Markdown body of one textbook file.
        source_name (str): Filename used for error diagnostics.

    Returns:
        str: Heading text without the leading ``# `` prefix.

    Raises:
        ValueError: If no top-level ``# `` heading exists in ``markdown_text``.
    """
    for _, line in _split_non_fenced_lines(markdown_text):
        if line.startswith("# "):
            return line[2:].strip()
    raise ValueError(f"Missing top-level '# ' heading in {source_name}")


def _discover_sources(textbook_dir: Path) -> tuple[list[Path], Path]:
    """Locate Front Matter, Chapters 01-16, Afterword, Appendix A, and Back Matter.

    Args:
        textbook_dir (Path): Path to ``docs/textbook/``.

    Returns:
        tuple[list[Path], Path]: Pre-Appendix-B ordered paths (Front Matter,
        Chapters 01-16, Afterword, Appendix A) paired with the Back Matter path.

    Raises:
        FileNotFoundError: If Front Matter, Afterword, Appendix A, or Back Matter is missing.
        ValueError: If any chapter ``01`` through ``16`` does not resolve to one file.
    """
    front_path = textbook_dir / FRONT_MATTER_NAME
    afterword_path = textbook_dir / AFTERWORD_NAME
    app_a_path = textbook_dir / APPENDIX_A_NAME
    back_path = textbook_dir / BACK_MATTER_NAME
    for required in (front_path, afterword_path, app_a_path, back_path):
        if not required.exists():
            raise FileNotFoundError(f"Missing required textbook file: {required}")

    pre_app_b: list[Path] = [front_path]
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
        pre_app_b.append(matches[0])

    pre_app_b.append(afterword_path)
    pre_app_b.append(app_a_path)
    return pre_app_b, back_path


def _resolve_all_section_slugs(
    preface_headings: list[str],
    pre_sections: list[tuple[Path, str, str]],
    appendix_b_h1: str,
    back_section: tuple[Path, str, str],
) -> tuple[list[SectionTocEntry], str, SectionTocEntry]:
    """Assign unique GitHub anchor slugs in exact document traversal order.

    Args:
        preface_headings (list[str]): Top-level headings emitted before sections.
        pre_sections (list[tuple[Path, str, str]]): Front Matter, Chapters 1-16,
            and Appendix A ``(path, h1_title, body)`` tuples.
        appendix_b_h1 (str): H1 heading text for auto-generated Appendix B.
        back_section (tuple[Path, str, str]): Back Matter ``(path, h1_title, body)``.

    Returns:
        tuple[list[SectionTocEntry], str, SectionTocEntry]: Resolved entries before
        Appendix B, the Appendix B H1 slug, and the Back Matter entry.

    Raises:
        ValueError: If a section H1 heading is missing or collides on slug.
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

    def _scan_one(path: Path, h1_title: str, body: str) -> SectionTocEntry:
        """Scan all headings in one file and collect H1 + H2 anchor metadata.

        Args:
            path (Path): Source Markdown path.
            h1_title (str): Extracted H1 title string.
            body (str): Cleaned Markdown body.

        Returns:
            SectionTocEntry: H1 and H2 titles/slugs in exact traversal order.

        Raises:
            ValueError: If the H1 slug is missing or collides.
        """
        sec_slug: str | None = None
        h2_list: list[tuple[str, str]] = []
        for _, line in _split_non_fenced_lines(body):
            match = _HEADING_RE.match(line)
            if not match:
                continue
            level = len(match.group(1))
            title_text = match.group(2).strip()
            slug = _register(title_text)
            if level == 1 and sec_slug is None:
                if slug != _github_slug(h1_title):
                    raise ValueError(
                        f"Duplicate anchor collision on heading {h1_title!r}: {slug!r}"
                    )
                sec_slug = slug
            elif level == 2:
                h2_list.append((title_text, slug))
        if sec_slug is None:
            raise ValueError(f"Failed to resolve H1 anchor for {path.name}")
        return SectionTocEntry(
            filename=path.name,
            h1_title=h1_title,
            h1_slug=sec_slug,
            h2_entries=tuple(h2_list),
        )

    for heading in preface_headings:
        _register(heading)

    pre_entries = [_scan_one(p, t, b) for p, t, b in pre_sections]
    app_b_slug = _register(appendix_b_h1)
    back_entry = _scan_one(*back_section)
    return pre_entries, app_b_slug, back_entry


def _format_brief_toc(
    pre_entries: list[SectionTocEntry],
    app_b_slug: str,
    back_entry: SectionTocEntry,
) -> str:
    """Render the compact 1-page Brief Table of Contents placed on Page 1.

    Args:
        pre_entries (list[SectionTocEntry]): Foreword, Chapters 1-16, Appendix A.
        app_b_slug (str): Anchor slug for Appendix B.
        back_entry (SectionTocEntry): Back Matter TOC metadata.

    Returns:
        str: Compact Markdown block for ``## Brief Table of Contents``.
    """
    part_short = {
        1: "Part I: Foundations & First-Order Blandness",
        4: "Part II: Orthogonal Layers & Second-Order Blandness",
        7: "Part III: Static Analysis, 10 -> 0 Scoring & Code Deeds",
        10: "Part IV: Bare-Metal Silicon Thermodynamics",
        13: "Part V: Cloud-to-Silicon Exchange Rate & FinOps",
        15: "Part VI: Ranked AI Laws (00–120) & Field Engineering",
    }
    lines: list[str] = [
        "## Brief Table of Contents",
        "",
        (
            "**TL;DR:** One-page chapter navigation map leading straight into the "
            "Author's Foreword and Chapter 1 (full section-level `chpt.sec` index "
            f"in [Appendix B](#{app_b_slug}); syllabi and lab setup in "
            f"[Appendix A](#{pre_entries[-1].h1_slug}))."
        ),
        "",
        f"- **Foreword:** [{pre_entries[0].h1_title}](#{pre_entries[0].h1_slug})",
    ]
    for idx in range(1, 17):
        entry = pre_entries[idx]
        prefix = f"**[{part_short[idx]}]** " if idx in part_short else ""
        lines.append(
            f"- {prefix}[{entry.h1_title}](#{entry.h1_slug}) *({len(entry.h2_entries) - 2} sections)*"
        )
    afterword = pre_entries[17]
    app_a = pre_entries[18]
    lines.extend(
        [
            f"- **Afterword:** [{afterword.h1_title}](#{afterword.h1_slug})",
            f"- **Appendix A:** [{app_a.h1_title}](#{app_a.h1_slug})",
            f"- **Appendix B:** [{APPENDIX_B_TITLE}](#{app_b_slug})",
            f"- **Back Matter:** [{back_entry.h1_title}](#{back_entry.h1_slug})",
        ]
    )
    return "\n".join(lines)


def _format_appendix_b_full_toc(
    pre_entries: list[SectionTocEntry],
    app_b_slug: str,
    back_entry: SectionTocEntry,
) -> str:
    """Render Appendix B containing the complete section-level ``chpt.sec`` TOC.

    Args:
        pre_entries (list[SectionTocEntry]): Foreword, Chapters 1-16, Appendix A.
        app_b_slug (str): Anchor slug for Appendix B itself.
        back_entry (SectionTocEntry): Back Matter TOC metadata.

    Returns:
        str: Complete Markdown chapter for Appendix B.
    """
    lines: list[str] = [
        f"# {APPENDIX_B_TITLE}",
        "",
        (
            "**TL;DR:** Complete hierarchical `chpt.sec (x.y of N total)` section "
            "directory linking directly to every chapter, `Start Here` primer, "
            "numbered instructional section, `Chapter References`, Appendix A "
            "teaching note, and Back Matter reference."
        ),
        "",
    ]
    all_entries = [*pre_entries, SectionTocEntry("Appendix_B", APPENDIX_B_TITLE, app_b_slug, ()), back_entry]
    for entry in all_entries:
        lines.append(f"- **[{entry.h1_title}](#{entry.h1_slug})**")
        for h2_title, h2_slug in entry.h2_entries:
            lines.append(f"  - [{h2_title}](#{h2_slug})")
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
    pre_paths, back_path = _discover_sources(textbook_dir)
    pre_sections: list[tuple[Path, str, str]] = []
    for path in pre_paths:
        cleaned = _strip_spdx_comments(path.read_text(encoding="utf-8"))
        pre_sections.append((path, _extract_first_h1(cleaned, path.name), cleaned))

    back_cleaned = _strip_spdx_comments(back_path.read_text(encoding="utf-8"))
    back_section = (back_path, _extract_first_h1(back_cleaned, back_path.name), back_cleaned)

    main_title = (
        "Finding the Signal in the Weights: A Systems Textbook on LEX Prompting, "
        "Inference Thermodynamics, and Deterministic AI Governance (Complete Edition)"
    )
    pre_entries, app_b_slug, back_entry = _resolve_all_section_slugs(
        [main_title, "Brief Table of Contents"],
        pre_sections,
        APPENDIX_B_TITLE,
        back_section,
    )
    brief_toc = _format_brief_toc(pre_entries, app_b_slug, back_entry)
    appendix_b_md = _format_appendix_b_full_toc(pre_entries, app_b_slug, back_entry)

    header_lines = [
        SPDX_HEADER_BLOCK,
        "",
        f"# {main_title}",
        "",
        (
            "**TL;DR:** Complete 6-Part, 16-Chapter edition of *Finding the Signal "
            "in the Weights*, opening directly with a 1-page Brief Table of Contents "
            "and the Author's Foreword before entering Chapter 1, with instructor "
            "syllabi in Appendix A and the full section-level `chpt.sec` directory "
            "in Appendix B (`is_legal_framework = False`, `MIT`, `Copyright © 2026–2027 Hakloud.art`)."
        ),
        "",
        brief_toc,
    ]

    compiled_chunks = ["\n".join(header_lines)]
    seen_part_imgs: set[str] = set()
    for _, _, body in pre_sections:
        dedup_body = _deduplicate_part_infographics(body, seen_part_imgs)
        compiled_chunks.append("\n---\n\n" + dedup_body)
    compiled_chunks.append("\n---\n\n" + appendix_b_md)
    compiled_chunks.append("\n---\n\n" + back_section[2])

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
