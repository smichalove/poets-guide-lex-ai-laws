"""Offline deterministic MockReplayClient for zero-network CI and pytest verification.

Implements ``ModelClient`` using an in-memory lookup table with exact-match, substring,
and default-text fallback semantics and heuristic token estimation.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import time
from typing import Mapping

from lex_bench.adapters.base import ModelClient, ModelResponse
from lex_bench.lexical_auditor import estimate_tokens


class MockReplayClient(ModelClient):
    """Return canned responses keyed by exact ``user_prompt`` or substring match."""

    def __init__(
        self,
        responses: Mapping[str, str] | None = None,
        *,
        default_text: str = "Mock response.",
        model_digest: str = "mock:v1",
    ) -> None:
        """Initialize the offline mock replay adapter with canned response mappings.

        Args:
            responses (Mapping[str, str] | None): Optional mapping from exact prompt
                strings or prompt substrings to deterministic reply text.
            default_text (str): Fallback text returned when no key matches the prompt.
            model_digest (str): Static model digest reported for forensic provenance.
        """
        self._responses = dict(responses or {})
        self._default_text = default_text
        self._model_digest = model_digest

    def warmup(self, num_ctx: int) -> None:
        """Perform a no-op warmup for the offline replay backend.

        Args:
            num_ctx (int): Requested context window size in tokens (unused by replay).
        """
        return None

    def get_model_digest(self) -> str:
        """Return the configured static digest string for this mock replay client.

        Returns:
            str: Immutable mock model digest string (defaults to ``"mock:v1"``).
        """
        return self._model_digest

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        num_ctx: int,
        max_tokens: int,
        temperature: float = 0.0,
        repeat_penalty: float = 1.0,
        think: bool = False,
    ) -> ModelResponse:
        """Resolve a canned completion offline and wrap it in a ``ModelResponse``.

        Looks up ``user_prompt`` by exact key match first, then falls back to the first
        insertion-ordered key contained as a substring of ``user_prompt``, and finally
        to ``default_text``. Estimates prompt and completion token counts locally and
        tags ``token_count_source`` as ``"estimated"``.

        Args:
            system_prompt (str): System instruction prompt included in token estimation.
            user_prompt (str): User prompt matched against the canned response mapping.
            num_ctx (int): Context window size recorded in ``applied_params``.
            max_tokens (int): Output token budget recorded in ``applied_params``.
            temperature (float): Sampling temperature recorded in ``applied_params``.
            repeat_penalty (float): Repetition penalty recorded in ``applied_params``.
            think (bool): Thinking-mode toggle recorded in ``applied_params``.

        Returns:
            ModelResponse: Deterministic replay response with estimated token counts,
            monotonic wall-clock timestamps, mock digest, and applied parameters.
        """
        t0 = time.time()
        text = self._responses.get(user_prompt)
        if text is None:
            for key, val in self._responses.items():
                if key in user_prompt:
                    text = val
                    break
        if text is None:
            text = self._default_text
        t1 = time.time()
        return ModelResponse(
            text=text,
            prompt_tokens=estimate_tokens(system_prompt + " " + user_prompt),
            eval_tokens=estimate_tokens(text),
            token_count_source="estimated",
            t0_epoch_s=t0,
            t1_epoch_s=max(t0, t1),
            model_digest=self._model_digest,
            applied_params={
                "num_ctx": num_ctx,
                "max_tokens": max_tokens,
                "temperature": temperature,
                "repeat_penalty": repeat_penalty,
                "think": think,
            },
        )
