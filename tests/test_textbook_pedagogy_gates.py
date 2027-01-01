# Copyright (c) 2026 Steven Michalove
# SPDX-License-Identifier: MIT OR Apache-2.0
# Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""Deterministic code-gate tests enforcing textbook Layer-1 & Layer-2 LEX rules.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0

Verifies that every textbook Markdown document under ``docs/textbook/`` obeys
the immediate first-line ``**TL;DR:**`` rule, avoids consecutive or nested
GitHub alert blocks, excludes raw LaTeX and external ``labs/`` directories,
includes all required pedagogical sections and inline ``<30s`` Python labs,
resolves all relative links/images, keeps the compiled Complete Edition in sync,
and confirms Layer-1 and Layer-2 prompts score ``LEXentr == 0.00``.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
TEXTBOOK_DIR = REPO_ROOT / "docs" / "textbook"

_ALERT_TAG_RE = re.compile(r"\[!(NOTE|TIP|WARNING|IMPORTANT|CAUTION)\]")
_NESTED_ALERT_RE = re.compile(r"^\s*>\s*>.*\[!(NOTE|TIP|WARNING|IMPORTANT|CAUTION)\]")
_LINK_RE = re.compile(r"\]\(([^)#]+)")
_RAW_LATEX_RE = re.compile(r"\\(to|ge|le|times|pm|alpha|beta|sum|approx|frac)\b|\$\$")
_SEMINAR_HEADING_RE = re.compile(
    r"^#{2,3}\s+[^\n]*(?:Review|Seminar|Problem[- ]Set|Discussion)[^\n]*$",
    re.MULTILINE | re.IGNORECASE,
)
_NEXT_HEADING_RE = re.compile(r"^#{1,3}\s+", re.MULTILINE)
_START_HERE_RE = re.compile(
    r"^##\s+Start Here[^\n]*\n(.*?)(?=\n##\s+|\Z)",
    re.MULTILINE | re.DOTALL,
)
_TABLE_SEP_COL_RE = re.compile(r"^:?-{3,}:?$")


def _resolve_lexify_script() -> Path:
    """Resolve the portable ``lexify.py`` path across primary and mirror repos.

    Returns:
        Path: Existing path to ``skills/lexifier/scripts/lexify.py``.

    Raises:
        FileNotFoundError: If ``lexify.py`` is missing from primary and mirror layouts.
    """
    candidates = (
        REPO_ROOT / "skills" / "lexifier" / "scripts" / "lexify.py",
        REPO_ROOT / "research" / "lex_invariant_bench" / "skills" / "lexifier" / "scripts" / "lexify.py",
    )
    for candidate in candidates:
        if candidate.exists():
            return candidate
    raise FileNotFoundError(
        "Unable to locate lexify.py in primary or mirror repo layout: "
        + ", ".join(str(p) for p in candidates)
    )


def _split_non_fenced_lines(text: str) -> list[tuple[int, str]]:
    """Return 1-based ``(line_number, line)`` pairs outside Markdown code fences.

    Handles both flush and indented backtick code fences (e.g. ``   ```python``)
    as well as longer outer fences wrapping inner three-backtick examples.

    Args:
        text (str): Full Markdown document text.

    Returns:
        list[tuple[int, str]]: Lines outside fenced code blocks with 1-based line numbers.
    """
    non_fenced: list[tuple[int, str]] = []
    fence_ticks = 0
    for idx, line in enumerate(text.splitlines(), start=1):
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


def _validate_immediate_tldr(
    md_path: Path,
    non_fenced_lines: list[tuple[int, str]],
    all_lines: list[str],
) -> None:
    """Assert every ``# `` and ``## `` heading opens immediately with ``**TL;DR:**``.

    Args:
        md_path (Path): Path to the Markdown file being checked.
        non_fenced_lines (list[tuple[int, str]]): Lines outside fenced code blocks.
        all_lines (list[str]): Complete list of 0-indexed file lines.
    """
    for line_no, line in non_fenced_lines:
        if line.startswith("# ") or line.startswith("## "):
            nxt = line_no
            while nxt < len(all_lines) and not all_lines[nxt].strip():
                nxt += 1
            assert nxt < len(all_lines) and all_lines[nxt].startswith("**TL;DR:**"), (
                f"{md_path.name}:L{line_no} heading {line!r} must be followed "
                "immediately by '**TL;DR:**' on the first non-blank line."
            )


def _validate_alert_blocks(
    md_path: Path,
    non_fenced_lines: list[tuple[int, str]],
) -> None:
    """Assert GitHub alert blocks are neither consecutive nor nested.

    Args:
        md_path (Path): Path to the Markdown file being checked.
        non_fenced_lines (list[tuple[int, str]]): Lines outside fenced code blocks.
    """
    in_blockquote = False
    pending_alert = False
    for line_no, line in non_fenced_lines:
        stripped = line.strip()
        if line.lstrip().startswith(">"):
            if _ALERT_TAG_RE.search(line):
                assert not _NESTED_ALERT_RE.match(line), (
                    f"{md_path.name}:L{line_no} contains a nested GitHub alert tag."
                )
                assert not in_blockquote, (
                    f"{md_path.name}:L{line_no} places a GitHub alert tag inside an "
                    "existing blockquote."
                )
                assert not pending_alert, (
                    f"{md_path.name}:L{line_no} places two GitHub alert blocks without "
                    "non-blockquote prose, table, or heading between them."
                )
                pending_alert = True
            in_blockquote = True
            continue

        in_blockquote = False
        if (
            stripped
            and not re.match(r"^[-*_]{3,}$", stripped)
            and not (stripped.startswith("<!--") and stripped.endswith("-->"))
        ):
            pending_alert = False


def _has_three_column_primer_table(start_here_body: str) -> bool:
    """Check whether the ``Start Here`` section includes a 3-column primer table.

    Args:
        start_here_body (str): Markdown text inside the ``Start Here`` section.

    Returns:
        bool: ``True`` when a valid 3-column Markdown table with a ``Term`` header exists.
    """
    lines = start_here_body.splitlines()
    for idx in range(len(lines) - 1):
        header_line = lines[idx].strip()
        sep_line = lines[idx + 1].strip()
        if "|" not in header_line or "|" not in sep_line:
            continue
        header_cols = [c.strip() for c in header_line.strip("|").split("|")]
        sep_cols = [c.strip() for c in sep_line.strip("|").split("|")]
        if (
            len(header_cols) == 3
            and len(sep_cols) == 3
            and "term" in header_cols[0].lower()
            and all(_TABLE_SEP_COL_RE.match(col) for col in sep_cols)
        ):
            return True
    return False


def _validate_chapter_requirements(
    md_path: Path,
    text: str,
    non_fenced_text: str,
) -> None:
    """Enforce mandatory sections, tables, inline Python lab, and 5 seminar questions.

    Args:
        md_path (Path): Chapter Markdown file path.
        text (str): Full chapter text including fenced code blocks.
        non_fenced_text (str): Chapter text excluding fenced code blocks.
    """
    for required in (
        "**Folklore Epigraph:**",
        "How Do I Measure This Myself?",
        "Chapter FAQ",
        "Chapter References",
        "Plain-English Concept",
        "Worked Example",
        "Watch Out",
        "Falsification Ledger",
        "Before -> After",
    ):
        assert required in non_fenced_text, (
            f"{md_path.name} missing required block: {required!r}"
        )
    assert re.search(r"^\*\*TL;DR:\*\*\s+\*\"", non_fenced_text, re.MULTILINE), (
        f"{md_path.name} chapter opening **TL;DR:** must lead with an italicized folklore metaphor ('*\"...\"*')"
    )

    start_here_match = _START_HERE_RE.search(non_fenced_text)
    assert start_here_match is not None, (
        f"{md_path.name} missing '## Start Here' primer section."
    )
    assert _has_three_column_primer_table(start_here_match.group(1)), (
        f"{md_path.name} missing 3-column Beginner Primer table ('| Term | ...') in Start Here."
    )

    assert re.search(r"^\s*```python\b", text, re.MULTILINE), (
        f"{md_path.name} missing inline <30s ```python lab code fence."
    )

    seminar_matches = list(_SEMINAR_HEADING_RE.finditer(non_fenced_text))
    assert seminar_matches, (
        f"{md_path.name} missing review/seminar questions section."
    )
    matched_five = False
    observed_lists: list[list[str]] = []
    for match in seminar_matches:
        next_heading = _NEXT_HEADING_RE.search(non_fenced_text, match.end())
        end_pos = next_heading.start() if next_heading else len(non_fenced_text)
        body = non_fenced_text[match.end() : end_pos]
        found_nums = re.findall(r"^(\d+)\.\s+", body, re.MULTILINE)
        observed_lists.append(found_nums)
        if found_nums == ["1", "2", "3", "4", "5"]:
            matched_five = True
            break
    assert matched_five, (
        f"{md_path.name} must contain exactly 5 numbered seminar questions (1..5) "
        f"under a review/seminar heading; observed {observed_lists}"
    )


def _first_h1_heading(md_path: Path) -> str | None:
    """Extract the first non-fenced ``# `` heading from a Markdown file.

    Args:
        md_path (Path): Markdown file path to inspect.

    Returns:
        str | None: First top-level ``# `` heading line, or ``None`` if absent.
    """
    text = md_path.read_text(encoding="utf-8")
    for _, line in _split_non_fenced_lines(text):
        if line.startswith("# "):
            return line.strip()
    return None


def test_pedagogical_layer1_and_layer2_prompts_score_zero_defects() -> None:
    """Verify Layer-1 structure and Layer-2 voice prompts score LEXentr 0.00."""
    lexify = _resolve_lexify_script()
    for rel in (
        "prompts/pedagogical_paper_layer1_baseline.txt",
        "prompts/pedagogical_textbook_layer2_author_voice.txt",
    ):
        target = REPO_ROOT / rel
        assert target.exists(), f"Missing pedagogical prompt: {rel}"
        out = subprocess.check_output(
            [sys.executable, str(lexify), str(target), "--dry-run", "--no-ollama", "--json"],
            text=True,
        )
        payload = json.loads(out)
        result = payload["results"][0]
        assert result["before"]["word_count"] <= 400, f"{rel} exceeds 400-word Layer-1/2 budget"
        assert result["lexentr_before"]["score"] == 0.0, (
            f"{rel} failed LEXentr 0.00: {result['lexentr_before']}"
        )


def test_textbook_markdown_immediate_tldr_and_required_sections() -> None:
    """Enforce immediate first-line TL;DR, alert hygiene, ASCII math, labs, and links."""
    assert not (TEXTBOOK_DIR / "labs").exists(), (
        "Separate docs/textbook/labs/ directory is forbidden; keep <30s labs inline."
    )
    md_files = sorted(TEXTBOOK_DIR.glob("*.md"))
    assert md_files, "Expected textbook Markdown files in docs/textbook/"

    for md_path in md_files:
        text = md_path.read_text(encoding="utf-8")
        all_lines = text.splitlines()
        non_fenced_lines = _split_non_fenced_lines(text)
        non_fenced_text = "\n".join(line for _, line in non_fenced_lines)

        assert not _RAW_LATEX_RE.search(non_fenced_text), (
            f"Raw LaTeX forbidden in {md_path.name}"
        )

        _validate_immediate_tldr(md_path, non_fenced_lines, all_lines)
        _validate_alert_blocks(md_path, non_fenced_lines)

        for match in _LINK_RE.finditer(non_fenced_text):
            target_str = match.group(1).strip()
            if target_str.startswith(("http://", "https://", "mailto:")):
                continue
            resolved = (md_path.parent / target_str).resolve()
            assert resolved.exists(), f"Broken relative link in {md_path.name}: {target_str}"

        if md_path.name.startswith("Chapter_"):
            _validate_chapter_requirements(md_path, text, non_fenced_text)


def test_textbook_completeness_and_complete_edition_sync() -> None:
    """Verify all 16 chapters, chpt.sec numbering, Appendices A & B, MIT Hakloud.art licensing, and sync."""
    required_files = (
        TEXTBOOK_DIR / "Front_Matter_Preface_and_How_to_Use_This_Book.md",
        TEXTBOOK_DIR / "Afterword_The_Poet_at_the_Bare_Metal_Bench.md",
        TEXTBOOK_DIR / "figures" / "Afterword_Punch_Cards_to_Silicon_Weights.jpg",
        TEXTBOOK_DIR / "Appendix_Teaching_Notes_Syllabi_and_Lab_Setup.md",
        TEXTBOOK_DIR / "Chapter_Financial_Business_Case_Saving_AI_Costs_While_Increasing_Accuracy.md",
        TEXTBOOK_DIR / "Back_Matter_Unified_Glossary_and_Bibliography.md",
        TEXTBOOK_DIR / "README.md",
        TEXTBOOK_DIR / "LICENSE",
        TEXTBOOK_DIR / "Finding_the_Signal_in_the_Weights_Complete_Edition.md",
        REPO_ROOT / "llms.txt",
        REPO_ROOT / "scripts" / "compile_textbook_complete_edition.py",
    )
    for req_path in required_files:
        assert req_path.exists(), f"Missing required textbook deliverable: {req_path}"

    license_text = (TEXTBOOK_DIR / "LICENSE").read_text(encoding="utf-8")
    assert "MIT License" in license_text, "docs/textbook/LICENSE missing 'MIT License'"
    assert "Copyright © 2026–2027 Hakloud.art" in license_text, (
        "docs/textbook/LICENSE missing 'Copyright © 2026–2027 Hakloud.art'"
    )

    llms_path = REPO_ROOT / "llms.txt"
    llms_text = llms_path.read_text(encoding="utf-8")
    assert "Copyright © 2026–2027 Hakloud.art" in llms_text, (
        "llms.txt missing 'Copyright © 2026–2027 Hakloud.art'"
    )
    assert "SPDX-License-Identifier: MIT" in llms_text, (
        "llms.txt missing 'SPDX-License-Identifier: MIT'"
    )
    checked_llms_links = 0
    for match in _LINK_RE.finditer(llms_text):
        target_str = match.group(1).strip()
        if target_str.startswith(("http://", "https://", "mailto:")):
            continue
        checked_llms_links += 1
        resolved = (llms_path.parent / target_str).resolve()
        assert resolved.exists(), f"Broken relative link in llms.txt: {target_str}"
    assert checked_llms_links > 0, "llms.txt must contain valid relative Markdown links"

    for md_path in sorted(TEXTBOOK_DIR.glob("*.md")):
        md_text = md_path.read_text(encoding="utf-8")
        assert "Copyright © 2026–2027 Hakloud.art" in md_text, (
            f"{md_path.name} missing 'Copyright © 2026–2027 Hakloud.art'"
        )
        assert "SPDX-License-Identifier: MIT" in md_text, (
            f"{md_path.name} missing 'SPDX-License-Identifier: MIT'"
        )

    chapter_paths: list[Path] = []
    for chapter_num in range(1, 17):
        matches = sorted(TEXTBOOK_DIR.glob(f"Chapter_{chapter_num:02d}_*.md"))
        assert len(matches) == 1, (
            f"Expected exactly 1 file matching Chapter_{chapter_num:02d}_*.md; found {len(matches)}"
        )
        chapter_paths.append(matches[0])
        ch_nf = "\n".join(
            line for _, line in _split_non_fenced_lines(matches[0].read_text(encoding="utf-8"))
        )
        sec_coords = re.findall(
            rf"^##\s+{chapter_num}\.(\d+)\s+.+?\({chapter_num}\.(\d+)\s+of\s+(\d+)\s+total\)\s*$",
            ch_nf,
            re.MULTILINE,
        )
        assert len(sec_coords) >= 4, (
            f"{matches[0].name} missing hierarchical chpt.sec '(x.y of N total)' headings"
        )
        expected_total = len(sec_coords)
        for idx_sec, (s1, s2, tot_str) in enumerate(sec_coords, start=1):
            assert int(s1) == idx_sec and int(s2) == idx_sec and int(tot_str) == expected_total, (
                f"{matches[0].name} broken chpt.sec coordinate: {(s1, s2, tot_str)} vs {idx_sec}/{expected_total}"
            )

    complete_path = (
        TEXTBOOK_DIR / "Finding_the_Signal_in_the_Weights_Complete_Edition.md"
    )
    complete_text = complete_path.read_text(encoding="utf-8")
    complete_non_fenced = "\n".join(line for _, line in _split_non_fenced_lines(complete_text))
    assert "## Brief Table of Contents" in complete_non_fenced, (
        "Complete Edition missing 1-page '## Brief Table of Contents'"
    )
    assert "# Afterword — The Poet at the Bare-Metal Bench" in complete_non_fenced, (
        "Complete Edition missing Author's Afterword"
    )
    assert "# Appendix A: Instructor Teaching Notes" in complete_non_fenced, (
        "Complete Edition missing Appendix A teaching notes"
    )
    assert "# Appendix B: Complete Detailed Table of Contents" in complete_non_fenced, (
        "Complete Edition missing Appendix B complete detailed TOC"
    )

    last_pos = -1
    for ch_path in chapter_paths:
        ch_heading = _first_h1_heading(ch_path)
        assert ch_heading is not None and ch_heading.startswith("# Chapter "), (
            f"{ch_path.name} missing top-level '# Chapter ...' heading"
        )
        pos = complete_non_fenced.find(ch_heading, last_pos + 1)
        assert pos != -1, (
            f"Complete Edition missing or out-of-order chapter heading from {ch_path.name}: {ch_heading!r}"
        )
        last_pos = pos
