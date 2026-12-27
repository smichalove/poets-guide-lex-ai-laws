"""Abstract ModelClient interface and default model-origin policy guard."""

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
    """Normalized model generation response with attempt-scoped timing bounds."""

    text: str
    prompt_tokens: int
    eval_tokens: int
    token_count_source: Literal["api_exact", "estimated"]
    t0_epoch_s: float
    t1_epoch_s: float
    model_digest: str
    applied_params: dict[str, Any]


class ModelPolicyGuard:
    """Enforces approved default model families unless explicitly overridden."""

    @staticmethod
    def assert_allowed(model_tag: str, *, allow_override: bool = False) -> None:
        """Execute assert allowed."""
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
        """Performs backend warmup without contaminating benchmark power windows."""

    @abstractmethod
    def get_model_digest(self) -> str:
        """Returns immutable model digest string recorded inside forensic leaves."""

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
        """Executes a single completion with t0/t1 scoped strictly to the successful attempt."""
