"""Stdlib Ollama HTTP adapter capturing attempt-scoped timing and ModelPolicyGuard checks.

Communicates directly with an Ollama server over ``urllib.request`` without third-party
HTTP dependencies, resolving model SHA-256 digests on warmup and extracting exact API
token counts whenever returned by ``/api/chat``.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import json
import time
import urllib.request
from typing import Literal

from lex_bench.adapters.base import ModelClient, ModelPolicyGuard, ModelResponse
from lex_bench.lexical_auditor import estimate_tokens


class OllamaClient(ModelClient):
    """Lightweight ``/api/chat`` client targeting a local or configured Ollama URL."""

    def __init__(
        self,
        model_tag: str,
        *,
        base_url: str = "http://localhost:11434",
        timeout_s: int = 120,
        allow_policy_override: bool = False,
    ) -> None:
        """Initialize the Ollama HTTP client after validating model-origin policy.

        Args:
            model_tag (str): Ollama model tag to invoke (for example ``"gemma4:26b"``).
            base_url (str): Base HTTP URL of the target Ollama daemon; trailing slashes
                are normalized away.
            timeout_s (int): Per-request socket timeout in seconds for ``/api/chat``.
            allow_policy_override (bool): When ``True``, allows restricted-origin model
                tags through :class:`ModelPolicyGuard`.

        Raises:
            ValueError: If :meth:`ModelPolicyGuard.assert_allowed` rejects ``model_tag``.
        """
        ModelPolicyGuard.assert_allowed(model_tag, allow_override=allow_policy_override)
        self.model_tag = model_tag
        self.base_url = base_url.rstrip("/")
        self.timeout_s = timeout_s
        self._digest = f"ollama:{model_tag}"

    def warmup(self, num_ctx: int) -> None:
        """Query ``/api/tags`` to resolve the live model SHA-256 digest before trials.

        Performs a short-timeout metadata lookup without running generation so benchmark
        power windows remain uncontaminated. Leaves the fallback ``ollama:<model_tag>``
        digest intact if the server is unreachable or does not list a digest.

        Args:
            num_ctx (int): Target context window size in tokens (accepted for interface
                conformance with :class:`ModelClient`).
        """
        try:
            req = urllib.request.Request(f"{self.base_url}/api/tags", method="GET")
            with urllib.request.urlopen(req, timeout=5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            for item in data.get("models", ()):
                if item.get("name") == self.model_tag and item.get("digest"):
                    self._digest = f"sha256:{item['digest']}"
                    break
        except Exception:
            return None

    def get_model_digest(self) -> str:
        """Return the resolved ``sha256:`` digest or fallback ``ollama:<tag>`` string.

        Returns:
            str: Model digest recorded into trial evidence leaves.
        """
        return self._digest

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
        """Send a non-streaming ``/api/chat`` completion request to Ollama.

        Captures ``t0_epoch_s`` and ``t1_epoch_s`` strictly around the HTTP request and
        response read. Uses Ollama's exact ``prompt_eval_count`` and ``eval_count``
        integers when both are present (tagging ``token_count_source="api_exact"``),
        and otherwise falls back to :func:`estimate_tokens` (tagging ``"estimated"``).

        Args:
            system_prompt (str): System role message content.
            user_prompt (str): User role message content.
            num_ctx (int): Context window allocation sent as ``options.num_ctx``.
            max_tokens (int): Output token cap sent as ``options.num_predict``.
            temperature (float): Sampling temperature sent as ``options.temperature``.
            repeat_penalty (float): Repetition penalty sent as ``options.repeat_penalty``.
            think (bool): Whether Ollama reasoning/thinking output is requested.

        Returns:
            ModelResponse: Normalized response containing generated text, exact or
            estimated token counts, timing bounds, resolved digest, and applied options.
        """
        payload = {
            "model": self.model_tag,
            "stream": False,
            "think": think,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "options": {
                "num_ctx": num_ctx,
                "num_predict": max_tokens,
                "temperature": temperature,
                "repeat_penalty": repeat_penalty,
            },
        }
        body = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            f"{self.base_url}/api/chat",
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        t0 = time.time()
        with urllib.request.urlopen(req, timeout=self.timeout_s) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
        t1 = time.time()

        text = str(raw.get("message", {}).get("content", ""))
        p_toks = raw.get("prompt_eval_count")
        e_toks = raw.get("eval_count")
        token_count_source: Literal["api_exact", "estimated"]
        if isinstance(p_toks, int) and isinstance(e_toks, int):
            token_count_source = "api_exact"
        else:
            p_toks = estimate_tokens(system_prompt + " " + user_prompt)
            e_toks = estimate_tokens(text)
            token_count_source = "estimated"
        return ModelResponse(
            text=text,
            prompt_tokens=p_toks,
            eval_tokens=e_toks,
            token_count_source=token_count_source,
            t0_epoch_s=t0,
            t1_epoch_s=t1,
            model_digest=self._digest,
            applied_params={
                "num_ctx": num_ctx,
                "max_tokens": max_tokens,
                "temperature": temperature,
                "repeat_penalty": repeat_penalty,
                "think": think,
            },
        )
