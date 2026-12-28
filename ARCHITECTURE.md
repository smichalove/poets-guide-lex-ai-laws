<!--
Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
-->

# `lex-invariant-bench` — Architecture & Implementation Blueprint

**Purpose:** A lightweight, zero-PII, cryptographically verifiable Python benchmark harness for **Architecture-Invariance, Recency-Pendulum Resistance, and Physical Energy Efficiency** across local edge, workstation, and cloud LLMs — explicitly engineered as a **scientific invariance control** (not a vendor shootout leaderboard).  
**Core Runtime:** Python `>= 3.11` stdlib + `numpy` only (optional extras: `[postgres]`, `[nvml]`).  
**License Target:** Dual-licensed `Apache-2.0 OR MIT` (personal open-source repository; zero private infrastructure or PII).

---

## 1. First-Class Two-Track Benchmark Architecture

`lex-invariant-bench` separates full-context capacity characterization from compaction/energy optimization via `--track`:

| Track Flag | Arms Executed | Primary Scientific Question | Core Metrics |
| :--- | :--- | :--- | :--- |
| `--track non-compacted` | `Arm A -> Arm B -> Arm C_NoCompact` | Does the model pass bounded lexical steering (`A -> B`) and clear the **uncompacted multi-branch capacity floor (`K_param`)** without phase-locking onto whichever exemplar sits last (`B` vs. `C_NoCompact`)? | `G1–G7` / `D1–D6`, `K_param` floor, **Recency-Pendulum Resistance Index (`RPRI`)**, inter-unit TF-IDF cosine, `MATTR-50`, sentence-length IQR |
| `--track compacted` | `Arm B -> Arm D_Compact` | Does **Single-Tuple Lexical Compaction + Deterministic Code-Gate Hoisting** rescue `< 5B` edge models to `100%` integrity and slash **physical Joules per valid diagnosis**? | Prompt token reduction `%`, `G7_no_math_inversion`, `Watts`, `J/output_tok`, `J/valid_diagnosis`, `compaction_energy_ratio`, TOST non-inferiority |
| `--track both` *(default)* | Deduplicated DAG `["A", "B", "C_NoCompact", "D_Compact"]` | Executes shared anchor `Arm B` once per `(pack, unit, model, repeat)` and audits both tracks side-by-side. | Full paired Wilcoxon + `PCG64(seed=42)` 5,000-resample bootstrap 95% CIs + Track-Partitioned `InvarianceMatrix` |

---

## 2. Core Data Structures & Interfaces (`src/lex_bench/`)

All core records use `@dataclass(frozen=True, slots=True)` with canonical UTF-8 JSON serialization (`sort_keys=True, separators=(",", ":")`).

### 2.1 Cantorian Custody Chain (`custody.py`, `forensics.py`)
* **`CustodyUnit`**: `unit_id`, `window_id`, `payload: dict`, `baseline_text`, `expected_events: tuple[str, ...]`, `unit_sha256`.
* **`CustodySetObject`**: `cso_id`, `unit_count`, `source_description`, `prompt_digests`, `units: tuple[CustodyUnit, ...]`, `merkle_root_sha256` (binary SHA-256 tree with domain separation `0x00` leaf / `0x01` internal node), `sorted_id_canonical_sha256`, and `verify_integrity() -> IntegrityReport`.
* **`ForensicEvidenceBundle` (Output Custody Retention):** Every completed trial computes a deterministic leaf digest:
  ```text
  trial_evidence_sha256 = SHA-256(canonical_json({
    input_cso_merkle_root, unit_sha256, track_membership, arm, repeat_idx,
    prompt_sha256, model_digest, raw_output, power_window, gate_results
  }))
  ```
  Sorted trial leaves fold into **`run_evidence_merkle_root_sha256`** anchored to `parent_hash_sha256 = input_cso_merkle_root`, paired with `report_digest_sha256` so `lex-bench verify` can prove **zero tampering and bit-exact offline reproduction** (exit `0` = `VERIFIED`, exit `3` = `TAMPER_DETECTED` with pinpoint offending unit).

### 2.2 Pluggable `ModelClient` ABC (`adapters/`)
* **`ModelClient(ABC)`**: `generate(system_prompt, user_prompt, *, num_ctx, max_tokens, temperature, repeat_penalty, think=False) -> ModelResponse`, `warmup(num_ctx)`, `get_model_digest()`.
* **Concrete Adapters:** `OllamaClient` (`/api/generate`), `OpenAICompatClient` (`/v1/chat/completions`), `VertexClient`, and `MockReplayClient` (100% offline CI).
* **Strict Timing & Policy Contracts:**
  * Captures `t0_epoch_s` / `t1_epoch_s` strictly inside the successful HTTP attempt so retry backoff never pollutes latency or power integration.
  * Records exact `applied_params` and `token_count_source` (`"api_exact"` vs. `"estimated"`).
  * **`ModelPolicyGuard`**: Enforces approved default model families and blocks restricted-origin defaults unless explicitly overridden.
  * **`MetadataSanitizer`**: Rejects RFC-1918/CGNAT IPs, local OS paths, hostnames, and personal identifiers from all sealed manifests and exported bundles.

### 2.3 Pluggable `PowerMeter` ABC (`telemetry/`)
* **`PowerMeter(ABC)`**: `start()`, `stop()`, `capture_idle(settle_s=2.0, window_s=1.5)`, `integrate_window(t0, t1, pad_s=0.15) -> PowerWindowSummary`, and `instrumentation_notes: InstrumentationMetadata` (explicitly tagging `scope` and `is_smoothed`).
* **Concrete Samplers:**
  * `INA3221PowerMeter`: Instantaneous `250ms` Linux `hwmon` 3-rail board/compute/SoC shunts (`scope="board"`, `is_smoothed=False`).
  * `AppleSMCPowerMeter`: `ioreg` `AppleSmartBattery` `SystemLoad`/`SystemPowerIn` (`scope="system_smc"`, `is_smoothed=True`, explicitly documenting ~30s SMC smoothing).
  * `NVMLPowerMeter` (`[nvml]` extra): GPU-package power via `pynvml` (`scope="gpu_only"`, `watts_board=None`).
  * `NullPowerMeter`: Zero-overhead no-op for cloud APIs and offline CI.

---

## 3. Deterministic Evaluation, Stylometry & Statistical Engine

### 3.1 `DomainEvaluator` ABC & `GateResult` (`gates.py`)
Separates **structural gates** (format, line/sentence budget, zero filler/jargon) from **semantic/arithmetic integrity gates** so skeleton cloning cannot mask inverted math:
* **`TelemetryHybridEvaluator` (`G1–G7`):** Structural (`G1_no_ev`, `G2_no_filler`, `G3_line_budget`, `G6_anti_truncation`) + Integrity (`G4_quant_grounding`, `G5_event_fidelity`, **`G7_no_math_inversion`** catching import/export polarity flips, submeter conservation violations, and false metering-error claims).
* **`TelemetryDFTEvaluator` (`D1–D6`):** Structural (`D2_no_salutation`, `D3_plain_paragraph`, `D4_sentence_budget`, `D5_zero_dft_jargon`) + Integrity (`D1_sunrise_sunset`, `D6_alignment_impact`).
* **`StructuredSpecEvaluator` (`S1–S6`)** and **`ConstrainedProseEvaluator` (`C1–C6`)** for multi-domain packs.
* `valid_diagnosis = structural_pass and integrity_pass` feeds directly into `EnergyEfficiencyCalculator` so failing/collapsed runs cannot look energy-efficient.

### 3.2 `SecondOrderMetrics` & `RecencyPendulumIndex` (`invariance.py`)
* `inter_unit_tfidf_cosine(docs)`, `corpus_mattr_50(docs)`, `sentence_length_iqr(docs)`, and `k_param_capacity_floor(results, min_integrity_rate=0.85)`.
* **Formal `RPRI` (Non-Compaction Track `Arm B` `[..., E0, E1]` vs. `Arm C_NoCompact` `[..., E1, E0]`):**
  * Similarity kernel: `S(r, e) = 0.6 * tfidf_cosine(r, e) + 0.4 * ngram_jaccard(r, e, n=3)`
  * Attraction: `A(r) = S(r, E1) - S(r, E0)`
  * **`RPRI = 0.5 * (mean(A(r_B)) - mean(A(r_C)))`** in `[-1.0, +1.0]` (`0.0` = order-invariant; `> 0` = recency mode-locking pendulum; `< 0` = primacy bias), plus `mode_lock_flip_rate` and `passthrough_swing`.

### 3.3 `EnergyEfficiencyCalculator`, `StatisticalAudit` & `InvarianceMatrix`
* **Energy Metrics:** `joules_per_output_token`, `joules_per_total_token`, `joules_per_valid_diagnosis` (`math.inf` if `0` valid), and `compaction_energy_ratio = J_valid(D_Compact) / J_valid(B)` (`< 1.0` = energy saved per valid diagnosis).
* **Exact Non-Parametric Inference (Zero SciPy):** Exact two-sided Wilcoxon signed-rank (`2^n` enumeration for `n <= 20`, continuity-corrected tie-adjusted `math.erfc` fallback for `n > 20`) + `PCG64(seed=42)` 5,000-resample paired bootstrap 95% CIs + Holm-Bonferroni correction.
* **Track-Partitioned `InvarianceMatrix`:** Computes `cross_silicon` vs. `cross_family` pairwise `non_regression_agreement`, `three_way_direction_agreement` + Cohen's kappa, `integrity_flip_conflicts`, `rpri_spread`, and `compaction_energy_ratio_spread` -> emits `"INVARIANT"`, `"PARTIAL_DRIFT"`, or `"ARCH_DEPENDENT"` verdicts (never a vendor leaderboard).

---

## 4. Repository Layout, CLI & Storage Backends

```text
lex-invariant-bench/
├── pyproject.toml                  # Python >= 3.11, numpy; extras: [postgres], [nvml], [dev]
├── .github/workflows/
│   ├── ci.yml                      # Offline mock_replay pytest + golden-report parity
│   └── sanitize-gate.yml           # Zero-PII/IP/path regex gate + `lex-bench seal --verify-only`
├── src/lex_bench/
│   ├── cli.py                      # seal | run | audit | verify | invariance | report
│   ├── tracks.py                   # Two-track DAG + Arm B deduplication
│   ├── custody.py & forensics.py   # CSO Merkle sealing + run_evidence_merkle_root_sha256
│   ├── runner.py                   # Crash-safe fsync JSONL checkpoint + torn-tail resume
│   ├── gates.py & invariance.py    # Evaluators, RPRI, Wilcoxon/PCG64, InvarianceMatrix
│   ├── adapters/                   # ollama_http, openai_compat, vertex, mock_replay
│   ├── telemetry/                  # ina3221, apple_smc, nvml, noop
│   └── storage/                    # CustodyStore ABC: JSONLStore, SQLiteStore, PostgresStore
├── cso_packs/
│   ├── edge_telemetry_24/          # Synthetic microgrid/IoT windows (N=12 core / N=24 full)
│   ├── structured_spec_12/         # Synthetic spatial/camera plate specs (N=12)
│   └── constrained_prose_10/       # Synthetic ledger prose + coupled syntagmatic lexicon (N=10)
└── tests/                          # Custody, tamper-exit-3, resume, stats, sanitization tests
```

### CLI Surface & Storage Tables
* **6 Subcommands:** `lex-bench seal`, `lex-bench run --track {non-compacted,compacted,both} --resume ... --export-bundle ...`, `lex-bench audit` (mutable re-scoring), **`lex-bench verify`** (immutable 4-stage offline forensic verifier), `lex-bench invariance`, `lex-bench report`.
* **4 Canonical Tables** (identical DDL across `JSONLStore`, `SQLiteStore`, and `PostgresStore`): `cso_custody_ledger` (storing `PACK_ROOT` + `RUN_EVIDENCE` Merkle roots & `report_digest_sha256`), `cso_units`, `cso_evaluations` (with `model_digest`, `power_window_json`, `trial_evidence_sha256`), and `cso_power_telemetry`.
