"""Paper 1 & 2 capacity router enforcing 26B-A4B vs 31B vs frontier boundaries."""

from __future__ import annotations

from lex_bench.lexicon import (
    ArchitectureClass,
    RenderTier,
    RoutingDecision,
    RoutingRequest,
)


class CapacityRouter:
    """Routes work respecting Ceiling = min(A_route(x_lex), K_param(theta)) and 16 GB VRAM caps."""

    @staticmethod
    def route(req: RoutingRequest) -> RoutingDecision:
        """Execute route."""
        if req.requires_open_world_recall:
            return RoutingDecision(
                selected_tier=RenderTier.V3_DENSE_ESCALATION,
                target_arch=ArchitectureClass.CLOUD_FRONTIER,
                model_tag="frontier-standard",
                num_ctx=max(8192, req.context_tokens),
                worker_slots=1,
                reason_code="OPEN_WORLD_PARAMETRIC_CEILING",
                parametric_ceiling_note="min(A_route, K_param) exceeds local closed-context recall.",
            )

        if req.ocr_char_count is not None and req.ocr_char_count < 500:
            return RoutingDecision(
                selected_tier=RenderTier.V3_DENSE_ESCALATION,
                target_arch=ArchitectureClass.DENSE_31B,
                model_tag="gemma4:31b",
                num_ctx=max(8192, req.context_tokens),
                worker_slots=1,
                reason_code="DEGRADED_STUB_ESCALATION",
                parametric_ceiling_note="26B-A4B STUB < 500 chars escalated to 31B Dense.",
            )

        if req.requires_zero_slip_orthography or req.word_count > 2000:
            return RoutingDecision(
                selected_tier=RenderTier.V3_DENSE_ESCALATION,
                target_arch=ArchitectureClass.DENSE_31B,
                model_tag="gemma4:31b",
                num_ctx=max(8192, req.context_tokens),
                worker_slots=1,
                reason_code="PRINT_ORTHOGRAPHY_ESCALATION",
                parametric_ceiling_note=">2,000w or zero-slip print task escalated to 31B Dense (0.00% slip).",
            )

        tight_vram = req.vram_gb_budget is not None and req.vram_gb_budget <= 16.0
        num_ctx = 8192 if tight_vram else max(8192, req.context_tokens)
        return RoutingDecision(
            selected_tier=RenderTier.V2_STEERED,
            target_arch=ArchitectureClass.SPARSE_MOE_26B_A4B,
            model_tag="gemma4:26b",
            num_ctx=num_ctx,
            worker_slots=1,
            reason_code="DEFAULT_26B_SINGLE_SLOT" if tight_vram else "DEFAULT_26B_MOE",
            parametric_ceiling_note="Closed-context task fits 26B-A4B Sparse MoE single-slot.",
        )
