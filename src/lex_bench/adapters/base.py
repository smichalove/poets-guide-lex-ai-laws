"""Abstract ModelClient interface and default model-origin policy guard.

Defines the backend-agnostic inference contract, normalized response container with
attempt-scoped timing bounds, and default restricted-origin model tag validation.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Literal

# Policy per research/AGENTS.md Section 6.2: restrict default model families to approved prefixes.
_RESTRICTED_ORIGIN_PREFIXES: tuple[str, ...] = (
    "qwen",
    "deepseek",
    "glm",
    "yi-",
    "yi:",
    "baichuan",
    "internlm",
    "kimi",
    "moonshot",
    "doubao",
    "ernie",
    "minimax",
    "hunyuan",
)


@dataclass(frozen=True, slots=True)
class ModelResponse:
    """Normalized model generation response with attempt-scoped timing bounds.

    Attributes:
        text (str): Generated completion text returned by the model backend.
        prompt_tokens (int): Number of input prompt tokens reported or estimated.
        eval_tokens (int): Number of output completion tokens reported or estimated.
        token_count_source (Literal["api_exact", "estimated"]): Provenance of token
            counts (exact backend telemetry vs local heuristic estimation).
        t0_epoch_s (float): UNIX epoch timestamp in seconds when the successful
            generation attempt began.
        t1_epoch_s (float): UNIX epoch timestamp in seconds when the successful
            generation attempt completed.
        model_digest (str): Immutable model digest recorded inside forensic trial leaves.
        applied_params (dict[str, Any]): Effective inference parameters applied during
            generation (context size, token cap, temperature, repeat penalty, think flag).
    """

    text: str
    prompt_tokens: int
    eval_tokens: int
    token_count_source: Literal["api_exact", "estimated"]
    t0_epoch_s: float
    t1_epoch_s: float
    model_digest: str
    applied_params: dict[str, Any]


class ModelPolicyGuard:
    """Enforce approved default model families unless explicitly overridden."""

    @staticmethod
    def assert_allowed(model_tag: str, *, allow_override: bool = False) -> None:
        """Validate that a model tag does not match a restricted default origin prefix.

        Normalizes ``model_tag`` by stripping whitespace, lowercasing, and inspecting
        the final ``/``-delimited path segment against ``_RESTRICTED_ORIGIN_PREFIXES``.
        Bypasses the check only when ``allow_override`` is explicitly ``True``.

        Args:
            model_tag (str): Backend model identifier or repository-qualified tag
                (for example ``"gemma4:26b"`` or ``"org/model:latest"``).
            allow_override (bool): When ``True``, bypasses the default restricted-origin
                policy gate for explicitly authorized experiments.

        Raises:
            ValueError: If ``allow_override`` is ``False`` and the normalized model
                name begins with a restricted-origin prefix.
        """
        if allow_override:
            return
        lowered = model_tag.strip().lower().split("/")[-1]
        for prefix in _RESTRICTED_ORIGIN_PREFIXES:
            if lowered.startswith(prefix):
                raise ValueError(
                    f"ModelPolicyGuard blocked restricted-origin default model tag: {model_tag}"
                )


class ModelClient(ABC):
    """Pluggable inference client contract for offline replay and live backends."""

    @abstractmethod
    def warmup(self, num_ctx: int) -> None:
        """Perform backend warmup without contaminating benchmark power windows.

        Args:
            num_ctx (int): Target context window size in tokens to prepare before timed
                benchmark trials start.
        """

    @abstractmethod
    def get_model_digest(self) -> str:
        """Return the immutable model digest string recorded inside forensic leaves.

        Returns:
            str: Stable digest or tagged identifier uniquely identifying the active
            model build for audit provenance.
        """

    @abstractmethod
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
        """Run a single completion with timing scoped strictly to the attempt.

        Args:
            system_prompt (str): System-level instruction prompt for the model.
            user_prompt (str): Per-unit user payload prompt to evaluate.
            num_ctx (int): Context window allocation in tokens.
            max_tokens (int): Maximum number of output tokens to generate.
            temperature (float): Sampling temperature (``0.0`` for greedy decoding).
            repeat_penalty (float): Multiplicative repetition penalty factor.
            think (bool): Whether backend chain-of-thought thinking mode is enabled.

        Returns:
            ModelResponse: Normalized generation output containing response text, token
            counts, provenance source, attempt epoch timestamps, digest, and parameters.
        """
