<!--
Copyright © 2026–2027 Hakloud.art
Author: Steven Michalove
SPDX-License-Identifier: MIT
Licensed under the MIT License (see docs/textbook/LICENSE and LICENSE-MIT).
-->

# Chapter 6: Deterministic Code-Gate Hoisting and Edge Silicon Rescue

**TL;DR:** *"In chasing scholarship, something is added every day; in finding the Way, something is dropped every day—until nothing is forced, and nothing is left undone."* Asking a language model in English prose to perform multi-branch arithmetic, verify schema keys, or enforce numeric thresholds burns thousands of prompt tokens for stochastic guessing (`3/12`, `0/12`, `5/12` `G7` failures on `< 5B` Dense). **Deterministic Code-Gate Hoisting (`Arm D`)** moves arithmetic, structural bounds, and threshold checks out of prompt text into `O(1)` Python evaluators (`DomainEvaluator`, `VeoPlateEvaluator`, `TelemetryHybridEvaluator`, `TelemetryDFTEvaluator`) while compressing the remaining natural-language synthesis prompt by `-84.9%` (`~2,780 -> 420.5` tokens). Across **`404` trials spanning `4` US open-weight model families** (`CSO-RAINFOREST-TELEM-12`, instrumented with `250ms` `INA3221` shunts and `AppleSMC`), `Arm D` lifted `< 5B` edge Dense silicon to **`12/12` (`100.0%`, exact Wilcoxon `p <= 0.00391`)**, slashed `J/output_tok` by **`2.83x` (`2.46 -> 0.87`)**, cut physical energy per valid diagnosis by **`6.12x` (`660.7 J @ 63.0 W` -> `107.9 J @ 15.6 W`)**, and neutralized opposite Google vs. OpenAI Sparse MoE post-training biases to **`12/12` parity**—all orchestrated deterministically by `TrackPlanner` and crash-safe `BenchmarkRunner`.

**Folklore Epigraph:** *"In chasing scholarship, something is added every day; in finding the Way, something is dropped every day—until nothing is forced, and nothing is left undone."* — Dropping `-84.9%` of forced arithmetic instructions out of English prose and letting deterministic Python carry what belongs to code allows a quiet `15.6 W` edge module to accomplish effortlessly what previously exhausted a `63 W` workstation.

**Book:** *Finding the Signal in the Weights: A Systems Textbook on LEX Prompting, Inference Thermodynamics, and Deterministic AI Governance* · **Part II:** Orthogonal Layers & Second-Order Blandness  
**Author:** Steven Michalove *(Independent Engineering Research)* · **License:** `MIT` (`Copyright © 2026–2027 Hakloud.art`)  
**Companion Modules:** [`gates.py`](../../src/lex_bench/gates.py) · [`tracks.py`](../../src/lex_bench/tracks.py) · [`runner.py`](../../src/lex_bench/runner.py) · [`telemetry/base.py`](../../src/lex_bench/telemetry/base.py)

> [!NOTE]
> **Author's Bench Note — The Brass Pressure-Relief Valve vs. The Boiler-Room Chalkboard:** Walk into any municipal steam plant built after 1890 and look at the boiler manifold. You will never see a `2,800`-word chalkboard bolted beside the gauge telling an exhausted night-shift apprentice: *"Subtract inlet pressure from header pressure, compare against seasonal ambient baselines, and remember to open the vent only if..."* Why? Because humans get tired, misread minus signs at three in the morning, and copy yesterday's log entry verbatim when two lines blur together. Instead, engineers bolt a five-dollar spring-loaded **brass pressure-relief valve** directly onto the iron pipe. It uses zero words, runs in microseconds, never hallucinates `0.49 > 2.11`, and leaves the operator's mind free for what requires judgment: explaining *why* the steam loop overheated.
>
> In production AI pipelines, teams routinely ask `4B` and `26B` language models to play both the brass valve *and* the diagnostic engineer inside one bloated English prompt. When we unbolted those nine arithmetic threshold checks out of the `CSO-RAINFOREST-TELEM-12` telemetry prompt and moved them into deterministic Python (`Arm D`), a `15.6 W` ARM64 edge module stopped oscillating on its recency pendulum, matched a `63.0 W` Sparse MoE workstation at `12/12` (`100%`), and dropped energy per valid diagnosis by `6.12x`. Good software architecture is knowing what belongs in brass and what belongs in language.

![Part II Architecture Overview. Contrasting First-Order vs. Second-Order Blandness, Two-Layer Orthogonal Decomposition, Syntagmatic Adjacency Invariance, and Deterministic Code-Gate Hoisting.](./figures/Part_02_Two_Layer_Orthogonality_and_Code_Gate_Hoisting.png)

> **Scope & Independence Disclaimer:** Standalone personal independent engineering textbook and lab curriculum (`is_legal_framework = False`); not a vendor benchmark and not endorsed by any employer. All hardware telemetry is reported strictly by Silicon-Family class (`ARM64 edge compute module`, `Apple Silicon unified-memory class`).

---

## Start Here — Plain-English Primer (The Rosetta Stone for Chapter 6)

**TL;DR:** Grasp eight foundational engineering abstractions—Code-Gate Hoisting (`Arm D`), structural vs. integrity separation, valid-diagnosis energy accounting (`math.inf` on `0` passes), vendor-bias neutralization, and `TrackPlanner` Arm-B deduplication—plus a real `Before -> After` refactor.

### Core Vocabulary Table (Zero Prior ML Background Required)

| Term | Plain-English Meaning | Everyday Physical Metaphor |
| :--- | :--- | :--- |
| **Code-Gate Hoisting (`Arm D`)** | Moving deterministic math comparisons, regex checks, and threshold logic *out* of English prompt prose and *into* `O(1)` Python executed before and after the LLM call. | **Steel highway guardrail / brass relief valve:** Runs mechanically for `$0` per car without asking a driver or clerk to memorize a manual. |
| **Structural vs. Integrity Gate** | Separating surface formatting checks (`line_budget`, `no_salutation`, `plain_paragraph`) from truth/math checks (`G7_no_math_inversion`, `G4_quant_grounding`). | **Spelling check vs. bridge load test:** A structural bridge report can have spotless margins while getting the concrete weight rating backwards. |
| **`DomainEvaluator` (`gates.py`)** | The abstract Python interface (`evaluate()`) scoring every model trial into immutable `GateResult` tuples across video plates, hybrid telemetry, and plain-English DFT synthesis. | **Standardized lab test bench:** Clips the same calibrated probes onto any model's output regardless of which vendor trained the weights. |
| **`J / Valid Diagnosis`** | Total measured hardware Joules divided strictly by the number of trials passing **both** structural and integrity gates (`math.inf` when `0` trials pass). | **Cost per *surviving* rocket launch:** A cheap fuel tank that explodes on the pad (`0` orbits) has infinite cost per successful satellite. |
| **`INA3221` vs. `AppleSMC` Scope** | Distinguishing instantaneous `250ms` 3-rail board shunts (`scope="board"`, `is_smoothed=False`) from ~30s thermally smoothed system management averages (`scope="system_smc"`, `is_smoothed=True`). | **Live tachometer needle vs. 30-second fuel-economy dashboard average:** Both measure real energy, but short `2s` sprints blur inside a `30s` moving average. |
| **Vendor-Bias Neutralization** | Eliminating opposite post-training quirks across rival open-weight families (e.g., chatty salutations vs. overly cautious pass-throughs) by keeping prompts short and deterministic. | **Tuning out instrument quirks with a strict sheet score:** Two very different violins land on the exact same pitch once ambiguity leaves the page. |
| **`TrackPlanner` Deduplication** | Running shared anchor `ArmId.B` once when `TrackMode.BOTH` executes `Non-Compacted` (`A, B, C_NoCompact`) and `Compacted` (`B, D_Compact`) together. | **Shared blood draw across two clinical studies:** You record the control sample once and link its certified ID to both audit folders. |
| **`BenchmarkRunner` Torn-Tail Resume** | An append-only `os.fsync` JSONL logger that automatically trims incomplete trailing lines after power loss (`truncate_torn_tail()`) and resumes only unfinished `(unit, arm)` keys. | **Black-box flight recorder with clean tape splice:** A sudden power cut leaves every finished second intact without corrupting the reel. |

### Concrete `Before -> After` Transformation (`Arm B` Uncompacted vs. `Arm D` Code-Hoisted)

| Engineering Dimension | Uncompacted Prose Prompt (`Arm B`, `~2,779` tok) | Code-Gate Hoisted + Compact (`Arm D`, `420.5` tok, `-84.9%`) | Measured Physical Impact (`CSO-RAINFOREST-TELEM-12`) |
| :--- | :--- | :--- | :--- |
| **Where 9 Inequalities Live** | Written as prose `IF delta_export > delta_solar + delta_bat ...` rules inside `2,779` tokens | **Evaluated in `O(1)` Python**; only verified telemetry values + triggered event flags enter the `420.5`-token prompt | **`< 5B` Dense `G7` jumps from `0–5/12` to `12/12` (`100%`) across all 3 US `< 5B` families** |
| **Edge Compute Energy (`INA3221`)** | `116.7 J` burned per call for `0/4` valid anomalies (`2.46 J/out_tok`, **`math.inf` J/valid**) | **`107.9 J`** (`4` hard anomalies) / **`87.4 J`** (`12` windows; `20.5 J` normal), **`0.87 J/out_tok` (`2.83x` cut)** | **`6.12x` less energy per valid diagnosis** vs. uncompacted `26B-A4B` (`660.7 -> 107.9 J`) |
| **Sparse MoE Vendor Parity** | Google `26B` chatty (`10/12` `"Hello!"` on `Arm A`); OpenAI `20B` conservative miss (`Z=+5.18`) + `6/12` `dB`/`SNR` bleed | Both families receive compact single-register synthesis + verified Python event flags | **Opposite vendor biases vanish: `12/12` (`100%`, `0` fails) parity on both MoEs** |

---

## 6.1 The Hoisting Principle (`Arm D`): Moving Logic From Prose to `O(1)` Python (6.1 of 8 total)

**TL;DR:** Never pay per-token latency and electrical Joules asking a neural network to check arithmetic inequalities, schema keys, or output budgets; hoist deterministic logic into `DomainEvaluator` subclasses (`VeoPlateEvaluator`, `TelemetryHybridEvaluator`, `TelemetryDFTEvaluator`) that run in microseconds and feed verified state into compact natural-language synthesis.

Every instruction inside a prompt splits cleanly into two computational classes:
1. **Probabilistic Semantic Synthesis (Hard for Code, Native to LLMs):** Writing clear, empathetic homeowner summaries of solar generation cycles without jargon, blocking dramatic camera motion around narrative actors, or weaving high-PMI imagery into literary prose.
2. **Deterministic Invariants & Arithmetic (Trivial for Code, Brittle for LLMs):** Checking `delta_export > delta_solar + delta_bat_discharge`, enforcing `1 <= len(lines) <= 6`, ensuring `{CHARACTER_DESC}` appears verbatim, blocking banned `"shaky cam"` or `"FFT"` tokens, and checking whether a numeric delta was inverted (`import` vs. `export`).

**Deterministic Code-Gate Hoisting (`Arm D`)** separates those two classes with surgical clarity. Upstream Python evaluates deterministic numeric conditions before the LLM runs and passes verified event flags into a `-84.9%` compacted prompt (`~420.5` tokens); downstream Python (`DomainEvaluator` in [`src/lex_bench/gates.py`](../../src/lex_bench/gates.py)) audits every trial output deterministically with zero LLM-as-judge variance:

- **`VeoPlateEvaluator` (`G1–G5`):** Verifies `G1_placeholders` (`integrity`), `G2_zero_lut_gimmick` (`structural`), `G3_zero_audio_leak` (`structural`), `G4_optics_and_planes` (`structural`, requiring concrete lens/rigging + `>= 2` depth planes), and `G5_linear_raw_plate` (`structural`, ending with `4K, 8s raw plate`).
- **`TelemetryHybridEvaluator` (`G1–G7`):** Separates structural gates (`G1_no_ev`, `G2_no_filler`, `G3_line_budget`, `G6_anti_truncation`) from semantic/arithmetic integrity gates (`G4_quant_grounding`, `G5_event_fidelity`, and **`G7_no_math_inversion`** catching `import`/`export` polarity flips).
- **`TelemetryDFTEvaluator` (`D1–D6`):** Separates structural formatting (`D2_no_salutation`, `D3_plain_paragraph`, `D4_sentence_budget`, `D5_zero_dft_jargon` blocking `DFT`/`FFT`/`SNR`/`dB`/`harmonic`) from integrity grounding (`D1_sunrise_sunset`, `D6_alignment_impact`).

Notice why `gates.py` explicitly tags every `GateResult` with `category: Literal["structural", "integrity"]`. In [`src/lex_bench/lexicon.py`](../../src/lex_bench/lexicon.py), a trial earns `valid_diagnosis = True` **only when `structural_pass and integrity_pass` are both `True`**. A model that clones every formatting rule cleanly (`structural_pass = True`) while inverting a minus sign (`G7_no_math_inversion = False`) gets `valid_diagnosis = False`—and `EnergyEfficiencyCalculator` immediately refuses to count its energy as a valid result.

> [!TIP]
> **Plain-English Concept — Why `EnergyEfficiencyCalculator` Returns `math.inf` on `0` Valid Runs:** Suppose a `< 5B` edge model runs on `15 W` and finishes fast—burning only `116.7 J` per call—while getting `0 / 4` anomaly diagnoses right (`Arm B`). If you only reported `"Joules per API call"`, the broken `< 5B` model would look `5.6x` *more efficient* than a `63 W` `26B-A4B` workstation (`660.7 J`) that actually got `4 / 4` right! Dividing `total_joules` strictly by `valid_count` returns `math.inf` when `valid_count == 0`, guaranteeing a broken model can never win an energy chart.

---

## 6.2 Study III (`CSO-RAINFOREST-TELEM-12`): `404` Trials & `6.12x` Edge Energy Rescue (6.2 of 8 total)

**TL;DR:** Across `404` audited evaluations spanning `4` US open-weight families on `CSO-RAINFOREST-TELEM-12` (`250ms` `INA3221` board rails + `AppleSMC`), `Arm D` code-gate hoisting plus `-84.9%` compaction rescued `< 5B` edge Dense silicon to **`12/12` (`100%`, `p <= 0.00391`)**, cut edge `J/output_tok` by **`2.83x` (`2.46 -> 0.87`)**, and slashed energy per valid diagnosis by **`6.12x` (`660.7 J -> 107.9 J`)**.

Study III sealed **`CSO-RAINFOREST-TELEM-12`** (`N = 12` frozen residential microgrid 4-hour delta + 48-hour spectral windows drawn from `1,168,784` meter readings: `3` clean normal solar/baseline windows + `9` verified operational anomalies including `9.91 kW` / `Z = +5.18` load spikes, `7.63 kWh` demand-response battery discharge, and partial inverter-gateway dropouts; Merkle root `3b6c385c...fc94`).

To measure real silicon thermodynamics without desktop x86 idle-floor contamination, trials ran on two ARM64 unified-memory platforms:
- **`ARM64 edge compute module` (`INA3221` `250ms` 3-rail shunts):** Instantaneous (`is_smoothed=False`), `scope="board"` (`6.72 W` idle `VDD_IN` total board; `2.10 W` idle `VDD_CPU_GPU_CV` compute rail; `1.64 W` idle `VDD_SOC`).
- **`Apple Silicon unified-memory class` (`AppleSMC`):** `scope="system_smc"` (`5.58 W` idle), explicitly disclosed as `is_smoothed=True` (`~30s` thermal moving average accurately capturing sustained `61–69 W` `26B-A4B` runs while smoothing short `< 3s` `4.6B` bursts).

### Physical Hardware Watt / Joule Accounting (`CSO-RAINFOREST-TELEM-12`)

| ARM64 Silicon Tier & Meter // Hardware Rail | Arm & Scope // `N` Windows | `7/7` Valid // Gate Pass | Mean Board W // `(Peak)` | Compute Rail W // `(Joules)` | Latency // Wall Time | Board `J` / Call // Total Energy | `J / Output Tok` // Efficiency | [WIN] `J / Valid Diagnosis` // Net Energy |
| :--- | :--- | :---: | :---: | :---: | ---: | ---: | ---: | ---: |
| **Edge `< 5B` Dense** (`INA3221`, `6.72 W` idle) | `Arm B` Uncompacted (`4` anom) | [RED:DN 0/4] failed `G7` | `13.52 W` (`17.87 W`) | `6.49 W` (`53.2 J`) | `9.64s` | [YELLOW:FL 116.7 J] wasted | [RED:UP 2.46 J/tok] prefill bloat | [RED:UP math.inf] (`0` valid) |
| **Edge `< 5B` Dense** (`INA3221`, `6.72 W` idle) | **`Arm D` Compact+Code (`4` anom)** | [GREEN:UP 4/4] `100%` pass | `15.63 W` (`18.66 W`) | `7.08 W` (`48.9 J`) | [GREEN:DN 6.90s] `-28.4%` vs B | [GREEN:DN 107.9 J] `-7.5%` vs B | [GREEN:DN 0.87 J/tok] `2.83x` cut | [GREEN:DN 107.9 J] `6.12x` cut vs 26B `Arm B` |
| **Edge `< 5B` Dense** (`INA3221`, `6.72 W` idle) | **`Arm D` Compact+Code (`12` all)** | [GREEN:UP 12/12] `100%` pass | `14.94 W` (`18.81 W`) | `6.76 W` (`39.6 J`) | [GREEN:DN 5.60s] fast sweep | [GREEN:DN 87.4 J] *(normal: `~20.5 J`)* | [GREEN:DN 0.91 J/tok] sustained | [GREEN:DN 87.4 J] `p <= 0.00391` |
| **Workstation `26B-A4B` MoE** (`AppleSMC`, `5.58 W` idle*) | `Arm B` Uncompacted (`4` anom) | [GREEN:UP 4/4] baseline pass | `62.98 W` (`68.60 W`) | — (unified pkg) | [YELLOW:UP 10.48s] uncompacted | [RED:UP 660.7 J] `6.12x` edge D | [RED:UP 3.09 J/tok] prefill heavy | [RED:UP 660.7 J] baseline cost |
| **Workstation `26B-A4B` MoE** (`AppleSMC`, `5.58 W` idle*) | **`Arm D` Compact+Code (`4` anom)** | [GREEN:UP 4/4] `100%` pass | `62.98 W` (`68.60 W`) | — (unified pkg) | [GREEN:DN 3.71s] `2.82x` faster | [GREEN:DN 234.8 J] `2.81x` cut | [GREEN:DN 1.96 J/tok] `-36.6%` cut | [GREEN:DN 234.8 J] `2.81x` cut |
| **Workstation `26B-A4B` MoE** (`AppleSMC`, `5.58 W` idle*) | **`Arm D` Compact+Code (`12` all)** | [GREEN:UP 12/12] `100%` pass | `64.40 W` (`68.60 W`) | — (unified pkg) | [GREEN:DN 3.18s] peak speed | [GREEN:DN 208.9 J] sustained | [GREEN:DN 2.06 J/tok] clean run | [GREEN:DN 208.9 J] `100%` valid |

Notice three clean physical insights sitting inside that table:
1. **Prefill Waste Converted Directly Into Useful Output (`2.83x` `J/out_tok` Cut):** On the ARM64 edge module, `Arm B` burned `116.7 J` (`2.46 J/output_tok`) over `9.64s` to produce `0/4` valid anomaly diagnoses. Hoisting the 9 inequalities into Python and trimming prompt tokens `-84.9%` (`Arm D`) dropped total energy to **`107.9 J` (`0.87 J/output_tok`)** while delivering `4/4` (`12/12` full suite) accuracy—a **`2.83x` improvement in energy per generated token**, with normal baseline windows finishing in `1.7s` at just **`20.5 J`**.
2. **`6.12x` Energy Efficiency Unlock at Exact `12/12` Parity:** Pairing deterministic Python gates with compact lexical steering lets a `15.6 W` `< 5B` edge module (`107.9 J/valid diagnosis`) match an uncompacted `63.0 W` `26B-A4B` MoE workstation (`660.7 J/valid diagnosis`) at identical **`12/12 (100.0%)`** accuracy—a **`6.12x` (`-83.7%`) energy reduction** (`exact paired Wilcoxon p <= 0.00391` on `< 5B` Dense).
3. **`2.81x` MoE Multiplier Too:** Even on `26B-A4B` Sparse MoE (which already cleared `12/12` uncompacted), `Arm D` cut energy per valid diagnosis **`2.81x` (`660.7 J -> 234.8 J`)** and latency **`2.82x` (`10.48s -> 3.71s`)**.

> [!TIP]
> **Worked Example — Checking `EnergyEfficiencyCalculator` Ratios By Hand:**
> Suppose a `4`-window anomaly test burns `431.6 J` total across `496` generated output tokens under `Arm D` with `4/4` passing `G1–G7`, compared against a `26B-A4B` uncompacted baseline at `660.7 J` per valid diagnosis:
> 1. `joules_per_output_token = 431.6 / 496 = 0.870161 J/tok` (`0.87 J/tok`).
> 2. `joules_per_valid_diagnosis = 431.6 / 4 = 107.9 J`.
> 3. `compaction_energy_ratio = 107.9 / 660.7 = 0.163312` (the reciprocal `660.7 / 107.9 = 6.123x`—a **`6.12x`** reduction in physical Joules per valid diagnosis!).

---

## 6.3 Neutralizing Opposite Vendor Biases Across Four US Model Families (`12/12` Parity) (6.3 of 8 total)

**TL;DR:** Replicating `CSO-RAINFOREST-TELEM-12` across `404` evaluations in `4` US open-weight families (`Google Gemma`, `OpenAI gpt-oss`, `Microsoft Phi`, `Meta Llama`) revealed opposite Sparse MoE post-training biases under uncompacted prompts—and proved that `Arm D` neutralizes **both** vendor quirks to identical **`12/12` (`100.0%`)** parity.

One of the sharpest perils in AI engineering is accidentally tuning a benchmark for a single model family's quirks. To verify that LEX Systems Engineering captures architecture-invariant physics rather than vendor tuning, Study III replicated `CSO-RAINFOREST-TELEM-12` (`404` total audited trials) across four distinct US open-weight families:

| Model Family & Architecture // 4 US Open-Weight Families | Target Goal // Band & Direction | Uncompacted Bias / Failure // `Arm A / B / C` | [WIN] `Arm D` Compact + Code // Outcome | Cross-Family Law // Parity Confirmed |
| :--- | :--- | :--- | :---: | :--- |
| **`Google Gemma-4` (`4.6B` Dense)** | [TARGET:UP 12/12 (100%)] Zero `G7` flips | [RED:DN 3/12 CUDA] `4/12` Metal under `Arm C`; `11/12` silence under `Arm B` | [GREEN:UP 12/12 (100%)] `9/9` anom + `3/3` normal (`p = 0.00391`) | `< 5B` Dense rescued cleanly by hoisting 9 thresholds |
| **`Microsoft Phi-4-Mini` (`< 5B` Dense)** | [TARGET:UP 12/12 (100%)] Zero `G7` flips | [RED:DN 0/12 G7] severe `Hybrid` arithmetic collapse under recency stress | [GREEN:UP 12/12 (100%)] `9/9` anom + `3/3` normal (`p <= 0.00391`) | Identical capacity cliff & identical `Arm D` rescue |
| **`Meta Llama-3.2` (`< 5B` Dense)** | [TARGET:UP 12/12 (100%)] Zero `G7` flips | [RED:DN 5/12 G7] uncompacted `Hybrid` multi-branch collapse under recency stress | [GREEN:UP 12/12 (100%)] `9/9` anom + `3/3` normal (`p <= 0.00391`) | Proves `< 5B` collapse is vendor-independent |
| **`Google Gemma-4` (`26B-A4B` Sparse MoE)** | [TARGET:UP 12/12 clean] Neutralize greeting | [YELLOW:FL 10/12 "Hello!"] held `12/12` `G7`, *but* chatty salutation bias on `Arm A` DFT | [GREEN:UP 12/12 (100%)] `0` fails; `2.81x` lower Joules | Opposite bias to OpenAI MoE—neutralized by `Arm D` |
| **`OpenAI gpt-oss:20b` (`20B`-Class MoE)** | [TARGET:UP 12/12 clean] Neutralize jargon | [YELLOW:FL 6/12 dB/SNR] held `12/12` `G7`, *but* dismissed `Z=+5.18` spike + jargon bleed on `Arm B` DFT | [GREEN:UP 12/12 (100%)] `0` fails; `1.92x–2.81x` faster | Both opposite MoE biases converge to **`12/12` parity** |

Look closely at the two Sparse MoEs before and after `Arm D`:
- **Google `26B-A4B` Sparse MoE** erred on the side of **over-friendly chattiness** (`10/12` `"Hello!"` greetings in `Arm A` DFT).
- **OpenAI `gpt-oss:20b` Sparse MoE** erred in the **exact opposite direction**: overly conservative suppression (dismissing a real `Z = +5.18` power spike as normal) paired with leaking raw spectral jargon (`6/12` `dB`/`SNR` echoes in `Arm B` DFT).
- Once `Arm D` stripped bloat, front-loaded Token `1–30` anchors, and handed the model verified Python event flags, **both opposite vendor biases vanished simultaneously**, driving `InvarianceMatrix.evaluate(..., partition="cross_family")` to **`non_regression_agreement = 1.0`, `integrity_flip_conflicts = 0`, and `InvarianceVerdict.INVARIANT`!**

> [!WARNING]
> **Watch Out — Edge Formatting Quirks & `InvarianceMatrix` Discipline (`Law 90.92`):** Even after `Arm D` rescued `< 5B` Dense arithmetic to `12/12` (`100%`) on `G1–G7`, `4.6B` still emitted occasional raw backslash/math formatting escapes on `2/12` edge windows unless explicitly instructed `"Plain text only; zero LaTeX or backslash escapes"`. Furthermore, never collapse `cross_silicon` (`CUDA` vs. `Metal` running the exact same GGUF weights) and `cross_family` (`Gemma` vs. `gpt-oss` vs. `Phi` vs. `Llama`) into one pooled score—`InvarianceMatrix` partitions them strictly so hardware drift never masks model drift.

---

## 6.4 Production Orchestration: `TrackPlanner` & Crash-Safe `BenchmarkRunner` (6.4 of 8 total)

**TL;DR:** `TrackPlanner` executes both benchmark tracks without duplicating the shared anchor `ArmId.B`, while `BenchmarkRunner` pairs `truncate_torn_tail()`, `os.fsync` JSONL checkpoints, `PowerMeter` windows, and `build_evidence_bundle()` Merkle sealing into one reproducible pipeline.

Reading research tables is useless if you cannot re-run the experiment cleanly after a laptop sleep, a power flicker, or a model swap. Inside [`src/lex_bench/tracks.py`](../../src/lex_bench/tracks.py) and [`src/lex_bench/runner.py`](../../src/lex_bench/runner.py), `lex-bench` implements the production two-track DAG:

1. **Arm-B Deduplication (`TrackPlanner`):**
   - `TrackPlanner.plan(TrackMode.NON_COMPACTED)` -> `(ArmId.A, ArmId.B, ArmId.C_NO_COMPACT)`
   - `TrackPlanner.plan(TrackMode.COMPACTED)` -> `(ArmId.B, ArmId.D_COMPACT)`
   - `TrackPlanner.plan(TrackMode.BOTH)` -> `(ArmId.A, ArmId.B, ArmId.C_NO_COMPACT, ArmId.D_COMPACT)` — running shared anchor **`ArmId.B` exactly once** while `TrackPlanner.membership(ArmId.B)` tags its trial records with *both* `NON_COMPACTED` and `COMPACTED` partitions!
2. **Torn-Tail Recovery & Durable `fsync` Resume (`truncate_torn_tail` & `load_checkpoint_keys`):**
   - If a multi-hour soak loses power mid-write, `truncate_torn_tail(checkpoint_path)` scans bytes from line 1, finds the first incomplete UTF-8 or malformed JSON trailing line, truncates to the last valid newline boundary, and calls `os.fsync()`.
   - `load_checkpoint_keys()` builds exact 5-element resume keys `(pack, unit_id, model_digest, arm, repeat_idx)` so re-running skips every completed trial deterministically.
3. **Hermetic Timing, Telemetry & Forensic Sealing (`BenchmarkRunner.run`):**
   - Calls `client.warmup(num_ctx)` **outside** the power window, then starts `meter.start()`.
   - Forces deterministic decoding (`temperature=0.0, repeat_penalty=1.0, think=False`) and integrates `meter.integrate_window(resp.t0_epoch_s, resp.t1_epoch_s)` strictly around each individual inference.
   - Scores `evaluator.evaluate(...)`, seals `trial_evidence_sha256 = compute_trial_leaf(record)`, flushes canonical JSONL with `os.fsync`, and folds all sorted leaves into a `ForensicEvidenceBundle` anchored to `cso.merkle_root_sha256`.

---

## 6.5 Falsification Ledger (6.5 of 8 total)

**TL;DR:** Hardware wattmeters, four-family cross-checks, and deterministic `G7` gates refute naive efficiency myths while bounding `Arm D` to deterministic pre-checkable constraints.

| Counter-Hypothesis / Skeptical Claim | Verdict | Empirical Evidence & Measured Boundary |
| :--- | :---: | :--- |
| **1. "Asking a `< 5B` edge model to check thresholds in prose is good enough if you write clear `IF/THEN` rules."** | **GREEN · REFUTED** | All three `< 5B` US Dense families failed `G7` arithmetic (`0/12`, `3/12`, `5/12`) on `~2,780`-tok `Hybrid` prompts; `Arm D` code hoisting lifted all three to `12/12` (`p <= 0.00391`). |
| **2. "Smaller edge models save energy per valid diagnosis even when their accuracy is low."** | **GREEN · REFUTED** | Uncompacted `< 5B` Dense (`Arm B`) burned `116.7 J/call` at `0/4` valid anomalies (`math.inf` `J/valid`); only after `Arm D` lifted validity to `4/4` (`12/12`) did edge silicon realize `107.9 J/valid` (`6.12x` better than uncompacted `26B-A4B`). |
| **3. "Prompt compaction only rescues Google models; OpenAI Sparse MoE behaves the same uncompacted."** | **GREEN · REFUTED** | Uncompacted `OpenAI gpt-oss:20b` showed conservative pass-through dismissal (`Z = +5.18`) and `6/12` `dB`/`SNR` bleed—the opposite bias from Google `26B-A4B` (`10/12` `"Hello!"`); `Arm D` eliminated both to `12/12` parity. |
| **4. "`AppleSMC` smoothed power and `INA3221` 250ms board shunts are directly comparable on `< 3s` bursts."** | **AMBER · MEASURED BOUNDARY** | `AppleSMC` applies `~30s` thermal smoothing (`is_smoothed=True`) and under-resolves `< 3s` `4.6B` bursts, whereas `INA3221` (`is_smoothed=False`) resolves `250ms` transients cleanly. Always check `InstrumentationMetadata.is_smoothed`. |
| **5. "Every domain rule can be hoisted into Python code."** | **RED · HARD SCOPE LIMIT** | Only **deterministic** invariants (math inequalities, regex/keyword bans, schema validation, range limits) hoist cleanly (`Arm D`); open-ended plain-English synthesis (`TelemetryDFTEvaluator` `D6`) still relies on the LLM. |

---

## 6.6 How Do I Measure This Myself? (6.6 of 8 total)

**TL;DR:** Audit any multi-branch LLM pipeline for hoistable prose rules and run `TrackPlanner` + `BenchmarkRunner` offline in four steps.

1. **Tag Every Rule in Your Current System Prompt:** Highlight every sentence containing `>`, `<`, `==`, `between`, `JSON key`, `word count`, or `forbidden string`. Move all highlighted checks into a `DomainEvaluator` subclass in Python.
2. **Pass Verified State Instead of Raw Threshold Tables:** Compute boolean/categorical flags upstream in Python, shrink the remaining synthesis prompt below `~500` tokens (`Arm D`), and re-benchmark with `TrackMode.BOTH` (`TrackPlanner`).
3. **Require `structural_pass and integrity_pass` Before Dividing Energy:** Feed outcomes and `PowerWindowSummary` records into `EnergyEfficiencyCalculator.summarize()` so `0`-valid failures report `math.inf` instead of fake energy wins.
4. **Separate `cross_silicon` vs. `cross_family` in `InvarianceMatrix`:** Verify `non_regression_agreement >= 0.85` and `integrity_flip_conflicts == 0` across at least two independent model families before declaring an `Arm D` refactor invariant.

---

## 6.7 Hands-On Lab & Seminar Problem Set (6.7 of 8 total)

**TL;DR:** Execute a `< 10`-second offline Python lab running `TrackPlanner`, `TelemetryHybridEvaluator`, `TelemetryDFTEvaluator`, `BenchmarkRunner` (with `MockReplayClient` and `NullPowerMeter`), `EnergyEfficiencyCalculator`, and `InvarianceMatrix`, then solve five seminar questions.

### Lab 6.7 — Run `Arm D` Code-Gate Hoisting, `TrackPlanner`, `BenchmarkRunner`, and `InvarianceMatrix` Offline (`< 10s`)

Save or pipe the following Python snippet via `PYTHONPATH=src python3 - <<'EOF' ... EOF` from the repository root (`Python >= 3.11`, zero GPUs, zero API keys):

```python
import math
from pathlib import Path
from lex_bench.adapters.mock_replay import MockReplayClient
from lex_bench.custody import CustodyUnit, seal_cso
from lex_bench.forensics import verify_bundle_offline
from lex_bench.gates import TelemetryDFTEvaluator, TelemetryHybridEvaluator
from lex_bench.invariance import InvarianceMatrix
from lex_bench.lexicon import ArmId, EvalOutcome, GateResult, TrackMode
from lex_bench.runner import BenchmarkRunner
from lex_bench.telemetry.base import (
    EnergyEfficiencyCalculator,
    InstrumentationScope,
    PowerWindowSummary,
)
from lex_bench.telemetry.noop import NullPowerMeter
from lex_bench.tracks import TrackPlanner

# 1. Verify TrackPlanner deduplicates shared anchor Arm B
print("Track NON_COMPACTED:", [a.value for a in TrackPlanner.plan(TrackMode.NON_COMPACTED)])
print("Track COMPACTED:    ", [a.value for a in TrackPlanner.plan(TrackMode.COMPACTED)])
print("Track BOTH (dedup): ", [a.value for a in TrackPlanner.plan(TrackMode.BOTH)])
print("Arm B membership:   ", [m.value for m in TrackPlanner.membership(ArmId.B)])

# 2. Build a mini CustodySetObject & run BenchmarkRunner completely offline
unit_anom = CustodyUnit.build(
    "W06",
    "peak_import_spike",
    {"expected_sign": "import", "reported_net_kw": 9.91, "expect_ev": False},
    baseline_text="window=W06 net_kw=9.91 event=grid_import_spike",
    expected_events=("grid import",),
)
cso = seal_cso(
    "CSO-LAB06-MINI",
    [unit_anom],
    {"arm_d": "sha_demo"},
    "Offline Lab 6.7 microgrid telemetry demo",
)

client = MockReplayClient(
    responses={
        "W06": "Grid import spike of 9.91 kW detected on main feeder. Zero solar backfeed."
    },
    model_digest="mock_edge_4b:v1",
)
runner = BenchmarkRunner(client, TelemetryHybridEvaluator(), NullPowerMeter())
sys_prompts = {
    ArmId.B: "Uncompacted baseline prompt.",
    ArmId.D_COMPACT: "Synthesize verified microgrid telemetry event concisely.",
}
trials, bundle = runner.run(cso, sys_prompts, track=TrackMode.COMPACTED, repeats=1)
report_obj = {
    "cso_id": cso.cso_id,
    "track": TrackMode.COMPACTED.value,
    "trial_count": len(trials),
    "model_digest": "mock_edge_4b:v1",
    "disclaimer_present": True,
}
verdict = verify_bundle_offline(cso, bundle, trials, report_obj)
print(f"Runner trials={len(trials)}, forensic exit_code={verdict.exit_code}, detail={verdict.detail}")

# 3. Verify TelemetryDFTEvaluator catches D2 salutation & D5 jargon leaks
dft_unit = CustodyUnit.build("D01", "daylight", {"require_daylight_mention": True})
bad_dft = TelemetryDFTEvaluator().evaluate(
    dft_unit, ArmId.A, "Hello! The 24h DFT SNR peaked at 14 dB.", {}
)
print("DFT failed gates:", [g.gate_id for g in bad_dft if not g.passed])

# 4. Contrast Arm B (0/4 valid -> inf J/valid) vs Arm D (4/4 valid -> 107.9 J/valid)
def mk_outcome(uid: str, arm: ArmId, ok: bool, out_toks: int) -> EvalOutcome:
    return EvalOutcome(
        uid, arm, TrackPlanner.membership(arm), ok, ok, ok,
        (GateResult("G7_no_math_inversion", "integrity", ok, "demo"),),
        "ok", 18, 420 if arm is ArmId.D_COMPACT else 2779, out_toks, "estimated", 6.9,
    )

pw_b = [PowerWindowSummary(0.0, 9.64, 6.72, 13.52, 17.87, 116.7, 52.0, 38, InstrumentationScope.BOARD, False) for _ in range(4)]
pw_d = [PowerWindowSummary(0.0, 6.90, 6.72, 15.63, 18.66, 107.9, 44.0, 27, InstrumentationScope.BOARD, False) for _ in range(4)]

sum_b = EnergyEfficiencyCalculator.summarize([mk_outcome(f"W{i}", ArmId.B, False, 47) for i in range(4)], pw_b)
sum_d = EnergyEfficiencyCalculator.summarize(
    [mk_outcome(f"W{i}", ArmId.D_COMPACT, True, 124) for i in range(4)],
    pw_d,
    baseline_j_valid=660.7,
)
print(f"Edge Arm B J/valid={sum_b.joules_per_valid_diagnosis} (is_inf={math.isinf(sum_b.joules_per_valid_diagnosis)})")
print(f"Edge Arm D J/valid={sum_d.joules_per_valid_diagnosis}, J/out_tok={sum_d.joules_per_output_token}, ratio_vs_26B={sum_d.compaction_energy_ratio}")

# 5. Cross-family InvarianceMatrix parity under Arm D
inv = InvarianceMatrix.evaluate(
    TrackMode.COMPACTED,
    {
        "gemma_4b": [mk_outcome("W1", ArmId.D_COMPACT, True, 100)],
        "gemma_26b_moe": [mk_outcome("W1", ArmId.D_COMPACT, True, 100)],
        "openai_20b_moe": [mk_outcome("W1", ArmId.D_COMPACT, True, 100)],
    },
    partition="cross_family",
)
print("Arm D cross-family verdict:", inv.verdict.value, "kappa=", inv.cohens_kappa)
```

### Five Seminar & Discussion Questions

1. **The Hoisting Boundary *(Software Architecture)*:** Explain why hoisting `delta_export > delta_solar + delta_bat_discharge` from a `~2,780`-token prompt into Python (`Arm D`) lifted `< 5B` Dense accuracy from `0–5/12` to `12/12` (`p <= 0.00391`). Give two examples from another engineering domain (e.g., clinical triage or FinOps alerting) of rules that should be hoisted into Python versus kept in LLM prose.
2. **Preventing Fake Energy Wins *(Physical Telemetry)*:** Suppose a `< 5B` model draws `13.5 W` (`116.7 J/call`) with `0/4` valid anomalies (`Arm B`), while `Arm D` draws `15.6 W` (`107.9 J/call`) with `4/4` valid anomalies. Why did `mean_watts` go *up* (`13.52 W -> 15.63 W`) under `Arm D` while `total_joules` and `J/output_tok` went *down* (`2.46 -> 0.87 J/tok`)? How does `EnergyEfficiencyCalculator` block `Arm B` from cheating?
3. **Neutralizing Opposite Vendor Biases *(Model Invariance)*:** Contrast the failure bias of uncompacted Google `26B-A4B` (`10/12` `"Hello!"` in DFT `Arm A`) against OpenAI `gpt-oss:20b` (dismissing a `Z = +5.18` spike and leaking `6/12` `dB`/`SNR` terms in DFT `Arm B`). Why does `Arm D` cure *both* biases simultaneously without fine-tuning either model?
4. **Sensor Smoothing Disclosure *(Hardware Instrumentation)*:** Why must `InstrumentationMetadata` record `is_smoothed=True` and `scope="system_smc"` for `AppleSMC` alongside `is_smoothed=False` and `scope="board"` for `INA3221`? What experimental artifact happens if you compare `1.7s` inference bursts across the two meters without disclosing smoothing?
5. **Deduplicating Shared Control Arms *(DAG Orchestration)*:** In `TrackPlanner.plan(TrackMode.BOTH)`, why is executing `ArmId.B` once and tagging it with `(NON_COMPACTED, COMPACTED)` superior to executing `ArmId.B` twice? What happens to statistical independence and energy budgets if you accidentally treat duplicated `ArmId.B` trials as separate samples?

---

## 6.8 Chapter FAQ (6.8 of 8 total)

**TL;DR:** Direct answers to five common engineering questions about `Arm D` code-gate hoisting, edge deployment, `INA3221` vs. `AppleSMC` meters, and vendor-bias parity.

> **Q1: Wait—if Python evaluates the 9 anomaly thresholds in `Arm D`, what is the LLM even doing?**
> The LLM performs **multi-signal synthesis and human-readable narrative diagnostics**—turning raw verified telemetry (`9.91 kW`, `Z = +5.18`, inverter status, sunrise/sunset windows) into concise, jargon-free homeowner explanations (`TelemetryDFTEvaluator` `D1–D6`) or actionable grid summaries (`G1–G6`). Python handles exact inequality arithmetic (`G7`); the LLM handles fluid linguistic synthesis.

> **Q2: Is `Arm D` cheating because we removed math from the LLM?**
> **No—it is fundamental systems engineering!** Nobody accuses a flight computer of "cheating" because a hardware altimeter feeds verified altitude numbers to the cockpit display instead of asking a language model to guess altitude from raw barometric voltage text. Moving deterministic math out of next-token prediction into `O(1)` code is the exact goal of `Arm D`.

> **Q3: Can `Arm D` eliminate the need for `26B-A4B` Sparse MoE entirely on edge devices?**
> For **bounded, pre-checkable telemetry tasks** like `CSO-RAINFOREST-TELEM-12`, yes—`Arm D` lets a `15.6 W` `< 5B` edge module match `26B-A4B` (`12/12`) at **`6.12x` less energy**. However, whenever a workflow cannot hoist conditional branching upstream into code—or requires `0.00%` long-form book orthography (Chapter 5)—you must still escalate to `20B–26B` Sparse MoE or `31B` Dense.

> **Q4: Why did `BenchmarkRunner` hardcode `temperature=0.0`, `repeat_penalty=1.0`, and `think=False` inside `runner.py`?**
> Reproducibility and energy hygiene. `temperature=0.0` removes sampling variance so `verify_bundle_offline()` and `MockReplayClient` audits isolate prompt/architecture effects cleanly, while `think=False` prevents hidden chain-of-thought reasoning loops from silently inflating output energy (`5x` billing / Joules) during controlled gate tests.

> **Q5: How do I know my `BenchmarkRunner` output file wasn't tampered with after the experiment finished?**
> Every completed trial hashes its exact inputs, `model_digest`, `power_window`, `gate_results`, and `raw_output` into `trial_evidence_sha256`, folds all leaves into `run_evidence_merkle_root_sha256`, and binds them to `cso.merkle_root_sha256`. Running `verify_bundle_offline()` (or `PYTHONPATH=src python3 -m lex_bench.cli verify ...`) returns `exit 0` (`VERIFIED`) or `exit 3` (`TAMPER_DETECTED` pinpointing the exact modified `unit_id`).

---

## Chapter References

**TL;DR:** Primary empirical, hardware-energy, statistical, cryptographic, and LEX Systems Engineering citations grounded in Chapter 6.

1. **Dror, R., Baumer, G., Shlomov, S., & Reichart, R. (2018).** *The Hitchhiker's Guide to Testing Statistical Significance in Natural Language Processing.* Proceedings of ACL 2018, 1383–1392. [`doi:10.18653/v1/P18-1128`](https://doi.org/10.18653/v1/P18-1128).
2. **Efron, B., & Tibshirani, R. J. (1994).** *An Introduction to the Bootstrap.* Monographs on Statistics and Applied Probability, Vol. 57, Chapman and Hall/CRC. [`doi:10.1201/9780429246593`](https://doi.org/10.1201/9780429246593).
3. **Fedus, W., Zoph, B., & Shazeer, N. (2022).** *Switch Transformers: Scaling to Trillion Parameter Models with Simple and Efficient Sparsity.* JMLR, 23(120), 1–39.
4. **Gemma Team (2026).** *Gemma 4 Technical Report.* [arXiv:2607.02770](https://arxiv.org/abs/2607.02770).
5. **Levy, M., Jacoby, A., & Goldberg, Y. (2024).** *Same Task, More Tokens: The Impact of Input Length on the Reasoning Performance of Large Language Models.* Proceedings of ACL 2024, 15339–15353. [`doi:10.18653/v1/2024.acl-long.818`](https://doi.org/10.18653/v1/2024.acl-long.818).
6. **Merkle, R. C. (1988).** *A Digital Signature Based on a Conventional Encryption Function.* CRYPTO '87, LNCS 293, 369–378. [`doi:10.1007/3-540-48184-2_32`](https://doi.org/10.1007/3-540-48184-2_32).
7. **Michalove, S. (2026a).** *The Poet's Guide to the Blandness Trap: Lexical Steering & Subspace Activation in Dense and Mixture-of-Experts (MoE) LLMs* (LEX Prompting Paper I).
8. **Michalove, S. (2026b).** *Escaping the Second-Order Blandness Trap: Avoiding Large Ordinal Defects in LEX Prompting* (LEX Prompting Paper II).
9. **Michalove, S. (2026c).** *AI Guardianship: A Declaration of Human Agency — Ranked Ethical Laws (00–120) and 7-Human Multi-Party Authorization.* CERN Zenodo [`doi:10.5281/zenodo.25612406`](https://doi.org/10.5281/zenodo.25612406).
10. **Samsi, S., et al. (2023).** *From Words to Watts: Benchmarking the Energy Costs of Large Language Model Inference.* IEEE HPEC 2023. [`doi:10.1109/HPEC58863.2023.10363447`](https://doi.org/10.1109/HPEC58863.2023.10363447).
11. **Stojkovic, J., et al. (2025).** *DynamoLLM: Designing LLM Inference Clusters for Performance and Energy Efficiency.* IEEE HPCA 2025, 1348–1362. [`doi:10.1109/HPCA61900.2025.00102`](https://doi.org/10.1109/HPCA61900.2025.00102).
12. **Wilcoxon, F. (1945).** *Individual Comparisons by Ranking Methods.* Biometrics Bulletin, 1(6), 80–83. [`doi:10.2307/3001968`](https://doi.org/10.2307/3001968).
