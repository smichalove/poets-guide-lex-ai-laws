<!--
Copyright © 2026–2027 Hakloud.art
Author: Steven Michalove
SPDX-License-Identifier: MIT
Licensed under the MIT License (see docs/textbook/LICENSE and LICENSE-MIT).
-->

# Chapter 10: Instrumenting Silicon Honestly — Eliminating Experimental Traps

**TL;DR:** *"Who can wait quietly while the mud settles? Only still water reflects the moon without distortion—and a warm scale flatters the merchant only until suppertime."* Between V3 (`13,561` trials) and V4 (`13,590` trials) across `27,151` total bare-metal runs, eliminating three silent experimental traps—adjacent-pair KV-cache bleed via equal-length cold nonces, `255 / 3,921` SSH polling blind spots via persistent `100 ms` NVML streams (`10,750 / 10,750` `100%` coverage at `+34%` throughput), and proxy telemetry corruption via fail-closed `check_native_telemetry_endpoint()`—turned suspect pilot measurements into falsifiable hardware physics, proved on the exact `44` shared V3/V4 repositories that un-busted V3 had actually *understated* cold energy savings (`-10.4% -> -35.9%` J), and established `PowerMeter`, `NullPowerMeter`, and `MockReplayClient` as auditable instrumentation contracts.

**Folklore Epigraph:** *"Who can wait quietly while the mud settles? Only still water reflects the moon without distortion—and a warm scale flatters the merchant only until suppertime."* — Leftover heat on the stone (`KV-cache bleed`), skipped beats of the watch (`SSH polling gaps`), and a middleman whispering extra words (`proxy suffix corruption`) ripple the pond until you still the harness down to bare silicon.

**Book:** *Finding the Signal in the Weights: A Systems Textbook on LEX Prompting, Inference Thermodynamics, and Deterministic AI Governance* · **Part IV:** *Bare-Metal Silicon Thermodynamics*  
**Author:** Steven Michalove *(Independent Engineering Research)* · **Studies:** `STUDY-20261227-SOAK2` (V3) · `STUDY-20261229-SOAK4` (V4)  
**Companion Code:** [`src/lex_bench/telemetry/base.py`](../../src/lex_bench/telemetry/base.py) · [`src/lex_bench/telemetry/noop.py`](../../src/lex_bench/telemetry/noop.py) · [`src/lex_bench/adapters/base.py`](../../src/lex_bench/adapters/base.py) · [`src/lex_bench/adapters/mock_replay.py`](../../src/lex_bench/adapters/mock_replay.py)

> [!NOTE]
> **Author's Bench Note — The Uncalibrated Bench Scale & The Warm Filing Cabinet:** In an RF shack or machine shop, the most dangerous instrument is not the one that crashes with a blown fuse—it is the bench scale whose tare spring sticks slightly when you weigh a warm brass fitting, or the RF meter sitting next to a steel filing cabinet that reflects half your signal back as phantom resonance. You write down tidy numbers in a lab notebook and convince yourself you discovered a law of physics, when all you actually measured was a warm spring and a cabinet reflection.
>
> Putting Large Language Models onto `100 ms` GPU power rails taught me that software engineers fall into the exact same trap with twice the confidence. In V3 (`13,561` trials), my own bench caught a third-party runtime proxy silently returning `None` for token counters while appending an invisible JSON suffix behind my back, `255` CUDA trials slipping past per-call SSH polling gaps, and consecutive `Control -> LEX` runs sharing warm GPU memory across pair boundaries. Before arguing with a single skeptical reviewer, I tore the test harness down to bare metal and eliminated every hidden reflection in code.

![Figure 1. End-to-end V4 testing methods, PostgreSQL schema dataflow, fail-closed telemetry guards, and the 2x3+1 input/output permutation matrix eliminating KV-cache bleed, SSH sampling gaps, and proxy telemetry corruption.](../labnotes/figures/fig1_v4_testing_methods_dataflow.png)

> **Scope & Independence Disclaimer:** Standalone independent engineering textbook (`is_legal_framework = False`); not a vendor benchmark and not endorsed by any employer. All hardware measurements are reported strictly by Silicon-Family class (`32 GB Datacenter CUDA (HBM2)`, `24 GB Pascal CUDA`, `Apple Silicon 32 GB UMA`) with zero internal hostnames, private IPs, or commercial GPU SKUs.

---

## Start Here — Plain-English Primer

**TL;DR:** Master the eight measurement-hygiene concepts required to trust any AI power or latency benchmark—plus a side-by-side `Before -> After` view showing how V4 fixed V3's hidden experimental traps.

### Core Vocabulary Table (Instrumentation & Experimental Hygiene)

| Term | Plain-English Meaning | Everyday Physical Metaphor |
| :--- | :--- | :--- |
| **Confounder** | An invisible second variable (warm GPU memory, thermal clock sag, answer length) that moves your meter and masquerades as your prompt change. | **Steel filing cabinet next to a dipole antenna:** The signal meter jumps because of metal reflection, not because you tuned the copper wire. |
| **KV-Cache Bleed** | When Trial 2 secretly reuses precomputed attention states (**Key-Value memory**) left over in GPU VRAM from Trial 1, making Trial 2 look artificially fast and low-watt. | **Weighing a second loaf on a hot oven stone:** The oven is already preheated from the first loaf, so the second loaf's energy reading lies about cold startup cost. |
| **Cold Nonce** | A unique, equal-length prefix tag (such as `[lex_cold_trial:p001_A]`) prepended in `cold` and `prefill_only` trials so consecutive runs cannot share a prefix hash. | **Fresh tare slip on a laboratory balance:** Forces the scale to zero out and measure the full mass of each sample from scratch. |
| **Persistent `100 ms` NVML Stream** | Keeping one continuous hardware power daemon polling NVIDIA Management Library (`NVML`) sensors every `100 ms`, replacing per-trial SSH login/teardown overhead. | **Continuous chart recorder bolted to the breaker panel:** Instead of walking out to read the meter only after the motor starts, every `0.1 s` tick stays on tape. |
| **Fail-Closed Telemetry Gate** | Software validation that aborts before Trial 1 if the serving engine drops token fields, injects hidden suffixes, or fails a minimum native runtime version check. | **Aircraft pre-flight pitot-tube cover check:** If the airspeed tube reads `None`, the plane never leaves the chocks. |
| **Alternating `ABABAB` Design** | Interleaving `Control(A) -> LEX(B) -> Control(A) -> LEX(B)` within every repository instead of running 50 Controls followed by 50 LEX calls. | **Swapping lanes every lap in a track trial:** Ensures rising afternoon wind or engine heat affects both sprinters equally. |
| **Retention Gate (`0.14 <= r <= 0.99`)** | Filtering benchmark cohorts so neither extreme deletions (`1584 -> 4` words) nor uncompacted no-ops (`r >= 1.00`) distort pooled averages. | **Excluding empty envelopes and unopened boxes from a shipping weight study:** Measures actual packaging reductions cleanly. |
| **`PowerMeter` & `NullPowerMeter`** | Abstract hardware wattmeter contract (`src/lex_bench/telemetry/base.py`) whose offline sibling (`noop.py`) explicitly outputs `None` (`"not tracked"`) rather than fake watts. | **Certified scale vs. "Weight Not Measured" stamp:** Never stamps `$0.00` or `0.0 W` onto an unweighed parcel. |

### Concrete `Before -> After` Transformation (`V3 Pilot -> V4 Hardened Bench`)

| Measurement Dimension | V3 Historical Bench (`13,561` Trials · `107` Repos) | V4 Hardened Bench (`13,590` Trials · `127` Clean Repos) | Proven Engineering Impact |
| :--- | :--- | :--- | :--- |
| **Inference Engine Guard** | Assumed all Ollama-compatible HTTP endpoints returned honest native token counters. | `check_native_telemetry_endpoint()` requires native Ollama `>= 0.30`; **blocks proxy `0.1.32` fail-closed**. | **Eliminated silent null `eval_count` & hidden JSON suffix injection** |
| **GPU Power Sampling** | Per-trial SSH NVML polling (`255 / 3,921` CUDA runs missed power telemetry; `6.5%` gap). | Persistent `100 ms` NVML rail stream (`pad_s = 0.15` window bracketing). | **`10,750 / 10,750` (`100.0%`) NVML coverage + `+34%` cluster speed (`56 -> 75 trials/min`)** |
| **Pair-Boundary KV Isolation** | Consecutive runs could partially overlap prefix memory on un-busted runs. | Equal-length per-trial cold nonce in `cold` & `prefill_only` + matched `warm_prefix` arm. | **Shared `44` repos: `-10.4%` J (`V3`) -> `-35.9%` J (`V4 cold`); proved V3 understated gains** |
| **Cohort Hygiene** | Mixed extreme outlier truncations and untouched `r = 1.0` rows in raw pool. | Explicit cohort filter `0.14 <= word_retention <= 0.99` (`181` clean deeds, `127` V4 soaked). | **Zero silent drops (`202 -> 200 -> 181 -> 127` full SQL lineage)** |

---

## 10.1 Anatomy of the Three Experimental Traps (and How Each One Fails Silently) (10.1 of 7 total)

**TL;DR:** An uncalibrated AI energy benchmark almost never crashes loudly; instead, KV-cache bleed, sampling blind spots, and proxy telemetry corruption quietly fabricate plausible-looking numbers unless eliminated at the protocol and socket boundary.

Walk through the dataflow in **Figure 1** (`../labnotes/figures/fig1_v4_testing_methods_dataflow.png`) from left to right. Every trial in the V4 corpus passes through five stages: **(1) Corpus & Clean Gate**, **(2) Fabric Orchestrator**, **(3) Input Permutations (`2 x 3 + 1`)**, **(4) Outputs & PostgreSQL DB**, and **(5) Verify & Gate**. Each stage exists because of a concrete failure observed during V3 development (`STUDY-20261227-SOAK2`) or V4 pre-flight smoke runs (`STUDY-20261229-SOAK4`).

### Trap 1 — Adjacent-Pair KV-Cache Bleed and Thermal Drift

When an inference server processes `(Control, LEX)` pairs for the same repository, two insidious physical effects collide:
1. **Prefix Memory Carryover (KV-Cache Bleed):** Local serving engines hash the leading token prefix of a prompt to avoid recomputing Key-Value (`KV`) tensors on back-to-back calls. If Trial `k` and Trial `k + 1` share an un-busted prefix—or if multiple repeats of `Control` run consecutively—the first call pays cold prefill (`~319 J`), while subsequent calls ride warm SRAM/VRAM (`~33 J`). Worse, if `Control` runs cold and `LEX` runs after a partial hit (or vice versa), the wattmeter records a cache artifact rather than a prompt-engineering effect.
2. **Thermal Clock Sag and Power-Rail Warmup:** Running 50 `Control` prompts back-to-back heats the GPU die and shifts boost clocks down before the 50 `LEX` prompts begin, creating systematic drift across arms.

**The V4 Cure (`ABABAB` + Equal-Length Cold Nonces):**
- Every repository executes in strictly **alternating `ABABAB` order**: `Control(A) -> LEX(B) -> Control(A) -> LEX(B)` across five repetitions per regime (`10` runs per repo-node-regime cell). Both arms experience identical thermal trajectories and background memory state.
- In both `prefill_only` and `cold` regimes, the runner prepends a **per-trial unique, fixed-token-width cold nonce** of the form `[lex_cold_trial:p001_A]` (identical character and token structure across arms). Because the leading prefix hash differs on every single dispatch, the serving engine *cannot* reuse cached KV blocks from the previous trial.
- Conversely, in the `warm_prefix` regime, the runner dispatches a deliberate **2-turn warm-hit sequence** sharing an identical system prompt prefix so we measure KV-cache amortization directly instead of guessing about it.

> [!TIP]
> **Plain-English Concept — Why the Cold Nonce Must Have Equal Length:** If you tagged `Control` with `[cold_trial_0001]` (`6` tokens) and `LEX` with `[c1]` (`2` tokens), your anti-cache tag itself would alter the token delta between arms! Keeping the nonce identically formatted and equal-length across `Control(A)` and `LEX(B)` cancels out completely in `Delta_tok = tokens(Control) - tokens(LEX)` while guaranteeing a cache miss on every cold dispatch.

### Trap 2 — SSH Polling Blind Spots (`255 / 3,921` Missing CUDA Readings in V3)

In V3, the orchestrator launched an SSH command to read NVML GPU wattage around individual trials. Establishing and tearing down SSH sessions thousands of times introduced two pathologies:
- **Missing Telemetry Rows:** Across `3,921` V3 CUDA runs, **`255` trials (`6.5%`) finished without a valid NVML power window** (`3,666` NVML logged vs. `3,921` CUDA runs—the exact cross-table reconciliation arithmetic later baked into `v4_accuracy_suite.py` case `rea_03_cross_table_reconcile`!).
- **Orchestration Bottleneck:** SSH handshake latency throttled the cluster to `~56 trials/min`.

**The V4 Cure (`100 ms` Persistent NVML Rail Stream):**
In V4, each CUDA worker starts one **persistent `100 ms` (`10 Hz`) NVML sampler** before Trial 1 and streams timestamped board wattage continuously until drain. Each inference call records monotonic UNIX epoch timestamps `[t0, t1]` strictly bracketing the actual HTTP request/response window, and integrates energy over `[t0 - pad_s, t1 + pad_s]` (`pad_s = 0.15 s` default in `PowerMeter.integrate_window()`).
- Result: **`10,750 / 10,750` (`100.0%`) NVML coverage** across all V4 CUDA trials (`0` missed runs), plus a **`+34%` cluster throughput gain** (`56 -> 75 trials/min`) simply by removing per-trial SSH overhead!

### Trap 3 — Third-Party Proxy Telemetry Corruption (`0.1.32` MLX Wrapper Incident)

During V4 pre-flight testing on Apple Silicon nodes, two workers routed requests through a third-party MLX compatibility proxy (`0.1.32`) masquerading as an Ollama HTTP endpoint. Inspecting the returned JSON payloads uncovered two silent corruptions:
1. The proxy returned `None` (`0` / missing) for native timing and token fields (`eval_count`, `prompt_eval_duration`), making it impossible to separate prefill latency (`TTFT`) from decode time.
2. Worse, the proxy **silently appended a hidden JSON formatting suffix** to outgoing prompts behind the benchmark's back—corrupting the exact token and lexical boundary being measured!

**The V4 Cure (`check_native_telemetry_endpoint()` Fail-Closed Gate):**
Before any worker pulls a single job from the PostgreSQL queue, the fabric orchestrator executes a pre-flight probe (`check_native_telemetry_endpoint()`):
- Verifies `/api/version` reports **native Ollama `>= 0.30`** (blocking `0.1.32` MLX proxy wrappers fail-closed).
- Executes a canary `/api/chat` probe and asserts non-null, positive `prompt_eval_count`, `eval_count`, `prompt_eval_duration`, and `eval_duration` nanoseconds.
- Purged the contaminated smoke rows from `silicon_runs` before production soaking (`2,840` clean native-Ollama Apple Silicon 32 GB UMA trials remained).

> [!WARNING]
> **Watch Out — Never Trust `estimated` Token Counters Inside Hardware Energy Claims:** Look at `ModelResponse.token_count_source` in `src/lex_bench/adapters/base.py`: it explicitly distinguishes `"api_exact"` (native runtime tokenizer counts) from `"estimated"` (local word-ratio heuristics used by `MockReplayClient`). Mixing heuristic estimates with NVML Joules corrupts `J / token` conservation slopes. Only `"api_exact"` native Ollama counters enter the V4 empirical regression; `"estimated"` belongs strictly to zero-network CI replay!

---

## 10.2 Dataset Provenance, Retention Gating & The `44`-Repo Reproducibility Proof (10.2 of 7 total)

**TL;DR:** Filtering the `240`-repository corpus down to `127` soaked V4 repos leaves zero silent drops (`202 -> 200 -> 181 -> 127`), and testing the `44` shared V3/V4 repositories proves V3's un-busted runs understated cold energy savings (`-10.4% -> -35.9%` J).

Good experimental science keeps a ledger of every excluded row. Look at how the full `240`-repo GitHub corpus narrows cleanly with deterministic audit predicates (stored in PostgreSQL tables `wild_repos`, `prompt_defects`, and `silicon_runs`):

| Cohort Stage // Provenance Funnel | Target Goal // Audit Gate | `[WIN]` Audited Count // Zero Silent Drops | Exact Inclusion Gate // SQL Predicate | Purpose // Empirical Pipeline Role |
| :--- | :--- | :---: | :--- | :--- |
| **Raw Audited Repositories** | `[TARGET:LK 240 Repos]` Discovery ceiling | `[YELLOW:FL 240]` full scan | Public AI frameworks & skill repos scanned by `O(n)` AST discovery | Broadest denominator across Medical, Legal, Academic, and Agent codebases |
| **Sealed Code Deeds (`prompt_defects`)** | `[TARGET:LK SHA3-512]` Sealed deeds | `[GREEN:LK 202]` `-38` non-deed | `SHA3-512` sealed `UserStory` + `DataStruct` + `compacted_text` | `LEXentr` (`10 -> 0`) static defect migration (`7.01 -> 2.32` mean) |
| **Non-Null Paired Texts** | `[TARGET:LK Paired]` Non-null texts | `[GREEN:LK 200]` `-2` (`id 1, 2`) | Both `compacted_text` and baseline `non_dense_text` non-null (`defect_id 1, 2` excluded) | Full paired `Gemini BPE` token reconciliation (`-58.79%` input cut) |
| **Clean-Gated Cohort (`0.14 <= r <= 0.99`)** | `[TARGET:BD 0.14-0.99]` Clean ratio | `[GREEN:LK 181]` `-19` outliers | `0.14 <= words_after / words_before <= 0.99` and both texts present (`182` pass ratio alone) | Excludes over-truncated outliers (`1584 -> 4` words) and untouched `r = 1.00` prompts |
| **V4 Soaked Clean Repos** | `[TARGET:UP 127 Soaked]` `3` regimes · `4` nodes | `[GREEN:LK 127]` `13,590` trials | Clean-gated cohort executed across `3` regimes on `4` silicon classes (`13,590` V4 trials) | Primary `prefill_only` (`127`), `cold` (`126`), and `warm_prefix` (`126`) hardware proof |

### Why `0.14 <= word_retention <= 0.99` Exists

Without a lower bound on retention (`r = words_after / words_before`), an aggressive prompt rewriter that collapses a `1,584`-word legal specification into `4` words (`r = 0.0025`) produces dramatic-looking `-99%` Joule reductions while destroying task semantics. Conversely, an untouched prompt (`r = 1.00`) introduces zero treatment contrast (`Control == LEX`), diluting effect sizes toward zero. Gating at `0.14 <= word_retention <= 0.99` isolates genuine signal-density compaction (`-58.35%` Gemini BPE input tokens across V4's `127` repos) while keeping all valid negative-Joule decode holdbacks inside pooled totals.

### The `44`-Repo V3 vs. V4 Reproducibility Proof (Answering the KV-Bleed Critique)

During hostile peer review, a referee raised an incisive objection: *"How do we know V3's energy drops were not caused by KV-cache bleed across consecutive pairs?"* Rather than guessing, we isolated the **exact intersection of `44` repositories** that had complete NVML telemetry in both V3 (un-busted) and V4 (`cold`, nonce-busted):

| Shared `44`-Repo NVML Cohort // Reproducibility Proof | Target Goal // Band & Direction | Trials (`NVML`) // Coverage | Mean Wall Latency // `Ctrl -> LEX` | Pooled NVML Energy ± SD // `Ctrl -> LEX` | `[WIN]` Relative Change // Cold Energy Delta |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **V3 Historical (Un-busted Pair Boundary)** | `[TARGET:DN Cold J]` Eliminate KV bleed | `[YELLOW:FL 2,680]` (`2,680` NVML) | `[YELLOW:DN -7.6%]` `3,611.7 -> 3,336.2 ms` | `[YELLOW:DN 458.7 J]` `511.8 ± 364.8 -> 458.7 ± 281.7` | `[YELLOW:DN -10.4% J]` understated by KV bleed |
| **V4 Hardened (`cold`, Nonce-Busted)** | `[TARGET:DN Cold J]` Equal-len nonces | `[GREEN:LK 1,770]` (`1,770` NVML) | `[GREEN:DN -27.5%]` `5,908.2 -> 4,283.0 ms` | `[GREEN:DN 567.6 J]` `885.4 ± 712.0 -> 567.6 ± 388.6` | `[GREEN:DN -35.9% J]` true cold causal delta |

> [!TIP]
> **Worked Example — Interpreting the `44`-Repo Reproducibility Jump (`-10.4% -> -35.9%` J):**
> Notice what happened to baseline Control energy when we inserted the equal-length cold nonce: Control energy jumped from `511.8 J` (V3) to `885.4 J` (V4 `cold`), and LEX energy rose from `458.7 J` to `567.6 J`. Why? Because V3 *had* suffered partial KV-cache carryover on both arms—which **compressed** the measurable gap down to `-53.1 J` (`-10.4%`)! Once V4 forced true cold prefills on every single dispatch, the true physical difference expanded to **`-317.8 J/call` (`-35.9%`)** and latency savings tripled from `-7.6%` to **`-27.5%`**. Testing the reviewer's attack empirically proved V3 had been conservative, not inflated.

---

## 10.3 Software Interfaces for Honest Silicon Instrumentation (`src/lex_bench/`) (10.3 of 7 total)

**TL;DR:** Hardware discipline survives only when enforced in code contracts; `PowerMeter`, `InstrumentationMetadata`, `NullPowerMeter`, `ModelClient`, and `MockReplayClient` guarantee explicit sensor scope disclosure, fail-closed `None` vs. `0.0` semantics, and infinite cost (`math.inf`) for broken model outputs.

Every telemetry claim in this textbook maps directly to typed, documented Python contracts inside `src/lex_bench/`. Below is the architecture separating **wattmeter abstraction** from **inference adapters** so identical benchmark harnesses run cleanly both on live bare-metal GPU racks and offline in laptop CI (`0` GPUs).

### 10.3.1 `PowerMeter`, `InstrumentationMetadata`, and `EnergyEfficiencyCalculator` (`telemetry/base.py`)

Look closely at the four design invariants implemented in [`src/lex_bench/telemetry/base.py`](../../src/lex_bench/telemetry/base.py):

1. **Explicit Physical Scope (`InstrumentationScope`):** A sensor must declare whether it measures `BOARD` (full module shunt such as an `INA3221` on an ARM64 edge compute module), `SYSTEM_SMC` (whole-chassis system management controller such as `AppleSMC`), `GPU_ONLY` (discrete GPU board rail via `NVML`), or `NONE` (uninstrumented CI/cloud). Calling `SYSTEM_SMC` watts identical to `GPU_ONLY` NVML watts is structurally prevented.
2. **Smoothing Disclosure (`InstrumentationMetadata`):** Sensors such as firmware SMCs often expose rolling moving averages rather than instantaneous `100 ms` samples. `InstrumentationMetadata` forces every meter to declare `is_smoothed: bool`, `sample_interval_ms: int`, and a human-readable `smoothing_note`.
3. **Never Coerce Missing Telemetry to `0.0` (`PowerWindowSummary`):** In `PowerWindowSummary`, `idle_watts`, `mean_watts`, `peak_watts`, `total_joules`, and `net_joules` are typed `float | None`. When no hardware sensor exists, [`NullPowerMeter`](../../src/lex_bench/telemetry/noop.py) populates `t0_epoch_s = max(0.0, t0 - pad_s)` and `t1_epoch_s = max(0.0, t1 + pad_s)` while leaving all energy fields explicitly `None` and `samples_n = 0`.
4. **Never Let Broken Runs Look Energy-Efficient (`EnergyEfficiencyCalculator`):** Look at `EnergyEfficiencyCalculator.summarize()` in `telemetry/base.py`:
   - It computes `joules_per_valid_diagnosis = total_j / valid_count` when `valid_count > 0`.
   - If **`valid_count == 0`** (the model hallucinated invalid JSON or failed every deterministic gate), `joules_per_valid_diagnosis` is set to **`math.inf`**—even if `total_j` was tiny (`10 J`) or untracked! A model that outputs fast garbage cannot score `0.0 J/valid`.
   - If `tracked_joules` is empty and `valid_count >= 1`, `joules_per_valid_diagnosis` returns `math.nan` (`None` for token ratios) and preserves `community_offset_status = "not tracked"` for `Law 120` disclosure.

### 10.3.2 `ModelClient`, `ModelPolicyGuard`, and `MockReplayClient` (`adapters/base.py`, `adapters/mock_replay.py`)

To run deterministic verification without touching network sockets or hardware wattmeters:
- [`ModelClient`](../../src/lex_bench/adapters/base.py) requires every backend adapter to implement `warmup(num_ctx)` (kept strictly outside timed `[t0, t1]` power windows), `get_model_digest()` (bound into forensic Merkle leaves), and `generate(...) -> ModelResponse`.
- `ModelResponse` locks attempt-scoped timestamps (`t0_epoch_s`, `t1_epoch_s`), exact vs. heuristic token provenance (`token_count_source: Literal["api_exact", "estimated"]`), and `applied_params` (`num_ctx`, `max_tokens`, `temperature`, `repeat_penalty`, `think`).
- [`MockReplayClient`](../../src/lex_bench/adapters/mock_replay.py) implements `ModelClient` offline using an in-memory `responses` lookup (exact match -> substring fallback -> `default_text`), tagging `token_count_source` as `"estimated"` so offline CI suites run in milliseconds while remaining clearly separated from bare-metal `"api_exact"` studies.

```text
Live Bare-Metal Run:
  OllamaClient (api_exact token counts) + NVMLPowerMeter (scope=GPU_ONLY, 100 ms)
     -> PowerWindowSummary(total_joules=361.1, samples_n=25) -> Validated V4 SQLite/Postgres

Offline Student CI Run:
  MockReplayClient (estimated token counts) + NullPowerMeter (scope=NONE, samples_n=0)
     -> PowerWindowSummary(total_joules=None, samples_n=0) -> EnergySummary(joules_per_valid_diagnosis=nan)
```

> [!WARNING]
> **Watch Out — Padding Window Asymmetry & Warmup Leakage:** Never call `client.warmup(num_ctx)` inside `integrate_window(t0, t1)`, and never set `pad_s` to `0.0` on `100 ms` polling loops! If an inference lasts `180 ms` (`t1 - t0 = 0.18 s`) and your sampler ticks every `100 ms`, a zero-padded window can trap only 1 sample (`100 ms` error = `55%` jitter). Using `pad_s = 0.15 s` brackets leading and trailing edge ticks cleanly across short prefill bursts, while keeping `warmup()` completely outside timed trials prevents model-loading spikes from polluting `prefill_only` Joules.

---

## 10.4 Adversarial Falsification Ledger — Instrumentation & Measurement Traps (10.4 of 7 total)

**TL;DR:** Every methodological objection aimed at how we wired the wattmeters and tokens is graded below—separating refuted confounders (`GREEN`), physical sensor boundaries (`AMBER`), and open hardware scopes (`RED`).

| Instrumentation Critique / Confounder | Verdict | Bare-Metal Evidence & Code Mechanism |
| :--- | :---: | :--- |
| **1. "Adjacent `Control`/`LEX` calls leaked KV cache across pair boundaries."** | **GREEN · REFUTED** | V4 prepends equal-length per-trial cold nonces in `prefill_only` and `cold` modes (`ABABAB` order); on the shared `44` NVML repos, eliminating carryover widened savings from `-10.4%` (V3) to **`-35.9%` J** (V4 `cold`), proving V3 had understated savings. |
| **2. "Per-trial SSH polling gaps biased V3 toward cherry-picked fast runs."** | **GREEN · REFUTED** | V3 missing gap (`255 / 3,921` = `6.5%`) was replaced in V4 by a persistent `100 ms` NVML stream achieving **`10,750 / 10,750` (`100.0%`)** CUDA coverage while raising throughput `+34%` (`56 -> 75 trials/min`). |
| **3. "A third-party runtime proxy corrupted token counters and injected suffixes."** | **GREEN · BLOCKED** | Caught `0.1.32` MLX proxy returning `None` counters + injecting a hidden suffix during V4 smoke tests; purged smoke rows and deployed fail-closed `check_native_telemetry_endpoint()` requiring native Ollama `>= 0.30`. |
| **4. "Apple Silicon `32 GB UMA` lacks NVML, so cross-architecture pooling corrupts wattage."** | **AMBER · BOUNDARY** | Confirmed architectural constraint: `Apple Silicon 32 GB UMA` (`2,840` V4 trials) reports wall latency (`-30.0%`, `4,816 -> 3,373 ms`) and schema pass (`99.37%`) separately from CUDA NVML Joules (`Table 1` unpooled rows) and is excluded from datacenter `PUE = 1.3` watt tables. |
| **5. "NVML board rails miss host CPU, DRAM, fans, and PSU wall-plug draw."** | **RED · HARD SCOPE LIMIT** | Explicitly bounded (`InstrumentationScope.GPU_ONLY`): NVML measures discrete accelerator board power only (`1.796 kWh` combined V3+V4 GPU rail vs. `~2.8–3.1 kWh` estimated wall draw). Full wall-plug smart meters at `concurrency = 4` are slated for V5. |

---

## 10.5 How Do I Measure This Myself? (10.5 of 7 total)

**TL;DR:** Reproduce fail-closed telemetry separation, `NullPowerMeter` explicit non-tracking, `EnergyEfficiencyCalculator` `math.inf` failure penalties, and offline `MockReplayClient` execution on your laptop in under 30 seconds.

Follow these four steps before trusting any local LLM energy benchmark:

1. **Enforce Native Engine Version & Counter Presence Before Trial 1:** Probe `/api/version` and run one warm-up canary `/api/chat` asserting `prompt_eval_count > 0`, `eval_count > 0`, `prompt_eval_duration > 0`, and `eval_duration > 0`. Reject any proxy returning `None` or zero nanoseconds.
2. **Separate Warmup From Timed Windows:** Load weights via `client.warmup(num_ctx)` before starting your wattmeter window so model disk-to-VRAM paging never enters `prefill_only` Joules.
3. **Alternate `ABABAB` With Equal-Length Cold Nonces:** Prepend `[trial_nonce:pNNN_A]` vs. `[trial_nonce:pNNN_B]` with matching byte/token structure when testing cold behavior, and explicitly test a second matching `warm_prefix` arm without nonces so you measure cache parity rather than assuming it.
4. **Never Coerce Unmeasured Watts to `0.0`:** Wire `NullPowerMeter` on uninstrumented nodes (`scope = InstrumentationScope.NONE`) and pass `EvalOutcome` records through `EnergyEfficiencyCalculator.summarize()` so `0` valid outputs return `math.inf` instead of zero Joules.

```bash
# Run offline unit tests covering telemetry contracts, adapters, and custody offline
PYTHONPATH=src python3 -m pytest -q tests/
```

---

## 10.6 Hands-On Lab & Seminar Problem Set (10.6 of 7 total)

**TL;DR:** Execute a `< 30`-second offline Python lab exercising `NullPowerMeter`, `MockReplayClient`, and `EnergyEfficiencyCalculator`—verifying `math.inf` failure gating and `None` untracked wattage—followed by five experimental-design seminar questions.

### Lab 10.6 — Auditing Honest Instrumentation & Failure Penalties (`< 30 Seconds`, `100%` Offline)

Save or pipe the self-contained Python block below using `PYTHONPATH=src python3` (`Python >= 3.11`, zero GPUs, zero network calls):

```python
import math
from lex_bench.adapters.mock_replay import MockReplayClient
from lex_bench.lexicon import ArmId, EvalOutcome, GateResult, TrackMode
from lex_bench.telemetry.base import (
    EnergyEfficiencyCalculator,
    InstrumentationScope,
    PowerWindowSummary,
)
from lex_bench.telemetry.noop import NullPowerMeter

# 1. Verify NullPowerMeter discloses Scope=NONE and never fabricates 0.0 Joules
meter = NullPowerMeter()
assert meter.instrumentation_notes.scope == InstrumentationScope.NONE
null_win = meter.integrate_window(1000.0, 1001.25, pad_s=0.15)
assert null_win.total_joules is None and null_win.samples_n == 0
print(f"NullPowerMeter window: bounds=[{null_win.t0_epoch_s}, {null_win.t1_epoch_s}], J={null_win.total_joules}")

# 2. Verify MockReplayClient tags token provenance as "estimated"
client = MockReplayClient({"Extract SQL": '{"tool": "run_sql", "limit": 25}'})
resp = client.generate("Emit JSON only.", "Extract SQL", num_ctx=4096, max_tokens=64)
assert resp.token_count_source == "estimated" and resp.eval_tokens > 0
print(f"MockReplayClient: source={resp.token_count_source}, ptok={resp.prompt_tokens}, etok={resp.eval_tokens}")

# 3. Verify broken runs (0 valid diagnoses) return math.inf even with tiny tracked Joules
est_source = "estimated"
failing_outcome = EvalOutcome(
    unit_id="u1",
    arm=ArmId.D_COMPACT,
    track_membership=(TrackMode.COMPACTED,),
    structural_pass=False,
    integrity_pass=False,
    valid_diagnosis=False,
    gates=(GateResult("g1", "structural", False, "json_parse_error"),),
    raw_output="broken prose",
    word_count=2,
    prompt_tokens=resp.prompt_tokens,
    eval_tokens=resp.eval_tokens,
    token_count_source=est_source,
    latency_s=0.2,
)
fake_tiny_win = PowerWindowSummary(
    t0_epoch_s=1000.0, t1_epoch_s=1000.2, idle_watts=40.0,
    mean_watts=50.0, peak_watts=55.0, total_joules=10.0, net_joules=2.0,
    samples_n=2, scope=InstrumentationScope.GPU_ONLY, is_smoothed=False,
)
summary = EnergyEfficiencyCalculator.summarize([failing_outcome], [fake_tiny_win])
assert math.isinf(summary.joules_per_valid_diagnosis)
print(f"Failed-run penalty: j_per_valid={summary.joules_per_valid_diagnosis}, offset={summary.community_offset_status}")
```

Run it directly from the repository root:

```bash
PYTHONPATH=src python3 -c "import math; from lex_bench.telemetry.noop import NullPowerMeter; m = NullPowerMeter(); w = m.integrate_window(1000.0, 1001.25); print(w.scope, w.total_joules, math.isfinite(0.0))"
```

### Five Review & Discussion Questions (Experimental Methodology Seminar)

1. **Equal-Length Nonce Invariance *(Experimental Design)*:** Suppose an engineer strips KV-cache reuse by prepending a random UUID string (`36` chars) only to `LEX` trials while leaving `Control` untagged. Explain two separate distortions this introduces into `(a)` `prompt_tokens` deltas and `(b)` Attention Sink Token `1–30` routing.
2. **Reading the `44`-Repo Reproducibility Jump *(Causal Inference)*:** On the exact `44` NVML repositories shared between V3 and V4, relative energy reduction jumped from `-10.4%` (`511.8 -> 458.7 J`) to `-35.9%` (`885.4 -> 567.6 J`). Why did eliminating KV-cache bleed make the baseline `Control` Joules rise more sharply (`+373.6 J`) than `LEX` (`+108.9 J`)?
3. **Padding Brackets & Nyquist Polling *(Embedded Telemetry)*:** A GPU inference completes in `0.22 s` while an NVML probe polls every `100 ms`. Compute the minimum and maximum number of samples captured when `pad_s = 0.0` vs. `pad_s = 0.15`, and explain why `PowerMeter.integrate_window()` defaults to `pad_s = 0.15`.
4. **Preventing the "Fast Trash" Benchmark Illusion *(Systems Metrics)*:** Why does `EnergyEfficiencyCalculator.summarize()` return `math.inf` rather than `None` or `10.0 J` when `valid_count == 0`? Design a concrete scenario where a broken `0%`-accuracy model would otherwise look `10x` greener than an accurate model.
5. **Fail-Closed Proxy Detection *(Production Ops)*:** In V4 pre-flight testing, a third-party runtime proxy returned valid HTTP `200` completions while omitting `eval_count` and silently injecting a JSON formatting suffix. Write down three concrete assertions you would put into `check_native_telemetry_endpoint()` before starting an overnight cluster soak.

---

## 10.7 Chapter FAQ (10.7 of 7 total)

**TL;DR:** Direct answers to the six methodological questions reviewers and engineers ask first about V3 -> V4 instrumentation hardening.

> **Q1: Why did you keep V3's `13,561` trials in the dataset instead of deleting V3 after building V4?**
> Under `Law 90.92` (and standard scientific provenance), preserving V3 (`schema_version = 3`) lets any external auditor verify *both* what an un-hardened benchmark measured and exactly how each V4 fix changed the numbers on the exact `44` overlapping repositories (`-10.4% -> -35.9%` J). Deleting earlier iterations hides the calibration trail.

> **Q2: Why did V4 add `[lex_cold_trial:p001_A]` inside the prompt instead of restarting Ollama between every run?**
> Restarting the serving daemon between `13,590` trials would take days and add tens of thousands of cold weight-loading spikes (`disk -> VRAM`), whereas an equal-length prefix nonce breaks prefix-cache hashing cleanly in `0 ms` while keeping the model hot in VRAM—measuring pure inference energy rather than OS filesystem I/O.

> **Q3: Does `pad_s = 0.15` overcount idle wattage around every inference?**
> Because `PowerWindowSummary` tracks *both* `total_joules` (total rail energy during the padded bracket) and `net_joules` (idle-subtracted incremental energy using `idle_watts`), researchers can inspect both gross and net energy without losing boundary samples on short `200 ms` prefill bursts.

> **Q4: Why does `NullPowerMeter` return `None` instead of estimating watts from TDP x wall time?**
> Estimating `TDP x time` assumes `100%` steady power draw, ignoring prefill vs. decode utilization waves, memory-bandwidth stalls, and thermal throttling. Returning explicit `None` (`"not tracked"`) guarantees that `JSON` logs and CI reports never masquerade software guesswork as hardware measurement.

> **Q5: Why separate `Apple Silicon 32 GB UMA` into its own unpooled row instead of estimating its watts from `AppleSMC`?**
> `AppleSMC` exposes chassis-wide smoothed readings (`InstrumentationScope.SYSTEM_SMC`, `is_smoothed = True`), whereas NVIDIA `NVML` measures discrete GPU-board power (`GPU_ONLY`, `is_smoothed = False` at `100 ms`). Comparing or averaging smoothed whole-chassis watts against discrete GPU-rail Joules mixes incompatible physical boundaries.

> **Q6: Can `MockReplayClient` be used to benchmark GPU speed or token reductions?**
> Use `MockReplayClient` strictly for **offline pipeline logic, formatting gates, and unit tests** (`token_count_source` reported as `"estimated"`). Never cite `MockReplayClient` latency or estimated tokens as empirical model behavior—that requires native `"api_exact"` counters and real inference execution.

---

## Chapter References

**TL;DR:** Primary instrumentation, statistical design, hardware power-measurement, and companion LEX corpus citations supporting Chapter 10.

1. **Dror, R., Baumer, G., Shlomov, S., & Reichart, R. (2018).** *The Hitchhiker's Guide to Testing Statistical Significance in Natural Language Processing.* Proceedings of ACL 2018, 1383–1392. [`doi:10.18653/v1/P18-1128`](https://doi.org/10.18653/v1/P18-1128).
2. **Hurlbert, S. H. (1984).** *Pseudoreplication and the Design of Ecological Field Experiments.* Ecological Monographs, 54(2), 187–211. [`doi:10.2307/1942661`](https://doi.org/10.2307/1942661).
3. **Levy, M., Jacoby, A., & Goldberg, Y. (2024).** *Same Task, More Tokens: The Impact of Input Length on the Reasoning Performance of Large Language Models.* Proceedings of ACL 2024, 15339–15353. [`doi:10.18653/v1/2024.acl-long.818`](https://doi.org/10.18653/v1/2024.acl-long.818).
4. **Michalove, S. (2026a).** *The Poet's Guide to the Blandness Trap: Lexical Steering & Subspace Activation in Dense and Mixture-of-Experts (MoE) LLMs* (LEX Prompting Paper I).
5. **Michalove, S. (2026b).** *Escaping the Second-Order Blandness Trap: Avoiding Large Ordinal Defects in LEX Prompting* (LEX Prompting Paper II).
6. **Michalove, S. (2026d).** *The Poet's Guide to High-Entropy Prompt Engineering: Syntagmatic Adjacency Invariance, Signal-Density Compaction, Bare-Metal Energy Economics, and Publish/Subscribe Governance Across 1,035 Production AI Prompts.* CERN Zenodo [`doi:10.5281/zenodo.25726812`](https://doi.org/10.5281/zenodo.25726812).
7. **Michalove, S. (2026e).** *LEX Prompting Teaching Guide & Lab Report: Causal Energy Physics, KV-Cache Boundaries & Empirical Benchmarking Across 27,151 Bare-Metal Trials (V3 + V4).* [`2026-12-28_10k_overnight_multi_silicon_soak.md`](../labnotes/2026-12-28_10k_overnight_multi_silicon_soak.md).
8. **NVIDIA Corporation (2025).** *NVIDIA Management Library (NVML) API Reference Guide — Power & Telemetry Sampling.*
9. **Samsi, S., Zhao, D., McDonald, J., Li, B., Michaleas, A., Jones, M., Bergeron, W., Kepner, J., Tiwari, D., & Gadepally, V. (2023).** *From Words to Watts: Benchmarking the Energy Costs of Large Language Model Inference.* IEEE HPEC 2023, 1–9. [`doi:10.1109/HPEC58863.2023.10363447`](https://doi.org/10.1109/HPEC58863.2023.10363447).
10. **Stojkovic, J., Zhang, C., Goiri, I., Torrellas, J., & Choukse, E. (2025).** *DynamoLLM: Designing LLM Inference Clusters for Performance and Energy Efficiency.* IEEE HPCA 2025, 1348–1362.
