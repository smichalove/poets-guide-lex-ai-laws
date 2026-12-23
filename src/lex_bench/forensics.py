"""Paper 2 & Law 90.92 offline 4-stage forensic evidence bundle builder and verifier."""

from __future__ import annotations

from typing import Any, Mapping, Sequence

from lex_bench.canonical import canonical_json, sha256_canonical
from lex_bench.custody import CustodySetObject, ForensicEvidenceBundle, IntegrityReport, merkle_root
from lex_bench.telemetry.base import InstrumentationMetadata


def compute_trial_leaf(trial: Mapping[str, Any]) -> str:
    """Computes deterministic SHA-256 leaf digest for a single completed trial record."""
    envelope = {
        "input_cso_merkle_root": trial["input_cso_merkle_root"],
        "unit_sha256": trial["unit_sha256"],
        "track_membership": list(trial["track_membership"]),
        "arm": trial["arm"],
        "repeat_idx": int(trial["repeat_idx"]),
        "prompt_sha256": trial["prompt_sha256"],
        "model_digest": trial["model_digest"],
        "raw_output": trial["raw_output"],
        "power_window": trial["power_window"],
        "gate_results": trial["gate_results"],
    }
    return sha256_canonical(envelope)


def build_evidence_bundle(
    cso: CustodySetObject,
    trials: Sequence[Mapping[str, Any]],
    report_obj: Mapping[str, Any],
    *,
    model_digests: Mapping[str, str],
    instrumentation: InstrumentationMetadata,
    disclaimer_present: bool,
) -> ForensicEvidenceBundle:
    """Folds sorted trial leaves into run_evidence_merkle_root anchored to input CSO root."""
    leaves = tuple(sorted(compute_trial_leaf(t) for t in trials))
    run_root = merkle_root([leaf.encode("ascii") for leaf in leaves])
    report_digest = sha256_canonical(report_obj)
    return ForensicEvidenceBundle(
        input_cso_merkle_root=cso.merkle_root_sha256,
        parent_hash_sha256=cso.merkle_root_sha256,
        trial_leaves_sha256=leaves,
        run_evidence_merkle_root_sha256=run_root,
        report_digest_sha256=report_digest,
        model_digests=dict(sorted(model_digests.items())),
        instrumentation=instrumentation,
        disclaimer_present=disclaimer_present,
    )


def verify_bundle_offline(
    cso: CustodySetObject,
    bundle: ForensicEvidenceBundle,
    trials: Sequence[Mapping[str, Any]],
    report_obj: Mapping[str, Any],
) -> IntegrityReport:
    """Runs 4-stage offline forensic audit; returns exit_code 0 (clean) or 3 (tampered)."""
    stages: dict[str, bool] = {}

    # Stage 1: Re-verify input CSO Merkle root.
    recomputed_cso_root = merkle_root([canonical_json(u) for u in sorted(cso.units, key=lambda x: x.unit_id)])
    s1_ok = (
        recomputed_cso_root == cso.merkle_root_sha256
        and bundle.input_cso_merkle_root == cso.merkle_root_sha256
        and bundle.parent_hash_sha256 == cso.merkle_root_sha256
    )
    stages["stage1_cso_root"] = s1_ok
    if not s1_ok:
        return IntegrityReport(
            verified=False,
            exit_code=3,
            stage_results=stages,
            offending_unit_id=None,
            detail="TAMPER_DETECTED: input CSO Merkle root mismatch.",
        )

    # Stage 2: Re-verify every trial leaf digest and pinpoint first mismatch.
    recomputed_leaves: list[str] = []
    for trial in trials:
        recomputed = compute_trial_leaf(trial)
        recorded = trial.get("trial_evidence_sha256")
        if recorded != recomputed:
            stages["stage2_trial_leaves"] = False
            return IntegrityReport(
                verified=False,
                exit_code=3,
                stage_results=stages,
                offending_unit_id=str(trial.get("unit_id") or "unknown"),
                detail=f"TAMPER_DETECTED: trial leaf digest mismatch for unit {trial.get('unit_id')}.",
            )
        recomputed_leaves.append(recomputed)
    sorted_leaves = tuple(sorted(recomputed_leaves))
    s2_ok = sorted_leaves == bundle.trial_leaves_sha256
    stages["stage2_trial_leaves"] = s2_ok
    if not s2_ok:
        return IntegrityReport(
            verified=False,
            exit_code=3,
            stage_results=stages,
            offending_unit_id=None,
            detail="TAMPER_DETECTED: trial leaf set does not match bundle manifest.",
        )

    # Stage 3: Re-verify run_evidence_merkle_root_sha256.
    recomputed_run_root = merkle_root([leaf.encode("ascii") for leaf in sorted_leaves])
    s3_ok = recomputed_run_root == bundle.run_evidence_merkle_root_sha256
    stages["stage3_run_evidence_root"] = s3_ok
    if not s3_ok:
        return IntegrityReport(
            verified=False,
            exit_code=3,
            stage_results=stages,
            offending_unit_id=None,
            detail="TAMPER_DETECTED: run_evidence_merkle_root_sha256 mismatch.",
        )

    # Stage 4: Re-verify report_digest_sha256.
    recomputed_report = sha256_canonical(report_obj)
    s4_ok = recomputed_report == bundle.report_digest_sha256
    stages["stage4_report_digest"] = s4_ok
    if not s4_ok:
        return IntegrityReport(
            verified=False,
            exit_code=3,
            stage_results=stages,
            offending_unit_id=None,
            detail="TAMPER_DETECTED: report_digest_sha256 mismatch.",
        )

    return IntegrityReport(
        verified=True,
        exit_code=0,
        stage_results=stages,
        offending_unit_id=None,
        detail="VERIFIED: all 4 offline forensic custody stages passed.",
    )
