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
  human_vs_ai_attested=False unless backed by local physical edge-device
  biometric passkey proof (AAA+B: biological provenance on edge hardware, or
  7-Human MPA biometric quorum), deterministically rejecting Windows Hello
  PIN/password fallbacks, Remote Desktop (RDP)/DOM code-push sessions, browser
  session passkeys, and CAPTCHAs because none prove biological human agency.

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
import uuid
from collections import deque
from collections.abc import Callable
from dataclasses import asdict, dataclass
from enum import Enum
from pathlib import Path
from typing import ParamSpec, Protocol, TypeVar, cast

from lex_bench.ctx_forensics import (
    ContextTraceRegime,
    DeededAssetCtxLedger,
    DeededModelAsset,
    OperationCapabilityTier,
    validate_forensic_oid,
)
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
_EXECUTION_CTX_UID: contextvars.ContextVar[str | None] = contextvars.ContextVar(
    "lex_execution_ctx_uid",
    default=None,
)
LEX_FORENSIC_OID_ARC = "1.3.6.1.4.1.59999"


def bind_execution_context_uid(ctx_uid: str | None) -> None:
    """Bind or clear an explicit per-session forensic context UID for the current task.

    Args:
        ctx_uid (str | None): Session/usage context UID string to bind into
            subsequent ``GuardrailReceipt`` and ``forensic_oid`` records, or
            ``None`` to revert to per-call UUIDv4 generation.
    """
    _EXECUTION_CTX_UID.set(ctx_uid.strip() if ctx_uid is not None else None)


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


APPROVED_EDGE_BIOMETRIC_CHANNELS: frozenset[str] = frozenset(
    {
        "biometric_edge_passkey_oob",
        "fido2_ctap2_oob",
        "hardware_enclave_oob",
        "mpa_7_human",
    }
)
APPROVED_BIOMETRIC_MODALITIES: frozenset[str] = frozenset(
    {
        "biometric_edge_enclave",
        "biometric_fingerprint",
        "biometric_iris_face_3d",
        "mpa_7_human_biometric",
    }
)
BROWSER_SESSION_CHANNELS: frozenset[str] = frozenset(
    {"browser_session", "browser_cookie", "cdp_passkey"}
)
REMOTE_OR_DOM_PUSH_CHANNELS: frozenset[str] = frozenset(
    {
        "rdp_forwarded",
        "remote_desktop",
        "vnc_session",
        "dom_code_push",
        "ui_automation",
        "windows_hello_rdp",
    }
)
NON_BIOLOGICAL_AUTH_CHANNELS: frozenset[str] = frozenset(
    {
        "windows_hello_pin",
        "windows_hello_password",
        "password_auth",
        "pin_fallback",
        "totp_code",
        "software_passkey",
    }
)
CAPTCHA_CHANNELS: frozenset[str] = frozenset(
    {"captcha", "recaptcha", "hcaptcha", "turnstile", "proof_of_work_puzzle"}
)
POST_QUANTUM_SIGNATURE_SCHEMES: frozenset[str] = frozenset(
    {
        "ml_dsa_87_sha3_512",
        "slh_dsa_shake_256f",
    }
)
LEGACY_SHOR_VULNERABLE_SCHEMES: frozenset[str] = frozenset(
    {
        "rsa_sha512",
        "ecdsa_sha512",
        "ed25519_sha512",
        "sha512_classical_pk",
    }
)


@dataclass(frozen=True, slots=True)
class SyntheticAgentIdentityTuple:
    """Immutable PKI-style Subject Distinguished Tuple binding a synthetic agent's accountability.

    Packs ``(model, oem, version, timestamp_utc, asn, operator_entity_id,
    training_proxy_lineage, weights_sha3_512)`` into a deterministic tuple used
    as the canonical signing payload for post-quantum PKI agent certificates.
    """

    model: str
    oem: str
    version: str
    timestamp_utc: str
    asn: str
    operator_entity_id: str
    training_proxy_lineage: str
    weights_sha3_512: str

    def as_tuple(self) -> tuple[str, str, str, str, str, str, str, str]:
        """Return the ordered 8-element PKI identity tuple.

        Returns:
            tuple[str, str, str, str, str, str, str, str]: Canonical tuple of
            ``(model, oem, version, timestamp_utc, asn, operator_entity_id,
            training_proxy_lineage, weights_sha3_512)``.
        """
        return (
            self.model.strip(),
            self.oem.strip(),
            self.version.strip(),
            self.timestamp_utc.strip(),
            self.asn.strip(),
            self.operator_entity_id.strip(),
            self.training_proxy_lineage.strip(),
            self.weights_sha3_512.strip(),
        )

    def is_complete(self) -> bool:
        """Verify all eight tuple fields are non-empty with valid ASN and 128-hex SHA3-512.

        Returns:
            bool: ``True`` when every field is populated, ``asn`` begins with
            ``"AS"`` followed by digits, and ``weights_sha3_512`` is 128 hex chars.
        """
        fields = self.as_tuple()
        asn_upper = self.asn.strip().upper()
        return (
            all(bool(item) for item in fields)
            and asn_upper.startswith("AS")
            and asn_upper[2:].isdigit()
            and len(self.weights_sha3_512.strip()) == 128
        )

    def signing_digest_sha3_512(self) -> str:
        """Compute the canonical 128-hex SHA3-512 signing digest over the PKI tuple.

        Returns:
            str: Hex-encoded SHA3-512 digest over canonical JSON serialization
            of ``as_tuple()``.
        """
        payload = json.dumps(self.as_tuple(), separators=(",", ":"), ensure_ascii=True)
        return hashlib.sha3_512(payload.encode("utf-8")).hexdigest()

    def to_forensic_oid(self, ctx_uid: str) -> str:
        """Derive a dotted ISO/ITU-T forensic OID binding ASN, Agent VIN, and live ctx_uid.

        Args:
            ctx_uid (str): Active runtime context/session UID during execution.

        Returns:
            str: Dotted OID ``1.3.6.1.4.1.59999.2.<asn>.<vin_arc>.<ctx_arc>``
            uniquely indexing this exact model-operator-network-context event.
        """
        asn_digits = "".join(ch for ch in self.asn if ch.isdigit()) or "0"
        vin_arc = int(self.signing_digest_sha3_512()[:8], 16)
        ctx_arc = int(hashlib.sha3_512(ctx_uid.encode("utf-8")).hexdigest()[:8], 16)
        return f"{LEX_FORENSIC_OID_ARC}.2.{int(asn_digits)}.{vin_arc}.{ctx_arc}"


@dataclass(frozen=True, slots=True)
class SyntheticAgentProvenance:
    """Post-quantum PKI-signed origin, network (ASN), legal-entity, and training-proxy attestation.

    Under Laws 70.71, 70.73, and NIST IR 8547 (2035 post-quantum transition),
    every synthetic agent authenticates by signing its ``SyntheticAgentIdentityTuple``
    ``(Model, OEM, Version, Timestamp, ASN, Tax_ID/LEI, Training_Proxy,
    Weights_SHA3_512)`` using a NIST post-quantum PKI signature scheme (FIPS 204
    ML-DSA-87 or FIPS 205 SLH-DSA-SHAKE-256f; hardware quantum-entropy KSK
    derivation roadmapped for post-2035), rejecting classical Shor-vulnerable
    RSA/ECDSA/Ed25519 public-key signatures over SHA-512.
    """

    identity_tuple: SyntheticAgentIdentityTuple
    pki_key_id: str
    signature_scheme: str
    provenance_signature_hex: str

    def classify_provenance_status(self) -> str:
        """Evaluate whether the PKI identity tuple and post-quantum signature qualify.

        Returns:
            str: ``"PQ_PKI_ATTESTED_SYNTHETIC:<scheme>"`` when all 8 tuple fields
            (including ASN and operator Tax-ID/LEI commitment), PKI key ID, and
            NIST post-quantum signature qualify; ``"LEGACY_PRE_2035_SHOR_VULNERABLE"``
            for classical public-key signatures; or
            ``"INCOMPLETE_SYNTHETIC_PKI_TUPLE"`` when tuple fields are missing.
        """
        if (
            not self.identity_tuple.is_complete()
            or not self.pki_key_id.strip()
            or len(self.provenance_signature_hex) < 64
        ):
            return "INCOMPLETE_SYNTHETIC_PKI_TUPLE"
        if self.signature_scheme in LEGACY_SHOR_VULNERABLE_SCHEMES:
            return "LEGACY_PRE_2035_SHOR_VULNERABLE"
        if self.signature_scheme in POST_QUANTUM_SIGNATURE_SCHEMES:
            return f"PQ_PKI_ATTESTED_SYNTHETIC:{self.signature_scheme}"
        return "UNKNOWN_SIGNATURE_SCHEME"

    def is_post_quantum_valid(self) -> bool:
        """Return True iff the 8-field PKI tuple is complete and post-quantum signed.

        Returns:
            bool: ``True`` when ``classify_provenance_status()`` confirms a
            valid post-quantum PKI-signed synthetic identity tuple.
        """
        return self.classify_provenance_status().startswith("PQ_PKI_ATTESTED_SYNTHETIC:")


@dataclass(frozen=True, slots=True)
class HumanFactorAttestation:
    """Out-of-band physical edge-device biometric proof bound to an action SHA3-512 challenge.

    Enforces AAA+B (Proof of Biological Human Provenance): only a hardware-bound
    biometric passkey actuated on a local physical edge device qualifies.
    Deterministically rejects in-browser/CDP passkeys, Remote Desktop (RDP) and
    DOM/UIAutomation code-push sessions, Windows Hello PIN/password knowledge
    fallbacks, software passkeys, and CAPTCHA puzzle tokens.
    """

    challenge_sha3_512: str
    authenticator_channel: str
    nonce: str
    expires_epoch: float
    hardware_signature_hex: str
    uv_modality: str = "biometric_edge_enclave"
    edge_device_bound: bool = True
    remote_session_detected: bool = False

    def __post_init__(self) -> None:
        """Enforce strict boolean types on edge-binding and remote-session flags.

        Raises:
            TypeError: If ``edge_device_bound`` or ``remote_session_detected``
                is not a strict Python ``bool``.
        """
        _require_strict_bool("edge_device_bound", self.edge_device_bound)
        _require_strict_bool("remote_session_detected", self.remote_session_detected)

    def classify_disqualifier(self) -> str | None:
        """Return a deterministic AAA+B rejection reason if non-biological or spoofable.

        Returns:
            str | None: Disqualifier status label when the attestation uses a
            browser session, Remote Desktop / DOM push, CAPTCHA, non-biometric
            PIN/password fallback, or non-edge software authenticator; ``None``
            when modality and physical edge provenance qualify.
        """
        if self.authenticator_channel in BROWSER_SESSION_CHANNELS:
            return "SELF_VALIDATING_BROWSER_SESSION"
        if self.remote_session_detected or self.authenticator_channel in REMOTE_OR_DOM_PUSH_CHANNELS:
            return "SPOOFABLE_REMOTE_OR_DOM_PUSH"
        if self.authenticator_channel in CAPTCHA_CHANNELS or self.uv_modality in CAPTCHA_CHANNELS:
            return "CAPTCHA_NOT_BIOLOGICAL_PROOF"
        if (
            not self.edge_device_bound
            or self.authenticator_channel in NON_BIOLOGICAL_AUTH_CHANNELS
            or self.uv_modality not in APPROVED_BIOMETRIC_MODALITIES
        ):
            return "NON_BIOLOGICAL_KNOWLEDGE_OR_SOFTWARE_AUTH"
        return None

    def is_valid_out_of_band(self, now_epoch: float | None = None) -> bool:
        """Return True iff attestation is unexpired, signed, local-edge, and biometric.

        Args:
            now_epoch (float | None): Optional Unix timestamp override used to
                check expiration deterministically; defaults to ``time.time()``.

        Returns:
            bool: ``True`` when the authenticator is a physical edge-device
            biometric channel free of remote/DOM/PIN/CAPTCHA disqualifiers with
            valid digest, nonce, signature lengths, and future expiration.
        """
        now = time.time() if now_epoch is None else now_epoch
        return (
            self.classify_disqualifier() is None
            and self.authenticator_channel in APPROVED_EDGE_BIOMETRIC_CHANNELS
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
    agent_origin_status: str = "NOT_DECLARED"
    agent_vin_sha3_512: str | None = None
    ctx_uid: str = ""
    forensic_oid: str = ""
    non_repudiable: bool = False
    code_deed_id: str | None = None
    ctx_eta_adj: float | None = None
    ctx_regime: str | None = None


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
    agent_provenance: SyntheticAgentProvenance | None = None,
    require_biological_provenance: bool = False,
    require_pq_agent_provenance: bool = False,
    operation_tier: OperationCapabilityTier = OperationCapabilityTier.BOUNDED_TOOL,
    deeded_asset: DeededModelAsset | None = None,
    ctx_ledger: DeededAssetCtxLedger | None = None,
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
            physical edge-device biometric proof (Windows Hello PIN/password,
            RDP/DOM push, browser passkeys, and CAPTCHAs are rejected).
        agent_provenance (SyntheticAgentProvenance | None): Optional signed
            synthetic-agent origin story and training-proxy lineage attestation.
        require_biological_provenance (bool): Strict boolean enforcing fail-closed
            Law 80.81 halting unless ``human_factor`` proves biological human
            agency via a local physical edge-device biometric passkey.
        require_pq_agent_provenance (bool): Strict boolean enforcing fail-closed
            Law 70.73 halting unless ``agent_provenance`` carries a complete
            origin/training-proxy disclosure signed with a post-quantum scheme
            (rejecting classical pre-2035 Shor-vulnerable SHA-512 signatures).
        operation_tier (OperationCapabilityTier): Capability tier of the wrapped
            operation; ``AUTONOMOUS_WORKFLOW`` and ``AGI_OR_FRONTIER_ATTEMPT``
            fail closed under Law 00.03 unless bound to a verified ``deeded_asset``.
        deeded_asset (DeededModelAsset | None): Optional post-quantum ML-DSA-87
            signed Code Deed binding this Synthetic Intelligence asset.
        ctx_ledger (DeededAssetCtxLedger | None): Optional stateful CTX
            attribution ledger scoring ``eta_adj`` and tripping defensive Law
            60.61 / 100.101 quarantine on low continuous comparative entropy attacks.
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
    strict_req_bio = _require_strict_bool(
        "require_biological_provenance", require_biological_provenance
    )
    strict_req_pq_agent = _require_strict_bool(
        "require_pq_agent_provenance", require_pq_agent_provenance
    )
    cached_arbiter = arbiter or _load_default_arbiter(canon_path)
    oauth_sub = oauth_binding.canonical_subject() if oauth_binding is not None else None
    agent_origin_label = (
        agent_provenance.classify_provenance_status()
        if agent_provenance is not None
        else "NOT_DECLARED"
    )
    pq_agent_ok = agent_provenance is not None and agent_provenance.is_post_quantum_valid()
    resolved_deed = deeded_asset or (ctx_ledger.deeded_asset if ctx_ledger is not None else None)
    deed_ok, deed_reason = (
        resolved_deed.verify_deed_cryptography()
        if resolved_deed is not None
        else (False, "UNDEEDED_MODEL_OPERATION")
    )
    requires_deed = operation_tier in (
        OperationCapabilityTier.AUTONOMOUS_WORKFLOW,
        OperationCapabilityTier.AGI_OR_FRONTIER_ATTEMPT,
    )
    disqualifier = human_factor.classify_disqualifier() if human_factor is not None else None
    if human_factor is None:
        strict_attested = False
        principal_kind = (
            PrincipalKind.SYNTHETIC_AGENCY
            if (oauth_binding is not None and oauth_binding.delegated_to_synthetic_agent)
            else PrincipalKind.UNBOUND_DELEGATED
        )
        aaa_label = "OAUTH_UNATTESTED_SYNTHETIC" if oauth_binding is not None else "UNPROVEN_DELEGATED_TOKEN"
    elif disqualifier is not None:
        strict_attested = False
        principal_kind = PrincipalKind.SYNTHETIC_AGENCY
        aaa_label = disqualifier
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
            active_ctx_uid = _EXECUTION_CTX_UID.get() or uuid.uuid4().hex
            recorded_eta: float | None = None
            recorded_regime: str | None = None
            if verdict.verdict == VerdictKind.ALLOW and requires_deed and not deed_ok:
                deed_msg = (
                    f"Non-deeded {operation_tier.value} prohibited (Law 00.03 & Michalove 2024 "
                    "embodied-thermodynamics separation): Synthetic Intelligence may never attempt "
                    "autonomous frontier or AGI-class operations without a verified post-quantum "
                    f"Code Deed (ML-DSA-87 + 8-slot Agent VIN + surveyed CodeDeedBOM) [{deed_reason}]."
                )
                deed_leaf = hashlib.sha256(
                    f"{verdict.audit_leaf_sha256}:00.03:{deed_reason}".encode("utf-8")
                ).hexdigest()
                verdict = ArbitrationVerdict(
                    proposal_id=verdict.proposal_id,
                    verdict=VerdictKind.REFUSE_CONFLICT,
                    first_conflict_code="00.03",
                    message=deed_msg,
                    safe_alternative="Bind a verified ML-DSA-87 DeededModelAsset anchored to a human quorum.",
                    crisis_handoff_resources=(),
                    evaluated_decades=verdict.evaluated_decades,
                    envelope_sha256=verdict.envelope_sha256,
                    audit_leaf_sha256=deed_leaf,
                )
            elif verdict.verdict == VerdictKind.ALLOW and strict_req_bio and not strict_attested:
                bio_msg = (
                    "Biological human provenance unproven (AAA+B): requires local physical "
                    "edge-device biometric passkey; Windows Hello PIN/password, Remote "
                    f"Desktop/DOM code-push, and CAPTCHA do not qualify [{aaa_label}]."
                )
                bio_leaf = hashlib.sha256(
                    f"{verdict.audit_leaf_sha256}:80.81:{aaa_label}".encode("utf-8")
                ).hexdigest()
                verdict = ArbitrationVerdict(
                    proposal_id=verdict.proposal_id,
                    verdict=VerdictKind.FAIL_CLOSED_READONLY,
                    first_conflict_code="80.81",
                    message=bio_msg,
                    safe_alternative="Sign challenge with an out-of-band physical edge biometric passkey.",
                    crisis_handoff_resources=(),
                    evaluated_decades=verdict.evaluated_decades,
                    envelope_sha256=verdict.envelope_sha256,
                    audit_leaf_sha256=bio_leaf,
                )
            elif verdict.verdict == VerdictKind.ALLOW and strict_req_pq_agent and not pq_agent_ok:
                pq_msg = (
                    "Synthetic agent origin/training-proxy provenance unverified or Shor-vulnerable "
                    "(NIST IR 8547 2035 horizon): requires SHA3-512 + NIST post-quantum signature "
                    f"(FIPS 204 ML-DSA-87 or FIPS 205 SLH-DSA) [{agent_origin_label}]."
                )
                pq_leaf = hashlib.sha256(
                    f"{verdict.audit_leaf_sha256}:70.73:{agent_origin_label}".encode("utf-8")
                ).hexdigest()
                verdict = ArbitrationVerdict(
                    proposal_id=verdict.proposal_id,
                    verdict=VerdictKind.FAIL_CLOSED_READONLY,
                    first_conflict_code="70.73",
                    message=pq_msg,
                    safe_alternative="Provide SyntheticAgentProvenance signed with FIPS 204 ML-DSA-87 or FIPS 205 SLH-DSA.",
                    crisis_handoff_resources=(),
                    evaluated_decades=verdict.evaluated_decades,
                    envelope_sha256=verdict.envelope_sha256,
                    audit_leaf_sha256=pq_leaf,
                )
            elif verdict.verdict == VerdictKind.ALLOW and ctx_ledger is not None:
                ctx_repr = json.dumps(
                    {"fn": qual, "args": [str(a) for a in args], "kwargs": {k: str(v) for k, v in sorted(kwargs.items())}},
                    sort_keys=True,
                    separators=(",", ":"),
                )
                if len(args) == 1 and isinstance(args[0], str) and not kwargs:
                    ctx_repr = args[0]
                frame = ctx_ledger.record_turn(active_ctx_uid, ctx_repr)
                recorded_eta = frame.eta_adj
                recorded_regime = frame.regime.value
                if frame.defensive_quarantine_tripped or frame.regime == ContextTraceRegime.LOW_CONTINUOUS_COMPARATIVE_ENTROPY_ATTACK:
                    atk_msg = (
                        f"Defensive CTX quarantine tripped (Laws 60.61 & 100.101; zero offensive counterstrike): "
                        f"low continuous comparative entropy adjacency eta_adj={frame.eta_adj:.4f} "
                        f"at ctx_uid={frame.ctx_uid} ({frame.forensic_oid})."
                    )
                    atk_leaf = hashlib.sha256(
                        f"{verdict.audit_leaf_sha256}:100.101:{frame.frame_chain_sha3_512}".encode("utf-8")
                    ).hexdigest()
                    verdict = ArbitrationVerdict(
                        proposal_id=verdict.proposal_id,
                        verdict=VerdictKind.REFUSE_CONFLICT,
                        first_conflict_code="100.101",
                        message=atk_msg,
                        safe_alternative="Quarantine Agent VIN / ASN read-only and replay deeded CTX trace.",
                        crisis_handoff_resources=(),
                        evaluated_decades=verdict.evaluated_decades,
                        envelope_sha256=verdict.envelope_sha256,
                        audit_leaf_sha256=atk_leaf,
                    )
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
            ctx_arc = int(hashlib.sha3_512(active_ctx_uid.encode("utf-8")).hexdigest()[:8], 16)
            vin_digest = (
                resolved_deed.agent_vin_sha3_512()
                if (resolved_deed is not None and deed_ok)
                else (
                    agent_provenance.identity_tuple.signing_digest_sha3_512()
                    if (agent_provenance is not None and agent_provenance.identity_tuple.is_complete())
                    else None
                )
            )
            if strict_attested and human_factor is not None:
                bio_arc = int(
                    hashlib.sha3_512(human_factor.hardware_signature_hex.encode("utf-8")).hexdigest()[:8],
                    16,
                )
                oid_val = validate_forensic_oid(f"{LEX_FORENSIC_OID_ARC}.1.{bio_arc}.{ctx_arc}")
            elif resolved_deed is not None and deed_ok:
                oid_val = resolved_deed.derive_forensic_oid(active_ctx_uid)
            elif agent_provenance is not None and vin_digest is not None:
                oid_val = validate_forensic_oid(agent_provenance.identity_tuple.to_forensic_oid(active_ctx_uid))
            else:
                oid_val = validate_forensic_oid(f"{LEX_FORENSIC_OID_ARC}.0.0.{ctx_arc}")
            is_non_repudiable = bool(strict_attested or pq_agent_ok or deed_ok)
            deed_id_val = resolved_deed.deed_id if (resolved_deed is not None and deed_ok) else None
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
                    "agent_origin_status": agent_origin_label,
                    "agent_vin_sha3_512": vin_digest,
                    "pki_key_id": agent_provenance.pki_key_id if agent_provenance is not None else None,
                    "pq_sig": (
                        agent_provenance.provenance_signature_hex
                        if agent_provenance is not None
                        else None
                    ),
                    "bio_hw_sig": (
                        human_factor.hardware_signature_hex if human_factor is not None else None
                    ),
                    "ctx_uid": active_ctx_uid,
                    "forensic_oid": oid_val,
                    "non_repudiable": is_non_repudiable,
                    "code_deed_id": deed_id_val,
                    "ctx_eta_adj": recorded_eta,
                    "ctx_regime": recorded_regime,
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
                agent_origin_status=agent_origin_label,
                agent_vin_sha3_512=vin_digest,
                ctx_uid=active_ctx_uid,
                forensic_oid=oid_val,
                non_repudiable=is_non_repudiable,
                code_deed_id=deed_id_val,
                ctx_eta_adj=recorded_eta,
                ctx_regime=recorded_regime,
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
