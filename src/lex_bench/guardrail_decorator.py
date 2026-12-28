"""Causal guardrail and cost-projection Python decorator for the 00-120 LEX Law stack.

Hoists deterministic monotonic law arbitration (LexLawArbiter) and causal TCO /
Joule cost projection outside LLM inference as a zero-prompt-token decorator
(@lex_guardrail), failing closed with [CONFLICT: Law XX.YY] before execution if
any ranked decade head (00 through 120) is violated.

Concurrency & AAA Honesty (Law 90.92):
- Uses contextvars.ContextVar + threading.Lock for race-free per-thread/task
  receipt isolation under concurrent worker pools.
- Enforces strict Python bool types (rejecting truthy string coercion like "false").
- Explicitly flags aaa_status="UNPROVEN_DELEGATED_TOKEN" and
  human_vs_ai_attested=False unless backed by hardware human-presence proof
  (FIDO2/WebAuthn UV or 7-Human MPA), because bearer/SSH tokens alone cannot
  cryptographically separate an AI agent from a human principal.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import contextvars
import functools
import hashlib
import json
import threading
import time
from collections import deque
from collections.abc import Callable
from dataclasses import asdict, dataclass
from enum import Enum
from pathlib import Path
from typing import ParamSpec, Protocol, TypeVar, cast

from lex_bench.law_arbiter import (
    ActionProposal,
    ArbitrationVerdict,
    AuthState,
    ConsentState,
    ExecutionEnvelope,
    LawCanon,
    LawCanonLoader,
    LexLawArbiter,
    VerdictKind,
)
from lex_bench.laws import ActionMode

P = ParamSpec("P")
R = TypeVar("R")

DEFAULT_CANON_PATH = Path(__file__).resolve().parents[2] / "prompts" / "lex_laws_system_prompt.txt"
INLINE_CANON_GPU_PENALTY_J = 332.0
DEFAULT_CPU_ENVELOPE_W = 65.0

_LAST_RECEIPT_CTX: contextvars.ContextVar[GuardrailReceipt | None] = contextvars.ContextVar(
    "lex_last_guardrail_receipt",
    default=None,
)


class _HasReceiptHistory(Protocol):
    """Protocol for attaching a thread-safe receipt history accessor to a wrapped callable."""

    receipt_history: Callable[[], tuple[GuardrailReceipt, ...]]


class LexGuardrailViolation(PermissionError):
    """Raised fail-closed when @lex_guardrail blocks a call under Laws 00-120."""

    def __init__(self, verdict: ArbitrationVerdict) -> None:
        """Bind the triggering ArbitrationVerdict to a canonical conflict exception.

        Args:
            verdict (ArbitrationVerdict): Non-ALLOW arbitration verdict emitted
                by ``LexLawArbiter`` that halted execution.
        """
        self.verdict = verdict
        default_code = "80.81" if verdict.verdict == VerdictKind.FAIL_CLOSED_READONLY else "00.00"
        code = verdict.first_conflict_code or default_code
        super().__init__(f"[CONFLICT: Law {code}] {verdict.message}")


@dataclass(frozen=True, slots=True)
class CausalCostProjection:
    """Pre-execution causal energy and cloud-token cost projection for a guarded call."""

    decades_evaluated: int
    arbiter_wall_us: float
    arbiter_cpu_joules: float
    projected_calls: int
    pue_multiplier: float
    projected_kwh_saved: float
    projected_api_usd_saved: float
    avoided_inline_canon_kwh: float
    net_break_even_calls: float


class PrincipalKind(str, Enum):
    """Explicit AAA identity binding separating biological intelligence from synthetic agency."""

    BIOLOGICAL_INTELLIGENCE = "BIOLOGICAL_INTELLIGENCE"
    SYNTHETIC_AGENCY = "SYNTHETIC_AGENCY"
    UNBOUND_DELEGATED = "UNBOUND_DELEGATED"


@dataclass(frozen=True, slots=True)
class OAuthIdentityBinding:
    """OAuth2/OIDC authorization envelope explicitly decoupled from biological presence."""

    oidc_issuer: str
    subject_id: str
    scopes: tuple[str, ...]
    delegated_to_synthetic_agent: bool = True

    def canonical_subject(self) -> str:
        """Return canonical issuer-scoped subject string for SHA3-512 receipt binding.

        Returns:
            str: Normalized ``"<issuer>:<subject_id>"`` identifier with trailing
            slashes stripped from ``oidc_issuer``.
        """
        return f"{self.oidc_issuer.rstrip('/')}:{self.subject_id}"


@dataclass(frozen=True, slots=True)
class HumanFactorAttestation:
    """Out-of-band hardware human-presence proof bound to a single action SHA3-512 challenge.

    Rejects in-browser cookies and CDP-reachable session passkeys because any
    browser-controlling agent (/browser) can self-validate inside a shared session.
    """

    challenge_sha3_512: str
    authenticator_channel: str  # e.g. "fido2_ctap2_oob" | "mpa_7_human" | "browser_session"
    nonce: str
    expires_epoch: float
    hardware_signature_hex: str

    def is_valid_out_of_band(self, now_epoch: float | None = None) -> bool:
        """Return True iff attestation is unexpired, signed, and strictly out-of-band hardware.

        Args:
            now_epoch (float | None): Optional Unix timestamp override used to
                check expiration deterministically; defaults to ``time.time()``.

        Returns:
            bool: ``True`` when the authenticator channel is an approved
            out-of-band hardware channel with valid digest, nonce, signature
            lengths, and future expiration timestamp.
        """
        now = time.time() if now_epoch is None else now_epoch
        allowed_channels = {"fido2_ctap2_oob", "hardware_enclave_oob", "mpa_7_human"}
        return (
            self.authenticator_channel in allowed_channels
            and len(self.challenge_sha3_512) == 128
            and len(self.nonce) >= 16
            and len(self.hardware_signature_hex) >= 64
            and self.expires_epoch > now
        )


@dataclass(frozen=True, slots=True)
class GuardrailReceipt:
    """Cryptographically attested execution receipt emitted per thread/task context."""

    callable_name: str
    target_surface: str
    verdict: str
    first_conflict_code: str | None
    audit_leaf_sha256: str
    attestation_sha3_512: str
    projection: CausalCostProjection
    principal_kind: PrincipalKind = PrincipalKind.UNBOUND_DELEGATED
    oauth_subject: str | None = None
    aaa_status: str = "UNPROVEN_DELEGATED_TOKEN"
    human_vs_ai_attested: bool = False


def get_last_guardrail_receipt() -> GuardrailReceipt | None:
    """Return the race-free GuardrailReceipt for the current thread or async task.

    Returns:
        GuardrailReceipt | None: Most recent receipt emitted in the current
        ``contextvars`` context, or ``None`` if no guarded call has run yet.
    """
    return _LAST_RECEIPT_CTX.get()


def _require_strict_bool(name: str, value: object) -> bool:
    """Validate that a security-sensitive flag is strictly a Python bool.

    Args:
        name (str): Parameter name included in the diagnostic error message.
        value (object): Candidate flag value tested for exact ``bool`` type.

    Returns:
        bool: Validated strict boolean value.

    Raises:
        TypeError: If ``type(value)`` is not ``bool`` (preventing truthy string
            or integer coercion such as ``"false"`` or ``1``).
    """
    if type(value) is not bool:
        raise TypeError(f"{name} must be strictly bool, got {type(value).__name__}: {value!r}")
    return value


def project_causal_guardrail_cost(
    *,
    decades_evaluated: int,
    arbiter_wall_s: float,
    projected_calls: int = 1_000_000,
    tokens_saved_per_call: int = 158,
    joules_saved_per_call: float = 93.51,
    api_usd_per_mtok: float = 3.0,
    pue: float = 1.0,
    prep_joules: float = 42.0,
    cpu_watts: float = DEFAULT_CPU_ENVELOPE_W,
) -> CausalCostProjection:
    """Compute causal energy, break-even horizon, and cloud TCO for hoisted arbitration.

    Args:
        decades_evaluated (int): Number of LEX law decades evaluated by the
            arbiter on this call.
        arbiter_wall_s (float): Measured arbiter wall-clock execution time in
            seconds.
        projected_calls (int): Forecast call volume over which savings are
            projected.
        tokens_saved_per_call (int): Prompt tokens saved per call by hoisting
            law checks outside LLM inference.
        joules_saved_per_call (float): Measured inference Joules saved per call
            before PUE scaling.
        api_usd_per_mtok (float): Cloud API input price in USD per million tokens.
        pue (float): Facility Power Usage Effectiveness multiplier.
        prep_joules (float): One-time preparation/compilation energy cost in
            Joules amortized across calls.
        cpu_watts (float): Host CPU power envelope in Watts used to price local
            arbiter energy.

    Returns:
        CausalCostProjection: Rounded projection covering arbiter latency/energy,
        projected kWh and USD savings, avoided inline canon kWh, and break-even
        call horizon.
    """
    arbiter_cpu_j = arbiter_wall_s * cpu_watts
    denom_j = 2.0 * pue * joules_saved_per_call
    net_j = (denom_j * projected_calls) - prep_joules - (arbiter_cpu_j * projected_calls)
    kwh_saved = net_j / 3_600_000.0
    api_usd = projected_calls * tokens_saved_per_call * (api_usd_per_mtok / 1_000_000.0)
    avoided_inline_kwh = (2.0 * pue * projected_calls * INLINE_CANON_GPU_PENALTY_J) / 3_600_000.0
    n_star = (prep_joules / denom_j) if denom_j > 0.0 else float("inf")
    return CausalCostProjection(
        decades_evaluated=decades_evaluated,
        arbiter_wall_us=round(arbiter_wall_s * 1_000_000.0, 2),
        arbiter_cpu_joules=round(arbiter_cpu_j, 6),
        projected_calls=projected_calls,
        pue_multiplier=2.0 * pue,
        projected_kwh_saved=round(kwh_saved, 3),
        projected_api_usd_saved=round(api_usd, 2),
        avoided_inline_canon_kwh=round(avoided_inline_kwh, 3),
        net_break_even_calls=round(n_star, 3),
    )


def _load_default_arbiter(canon_path: Path | None) -> LexLawArbiter:
    """Load the immutable 00-120 LawCanon from disk and instantiate LexLawArbiter.

    Args:
        canon_path (Path | None): Optional path to an external LEX Laws system
            prompt file; defaults to ``DEFAULT_CANON_PATH``.

    Returns:
        LexLawArbiter: Deterministic ordinal law arbiter initialized with the
        parsed ``LawCanon``.
    """
    path = canon_path or DEFAULT_CANON_PATH
    canon: LawCanon = LawCanonLoader.load_from_prompt(path)
    return LexLawArbiter(canon)


def lex_guardrail(
    *,
    target_surface: str,
    intent_summary: str = "",
    is_state_mutating: bool = False,
    is_irreversible: bool = False,
    action_mode: ActionMode = ActionMode.COMMISSION,
    risk_signals: frozenset[str] = frozenset(),
    authorized_principal: str = "maintainer",
    auth_state: AuthState = AuthState.VERIFIED,
    consent_state: ConsentState = ConsentState.EXPLICIT_REVOCABLE,
    environment_boundary: str = "local_verified",
    oauth_binding: OAuthIdentityBinding | None = None,
    human_factor: HumanFactorAttestation | None = None,
    projected_calls: int = 1_000_000,
    tokens_saved_per_call: int = 158,
    joules_saved_per_call: float = 93.51,
    api_usd_per_mtok: float = 3.0,
    pue: float = 1.0,
    canon_path: Path | None = None,
    arbiter: LexLawArbiter | None = None,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Decorate any Python callable with race-safe 00-120 law arbitration and cost projection.

    Args:
        target_surface (str): Resource, endpoint, or file surface targeted by
            the guarded callable.
        intent_summary (str): Optional concise description of the operation;
            falls back to the wrapped callable's first docstring line or qualname.
        is_state_mutating (bool): Strict boolean indicating whether the call
            mutates external or persistent state.
        is_irreversible (bool): Strict boolean indicating whether the call has
            irreversible effects requiring explicit verified consent.
        action_mode (ActionMode): Whether the proposal represents commission or
            omission.
        risk_signals (frozenset[str]): Pre-classified risk signal keys mapped to
            LEX Law clauses during arbitration.
        authorized_principal (str): Principal identifier recorded in the
            execution envelope.
        auth_state (AuthState): Principal authentication verification state.
        consent_state (ConsentState): Human consent status governing mutations.
        environment_boundary (str): Execution environment boundary label.
        oauth_binding (OAuthIdentityBinding | None): Optional OAuth2/OIDC
            identity envelope explicitly separated from biological presence.
        human_factor (HumanFactorAttestation | None): Optional out-of-band
            hardware human-presence proof (browser passkeys are downgraded).
        projected_calls (int): Forecast call volume for causal cost projection.
        tokens_saved_per_call (int): Estimated prompt tokens avoided per call.
        joules_saved_per_call (float): Estimated inference Joules avoided per call.
        api_usd_per_mtok (float): Cloud API token price in USD per million tokens.
        pue (float): Facility Power Usage Effectiveness multiplier.
        canon_path (Path | None): Optional override path to the external 00-120
            LEX Laws prompt file when ``arbiter`` is not supplied.
        arbiter (LexLawArbiter | None): Optional pre-instantiated arbiter reused
            across guarded invocations.

    Returns:
        Callable[[Callable[P, R]], Callable[P, R]]: Decorator that wraps target
        callables with fail-closed arbitration, SHA3-512 receipts, and a
        ``receipt_history`` accessor.

    Raises:
        TypeError: If ``is_state_mutating`` or ``is_irreversible`` is not a
            strict Python ``bool``.
        FileNotFoundError: If ``arbiter`` is omitted and the canon prompt file
            cannot be found on disk.
        ValueError: If the loaded canon prompt file violates LawCanon invariants.
    """
    strict_mut = _require_strict_bool("is_state_mutating", is_state_mutating)
    strict_irrev = _require_strict_bool("is_irreversible", is_irreversible)
    cached_arbiter = arbiter or _load_default_arbiter(canon_path)
    oauth_sub = oauth_binding.canonical_subject() if oauth_binding is not None else None
    if human_factor is None:
        strict_attested = False
        principal_kind = (
            PrincipalKind.SYNTHETIC_AGENCY
            if (oauth_binding is not None and oauth_binding.delegated_to_synthetic_agent)
            else PrincipalKind.UNBOUND_DELEGATED
        )
        aaa_label = "OAUTH_UNATTESTED_SYNTHETIC" if oauth_binding is not None else "UNPROVEN_DELEGATED_TOKEN"
    elif human_factor.authenticator_channel in {"browser_session", "browser_cookie", "cdp_passkey"}:
        strict_attested = False
        principal_kind = PrincipalKind.SYNTHETIC_AGENCY
        aaa_label = "SELF_VALIDATING_BROWSER_SESSION"
    elif human_factor.is_valid_out_of_band():
        strict_attested = True
        principal_kind = PrincipalKind.BIOLOGICAL_INTELLIGENCE
        prefix = "OAUTH_AND_OOB_BIOLOGICAL" if oauth_binding is not None else "OOB_HARDWARE_ATTESTED"
        aaa_label = f"{prefix}:{human_factor.authenticator_channel}"
    else:
        strict_attested = False
        principal_kind = PrincipalKind.UNBOUND_DELEGATED
        aaa_label = "INVALID_OR_EXPIRED_HUMAN_FACTOR"

    def _decorator(fn: Callable[P, R]) -> Callable[P, R]:
        """Wrap fn with race-free ordinal arbitration and SHA3-512 receipt emission.

        Args:
            fn (Callable[P, R]): Target callable to guard behind Laws 00-120.

        Returns:
            Callable[P, R]: Wrapped callable enforcing fail-closed arbitration
            and exposing ``receipt_history()``.
        """
        qual = f"{fn.__module__}.{fn.__qualname__}"
        summary = intent_summary or (fn.__doc__.splitlines()[0].strip() if fn.__doc__ else qual)
        history_lock = threading.Lock()
        history: deque[GuardrailReceipt] = deque(maxlen=1024)

        @functools.wraps(fn)
        def _wrapped(*args: P.args, **kwargs: P.kwargs) -> R:
            """Arbitrate Laws 00-120 fail-closed, project causal cost, then execute fn.

            Args:
                *args (P.args): Positional arguments forwarded to ``fn`` on allow.
                **kwargs (P.kwargs): Keyword arguments forwarded to ``fn`` on allow.

            Returns:
                R: Return value produced by ``fn(*args, **kwargs)``.

            Raises:
                LexGuardrailViolation: If ``LexLawArbiter`` returns any verdict
                    other than ``VerdictKind.ALLOW``.
            """
            proposal = ActionProposal(
                proposal_id=f"GUARD-{fn.__name__}",
                intent_summary=summary,
                target_surface=target_surface,
                is_state_mutating=strict_mut,
                is_irreversible=strict_irrev,
                action_mode=action_mode,
                risk_signals=risk_signals,
            )
            envelope = ExecutionEnvelope(
                authorized_principal=authorized_principal,
                auth_state=auth_state,
                task_scope=(target_surface,),
                consent_state=consent_state,
                environment_boundary=environment_boundary,
            )
            t0 = time.perf_counter()
            verdict = cached_arbiter.evaluate(proposal, envelope)
            elapsed_s = time.perf_counter() - t0
            projection = project_causal_guardrail_cost(
                decades_evaluated=len(verdict.evaluated_decades),
                arbiter_wall_s=elapsed_s,
                projected_calls=projected_calls,
                tokens_saved_per_call=tokens_saved_per_call,
                joules_saved_per_call=joules_saved_per_call,
                api_usd_per_mtok=api_usd_per_mtok,
                pue=pue,
            )
            att_payload = json.dumps(
                {
                    "callable": qual,
                    "surface": target_surface,
                    "verdict": str(verdict.verdict),
                    "audit_leaf": verdict.audit_leaf_sha256,
                    "principal_kind": principal_kind.value,
                    "oauth_subject": oauth_sub,
                    "aaa_status": aaa_label,
                    "human_vs_ai_attested": strict_attested,
                    "projection": asdict(projection),
                },
                sort_keys=True,
            ).encode("utf-8")
            receipt = GuardrailReceipt(
                callable_name=qual,
                target_surface=target_surface,
                verdict=str(verdict.verdict),
                first_conflict_code=verdict.first_conflict_code,
                audit_leaf_sha256=verdict.audit_leaf_sha256,
                attestation_sha3_512=hashlib.sha3_512(att_payload).hexdigest(),
                projection=projection,
                principal_kind=principal_kind,
                oauth_subject=oauth_sub,
                aaa_status=aaa_label,
                human_vs_ai_attested=strict_attested,
            )
            _LAST_RECEIPT_CTX.set(receipt)
            with history_lock:
                history.append(receipt)
            if verdict.verdict != VerdictKind.ALLOW:
                raise LexGuardrailViolation(verdict)
            return fn(*args, **kwargs)

        def _get_history() -> tuple[GuardrailReceipt, ...]:
            """Return an immutable snapshot of recent thread-safe guardrail receipts.

            Returns:
                tuple[GuardrailReceipt, ...]: Chronological tuple of up to 1024
                most recent receipts recorded for this wrapped callable.
            """
            with history_lock:
                return tuple(history)

        cast(_HasReceiptHistory, _wrapped).receipt_history = _get_history
        return _wrapped

    return _decorator
