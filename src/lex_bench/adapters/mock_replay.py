"""Offline deterministic MockReplayClient for zero-network CI and pytest verification."""

from __future__ import annotations

import time
from typing import Mapping

from lex_bench.adapters.base import ModelClient, ModelResponse
from lex_bench.lexical_auditor import estimate_tokens


class MockReplayClient(ModelClient):
    """Returns canned responses keyed by exact user_prompt or substring match."""

    def __init__(
        self,
        responses: Mapping[str, str] | None = None,
        *,
        default_text: str = "Mock response.",
        model_digest: str = "mock:v1",
    ) -> None:
        """Initialize instance state."""
        self._responses = dict(responses or {})
        self._default_text = default_text
        self._model_digest = model_digest

    def warmup(self, num_ctx: int) -> None:
        """Execute warmup."""
        return None

    def get_model_digest(self) -> str:
        """Execute get model digest."""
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
        """Execute generate."""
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
