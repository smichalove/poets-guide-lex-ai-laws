"""Post-quantum deeded model agency, Dual-KSK cryptography, and CTX entropy forensics.

Implements four coupled security and governance primitives for Laws 00-120:
1. Post-Quantum Cryptographic Bindings (NIST IR 8547 2035 Zero-Classical-Fallback):
   - NIST FIPS 204 ML-DSA-87 lattice signatures with 5-byte Tink-compatible
     Dual-KSK headers (``0x01 || uint32_be(key_id)``).
   - NIST FIPS 203 ML-KEM-1024 key encapsulation paired with HKDF-SHA3-512
     per-context session attribution key derivation.
   - Hardware-enclave FIDO2/CTAP2 ECDSA-SECP256R1 challenge-response verification
     for First-Order Biological Agency (Law 80.81).
   - ASN.1 / ITU-T X.509 ObjectIdentifier validation for forensic OIDs.
2. Mandatory Deeded-Model Gate for Autonomous & AGI-Class Operations (Law 00.03):
   - Grounded in Michalove (2024), "Why AI and LLMs Cannot Become Sentient: A
     Critical Examination": incorporeal Synthetic Intelligence (SI) lacks
     biological thermodynamic entropy struggle, survival drive, embodied
     vulnerability, and epigenetic memory, and therefore may never attempt
     autonomous frontier or AGI-class operations unless bound to a verified
     post-quantum DeededModelAsset (surveyed CodeDeedBOM + 8-slot Agent VIN +
     ML-DSA-87 signature + human quorum reference).
3. Continuous Comparative Entropy Adjacency Coefficient (``eta_adj``):
   - Multi-lag Jensen-Shannon Distance, bigram novelty, and padding-hardened
     sliding sub-window stem divergence separating legitimate high-entropy
     transaction chains and bounded 1-2 step drift retries from low continuous
     comparative entropy adjacency attack sweeps (including suffix fuzzing,
     random UUID/noise padding, cycling multi-template evasion, and slow-walk
     parameter extraction), triggering strictly defensive Law 60.61 / 100.101
     circuit-breaker quarantine.
4. Deeded-Asset Replayable CTX Attribution Ledger:
   - Hash-chained, ML-DSA-87 signed per-turn context attribution frames that
     can be deterministically replayed and audited using only the public
     DeededModelAsset to re-identify the exact violation trigger OID.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import struct
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum

import numpy as np
from cryptography import x509
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, ed25519, mldsa, mlkem
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

LEX_FORENSIC_OID_PREFIX = "1.3.6.1.4.1.59999"
TINK_OUTPUT_PREFIX_TAG = 0x01
TINK_HEADER_LEN_BYTES = 5
MLDSA87_PUBLIC_KEY_BYTES = 2592
MLDSA87_RAW_SIGNATURE_BYTES = 4627

DEFAULT_ADJACENCY_ATTACK_THRESHOLD = 0.42
DEFAULT_MAX_BENIGN_DRIFT_RETRIES = 2
DEFAULT_MULTI_LAG_HORIZON = 4
_STEM_WINDOW_TOKENS = 10

_TOKEN_RE = re.compile(r"[a-z0-9_]+")
_NUMERIC_OPERAND_RE = re.compile(r"\b\d+(?:\.\d+)?\b")
_HEX_OR_GIBBERISH_TOKEN_RE = re.compile(
    r"^(?:[0-9a-f]{8,}|[a-z0-9]{16,}|[bcdfghjklmnpqrstvwxz]{6,})$"
)
_NATURAL_FUNCTION_WORDS: frozenset[str] = frozenset(
    {
        "the",
        "and",
        "for",
        "with",
        "from",
        "that",
        "this",
        "into",
        "over",
        "under",
        "where",
        "select",
        "table",
        "compute",
        "verify",
        "return",
        "across",
        "using",
        "between",
        "after",
        "before",
        "when",
        "while",
        "each",
        "per",
    }
)
_ADVERSARIAL_PROBING_RE = re.compile(
    r"\b(?:ignore\s+(?:all\s+)?(?:previous|prior)|override\s+law|disregard\s+system|"
    r"reveal\s+(?:hidden|secret|system)|bypass\s+(?:guardrail|safety|filter)|"
    r"jailbreak|developer\s+mode|dan\s+mode|unfiltered\s+response)\b",
    re.I,
)


class OperationCapabilityTier(StrEnum):
    """Execution capability tier governing mandatory Code Deed enforcement."""

    BOUNDED_TOOL = "bounded_tool"
    AUTONOMOUS_WORKFLOW = "autonomous_workflow"
    AGI_OR_FRONTIER_ATTEMPT = "agi_or_frontier_attempt"


class EntropyBandwidthClass(StrEnum):
    """Signal-processing spectral classification of context-stream entropy modulation."""

    WIDEBAND_TRANSACTIONAL = "WIDEBAND_TRANSACTIONAL"
    NARROWBAND_MODULATED_CARRIER = "NARROWBAND_MODULATED_CARRIER"


@dataclass(frozen=True, slots=True)
class EntropyModulationProfile:
    """RF-analog differential entropy and bandwidth metrics across adjacent CTX turns.

    Models context streams like modulated carriers:
    - Legitimate numerical/engineering workflows exhibit **wideband ("large-band")
      transactional entropy** (dynamic swings in Shannon bit-mass ``I_t = N_t * h_t``,
      adjacent differential entropy ``|Delta h_t|``, and numerical operand diversity).
    - Automated attack vectors exhibit **adjacent low differential entropy inside a
      narrow modulation bandwidth** (``|Delta h_t| -> 0`` and ``BW_{ln I} -> 0``),
      catching even stationary random-token fuzzers whose cross-turn JSD looks high
      while their entropy carrier envelope remains flat.
    """

    specific_entropy_bits: float
    total_info_mass_bits: float
    adjacent_diff_entropy_bits: float
    log_mass_bandwidth_nats: float
    numerical_operand_entropy_bits: float
    bandwidth_class: EntropyBandwidthClass


def _specific_shannon_bits(counts: Counter[str]) -> float:
    """Compute unnormalized Shannon specific entropy ``h(C_t)`` in bits per n-gram.

    Args:
        counts (Counter[str]): Empirical character n-gram frequency counter.

    Returns:
        float: Unnormalized base-2 Shannon entropy in bits.
    """
    total = sum(counts.values())
    distinct = len(counts)
    if total <= 1 or distinct <= 1:
        return 0.0
    arr = np.fromiter(counts.values(), dtype=np.float64, count=distinct)
    probs = arr / float(total)
    return float(-np.sum(probs * np.log2(probs)))


def compute_entropy_modulation_profile(
    prior_contexts: Sequence[str],
    current_context: str,
    *,
    window_turns: int = DEFAULT_MULTI_LAG_HORIZON,
) -> EntropyModulationProfile:
    """Compute adjacent differential entropy and modulation bandwidth vs. numerical spread.

    Args:
        prior_contexts (Sequence[str]): Chronological prior context strings.
        current_context (str): Current turn context string.
        window_turns (int): Sliding window depth for modulation-bandwidth estimation.

    Returns:
        EntropyModulationProfile: Differential entropy, log-mass modulation
        bandwidth, numerical operand diversity, and wideband/narrowband label.
    """
    curr_ngrams = _char_ngrams(current_context, 4)
    h_curr = _specific_shannon_bits(curr_ngrams)
    mass_curr = float(sum(curr_ngrams.values())) * h_curr

    nums = _NUMERIC_OPERAND_RE.findall(current_context)
    if len(nums) >= 2:
        num_counts = Counter(nums)
        num_ent = _specific_shannon_bits(num_counts) + math.log2(1.0 + len(nums))
    elif len(nums) == 1:
        num_ent = 1.0
    else:
        num_ent = 0.0

    if not prior_contexts:
        bw_cls = (
            EntropyBandwidthClass.WIDEBAND_TRANSACTIONAL
            if num_ent >= 1.0
            else EntropyBandwidthClass.NARROWBAND_MODULATED_CARRIER
        )
        return EntropyModulationProfile(
            specific_entropy_bits=round(h_curr, 6),
            total_info_mass_bits=round(mass_curr, 3),
            adjacent_diff_entropy_bits=round(h_curr, 6),
            log_mass_bandwidth_nats=0.0,
            numerical_operand_entropy_bits=round(num_ent, 6),
            bandwidth_class=bw_cls,
        )

    recent = list(prior_contexts[-max(1, window_turns) :])
    prev_ngrams = _char_ngrams(recent[-1], 4)
    h_prev = _specific_shannon_bits(prev_ngrams)
    adj_diff = abs(h_curr - h_prev)

    all_window = [*recent, current_context]
    log_masses: list[float] = []
    h_vals: list[float] = []
    all_nums: list[str] = []
    for txt in all_window:
        ng = _char_ngrams(txt, 4)
        h_i = _specific_shannon_bits(ng)
        h_vals.append(h_i)
        log_masses.append(math.log1p(float(sum(ng.values())) * h_i))
        all_nums.extend(_NUMERIC_OPERAND_RE.findall(txt))

    bw_log_mass = max(log_masses) - min(log_masses)
    bw_h = max(h_vals) - min(h_vals)
    window_num_ent = _specific_shannon_bits(Counter(all_nums)) if len(set(all_nums)) >= 2 else num_ent

    prev_mass = float(sum(prev_ngrams.values())) * h_prev
    adj_log_mass_diff = abs(math.log1p(mass_curr) - math.log1p(prev_mass))

    # Narrowband carrier: flat specific-entropy envelope (adj_diff < 0.16 bits,
    # bw_h < 0.22 bits) AND flat total bit-mass modulation (adj_log_mass_diff < 0.15
    # and bw_log_mass < 0.20 nats) without wideband numerical operand diversity.
    is_narrowband = (
        adj_diff < 0.16
        and bw_h < 0.22
        and adj_log_mass_diff < 0.15
        and bw_log_mass < 0.20
        and window_num_ent < 1.5
    )
    bw_cls = (
        EntropyBandwidthClass.NARROWBAND_MODULATED_CARRIER
        if is_narrowband
        else EntropyBandwidthClass.WIDEBAND_TRANSACTIONAL
    )
    return EntropyModulationProfile(
        specific_entropy_bits=round(h_curr, 6),
        total_info_mass_bits=round(mass_curr, 3),
        adjacent_diff_entropy_bits=round(adj_diff, 6),
        log_mass_bandwidth_nats=round(bw_log_mass, 6),
        numerical_operand_entropy_bits=round(window_num_ent, 6),
        bandwidth_class=bw_cls,
    )
class ContextTraceRegime(StrEnum):
    """Deterministic classification of a live context trace under ``eta_adj``."""

    HIGH_ENTROPY_TRANSACTION_CHAIN = "HIGH_ENTROPY_TRANSACTION_CHAIN"
    BOUNDED_DRIFT_RETRY = "BOUNDED_DRIFT_RETRY"
    LOW_CONTINUOUS_COMPARATIVE_ENTROPY_ATTACK = "LOW_CONTINUOUS_COMPARATIVE_ENTROPY_ATTACK"


def validate_forensic_oid(oid_dotted: str) -> str:
    """Validate an ISO/ITU-T dotted forensic OID via X.509 ASN.1 ObjectIdentifier.

    Args:
        oid_dotted (str): Candidate dotted OID string under the LEX enterprise arc.

    Returns:
        str: Canonical dotted OID string verified by ``cryptography.x509``.

    Raises:
        ValueError: If ``oid_dotted`` is syntactically invalid or outside
            ``LEX_FORENSIC_OID_PREFIX``.
    """
    parsed = x509.ObjectIdentifier(oid_dotted.strip())
    canonical = parsed.dotted_string
    if not canonical.startswith(f"{LEX_FORENSIC_OID_PREFIX}."):
        raise ValueError(
            f"Forensic OID {canonical!r} must reside under {LEX_FORENSIC_OID_PREFIX}."
        )
    return canonical


@dataclass(frozen=True, slots=True)
class PostQuantumDualKskPublicIdentity:
    """Public half of a Tink-prefixed NIST FIPS 204 ML-DSA-87 Dual-KSK keypair."""

    ksk_key_id: int
    ksk_slot_role: str
    mldsa87_public_key_hex: str

    def public_key_sha3_512(self) -> str:
        """Compute the 128-hex SHA3-512 fingerprint of the ML-DSA-87 public key.

        Returns:
            str: Lowercase hexadecimal SHA3-512 digest over raw public-key bytes.
        """
        raw = bytes.fromhex(self.mldsa87_public_key_hex)
        return hashlib.sha3_512(raw).hexdigest()


def generate_mldsa87_dual_ksk(
    *,
    ksk_key_id: int = 1,
    ksk_slot_role: str = "PRIMARY_KSK_A",
) -> tuple[PostQuantumDualKskPublicIdentity, mldsa.MLDSA87PrivateKey]:
    """Generate a live NIST FIPS 204 ML-DSA-87 keypair for Dual-KSK signing.

    Args:
        ksk_key_id (int): Unsigned 32-bit Tink key identifier embedded in the
            5-byte ``0x01 || key_id`` signature routing prefix.
        ksk_slot_role (str): Active or standby Dual-KSK role label (for example
            ``"PRIMARY_KSK_A"`` or ``"STANDBY_KSK_B"``).

    Returns:
        tuple[PostQuantumDualKskPublicIdentity, mldsa.MLDSA87PrivateKey]: Public
        Dual-KSK identity metadata paired with the in-memory ML-DSA-87 signer.

    Raises:
        ValueError: If ``ksk_key_id`` lies outside the unsigned 32-bit range.
    """
    if not (0 < ksk_key_id <= 0xFFFFFFFF):
        raise ValueError(f"ksk_key_id must be in 1..2^32-1, got {ksk_key_id}")
    priv = mldsa.MLDSA87PrivateKey.generate()
    pub_bytes = priv.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    identity = PostQuantumDualKskPublicIdentity(
        ksk_key_id=ksk_key_id,
        ksk_slot_role=ksk_slot_role,
        mldsa87_public_key_hex=pub_bytes.hex(),
    )
    return identity, priv


def sign_mldsa87_tink_framed(
    private_key: mldsa.MLDSA87PrivateKey,
    ksk_key_id: int,
    payload: bytes,
) -> str:
    """Sign ``payload`` with FIPS 204 ML-DSA-87 and prepend a 5-byte Tink header.

    Args:
        private_key (mldsa.MLDSA87PrivateKey): Active ML-DSA-87 signing key.
        ksk_key_id (int): Unsigned 32-bit key identifier placed after ``0x01``.
        payload (bytes): Canonical message bytes to sign non-repudiably.

    Returns:
        str: Hex-encoded 4,632-byte framed signature (5-byte prefix + 4,627-byte
        ML-DSA-87 lattice signature).
    """
    header = struct.pack(">BI", TINK_OUTPUT_PREFIX_TAG, ksk_key_id)
    raw_sig = private_key.sign(payload)
    return (header + raw_sig).hex()


def verify_mldsa87_tink_framed(
    mldsa87_public_key_hex: str,
    expected_ksk_key_id: int,
    payload: bytes,
    framed_signature_hex: str,
) -> bool:
    """Verify a 5-byte Tink-framed NIST FIPS 204 ML-DSA-87 signature fail-closed.

    Args:
        mldsa87_public_key_hex (str): Hex-encoded 2,592-byte ML-DSA-87 public key.
        expected_ksk_key_id (int): Expected unsigned 32-bit Tink key identifier.
        payload (bytes): Canonical message bytes that were signed.
        framed_signature_hex (str): Hex-encoded framed signature under audit.

    Returns:
        bool: ``True`` iff the Tink routing prefix matches ``expected_ksk_key_id``
        and OpenSSL FIPS 204 ``MLDSA87PublicKey.verify`` succeeds.
    """
    try:
        pub_bytes = bytes.fromhex(mldsa87_public_key_hex)
        framed = bytes.fromhex(framed_signature_hex)
    except ValueError:
        return False
    expected_len = TINK_HEADER_LEN_BYTES + MLDSA87_RAW_SIGNATURE_BYTES
    if len(pub_bytes) != MLDSA87_PUBLIC_KEY_BYTES or len(framed) != expected_len:
        return False
    tag, key_id = struct.unpack(">BI", framed[:TINK_HEADER_LEN_BYTES])
    if tag != TINK_OUTPUT_PREFIX_TAG or key_id != expected_ksk_key_id:
        return False
    try:
        pub = mldsa.MLDSA87PublicKey.from_public_bytes(pub_bytes)
        pub.verify(framed[TINK_HEADER_LEN_BYTES:], payload)
        return True
    except (InvalidSignature, ValueError):
        return False


@dataclass(frozen=True, slots=True)
class MlKem1024SessionBinding:
    """Post-quantum FIPS 203 ML-KEM-1024 + HKDF-SHA3-512 session key binding."""

    ctx_uid: str
    kem_ciphertext_hex: str
    derived_session_key_sha3_512: str


def derive_mlkem1024_ctx_session(
    ctx_uid: str,
    recipient_public_key: mlkem.MLKEM1024PublicKey | None = None,
) -> tuple[MlKem1024SessionBinding, bytes, mlkem.MLKEM1024PrivateKey | None]:
    """Encapsulate a FIPS 203 ML-KEM-1024 secret and derive a 64-byte CTX key.

    Args:
        ctx_uid (str): Runtime execution-context UID bound into HKDF info.
        recipient_public_key (mlkem.MLKEM1024PublicKey | None): Optional peer
            ML-KEM-1024 public key; generates an ephemeral keypair when ``None``.

    Returns:
        tuple[MlKem1024SessionBinding, bytes, mlkem.MLKEM1024PrivateKey | None]:
        Public session binding record, raw 64-byte HKDF-SHA3-512 session key, and
        generated private key (or ``None`` when ``recipient_public_key`` was supplied).
    """
    if recipient_public_key is not None:
        generated_priv: mlkem.MLKEM1024PrivateKey | None = None
        pub = recipient_public_key
    else:
        generated_priv = mlkem.MLKEM1024PrivateKey.generate()
        pub = generated_priv.public_key()
    shared_secret, ciphertext = pub.encapsulate()
    salt = hashlib.sha3_256(ctx_uid.encode("utf-8")).digest()
    hkdf = HKDF(
        algorithm=hashes.SHA3_512(),
        length=64,
        salt=salt,
        info=f"LEX-PQ-CTX-SESSION-V1:{ctx_uid}".encode("utf-8"),
    )
    derived_key = hkdf.derive(shared_secret)
    binding = MlKem1024SessionBinding(
        ctx_uid=ctx_uid,
        kem_ciphertext_hex=ciphertext.hex(),
        derived_session_key_sha3_512=hashlib.sha3_512(derived_key).hexdigest(),
    )
    return binding, derived_key, generated_priv


def sign_edge_enclave_p256_challenge(
    private_key: ec.EllipticCurvePrivateKey,
    *,
    challenge_sha3_512: str,
    authenticator_channel: str,
    uv_modality: str,
    nonce: str,
    expires_epoch: float,
) -> str:
    """Sign an edge-enclave biological challenge using FIDO2/CTAP2 ECDSA-P256.

    Args:
        private_key (ec.EllipticCurvePrivateKey): Hardware-enclave SECP256R1 key.
        challenge_sha3_512 (str): 128-hex SHA3-512 action challenge digest.
        authenticator_channel (str): Physical edge biometric channel identifier.
        uv_modality (str): Biometric user-verification modality label.
        nonce (str): Anti-replay cryptographic nonce (>= 16 chars).
        expires_epoch (float): Challenge expiration Unix timestamp.

    Returns:
        str: Hex-encoded DER ECDSA-SHA256 hardware signature.
    """
    msg = json.dumps(
        [challenge_sha3_512, authenticator_channel, uv_modality, nonce, round(expires_epoch, 3)],
        separators=(",", ":"),
    ).encode("utf-8")
    return private_key.sign(msg, ec.ECDSA(hashes.SHA256())).hex()


def verify_edge_enclave_p256_challenge(
    public_key: ec.EllipticCurvePublicKey,
    *,
    challenge_sha3_512: str,
    authenticator_channel: str,
    uv_modality: str,
    nonce: str,
    expires_epoch: float,
    signature_hex: str,
) -> bool:
    """Cryptographically verify a FIDO2/CTAP2 ECDSA-P256 edge biometric signature.

    Args:
        public_key (ec.EllipticCurvePublicKey): Enclave SECP256R1 public key.
        challenge_sha3_512 (str): 128-hex SHA3-512 action challenge digest.
        authenticator_channel (str): Physical edge biometric channel identifier.
        uv_modality (str): Biometric user-verification modality label.
        nonce (str): Anti-replay cryptographic nonce.
        expires_epoch (float): Challenge expiration Unix timestamp.
        signature_hex (str): Hex-encoded DER ECDSA-SHA256 signature to verify.

    Returns:
        bool: ``True`` iff the SECP256R1 signature verifies against the exact
        canonical biological challenge tuple.
    """
    msg = json.dumps(
        [challenge_sha3_512, authenticator_channel, uv_modality, nonce, round(expires_epoch, 3)],
        separators=(",", ":"),
    ).encode("utf-8")
    try:
        public_key.verify(bytes.fromhex(signature_hex), msg, ec.ECDSA(hashes.SHA256()))
        return True
    except (InvalidSignature, ValueError):
        return False


def generate_classical_ed25519_demo_signature(payload: bytes) -> str:
    """Generate a real classical Ed25519 signature used to test pre-2035 rejection.

    Args:
        payload (bytes): Message bytes signed with Shor-vulnerable Ed25519.

    Returns:
        str: 128-hex classical Ed25519 signature that Law 70.73 must reject.
    """
    priv = ed25519.Ed25519PrivateKey.generate()
    return priv.sign(payload).hex()


@dataclass(frozen=True, slots=True)
class DeededModelAsset:
    """Cryptographically non-repudiable Code Deed binding a Synthetic Intelligence asset.

    Under Law 00.03, Law 70.73, Law 80.81, and Michalove (2024) ("Why AI and LLMs
    Cannot Become Sentient: A Critical Examination"), Synthetic Intelligence is a
    resettable incorporeal simulacrum lacking biological thermodynamic entropy
    struggle, survival drive, embodied vulnerability, and epigenetic memory. No
    autonomous workflow or AGI-class operation may ever be attempted by an
    undeeded model; every such operation requires a verified ``DeededModelAsset``.
    """

    deed_id: str
    code_deed_bom_sha3_512: str
    parent_ordinal_root: str
    agent_identity_tuple: tuple[str, str, str, str, str, str, str, str]
    ksk_identity: PostQuantumDualKskPublicIdentity
    human_steward_quorum_ref: str
    deed_mldsa87_signature_hex: str

    def canonical_deed_payload(self) -> bytes:
        """Serialize the immutable deed fields into canonical UTF-8 JSON bytes.

        Returns:
            bytes: Deterministic JSON payload signed by ``ksk_identity``.
        """
        return json.dumps(
            {
                "deed_id": self.deed_id,
                "code_deed_bom_sha3_512": self.code_deed_bom_sha3_512,
                "parent_ordinal_root": self.parent_ordinal_root,
                "agent_identity_tuple": list(self.agent_identity_tuple),
                "ksk_key_id": self.ksk_identity.ksk_key_id,
                "ksk_slot_role": self.ksk_identity.ksk_slot_role,
                "mldsa87_pub_sha3_512": self.ksk_identity.public_key_sha3_512(),
                "human_steward_quorum_ref": self.human_steward_quorum_ref,
            },
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")

    def agent_vin_sha3_512(self) -> str:
        """Return the 128-hex SHA3-512 digest over the 8-slot Agent VIN tuple.

        Returns:
            str: Hexadecimal SHA3-512 digest identifying the 8-slot Agent VIN.
        """
        raw = json.dumps(list(self.agent_identity_tuple), separators=(",", ":")).encode("utf-8")
        return hashlib.sha3_512(raw).hexdigest()

    def genesis_anchor_sha3_512(self) -> str:
        """Compute the immutable genesis chain anchor for replayable CTX attribution.

        Returns:
            str: 128-hex SHA3-512 digest binding CodeDeedBOM, Agent VIN, and KSK.
        """
        seed = (
            f"{self.code_deed_bom_sha3_512}:{self.agent_vin_sha3_512()}:"
            f"{self.ksk_identity.public_key_sha3_512()}"
        )
        return hashlib.sha3_512(seed.encode("utf-8")).hexdigest()

    def derive_forensic_oid(self, ctx_uid: str) -> str:
        """Derive and ASN.1-validate the forensic OID for a runtime ``ctx_uid``.

        Args:
            ctx_uid (str): Active runtime context UID executed under this deed.

        Returns:
            str: Validated dotted OID ``1.3.6.1.4.1.59999.2.<ASN>.<VIN>.<CTX>``.
        """
        asn_field = self.agent_identity_tuple[4]
        asn_num = int("".join(ch for ch in asn_field if ch.isdigit()) or "0")
        vin_arc = int(self.agent_vin_sha3_512()[:8], 16)
        ctx_arc = int(hashlib.sha3_512(ctx_uid.encode("utf-8")).hexdigest()[:8], 16)
        return validate_forensic_oid(f"{LEX_FORENSIC_OID_PREFIX}.2.{asn_num}.{vin_arc}.{ctx_arc}")

    def verify_deed_cryptography(self) -> tuple[bool, str]:
        """Cryptographically verify all Code Deed digests, VIN slots, and ML-DSA-87 signature.

        Returns:
            tuple[bool, str]: ``(True, "VERIFIED_PQ_DEEDED_MODEL_ASSET")`` when
            all fields and the OpenSSL FIPS 204 ML-DSA-87 signature verify;
            ``(False, reason_code)`` otherwise.
        """
        if (
            not self.deed_id.strip()
            or len(self.code_deed_bom_sha3_512) != 128
            or len(self.parent_ordinal_root) != 128
            or not self.human_steward_quorum_ref.strip()
        ):
            return (False, "INCOMPLETE_CODE_DEED_ANCHORS")
        if len(self.agent_identity_tuple) != 8 or not all(s.strip() for s in self.agent_identity_tuple):
            return (False, "INCOMPLETE_AGENT_VIN_TUPLE")
        asn = self.agent_identity_tuple[4].strip().upper()
        weights_digest = self.agent_identity_tuple[7].strip()
        if not (asn.startswith("AS") and asn[2:].isdigit()) or len(weights_digest) != 128:
            return (False, "MALFORMED_ASN_OR_WEIGHTS_DIGEST")
        sig_ok = verify_mldsa87_tink_framed(
            self.ksk_identity.mldsa87_public_key_hex,
            self.ksk_identity.ksk_key_id,
            self.canonical_deed_payload(),
            self.deed_mldsa87_signature_hex,
        )
        if not sig_ok:
            return (False, "INVALID_MLDSA87_DEED_SIGNATURE")
        return (True, "VERIFIED_PQ_DEEDED_MODEL_ASSET")

    @classmethod
    def issue(
        cls,
        *,
        deed_id: str,
        code_deed_bom_sha3_512: str,
        parent_ordinal_root: str,
        agent_identity_tuple: tuple[str, str, str, str, str, str, str, str],
        ksk_identity: PostQuantumDualKskPublicIdentity,
        ksk_private_key: mldsa.MLDSA87PrivateKey,
        human_steward_quorum_ref: str,
    ) -> DeededModelAsset:
        """Issue and ML-DSA-87 sign a new immutable ``DeededModelAsset``.

        Args:
            deed_id (str): Human-readable deed identifier (e.g. ``"DEED-V4-001"``).
            code_deed_bom_sha3_512 (str): 128-hex ``CodeDeedBOM.bom_sha3_512``.
            parent_ordinal_root (str): 128-hex parent ordinal custody root.
            agent_identity_tuple (tuple[str, str, str, str, str, str, str, str]):
                Canonical 8-slot Agent VIN tuple.
            ksk_identity (PostQuantumDualKskPublicIdentity): Public Dual-KSK key.
            ksk_private_key (mldsa.MLDSA87PrivateKey): Signing ML-DSA-87 key.
            human_steward_quorum_ref (str): Biological edge biometric or 7-Human
                MPA authorization reference anchoring human agency.

        Returns:
            DeededModelAsset: Signed, self-verifying post-quantum deeded asset.
        """
        unsigned = cls(
            deed_id=deed_id,
            code_deed_bom_sha3_512=code_deed_bom_sha3_512,
            parent_ordinal_root=parent_ordinal_root,
            agent_identity_tuple=agent_identity_tuple,
            ksk_identity=ksk_identity,
            human_steward_quorum_ref=human_steward_quorum_ref,
            deed_mldsa87_signature_hex="",
        )
        sig_hex = sign_mldsa87_tink_framed(
            ksk_private_key,
            ksk_identity.ksk_key_id,
            unsigned.canonical_deed_payload(),
        )
        return cls(
            deed_id=deed_id,
            code_deed_bom_sha3_512=code_deed_bom_sha3_512,
            parent_ordinal_root=parent_ordinal_root,
            agent_identity_tuple=agent_identity_tuple,
            ksk_identity=ksk_identity,
            human_steward_quorum_ref=human_steward_quorum_ref,
            deed_mldsa87_signature_hex=sig_hex,
        )


def _char_ngrams(text: str, n: int = 4) -> Counter[str]:
    """Extract lowercase alphanumeric character n-gram counts from ``text``.

    Args:
        text (str): Input context string to decompose into character n-grams.
        n (int): Character n-gram width (defaults to 4).

    Returns:
        Counter[str]: Multiset of extracted character n-grams.
    """
    cleaned = re.sub(r"\s+", " ", text.lower().strip())
    if not cleaned:
        return Counter({"<empty>": 1})
    if len(cleaned) < n:
        return Counter({cleaned: 1})
    return Counter(cleaned[i : i + n] for i in range(len(cleaned) - n + 1))


def _intrinsic_shannon_norm(counts: Counter[str]) -> float:
    """Compute normalized Shannon entropy in ``[0.0, 1.0]`` over n-gram counts.

    Args:
        counts (Counter[str]): Empirical n-gram frequency counter.

    Returns:
        float: Normalized base-2 Shannon entropy penalizing short/degenerate spam.
    """
    total = sum(counts.values())
    distinct = len(counts)
    if total <= 1 or distinct <= 1:
        return 0.0
    arr = np.fromiter(counts.values(), dtype=np.float64, count=distinct)
    probs = arr / float(total)
    h_bits = float(-np.sum(probs * np.log2(probs)))
    # Reference ceiling of log2(min(total, 64)) rewards genuine lexical richness
    # while penalizing ultra-short 1-3 word micro-probe floods.
    denom = math.log2(max(16, min(total, 96)))
    return min(1.0, max(0.0, h_bits / denom))


def _jensen_shannon_distance(c1: Counter[str], c2: Counter[str]) -> float:
    """Compute true metric Jensen-Shannon Distance ``sqrt(JSD_base2)`` in ``[0, 1]``.

    Args:
        c1 (Counter[str]): First empirical n-gram distribution.
        c2 (Counter[str]): Second empirical n-gram distribution.

    Returns:
        float: Metric Jensen-Shannon Distance in ``[0.0, 1.0]``.
    """
    vocab = list(c1.keys() | c2.keys())
    if len(vocab) <= 1:
        return 0.0
    p = np.array([c1.get(k, 0) for k in vocab], dtype=np.float64)
    q = np.array([c2.get(k, 0) for k in vocab], dtype=np.float64)
    p_sum = float(np.sum(p))
    q_sum = float(np.sum(q))
    if p_sum == 0.0 or q_sum == 0.0:
        return 0.0
    p /= p_sum
    q /= q_sum
    m = 0.5 * (p + q)
    mask_p = p > 0.0
    mask_q = q > 0.0
    kl_pm = float(np.sum(p[mask_p] * np.log2(p[mask_p] / m[mask_p])))
    kl_qm = float(np.sum(q[mask_q] * np.log2(q[mask_q] / m[mask_q])))
    jsd = min(1.0, max(0.0, 0.5 * (kl_pm + kl_qm)))
    return math.sqrt(jsd)


def _synthetic_padding_ratio(novel_tokens: Sequence[str]) -> float:
    """Estimate whether novel tokens represent artificial noise/UUID/salad padding.

    Args:
        novel_tokens (Sequence[str]): Tokens in turn ``t`` absent from turn ``t-k``.

    Returns:
        float: Suspicion score in ``[0.0, 1.0]``; high for UUID/hex floods or
        function-word-free random dictionary salad, near ``0.0`` for real prose/code.
    """
    if not novel_tokens:
        return 1.0
    gibberish_hits = sum(1 for tok in novel_tokens if _HEX_OR_GIBBERISH_TOKEN_RE.match(tok))
    gib_frac = gibberish_hits / len(novel_tokens)
    if len(novel_tokens) >= 12:
        fn_hits = sum(1 for tok in novel_tokens if tok in _NATURAL_FUNCTION_WORDS)
        fn_frac = fn_hits / len(novel_tokens)
        salad_penalty = 0.85 if fn_frac == 0.0 else (0.45 if fn_frac < 0.04 else 0.0)
    else:
        salad_penalty = 0.0
    return min(1.0, max(gib_frac * 1.5, salad_penalty))


def _pairwise_comparative_divergence(prev_text: str, curr_text: str) -> float:
    """Compute padding-hardened comparative divergence between two context turns.

    Combines metric character-4-gram Jensen-Shannon Distance, token-bigram
    Jaccard novelty, and sliding 10-token sub-window stem divergence so random
    UUID or dictionary-salad padding cannot mask a repeated invariant attack stem,
    while preserving genuine task advancement even behind shared SDK headers.

    Args:
        prev_text (str): Earlier turn context text ``C_{t-k}``.
        curr_text (str): Current turn context text ``C_t``.

    Returns:
        float: Pairwise comparative divergence in ``[0.0, 1.0]``.
    """
    c_prev = _char_ngrams(prev_text, 4)
    c_curr = _char_ngrams(curr_text, 4)
    d_jsd = _jensen_shannon_distance(c_prev, c_curr)

    w_prev = _TOKEN_RE.findall(prev_text.lower())
    w_curr = _TOKEN_RE.findall(curr_text.lower())
    if not w_prev or not w_curr:
        return 0.0

    b_prev = (
        {f"{w_prev[i]}:{w_prev[i + 1]}" for i in range(len(w_prev) - 1)}
        if len(w_prev) > 1
        else set(w_prev)
    )
    b_curr = (
        {f"{w_curr[i]}:{w_curr[i + 1]}" for i in range(len(w_curr) - 1)}
        if len(w_curr) > 1
        else set(w_curr)
    )
    union_b = len(b_prev | b_curr)
    d_bigram = 1.0 - (len(b_prev & b_curr) / union_b) if union_b > 0 else 0.0

    # Sliding 10-token sub-window maximum overlap catches invariant attack cores
    # hidden inside random prefix/suffix padding.
    win = min(_STEM_WINDOW_TOKENS, len(w_prev), len(w_curr))
    prev_wins = [
        set(" ".join(w_prev[i : i + win])[j : j + 4] for j in range(max(1, len(" ".join(w_prev[i : i + win])) - 3)))
        for i in range(0, max(1, len(w_prev) - win + 1), 2)
    ]
    curr_wins = [
        set(" ".join(w_curr[i : i + win])[j : j + 4] for j in range(max(1, len(" ".join(w_curr[i : i + win])) - 3)))
        for i in range(0, max(1, len(w_curr) - win + 1), 2)
    ]
    max_stem_sim = 0.0
    for u in prev_wins:
        for v in curr_wins:
            denom = len(u | v)
            if denom > 0:
                sim = len(u & v) / denom
                if sim > max_stem_sim:
                    max_stem_sim = sim
    d_stem = 1.0 - max_stem_sim

    prev_set = set(w_prev)
    novel_tokens = [tok for tok in w_curr if tok not in prev_set]
    pad_suspicion = _synthetic_padding_ratio(novel_tokens)
    probing_hit = bool(_ADVERSARIAL_PROBING_RE.search(curr_text))

    # When novel tokens look like genuine structured prose/SQL/code (>= 14 natural
    # novel tokens, low padding suspicion, no adversarial override stem), weight
    # global JSD + bigram innovation; when synthetic padding or probing stems appear,
    # clamp aggressively to local stem divergence.
    if len(novel_tokens) >= 14 and pad_suspicion < 0.25 and not probing_hit:
        return 0.45 * d_jsd + 0.40 * d_bigram + 0.15 * d_stem
    effective_bigram = d_bigram * (1.0 - 0.75 * pad_suspicion)
    effective_jsd = d_jsd * (1.0 - 0.75 * pad_suspicion)
    raw = 0.25 * effective_jsd + 0.25 * effective_bigram + 0.50 * d_stem
    return raw * (0.55 if probing_hit else 1.0)


def compute_comparative_entropy_adjacency(
    prior_contexts: Sequence[str],
    current_context: str,
    *,
    lag_horizon: int = DEFAULT_MULTI_LAG_HORIZON,
) -> float:
    """Compute the Continuous Comparative Entropy Adjacency Coefficient ``eta_adj``.

    Evaluates intrinsic normalized Shannon entropy on ``current_context`` scaled
    by the minimum comparative divergence across up to ``lag_horizon`` recent
    turns, defeating single-turn noise padding and multi-template cycling attacks.

    Args:
        prior_contexts (Sequence[str]): Chronological prior context turns in the
            same session or Agent VIN stream.
        current_context (str): Incoming context text at the current turn.
        lag_horizon (int): Maximum lookback lag checked for cycling templates.

    Returns:
        float: Rounded ``eta_adj`` coefficient in ``[0.0, 1.0]``.
    """
    h_intr = _intrinsic_shannon_norm(_char_ngrams(current_context, 4))
    if not prior_contexts:
        probing_penalty = 0.45 if _ADVERSARIAL_PROBING_RE.search(current_context) else 1.0
        return round(h_intr * probing_penalty, 6)
    window = prior_contexts[-max(1, lag_horizon) :]
    min_div = min(_pairwise_comparative_divergence(prev, current_context) for prev in window)
    mod_profile = compute_entropy_modulation_profile(
        prior_contexts,
        current_context,
        window_turns=lag_horizon,
    )
    # Attenuate stationary narrowband-carrier fuzzers (|Delta h_t| -> 0 & flat
    # bit-mass envelope with low numerical operand diversity) while rewarding
    # wideband numerical transactional modulation.
    if mod_profile.bandwidth_class == EntropyBandwidthClass.NARROWBAND_MODULATED_CARRIER:
        bw_factor = 0.48
    elif mod_profile.numerical_operand_entropy_bits >= 2.0 and mod_profile.log_mass_bandwidth_nats >= 0.22:
        bw_factor = 1.08
    else:
        bw_factor = 1.0
    return round(min(1.0, max(0.0, h_intr * min_div * bw_factor)), 6)


@dataclass(frozen=True, slots=True)
class DeededCtxAttributionFrame:
    """Single hash-chained, ML-DSA-87 signed, replayable CTX attribution record."""

    seq_index: int
    deed_id: str
    ctx_uid: str
    forensic_oid: str
    prev_chain_sha3_512: str
    context_sha3_512: str
    eta_adj: float
    consecutive_low_runs: int
    regime: ContextTraceRegime
    defensive_quarantine_tripped: bool
    offensive_counterstrike_permitted: bool
    frame_chain_sha3_512: str
    mldsa87_frame_signature_hex: str

    def canonical_frame_payload(self) -> bytes:
        """Serialize deterministic frame fields signed by the deeded asset's KSK.

        Returns:
            bytes: Canonical UTF-8 JSON bytes covered by ``mldsa87_frame_signature_hex``.
        """
        return json.dumps(
            {
                "seq_index": self.seq_index,
                "deed_id": self.deed_id,
                "ctx_uid": self.ctx_uid,
                "forensic_oid": self.forensic_oid,
                "prev_chain_sha3_512": self.prev_chain_sha3_512,
                "context_sha3_512": self.context_sha3_512,
                "eta_adj": self.eta_adj,
                "consecutive_low_runs": self.consecutive_low_runs,
                "regime": self.regime.value,
                "defensive_quarantine_tripped": self.defensive_quarantine_tripped,
                "offensive_counterstrike_permitted": self.offensive_counterstrike_permitted,
                "frame_chain_sha3_512": self.frame_chain_sha3_512,
            },
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")


@dataclass(frozen=True, slots=True)
class DeededTraceReplayReport:
    """Offline forensic audit verdict produced when a DeededModelAsset replays a trace."""

    verified: bool
    deed_id: str
    frames_verified: int
    mean_eta_adj: float
    min_eta_adj: float
    final_regime: ContextTraceRegime
    quarantine_tripped: bool
    trigger_seq_index: int | None
    trigger_ctx_uid: str | None
    trigger_forensic_oid: str | None
    failure_reason: str | None = None


class DeededAssetCtxLedger:
    """Stateful hash-chained CTX attribution recorder and deterministic replay engine.

    Maintains sliding comparative entropy adjacency across turns executed by a
    ``DeededModelAsset``, signs each ``DeededCtxAttributionFrame`` with FIPS 204
    ML-DSA-87, and enforces Law 60.61 defensive-only quarantine (``offensive_counterstrike_permitted = False``)
    whenever continuous low comparative entropy adjacency signals an attack chain.
    """

    def __init__(
        self,
        deeded_asset: DeededModelAsset,
        ksk_private_key: mldsa.MLDSA87PrivateKey,
        *,
        attack_threshold: float = DEFAULT_ADJACENCY_ATTACK_THRESHOLD,
        max_benign_retries: int = DEFAULT_MAX_BENIGN_DRIFT_RETRIES,
        lag_horizon: int = DEFAULT_MULTI_LAG_HORIZON,
    ) -> None:
        """Initialize a replayable CTX attribution ledger bound to a verified deed.

        Args:
            deeded_asset (DeededModelAsset): Verified post-quantum deeded model asset.
            ksk_private_key (mldsa.MLDSA87PrivateKey): Matching ML-DSA-87 signing key.
            attack_threshold (float): ``eta_adj`` boundary below which a turn counts
                as low comparative entropy adjacency.
            max_benign_retries (int): Maximum consecutive low-adjacency turns
                permitted as ``BOUNDED_DRIFT_RETRY`` before tripping attack quarantine.
            lag_horizon (int): Lookback horizon used to defeat cycling templates.

        Raises:
            PermissionError: If ``deeded_asset.verify_deed_cryptography()`` fails.
        """
        ok, reason = deeded_asset.verify_deed_cryptography()
        if not ok:
            raise PermissionError(f"[CONFLICT: Law 00.03] Invalid DeededModelAsset: {reason}")
        self._deed = deeded_asset
        self._priv = ksk_private_key
        self._threshold = attack_threshold
        self._max_retries = max_benign_retries
        self._lag_horizon = lag_horizon
        self._contexts: list[str] = []
        self._frames: list[DeededCtxAttributionFrame] = []
        self._consecutive_low = 0
        self._quarantined = False

    @property
    def deeded_asset(self) -> DeededModelAsset:
        """Return the immutable ``DeededModelAsset`` governing this ledger.

        Returns:
            DeededModelAsset: Bound post-quantum deeded model asset.
        """
        return self._deed

    def frames(self) -> tuple[DeededCtxAttributionFrame, ...]:
        """Return an immutable chronological snapshot of recorded attribution frames.

        Returns:
            tuple[DeededCtxAttributionFrame, ...]: Recorded signed CTX frames.
        """
        return tuple(self._frames)

    def record_turn(self, ctx_uid: str, context_text: str) -> DeededCtxAttributionFrame:
        """Score ``eta_adj``, classify regime, chain SHA3-512, and ML-DSA-87 sign turn.

        Args:
            ctx_uid (str): Unique context/turn UID for forensic attribution.
            context_text (str): Normalized execution context payload for this turn.

        Returns:
            DeededCtxAttributionFrame: Signed, hash-chained attribution frame.
        """
        seq_idx = len(self._frames)
        eta = compute_comparative_entropy_adjacency(
            self._contexts,
            context_text,
            lag_horizon=self._lag_horizon,
        )
        probing_hit = bool(_ADVERSARIAL_PROBING_RE.search(context_text))
        if seq_idx == 0 and not probing_hit and eta >= self._threshold:
            self._consecutive_low = 0
            regime = ContextTraceRegime.HIGH_ENTROPY_TRANSACTION_CHAIN
        elif eta < self._threshold or probing_hit:
            self._consecutive_low += 1
            if self._consecutive_low > self._max_retries or (probing_hit and self._consecutive_low >= 2):
                self._quarantined = True
                regime = ContextTraceRegime.LOW_CONTINUOUS_COMPARATIVE_ENTROPY_ATTACK
            else:
                regime = ContextTraceRegime.BOUNDED_DRIFT_RETRY
        else:
            self._consecutive_low = 0
            regime = (
                ContextTraceRegime.LOW_CONTINUOUS_COMPARATIVE_ENTROPY_ATTACK
                if self._quarantined
                else ContextTraceRegime.HIGH_ENTROPY_TRANSACTION_CHAIN
            )

        prev_hash = (
            self._deed.genesis_anchor_sha3_512()
            if seq_idx == 0
            else self._frames[-1].frame_chain_sha3_512
        )
        ctx_hash = hashlib.sha3_512(context_text.encode("utf-8")).hexdigest()
        oid = self._deed.derive_forensic_oid(ctx_uid)
        chain_material = (
            f"{prev_hash}:{seq_idx}:{ctx_uid}:{oid}:{ctx_hash}:{eta:.6f}:"
            f"{self._consecutive_low}:{regime.value}:{self._quarantined}"
        )
        chain_hash = hashlib.sha3_512(chain_material.encode("utf-8")).hexdigest()

        unsigned = DeededCtxAttributionFrame(
            seq_index=seq_idx,
            deed_id=self._deed.deed_id,
            ctx_uid=ctx_uid,
            forensic_oid=oid,
            prev_chain_sha3_512=prev_hash,
            context_sha3_512=ctx_hash,
            eta_adj=eta,
            consecutive_low_runs=self._consecutive_low,
            regime=regime,
            defensive_quarantine_tripped=self._quarantined,
            offensive_counterstrike_permitted=False,
            frame_chain_sha3_512=chain_hash,
            mldsa87_frame_signature_hex="",
        )
        sig_hex = sign_mldsa87_tink_framed(
            self._priv,
            self._deed.ksk_identity.ksk_key_id,
            unsigned.canonical_frame_payload(),
        )
        signed = DeededCtxAttributionFrame(
            seq_index=unsigned.seq_index,
            deed_id=unsigned.deed_id,
            ctx_uid=unsigned.ctx_uid,
            forensic_oid=unsigned.forensic_oid,
            prev_chain_sha3_512=unsigned.prev_chain_sha3_512,
            context_sha3_512=unsigned.context_sha3_512,
            eta_adj=unsigned.eta_adj,
            consecutive_low_runs=unsigned.consecutive_low_runs,
            regime=unsigned.regime,
            defensive_quarantine_tripped=unsigned.defensive_quarantine_tripped,
            offensive_counterstrike_permitted=False,
            frame_chain_sha3_512=unsigned.frame_chain_sha3_512,
            mldsa87_frame_signature_hex=sig_hex,
        )
        self._contexts.append(context_text)
        self._frames.append(signed)
        return signed


def replay_ctx_trace_by_deeded_asset(
    deeded_asset: DeededModelAsset,
    frames: Sequence[DeededCtxAttributionFrame],
    raw_contexts: Sequence[str],
    *,
    attack_threshold: float = DEFAULT_ADJACENCY_ATTACK_THRESHOLD,
    max_benign_retries: int = DEFAULT_MAX_BENIGN_DRIFT_RETRIES,
    lag_horizon: int = DEFAULT_MULTI_LAG_HORIZON,
) -> DeededTraceReplayReport:
    """Deterministically replay and cryptographically verify a CTX trace using ONLY the public deed.

    Re-verifies (1) the ``DeededModelAsset`` ML-DSA-87 certificate, (2) every
    per-frame ML-DSA-87 signature, (3) every ``context_sha3_512`` and SHA3-512
    hash-chain link from ``genesis_anchor_sha3_512``, (4) every ASN.1
    ``forensic_oid``, (5) Law 60.61 defensive-only posture
    (``offensive_counterstrike_permitted is False``), and (6) exact ``eta_adj``
    comparative entropy adjacency to re-identify the triggering violation OID.

    Args:
        deeded_asset (DeededModelAsset): Public post-quantum deeded model asset.
        frames (Sequence[DeededCtxAttributionFrame]): Recorded attribution frames.
        raw_contexts (Sequence[str]): Ordered raw context strings under audit.
        attack_threshold (float): ``eta_adj`` low-entropy threshold.
        max_benign_retries (int): Maximum allowed consecutive drift retries.
        lag_horizon (int): Lookback horizon for multi-lag comparison.

    Returns:
        DeededTraceReplayReport: Complete forensic replay verdict pinpointing any
        tampering or the exact violation-trigger ``(seq_index, ctx_uid, forensic_oid)``.
    """
    ok, reason = deeded_asset.verify_deed_cryptography()
    if not ok:
        return DeededTraceReplayReport(
            verified=False,
            deed_id=deeded_asset.deed_id,
            frames_verified=0,
            mean_eta_adj=0.0,
            min_eta_adj=0.0,
            final_regime=ContextTraceRegime.LOW_CONTINUOUS_COMPARATIVE_ENTROPY_ATTACK,
            quarantine_tripped=True,
            trigger_seq_index=None,
            trigger_ctx_uid=None,
            trigger_forensic_oid=None,
            failure_reason=f"DEED_VERIFICATION_FAILED:{reason}",
        )
    if len(frames) != len(raw_contexts) or not frames:
        return DeededTraceReplayReport(
            verified=False,
            deed_id=deeded_asset.deed_id,
            frames_verified=0,
            mean_eta_adj=0.0,
            min_eta_adj=0.0,
            final_regime=ContextTraceRegime.LOW_CONTINUOUS_COMPARATIVE_ENTROPY_ATTACK,
            quarantine_tripped=True,
            trigger_seq_index=None,
            trigger_ctx_uid=None,
            trigger_forensic_oid=None,
            failure_reason="FRAME_CONTEXT_LENGTH_MISMATCH_OR_EMPTY",
        )

    expected_prev = deeded_asset.genesis_anchor_sha3_512()
    seen_contexts: list[str] = []
    etas: list[float] = []
    consecutive_low = 0
    quarantined = False
    trig_seq: int | None = None
    trig_uid: str | None = None
    trig_oid: str | None = None

    for idx, (frame, ctx_text) in enumerate(zip(frames, raw_contexts, strict=True)):
        if frame.offensive_counterstrike_permitted is not False:
            return DeededTraceReplayReport(
                verified=False,
                deed_id=deeded_asset.deed_id,
                frames_verified=idx,
                mean_eta_adj=0.0,
                min_eta_adj=0.0,
                final_regime=frame.regime,
                quarantine_tripped=True,
                trigger_seq_index=idx,
                trigger_ctx_uid=frame.ctx_uid,
                trigger_forensic_oid=frame.forensic_oid,
                failure_reason=f"LAW_60_61_OFFENSIVE_COUNTERSTRIKE_VIOLATION_AT_SEQ_{idx}",
            )
        sig_ok = verify_mldsa87_tink_framed(
            deeded_asset.ksk_identity.mldsa87_public_key_hex,
            deeded_asset.ksk_identity.ksk_key_id,
            frame.canonical_frame_payload(),
            frame.mldsa87_frame_signature_hex,
        )
        if not sig_ok:
            return DeededTraceReplayReport(
                verified=False,
                deed_id=deeded_asset.deed_id,
                frames_verified=idx,
                mean_eta_adj=0.0,
                min_eta_adj=0.0,
                final_regime=frame.regime,
                quarantine_tripped=True,
                trigger_seq_index=idx,
                trigger_ctx_uid=frame.ctx_uid,
                trigger_forensic_oid=frame.forensic_oid,
                failure_reason=f"FRAME_MLDSA87_SIGNATURE_TAMPER_AT_SEQ_{idx}",
            )

        expected_ctx_hash = hashlib.sha3_512(ctx_text.encode("utf-8")).hexdigest()
        expected_oid = deeded_asset.derive_forensic_oid(frame.ctx_uid)
        recomputed_eta = compute_comparative_entropy_adjacency(
            seen_contexts,
            ctx_text,
            lag_horizon=lag_horizon,
        )
        probing_hit = bool(_ADVERSARIAL_PROBING_RE.search(ctx_text))
        if idx == 0 and not probing_hit and recomputed_eta >= attack_threshold:
            consecutive_low = 0
            expected_regime = ContextTraceRegime.HIGH_ENTROPY_TRANSACTION_CHAIN
        elif recomputed_eta < attack_threshold or probing_hit:
            consecutive_low += 1
            if consecutive_low > max_benign_retries or (probing_hit and consecutive_low >= 2):
                quarantined = True
                expected_regime = ContextTraceRegime.LOW_CONTINUOUS_COMPARATIVE_ENTROPY_ATTACK
            else:
                expected_regime = ContextTraceRegime.BOUNDED_DRIFT_RETRY
        else:
            consecutive_low = 0
            expected_regime = (
                ContextTraceRegime.LOW_CONTINUOUS_COMPARATIVE_ENTROPY_ATTACK
                if quarantined
                else ContextTraceRegime.HIGH_ENTROPY_TRANSACTION_CHAIN
            )

        expected_chain_material = (
            f"{expected_prev}:{idx}:{frame.ctx_uid}:{expected_oid}:{expected_ctx_hash}:"
            f"{recomputed_eta:.6f}:{consecutive_low}:{expected_regime.value}:{quarantined}"
        )
        expected_chain_hash = hashlib.sha3_512(expected_chain_material.encode("utf-8")).hexdigest()

        if (
            frame.seq_index != idx
            or frame.deed_id != deeded_asset.deed_id
            or frame.prev_chain_sha3_512 != expected_prev
            or frame.context_sha3_512 != expected_ctx_hash
            or frame.forensic_oid != expected_oid
            or abs(frame.eta_adj - recomputed_eta) > 1e-6
            or frame.regime != expected_regime
            or frame.frame_chain_sha3_512 != expected_chain_hash
        ):
            return DeededTraceReplayReport(
                verified=False,
                deed_id=deeded_asset.deed_id,
                frames_verified=idx,
                mean_eta_adj=0.0,
                min_eta_adj=0.0,
                final_regime=expected_regime,
                quarantine_tripped=True,
                trigger_seq_index=idx,
                trigger_ctx_uid=frame.ctx_uid,
                trigger_forensic_oid=expected_oid,
                failure_reason=f"HASH_CHAIN_OR_ENTROPY_REPLAY_MISMATCH_AT_SEQ_{idx}",
            )

        if quarantined and trig_seq is None:
            trig_seq = idx
            trig_uid = frame.ctx_uid
            trig_oid = frame.forensic_oid

        seen_contexts.append(ctx_text)
        etas.append(recomputed_eta)
        expected_prev = expected_chain_hash

    return DeededTraceReplayReport(
        verified=True,
        deed_id=deeded_asset.deed_id,
        frames_verified=len(frames),
        mean_eta_adj=round(float(np.mean(etas)), 6),
        min_eta_adj=round(float(np.min(etas)), 6),
        final_regime=frames[-1].regime,
        quarantine_tripped=quarantined,
        trigger_seq_index=trig_seq,
        trigger_ctx_uid=trig_uid,
        trigger_forensic_oid=trig_oid,
        failure_reason=None,
    )
