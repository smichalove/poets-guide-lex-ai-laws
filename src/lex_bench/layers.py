"""Paper 2 Study II Two-Layer Orthogonal Decomposition & Coupled Syntagmatic span composer.

Loads external Layer-1 global mechanical hygiene prompts with forbidden-operator
enforcement, filters Layer-2 structured payloads against strict column allowlists,
and compiles reproducible two-layer system/user prompt pairs with SHA-256 digests.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

from lex_bench.canonical import sha256_text
from lex_bench.lexicon import ComposedPrompt, Layer1HygieneSpec, Layer2IntentPayload


class TwoLayerComposer:
    """Composer separating Layer-1 global mechanical hygiene from Layer-2 beat-scoped intent."""

    @staticmethod
    def load_layer1(
        prompt_path: Path,
        domain_register: str,
        forbidden_global_operators: tuple[str, ...] = (),
        invariant_rules: tuple[str, ...] = (),
    ) -> Layer1HygieneSpec:
        """Load and validate an external Layer-1 global hygiene prompt file.

        Args:
            prompt_path (Path): Filesystem path to the external Layer-1 UTF-8
                prompt file.
            domain_register (str): Target operational domain register label.
            forbidden_global_operators (tuple[str, ...]): Case-insensitive
                substrings prohibited from appearing in the Layer-1 hygiene prompt.
            invariant_rules (tuple[str, ...]): Declared structural or safety
                invariants bound to the specification.

        Returns:
            Layer1HygieneSpec: Immutable specification with computed SHA-256
            digest and whitespace word count.

        Raises:
            FileNotFoundError: If ``prompt_path`` does not exist as a regular file.
            ValueError: If any forbidden global operator appears in the prompt text.
        """
        if not prompt_path.is_file():
            raise FileNotFoundError(
                f"External Layer-1 prompt file required (no inline fallbacks): {prompt_path}"
            )
        text = prompt_path.read_text(encoding="utf-8")
        lowered = text.lower()
        for op in forbidden_global_operators:
            if op.lower() in lowered:
                raise ValueError(
                    f"Layer-1 hygiene prompt contains forbidden global operator: {op!r}"
                )
        return Layer1HygieneSpec(
            domain_register=domain_register,
            prompt_path=prompt_path,
            prompt_sha256=sha256_text(text),
            word_count=len(text.split()),
            forbidden_global_operators=forbidden_global_operators,
            invariant_rules=invariant_rules,
        )

    @staticmethod
    def strip_foreign_columns(
        payload: Mapping[str, Any],
        allowlist: frozenset[str],
    ) -> tuple[dict[str, Any], tuple[str, ...]]:
        """Filter a structured payload to keep only allowlisted columns.

        Args:
            payload (Mapping[str, Any]): Input record containing candidate
                columns for Layer-2 injection.
            allowlist (frozenset[str]): Permitted column names allowed into the
                sanitized payload.

        Returns:
            tuple[dict[str, Any], tuple[str, ...]]: Two-tuple of the filtered
            payload dictionary and the sorted tuple of stripped foreign column names.
        """
        kept: dict[str, Any] = {}
        stripped: list[str] = []
        for k, v in payload.items():
            if k in allowlist:
                kept[k] = v
            else:
                stripped.append(str(k))
        return kept, tuple(sorted(stripped))

    @staticmethod
    def compose(
        layer1: Layer1HygieneSpec,
        layer2: Layer2IntentPayload,
        user_tmpl_path: Path,
        *,
        baseline_word_count: int | None = None,
    ) -> ComposedPrompt:
        """Compile Layer-1 system hygiene and Layer-2 intent into a hashed prompt pair.

        Args:
            layer1 (Layer1HygieneSpec): Validated Layer-1 global hygiene
                specification whose prompt file supplies the system message.
            layer2 (Layer2IntentPayload): Beat- or chapter-scoped intent payload
                providing header, tempo, polarity, coupled spans, anchors, and
                source markdown.
            user_tmpl_path (Path): Filesystem path to the external Layer-2 user
                template file containing ``<<...>>`` substitution markers.
            baseline_word_count (int | None): Optional uncompacted baseline word
                count used to compute ``compaction_ratio_vs_baseline``.

        Returns:
            ComposedPrompt: Rendered system and user prompts paired with their
            UTF-8 SHA-256 digests, system word count, and optional compaction ratio.

        Raises:
            FileNotFoundError: If ``user_tmpl_path`` does not exist as a regular file.
        """
        if not user_tmpl_path.is_file():
            raise FileNotFoundError(f"External Layer-2 template file required: {user_tmpl_path}")
        system_text = layer1.prompt_path.read_text(encoding="utf-8")
        user_tmpl = user_tmpl_path.read_text(encoding="utf-8")

        inv_lines = [
            f'- [{span.span_id} | {span.work_title}] "{span.verbatim_coupled_span}" '
            f"(Prosody: {span.prosodic_cadence})"
            for span in layer2.coupled_spans
        ]
        anchor_lines = [f"- {anchor}" for anchor in layer2.verbatim_anchors]
        directive = (
            f"Tempo: {layer2.tempo_class}\n"
            f"Polarity: {layer2.polarity_directive}"
        )
        user_text = (
            user_tmpl.replace("<<CHAPTER_HEADER>>", layer2.beat_or_chapter_header)
            .replace("<<LAYER2_DIRECTIVE>>", directive)
            .replace("<<COUPLED_INVOCATIONS>>", "\n".join(inv_lines))
            .replace("<<VERBATIM_ANCHORS>>", "\n".join(anchor_lines))
            .replace("<<SOURCE_CHAPTER_MARKDOWN>>", layer2.source_payload)
        )
        ratio = (
            round(layer1.word_count / float(baseline_word_count), 4)
            if baseline_word_count and baseline_word_count > 0
            else None
        )
        return ComposedPrompt(
            system_text=system_text,
            user_text=user_text,
            system_sha256=sha256_text(system_text),
            user_sha256=sha256_text(user_text),
            system_word_count=layer1.word_count,
            compaction_ratio_vs_baseline=ratio,
        )
