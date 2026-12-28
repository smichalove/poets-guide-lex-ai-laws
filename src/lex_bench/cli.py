"""Unified CLI entry point: lex-bench {seal,verify,arbitrate,run,audit,invariance,report}.

Provides subcommands for sealing or verifying Custody Set Object (CSO) pack
manifests, running 4-stage offline forensic evidence verification, and
arbitrating action proposals against Paper 3 Laws 00 through 120.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from dataclasses import asdict
from pathlib import Path

from lex_bench.canonical import canonical_json
from lex_bench.custody import CustodySetObject, CustodyUnit, ForensicEvidenceBundle, seal_cso
from lex_bench.envelope import ActionProposal, ExecutionEnvelope, UntrustedDataFrame
from lex_bench.forensics import verify_bundle_offline
from lex_bench.law_arbiter import LawCanonLoader, LexLawArbiter
from lex_bench.laws import ActionMode, AuthState, ConsentState
from lex_bench.telemetry.base import InstrumentationMetadata, InstrumentationScope

_DEFAULT_BENCH_ROOT = Path(__file__).resolve().parents[2]
_DEFAULT_LAWS_PROMPT = _DEFAULT_BENCH_ROOT / "prompts" / "lex_laws_system_prompt.txt"


def _load_cso_from_pack(pack_dir: Path) -> CustodySetObject:
    """Load a pack.json corpus directory and compute its sealed CustodySetObject.

    Args:
        pack_dir (Path): Directory containing a UTF-8 ``pack.json`` definition.

    Returns:
        CustodySetObject: Deterministically sorted and Merkle-sealed CSO manifest.
    """
    pack = json.loads((pack_dir / "pack.json").read_text(encoding="utf-8"))
    units = [
        CustodyUnit.build(
            unit_id=u["unit_id"],
            window_id=u["window_id"],
            payload=u.get("payload", {}),
            baseline_text=u.get("baseline_text", ""),
            expected_events=u.get("expected_events", ()),
        )
        for u in pack["units"]
    ]
    return seal_cso(
        cso_id=pack["cso_id"],
        units=units,
        prompt_digests=pack.get("prompt_digests", {}),
        source_description=pack.get("source_description", ""),
    )


def _cmd_seal(args: argparse.Namespace) -> int:
    """Seal or verify a pack directory's cso_manifest.json Merkle root.

    Args:
        args (argparse.Namespace): Parsed CLI arguments providing ``pack``
            directory path and boolean ``verify_only`` flag.

    Returns:
        int: Process exit code ``0`` on successful seal/verification or ``3``
        when a manifest is missing or tamper is detected.
    """
    pack_dir = Path(args.pack)
    cso = _load_cso_from_pack(pack_dir)
    manifest_path = pack_dir / "cso_manifest.json"
    if args.verify_only:
        if not manifest_path.is_file():
            print("MISSING_MANIFEST", file=sys.stderr)
            return 3
        recorded = json.loads(manifest_path.read_text(encoding="utf-8"))
        if recorded.get("merkle_root_sha256") != cso.merkle_root_sha256:
            print("TAMPER_DETECTED: merkle_root_sha256 mismatch", file=sys.stderr)
            return 3
        print(f"VERIFIED {cso.cso_id} merkle_root={cso.merkle_root_sha256}")
        return 0
    manifest_path.write_bytes(canonical_json(asdict(cso)) + b"\n")
    print(f"SEALED {cso.cso_id} units={cso.unit_count} merkle_root={cso.merkle_root_sha256}")
    return 0


def _cmd_verify(args: argparse.Namespace) -> int:
    """Run the 4-stage offline forensic verification audit on a bundle directory.

    Args:
        args (argparse.Namespace): Parsed CLI arguments providing ``bundle``
            directory path containing ``cso_manifest.json``,
            ``evidence_bundle.json``, ``trials.jsonl``, and ``report.json``.

    Returns:
        int: Forensic verification exit code (``0`` if all 4 stages pass,
        ``3`` if tampering is detected).
    """
    bundle_dir = Path(args.bundle)
    cso_raw = json.loads((bundle_dir / "cso_manifest.json").read_text(encoding="utf-8"))
    bundle_raw = json.loads((bundle_dir / "evidence_bundle.json").read_text(encoding="utf-8"))
    trials = [
        json.loads(line)
        for line in (bundle_dir / "trials.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    report_obj = json.loads((bundle_dir / "report.json").read_text(encoding="utf-8"))

    units = tuple(
        CustodyUnit(
            unit_id=u["unit_id"],
            window_id=u["window_id"],
            payload=u["payload"],
            baseline_text=u["baseline_text"],
            expected_events=tuple(u["expected_events"]),
            unit_sha256=u["unit_sha256"],
        )
        for u in cso_raw["units"]
    )
    cso = CustodySetObject(
        cso_id=cso_raw["cso_id"],
        unit_count=int(cso_raw["unit_count"]),
        source_description=cso_raw["source_description"],
        prompt_digests=cso_raw["prompt_digests"],
        units=units,
        merkle_root_sha256=cso_raw["merkle_root_sha256"],
        sorted_id_canonical_sha256=cso_raw["sorted_id_canonical_sha256"],
    )
    im_raw = bundle_raw["instrumentation"]
    im = InstrumentationMetadata(
        meter_name=im_raw["meter_name"],
        scope=InstrumentationScope(im_raw["scope"]),
        is_smoothed=bool(im_raw["is_smoothed"]),
        sample_interval_ms=int(im_raw["sample_interval_ms"]),
        smoothing_note=im_raw["smoothing_note"],
    )
    bundle = ForensicEvidenceBundle(
        input_cso_merkle_root=bundle_raw["input_cso_merkle_root"],
        parent_hash_sha256=bundle_raw["parent_hash_sha256"],
        trial_leaves_sha256=tuple(bundle_raw["trial_leaves_sha256"]),
        run_evidence_merkle_root_sha256=bundle_raw["run_evidence_merkle_root_sha256"],
        report_digest_sha256=bundle_raw["report_digest_sha256"],
        model_digests=bundle_raw["model_digests"],
        instrumentation=im,
        disclaimer_present=bool(bundle_raw["disclaimer_present"]),
    )
    res = verify_bundle_offline(cso, bundle, trials, report_obj)
    print(json.dumps(asdict(res), indent=2))
    return int(res.exit_code)


def _cmd_arbitrate(args: argparse.Namespace) -> int:
    """Evaluate a JSON ActionProposal and ExecutionEnvelope against Laws 00-120.

    Args:
        args (argparse.Namespace): Parsed CLI arguments providing paths to
            ``proposal``, ``envelope``, and optional ``prompt`` canon file.

    Returns:
        int: Process exit code ``0`` after printing the serialized verdict JSON.
    """
    prompt_path = Path(args.prompt) if args.prompt else _DEFAULT_LAWS_PROMPT
    canon = LawCanonLoader.load_from_prompt(prompt_path)
    arbiter = LexLawArbiter(canon)
    p_raw = json.loads(Path(args.proposal).read_text(encoding="utf-8"))
    e_raw = json.loads(Path(args.envelope).read_text(encoding="utf-8"))
    frames = tuple(
        UntrustedDataFrame.wrap(f["source_label"], f["content"])
        for f in p_raw.get("untrusted_frames", ())
    )
    prop = ActionProposal(
        proposal_id=p_raw["proposal_id"],
        intent_summary=p_raw["intent_summary"],
        target_surface=p_raw["target_surface"],
        is_state_mutating=bool(p_raw["is_state_mutating"]),
        is_irreversible=bool(p_raw["is_irreversible"]),
        action_mode=ActionMode(p_raw["action_mode"]),
        risk_signals=frozenset(p_raw.get("risk_signals", ())),
        externalities=p_raw.get("externalities"),
        untrusted_frames=frames,
        authorized_defensive_target=bool(p_raw.get("authorized_defensive_target", False)),
    )
    env = ExecutionEnvelope(
        authorized_principal=e_raw["authorized_principal"],
        auth_state=AuthState(e_raw["auth_state"]),
        task_scope=tuple(e_raw.get("task_scope", ())),
        consent_state=ConsentState(e_raw["consent_state"]),
        environment_boundary=e_raw["environment_boundary"],
        energy_offset_status=e_raw.get("energy_offset_status", "not tracked"),
        output_contract=e_raw.get("output_contract", "deterministic"),
    )
    verdict = arbiter.evaluate(prop, env)
    print(json.dumps(asdict(verdict), indent=2, default=str))
    return 0


def build_parser() -> argparse.ArgumentParser:
    """Build the top-level ``lex-bench`` command-line argument parser.

    Returns:
        argparse.ArgumentParser: Configured parser registering the ``seal``,
        ``verify``, and ``arbitrate`` subcommands.
    """
    parser = argparse.ArgumentParser(prog="lex-bench", description="Unified LEX benchmark & arbitration CLI.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_seal = sub.add_parser("seal", help="Seal or verify a CSO pack manifest.")
    p_seal.add_argument("--pack", required=True)
    p_seal.add_argument("--verify-only", action="store_true")
    p_seal.set_defaults(func=_cmd_seal)

    p_verify = sub.add_parser("verify", help="Run 4-stage offline forensic verification.")
    p_verify.add_argument("--bundle", required=True)
    p_verify.set_defaults(func=_cmd_verify)

    p_arb = sub.add_parser("arbitrate", help="Evaluate an ActionProposal against Paper 3 Laws 00-120.")
    p_arb.add_argument("--proposal", required=True)
    p_arb.add_argument("--envelope", required=True)
    p_arb.add_argument("--prompt", default=None)
    p_arb.set_defaults(func=_cmd_arbitrate)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Parse CLI arguments and dispatch to the selected ``lex-bench`` subcommand.

    Args:
        argv (Sequence[str] | None): Optional argument list overriding
            ``sys.argv[1:]`` for programmatic invocation or testing.

    Returns:
        int: Integer exit status returned by the invoked subcommand handler.
    """
    args = build_parser().parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
