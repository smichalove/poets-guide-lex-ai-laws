"""Model client adapters and model-origin policy guard package.

Re-exports the abstract ``ModelClient`` contract, ``ModelResponse`` payload, and
``ModelPolicyGuard`` enforcement helper shared across live and offline replay adapters.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from lex_bench.adapters.base import ModelClient, ModelPolicyGuard, ModelResponse

__all__ = ["ModelClient", "ModelPolicyGuard", "ModelResponse"]
