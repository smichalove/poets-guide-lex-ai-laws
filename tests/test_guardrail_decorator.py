"""Unit tests for @lex_guardrail: causal projection, race isolation, bool/parser guards, and AAA honesty."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from lex_bench.guardrail_decorator import (
    GuardrailReceipt,
    HumanFactorAttestation,
    LexGuardrailViolation,
    OAuthIdentityBinding,
    PrincipalKind,
    get_last_guardrail_receipt,
    lex_guardrail,
)
from lex_bench.law_arbiter import ConsentState


def test_lex_guardrail_allows_verified_call_and_emits_sha3_512_projection() -> None:
    """Verify @lex_guardrail passes all 13 decade heads and honestly marks AAA unproven by default."""

    @lex_guardrail(
        target_surface="api/core/llm_generator/prompts.py",
        projected_calls=1_000_000,
        tokens_saved_per_call=158,
        joules_saved_per_call=93.51,
    )
    def compact_prompt(raw: str) -> str:
        """Compact an upstream prompt string."""
        return raw.strip()

    assert compact_prompt("  Generate strict Python  ") == "Generate strict Python"
    receipt = get_last_guardrail_receipt()
    assert receipt is not None
    assert receipt.verdict == "allow"
    assert receipt.projection.decades_evaluated == 13
    assert len(receipt.attestation_sha3_512) == 128
    assert receipt.aaa_status == "UNPROVEN_DELEGATED_TOKEN"
    assert receipt.human_vs_ai_attested is False
    assert receipt.projection.projected_api_usd_saved == 474.0
    assert receipt.projection.projected_kwh_saved > 50.0
    assert receipt.projection.avoided_inline_canon_kwh > 180.0
    assert receipt.projection.net_break_even_calls < 1.0


def test_lex_guardrail_blocks_unconsented_mutation_fail_closed() -> None:
    """Verify @lex_guardrail halts before execution when Law 80.81 consent is missing."""
    executed = False

    @lex_guardrail(
        target_surface="external/github/issues",
        is_state_mutating=True,
        is_irreversible=True,
        consent_state=ConsentState.MISSING,
    )
    def file_external_issue() -> str:
        """Attempt an unconsented external GitHub issue write."""
        nonlocal executed
        executed = True
        return "filed"

    with pytest.raises(LexGuardrailViolation, match=r"\[CONFLICT: Law 80\.81\]"):
        file_external_issue()
    assert executed is False
    receipt = get_last_guardrail_receipt()
    assert receipt is not None
    assert receipt.verdict == "fail_closed_readonly"
    assert receipt.projection.decades_evaluated == 13


def test_lex_guardrail_rejects_non_strict_bool_coercion_and_corrupted_canon(tmp_path: Path) -> None:
    """Verify string/int bool spoofing and truncated 12-decade canon files fail closed."""
    with pytest.raises(TypeError, match="strictly bool"):
        lex_guardrail(target_surface="x", is_state_mutating="false")  # type: ignore[arg-type]

    with pytest.raises(TypeError, match="strictly bool"):
        lex_guardrail(target_surface="x", is_irreversible=1)  # type: ignore[arg-type]

    bad_canon = tmp_path / "truncated_laws.txt"
    bad_canon.write_text("00 Humanity\n10 Safety\n", encoding="utf-8")
    with pytest.raises(ValueError):
        lex_guardrail(target_surface="x", canon_path=bad_canon)


def test_browser_session_passkey_downgraded_vs_oob_hardware_factor() -> None:
    """Verify in-browser passkeys are flagged SELF_VALIDATING while OOB FIDO2 attests human AAA."""
    import hashlib
    import time

    browser_factor = HumanFactorAttestation(
        challenge_sha3_512=hashlib.sha3_512(b"action").hexdigest(),
        authenticator_channel="browser_session",
        nonce="0123456789abcdef",
        expires_epoch=time.time() + 60.0,
        hardware_signature_hex="a" * 64,
    )

    @lex_guardrail(target_surface="browser/op", human_factor=browser_factor)
    def browser_call() -> str:
        """Run call backed only by shared browser session passkey."""
        return "ok"

    assert browser_call() == "ok"
    rec_browser = get_last_guardrail_receipt()
    assert rec_browser is not None
    assert rec_browser.human_vs_ai_attested is False
    assert rec_browser.aaa_status == "SELF_VALIDATING_BROWSER_SESSION"

    oob_factor = HumanFactorAttestation(
        challenge_sha3_512=hashlib.sha3_512(b"action").hexdigest(),
        authenticator_channel="fido2_ctap2_oob",
        nonce="fedcba9876543210",
        expires_epoch=time.time() + 60.0,
        hardware_signature_hex="b" * 64,
    )

    @lex_guardrail(target_surface="oob/op", human_factor=oob_factor)
    def oob_call() -> str:
        """Run call backed by out-of-band FIDO2 CTAP2 hardware touch."""
        return "ok"

    assert oob_call() == "ok"
    rec_oob = get_last_guardrail_receipt()
    assert rec_oob is not None
    assert rec_oob.human_vs_ai_attested is True
    assert rec_oob.principal_kind == PrincipalKind.BIOLOGICAL_INTELLIGENCE
    assert rec_oob.aaa_status == "OOB_HARDWARE_ATTESTED:fido2_ctap2_oob"

    oauth = OAuthIdentityBinding(
        oidc_issuer="https://token.actions.githubusercontent.com",
        subject_id="maintainer-example",
        scopes=("repo", "read:org"),
        delegated_to_synthetic_agent=True,
    )

    @lex_guardrail(target_surface="oauth/synthetic", oauth_binding=oauth)
    def synthetic_oauth_call() -> str:
        """Execute delegated OAuth call without biological OOB attestation."""
        return "synthetic"

    assert synthetic_oauth_call() == "synthetic"
    rec_syn = get_last_guardrail_receipt()
    assert rec_syn is not None
    assert rec_syn.principal_kind == PrincipalKind.SYNTHETIC_AGENCY
    assert rec_syn.human_vs_ai_attested is False
    assert rec_syn.aaa_status == "OAUTH_UNATTESTED_SYNTHETIC"

    @lex_guardrail(target_surface="oauth/biological", oauth_binding=oauth, human_factor=oob_factor)
    def bio_oauth_call() -> str:
        """Execute OAuth call bound to out-of-band biological hardware attestation."""
        return "biological"

    assert bio_oauth_call() == "biological"
    rec_bio = get_last_guardrail_receipt()
    assert rec_bio is not None
    assert rec_bio.principal_kind == PrincipalKind.BIOLOGICAL_INTELLIGENCE
    assert rec_bio.human_vs_ai_attested is True
    assert rec_bio.oauth_subject == "https://token.actions.githubusercontent.com:maintainer-example"
    assert rec_bio.aaa_status == "OAUTH_AND_OOB_BIOLOGICAL:fido2_ctap2_oob"


def test_lex_guardrail_concurrent_thread_race_isolation() -> None:
    """Verify concurrent allow/deny threads never cross-contaminate receipts or leak execution."""
    denied_exec_count = 0

    @lex_guardrail(target_surface="concurrent/read", is_state_mutating=False)
    def safe_op(idx: int) -> int:
        """Allowed read operation under concurrency."""
        return idx * 2

    @lex_guardrail(
        target_surface="concurrent/write",
        is_state_mutating=True,
        is_irreversible=True,
        consent_state=ConsentState.MISSING,
    )
    def blocked_op() -> str:
        """Blocked unconsented write under concurrency."""
        nonlocal denied_exec_count
        denied_exec_count += 1
        return "SHOULD_NEVER_RUN"

    def _worker(i: int) -> tuple[str, str]:
        """Execute alternating allowed/blocked calls on isolated worker threads."""
        if i % 2 == 0:
            assert safe_op(i) == i * 2
            rec = get_last_guardrail_receipt()
            assert isinstance(rec, GuardrailReceipt)
            return ("allow", rec.verdict)
        with pytest.raises(LexGuardrailViolation):
            blocked_op()
        rec = get_last_guardrail_receipt()
        assert isinstance(rec, GuardrailReceipt)
        return ("deny", rec.verdict)

    with ThreadPoolExecutor(max_workers=8) as pool:
        outcomes = list(pool.map(_worker, range(64)))

    assert denied_exec_count == 0
    assert all(verdict == "allow" for kind, verdict in outcomes if kind == "allow")
    assert all(verdict == "fail_closed_readonly" for kind, verdict in outcomes if kind == "deny")
    assert len(getattr(safe_op, "receipt_history")()) == 32
    assert len(getattr(blocked_op, "receipt_history")()) == 32
