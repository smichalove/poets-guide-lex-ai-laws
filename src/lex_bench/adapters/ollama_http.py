"""Stdlib Ollama HTTP adapter capturing attempt-scoped timing and ModelPolicyGuard checks."""

from __future__ import annotations

import json
import time
import urllib.request

from lex_bench.adapters.base import ModelClient, ModelPolicyGuard, ModelResponse
from lex_bench.lexical_auditor import estimate_tokens


class OllamaClient(ModelClient):
    """Lightweight /api/chat client targeting a local or explicitly configured Ollama URL."""

    def __init__(
        self,
        model_tag: str,
        *,
        base_url: str = "http://localhost:11434",
        timeout_s: int = 120,
        allow_policy_override: bool = False,
    ) -> None:
        """Initialize instance state."""
        ModelPolicyGuard.assert_allowed(model_tag, allow_override=allow_policy_override)
        self.model_tag = model_tag
        self.base_url = base_url.rstrip("/")
        self.timeout_s = timeout_s
        self._digest = f"ollama:{model_tag}"

    def warmup(self, num_ctx: int) -> None:
        """Execute warmup."""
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
        """Execute get model digest."""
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
        """Execute generate."""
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
        if isinstance(p_toks, int) and isinstance(e_toks, int):
            src = "api_exact"
        else:
            p_toks = estimate_tokens(system_prompt + " " + user_prompt)
            e_toks = estimate_tokens(text)
            src = "estimated"
        return ModelResponse(
            text=text,
            prompt_tokens=p_toks,
            eval_tokens=e_toks,
            token_count_source=src,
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
