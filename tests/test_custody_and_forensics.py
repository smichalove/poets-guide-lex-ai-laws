"""Pre-implementation tests for Merkle custody, tamper exit-3 detection, and crash-safe resume."""

from __future__ import annotations

from pathlib import Path

from lex_bench.adapters.mock_replay import MockReplayClient
from lex_bench.custody import CustodyUnit, merkle_root, seal_cso
from lex_bench.forensics import build_evidence_bundle, compute_trial_leaf, verify_bundle_offline
from lex_bench.lexicon import ArmId, TrackMode
from lex_bench.runner import load_checkpoint_keys, truncate_torn_tail
from lex_bench.telemetry.noop import NullPowerMeter


def _make_sample_cso():
    """Internal helper: make sample cso."""
    units = [
        CustodyUnit.build("U02", "W02", {"val": 2}, "base 2", ("evt_b",)),
        CustodyUnit.build("U01", "W01", {"val": 1}, "base 1", ("evt_a",)),
    ]
    return seal_cso("CSO-TEST-2", units, {"sys": "deadbeef"}, "synthetic unit test pack")


def test_merkle_root_domain_separation_and_order_determinism() -> None:
    """Verify merkle root domain separation and order determinism."""
    a = seal_cso(
        "CSO-X",
        [CustodyUnit.build("B", "W", {"k": 2}), CustodyUnit.build("A", "W", {"k": 1})],
        {"p": "1"},
        "d",
    )
    b = seal_cso(
        "CSO-X",
        [CustodyUnit.build("A", "W", {"k": 1}), CustodyUnit.build("B", "W", {"k": 2})],
        {"p": "1"},
        "d",
    )
    assert a.merkle_root_sha256 == b.merkle_root_sha256
    assert a.sorted_id_canonical_sha256 == b.sorted_id_canonical_sha256
    assert merkle_root([b"leaf"]) != merkle_root([b"leaf", b"leaf"])


def test_offline_forensic_verifier_exit_0_and_tamper_exit_3() -> None:
    """Verify offline forensic verifier exit 0 and tamper exit 3."""
    cso = _make_sample_cso()
    meter = NullPowerMeter()
    pw = meter.integrate_window(10.0, 11.0).t0_epoch_s
    assert pw >= 0.0
    trials = []
    for u in cso.units:
        t = {
            "input_cso_merkle_root": cso.merkle_root_sha256,
            "unit_id": u.unit_id,
            "unit_sha256": u.unit_sha256,
            "track_membership": [TrackMode.BOTH.value],
            "arm": ArmId.B.value,
            "repeat_idx": 0,
            "prompt_sha256": "p_sha",
            "model_digest": "mock:v1",
            "raw_output": f"ok:{u.unit_id}",
            "power_window": {"total_joules": None},
            "gate_results": [{"gate_id": "G1", "passed": True}],
        }
        t["trial_evidence_sha256"] = compute_trial_leaf(t)
        trials.append(t)

    report_obj = {"cso_id": cso.cso_id, "disclaimer": "does not represent Google", "valid": 2}
    bundle = build_evidence_bundle(
        cso,
        trials,
        report_obj,
        model_digests={"mock": "mock:v1"},
        instrumentation=meter.instrumentation_notes,
        disclaimer_present=True,
    )
    ok_rep = verify_bundle_offline(cso, bundle, trials, report_obj)
    assert ok_rep.verified is True
    assert ok_rep.exit_code == 0

    tampered_trials = [dict(t) for t in trials]
    tampered_trials[1]["raw_output"] = "TAMPERED_OUTPUT"
    bad_rep = verify_bundle_offline(cso, bundle, tampered_trials, report_obj)
    assert bad_rep.verified is False
    assert bad_rep.exit_code == 3
    assert bad_rep.offending_unit_id == cso.units[1].unit_id


def test_torn_tail_checkpoint_recovery(tmp_path: Path) -> None:
    """Verify torn tail checkpoint recovery."""
    ckpt = tmp_path / "run.jsonl"
    good_line = '{"pack":"P","unit_id":"U01","model_digest":"m","arm":"B","repeat_idx":0}\n'
    ckpt.write_text(good_line + '{"pack":"P","unit_id":"U02",', encoding="utf-8")
    removed = truncate_torn_tail(ckpt)
    assert removed is True
    keys = load_checkpoint_keys(ckpt)
    assert ("P", "U01", "m", "B", 0) in keys
    assert len(keys) == 1

    client = MockReplayClient({"hello": "world"})
    resp = client.generate("sys", "hello", num_ctx=4096, max_tokens=64)
    assert resp.text == "world"
    assert resp.token_count_source == "estimated"
