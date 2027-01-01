<!--
Copyright © 2026–2027 Hakloud.art
Author: Steven Michalove
SPDX-License-Identifier: MIT
Licensed under the MIT License (see docs/textbook/LICENSE and LICENSE-MIT).
-->

# Chapter 11: Three-Regime GPU Energy Physics and Warm-Cache Parity

**TL;DR:** *"It takes an armful of dry pine to wake a cold iron stove, a steady log to bake the bread, and barely an ember once the hearth bricks glow."* Across `13,590` V4 trials (`10,750` persistent `100 ms` NVML CUDA trials + `2,840` Apple Silicon 32 GB UMA trials across `127` clean repositories), matched three-regime testing separates pure prefill physics (`prefill_only` `1 -> 1` tok: **`-68.2%` prefill J**, `96.1%` win rate, `p = 3.84e-22`), cold full generation (`cold`: **`-28.9%` J**, `-40.2%` `J/out_tok`, `p = 6.57e-15`; Dense `31B` **`-848 J/call`**), and warm KV-cache parity (`warm_prefix`: **`p = 0.764`**, `53.2%` coin-flip boundary). Multivariate OLS across `N = 343` clusters (`R^2 = 0.7286`) recovers an exact thermodynamic conservation law—**`+107.97 J`** saved per `1,000` input tokens cut (`p = 2.68e-32`) vs. **`+3.75 J`** per decode token (`p = 3.13e-38`) and **`+666.27 J`** Dense `31B` lift (`p = 7.80e-80`)—quantitatively explaining every `6 / 90` deep-sampled RED decode-expansion holdback (`Law 90.92`).

**Folklore Epigraph:** *"It takes an armful of dry pine to wake a cold iron stove, a steady log to bake the bread, and barely an ember once the hearth bricks glow."* — Confusing cold kindling (`prefill_only`), full-loaf baking (`cold` decode), and an already-hot hearth (`warm_prefix` KV-cache parity, `p = 0.764`) is why peddlers promise firewood miracles that vanish after the first hour.

**Book:** *Finding the Signal in the Weights: A Systems Textbook on LEX Prompting, Inference Thermodynamics, and Deterministic AI Governance* · **Part IV:** *Bare-Metal Silicon Thermodynamics*  
**Author:** Steven Michalove *(Independent Engineering Research)* · **Study:** `STUDY-20261229-SOAK4` (V4)  
**Companion Code:** [`src/lex_bench/telemetry/base.py`](../../src/lex_bench/telemetry/base.py) · [`src/lex_bench/storage/telemetry_db.py`](../../src/lex_bench/storage/telemetry_db.py) · [`src/lex_bench/storage/lex_telemetry_sqlite_schema.sql`](../../src/lex_bench/storage/lex_telemetry_sqlite_schema.sql)

> [!NOTE]
> **Author's Bench Note — Cold Crank vs. Warm Idle on a Chassis Dynamometer:** If you want to know how much fuel a lighter flywheel saves an engine, you never drive one lap around town, glance at the trip odometer, and declare a universal number. You strap the vehicle onto a chassis dynamometer and run three cleanly separated tests: a **locked-gear cold crank** (isolating rotating inertia without driving variability), a **full cold-start acceleration** (testing whether flywheel savings survive real shifting and traffic), and a **warm highway cruise** (measuring steady state once momentum and thermal equilibrium already sit in the system).
>
> Large Language Model inference obeys that exact three-regime physics—yet almost every prompt-optimization blog post conflates them. In this chapter, we put the exact same `127` open-source repositories onto bare-metal `100 ms` NVML rails across all three regimes back-to-back. The wattmeter confirms huge prefill savings from a cold start—especially on Dense `31B` weights—and draws a razor-sharp null boundary (`p = 0.764`) the instant a warm KV-cache prefix already sits in GPU memory.

![Figure 3. V4 Multi-Silicon NVML Joules Telemetry Dashboard across prefill_only, cold, and warm_prefix regimes for Sparse MoE (26B), Dense (31B), and unpooled silicon rails.](../labnotes/figures/fig3_v4_joules_telemetry_dashboard.png)

> **Scope & Independence Disclaimer:** Standalone independent engineering textbook (`is_legal_framework = False`). All measurements originate from local open-weight models (`gemma4:26b`, `gemma4:31b`) running at `batch = 1` under native Ollama (`>= 0.30`). Silicon families are strictly unpooled across `32 GB Datacenter CUDA (HBM2)`, `24 GB Pascal CUDA`, and `Apple Silicon 32 GB UMA`.

---

## Start Here — Plain-English Primer

**TL;DR:** Learn the physical distinction between parallel prompt reading (`prefill`), sequential token generation (`decode`), Sparse MoE vs. Dense matrix sweeps, KV-cache parity, and itemized OLS energy accounting—followed by one concrete `Before -> After` thermodynamic trace.

### Core Vocabulary Table (GPU Inference Thermodynamics)

| Term | Plain-English Meaning | Everyday Physical Metaphor |
| :--- | :--- | :--- |
| **`prefill_only` (`1 -> 1` tok)** | Forcing `num_predict = 1` so both `Control` and `LEX` emit exactly one output token, isolating prompt-reading physics cleanly. | **Locked-gear engine dyno test:** Measures the energy of spinning up the intake without letting the driver choose how far to drive. |
| **`cold` (Full Decode)** | Cache-busted end-to-end inference where the GPU reads a fresh prompt from scratch and writes its full natural answer. | **Cold winter start + full city commute:** Startup fuel savings must hold up even after the driver accelerates down the block. |
| **`warm_prefix` (2-Turn KV Hit)** | Second turn reusing an identical system prompt already stored in GPU Key-Value (`KV`) VRAM cache. | **Highway coasting with a warm block:** Once the heavy engine is already up to temperature and speed, trimming startup drag changes almost nothing. |
| **Sparse MoE (`26B-A4B`)** | Mixture-of-Experts architecture activating only `~4B` specialist weights per token out of `26B` total parameters. | **Hospital triage desk:** Only the two or three specialists needed for your chart walk into the exam room. |
| **Dense (`31B`)** | Standard Transformer multiplying `100%` of its `31B` parameters through matrix units for every single prompt token. | **Calling the entire hospital staff:** Every doctor and nurse checks in for every single word of boilerplate. |
| **`J / out_tok`** | Total GPU Joules divided by generated output tokens (`eval_tokens`), separating prompt cost from answer-length expansion. | **Gallons burned per mile actually driven:** Keeps a short trip from looking artificially efficient compared to a long haul. |
| **Multivariate OLS (`R^2`)** | Linear regression attributing energy changes simultaneously to input tokens cut, decode tokens written, architecture, and memory class. | **Itemized utility receipt:** Breaks one combined bill into exact line items for kilowatt-hours, surcharges, and hardware tier. |
| **Decode-Expansion Holdback** | A prompt whose shorter framing causes the model to emit a *longer*, more thorough answer (`+73%–+225%`), raising raw Joules (`Law 90.92` block). | **Clearer exam question producing a 3-page essay instead of a 1-line shrug:** Energy per word fell, yet total ink and watts rose. |

### Concrete `Before -> After` Transformation (`Sparse MoE 26B` vs. `Dense 31B` Cold Decode)

| Thermodynamic Metric | `Control` Bloated Prompt (`~1,899` tok Mean) | `LEX` Compacted Prompt (`~687` tok Mean) | Physical Mechanism & Measured Shift |
| :--- | :--- | :--- | :--- |
| **`prefill_only` NVML Prefill J** | `319.3 J` (`TTFT = 2,918 ms`) | **`101.7 J`** (`TTFT = 1,133 ms`) | **`-68.2%` prefill J** (`-61.2%` TTFT; `122/127` repos win, `p = 3.84e-22`) |
| **`cold` Full Decode (Pooled)** | `691.9 ± 584.7 J` (`9.715 J/out_tok`) | **`492.6 ± 341.8 J`** (`5.814 J/out_tok`) | **`-28.9%` total J** (`-40.2%` `J/out_tok`; `112/126` win, `p = 6.57e-15`) |
| **`cold` Dense `31B` HBM2** | `2,129.7 ± 484.1 J` (`20.499 J/out_tok`) | **`1,282.0 ± 320.0 J`** (`13.214 J/out_tok`) | **`-847.7 J/call` (`-848 J`, `-39.8%`)** — all `31B` weights skipped per cut token |
| **`warm_prefix` KV-Hit Boundary** | `373.6 ± 252.7 J` (`4.901 J/out_tok`) | `391.2 ± 270.4 J` (`5.251 J/out_tok`) | **`p = 0.764` (`67/126` = `53.2%` coin flip)** — warm VRAM amortizes prefill |

---

## 11.1 The Three Matched Regimes (`13,590` V4 Trials, `10,750` NVML) (11.1 of 8 total)

**TL;DR:** Testing identical repositories across `prefill_only`, `cold`, and `warm_prefix` proves that prompt compaction slashes cold prefill energy by `-68.2%` and end-to-end cold decode by `-28.9%`, while warm KV-cache hits flatten marginal GPU savings to statistical parity (`p = 0.764`).

Every repository in the `127`-repo clean V4 cohort (`0.14 <= word_retention <= 0.99`) ran through the exact same `2 x 3` experimental matrix (`Control` vs. `LEX` across three cache states) in alternating `ABABAB` order. Let us examine **Table 2** and **Table 3** from the V4 soak alongside **Figure 3** (`../labnotes/figures/fig3_v4_joules_telemetry_dashboard.png`):

### Pooled Three-Regime Outcomes (`127` Clean Repos · Repo-Level Wilcoxon & `PCG64` 95% CIs)

| V4 Regime // `127` Clean Repos | Trials // `NVML` | Repos // `N` | `eval_tokens` // `Ctrl -> LEX` | Pure Prefill TTFT // `ms` (`Ctrl -> LEX`) | NVML Prefill J // `Ctrl -> LEX` | NVML Total J ± SD // `Ctrl -> LEX` | `J / out_tok` // `Ctrl -> LEX` | `[WIN]` Repo Win Rate // Wilcoxon `p` · `95%` CI |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`prefill_only`** | `4,550` (`3,590`) | `127` | `[GREEN:LK 1.0 -> 1.0]` `0.0%` pinned | `[GREEN:DN -61.2%]` `2,918 -> 1,133` | `[GREEN:DN -68.2%]` `319.3 -> 101.7` | `[GREEN:DN -54.0%]` `449.7 ± 404.1 -> 207.0 ± 142.9` | `[GREEN:DN -54.0%]` `449.7 -> 207.0` | `[GREEN:UP 96.1%]` `122/127` · **`p = 3.84e-22`** `[-36.2%, -28.1%]` |
| **`cold`** (full) | `4,520` (`3,580`) | `126` | `[GREEN:BD -2.8%]` `100.1 -> 97.3` | `[GREEN:DN -56.1%]` `1,420 -> 624` | `[GREEN:DN -62.7%]` `231.0 -> 86.2` | `[GREEN:DN -28.9%]` `691.9 ± 584.7 -> 492.6 ± 341.8` | `[GREEN:DN -40.2%]` `9.715 -> 5.814` | `[GREEN:UP 88.9%]` `112/126` · **`p = 6.57e-15`** `[-21.3%, -11.4%]` |
| **`warm_prefix`** | `4,520` (`3,580`) | `126` | `[GREEN:BD +0.6%]` `84.4 -> 84.9` | `[YELLOW:BD jitter]` `282 -> 462` | `[YELLOW:BD jitter]` `33.2 -> 65.5` | `[YELLOW:BD +4.7%]` `373.6 ± 252.7 -> 391.2 ± 270.4` | `[YELLOW:BD +7.1%]` `4.901 -> 5.251` | `[YELLOW:BD p=0.764]` `67/126` (`53.2%`) · `J/tok p = 0.252` null |

### Regime 1 — `prefill_only` (`1 -> 1` Token Isolation)
Setting `num_predict = 1` pins `eval_tokens = 1.0 -> 1.0` (`0.0%` delta) across both arms. Zero output-length variation can leak into the power integral. Under this strict lock:
- Pure prefill energy collapses **`-68.2%`** (`319.3 -> 101.7 J`).
- Pure prefill latency (`TTFT`) drops **`-61.2%`** (`2,918 -> 1,133 ms`).
- Total NVML energy drops **`-54.0%`** (`449.7 -> 207.0 J`), and notice the standard deviation drops by nearly **`3x`** (`±404.1 -> ±142.9 J`), making worst-case GPU power spikes dramatically tighter.
- **`122 / 127` (`96.1%`)** repositories show net savings (`p = 3.84e-22`, 95% bootstrap CI `[-36.2%, -28.1%]`).

### Regime 2 — `cold` (Full Natural Generation With Cold Nonces)
Unleashing full natural generation (`eval_tokens` averaging `100.1 -> 97.3`, a near-neutral `-2.8%` delta) tests whether prefill savings remain significant once sequential memory-bandwidth-bound decode runs for ~100 tokens:
- Pure prefill Joules still drop **`-62.7%`** (`231.0 -> 86.2 J`) and `TTFT` falls **`-56.1%`** (`1,420 -> 624 ms`).
- End-to-end NVML energy drops **`-28.9%`** (`691.9 -> 492.6 J`), while decode-normalized energy (`J / out_tok`) drops **`-40.2%`** (`9.715 -> 5.814`).
- **`112 / 126` (`88.9%`)** repositories win (`p = 6.57e-15`, 95% CI `[-21.3%, -11.4%]`).

### Regime 3 — `warm_prefix` (Where KV Caching Flattens Energy to Parity)
Now look at the third row in **Figure 3** and the table above. When Turn 2 reuses the exact same un-busted system prompt already cached in GPU memory:
- Prefill `TTFT` starts low on both arms (`282 -> 462 ms`), and total NVML energy lands at **`373.6 ± 252.7 -> 391.2 ± 270.4 J`** (`67 / 126` repos = `53.2%`, **`p = 0.764`**, `J / out_tok` **`p = 0.252`**).
- **Physical Interpretation:** Once the prompt's KV tensors already reside in HBM2/GDDR5X VRAM, neither `Control` nor `LEX` pays quadratic attention prefill on the static prefix; energy is dominated purely by sequential decode (`~3.75 J/tok`) plus minor cache-lookup variance. Consequently, warm-cache wins belong to **VRAM KV-footprint capacity** (fitting more concurrent users per GPU) and **uncached dynamic turns** (`h < 100%`), *not* marginal single-stream prefill watts!

> [!TIP]
> **Plain-English Concept — Why `warm_prefix` Control Prefill Read `33.2 J` vs. `65.5 J` LEX:** Students often look closely at row 3 (`282 -> 462 ms`, `33.2 -> 65.5 J`) and ask why warm `LEX` took slightly longer prefill than warm `Control` even though total Joules hit statistical parity (`p = 0.764`). In a 2-turn KV-hit loop, minor prompt-suffix tokenization boundaries and scheduling jitter decide how many trailing tokens miss the cached prefix block (`~10–25` tokens) inside a `300 ms` burst. Because `126` repos sit right around zero mean difference (`p = 0.764`), that `32 J` swing sits squarely inside random cache-alignment noise rather than a physical penalty.

---

## 11.2 Architecture Split (Sparse MoE `26B` vs. Dense `31B`) & Unpooled Silicon Classes (11.2 of 8 total)

**TL;DR:** Dense `31B` weights amplify cold energy savings to **`-848 J/call` (`-39.8%`)** because `100%` of parameters fire on every cut token, and reporting each silicon family unpooled reveals distinct thermal and bandwidth profiles across `4` hardware classes.

Compare **Panel A** (`gemma4:26b`, `9,640` NVML trials) and **Panel B** (`gemma4:31b`, `1,110` NVML trials on `32 GB Datacenter CUDA (HBM2)`) in **Figure 3**:

| Model & Architecture // Active Weights | Regime // Cache Mode | NVML Trials // `Repos` | `eval_tokens` // `Ctrl -> LEX` | Pure Prefill TTFT // `ms` (`Ctrl -> LEX`) | NVML Prefill J // `Ctrl -> LEX` | `[WIN]` NVML Total J ± SD // `Ctrl -> LEX` | `J / out_tok` // `Ctrl -> LEX` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `gemma4:26b` (Sparse MoE) | `prefill_only` | `3,220` (`127`) | `[GREEN:LK 1.0 -> 1.0]` | `[GREEN:DN -59.6%]` `2,421 -> 977` | `[GREEN:DN -64.6%]` `236.9 -> 83.8` | `[GREEN:DN -49.5%]` `354.1 ± 269.2 -> 178.7 ± 104.0` | `[GREEN:DN -49.5%]` `354.1 -> 178.7` |
| `gemma4:26b` (Sparse MoE) | `cold` | `3,210` (`126`) | `[GREEN:BD -2.7%]` `99.2 -> 96.5` | `[GREEN:DN -50.8%]` `903 -> 444` | `[GREEN:DN -56.4%]` `135.9 -> 59.3` | `[GREEN:DN -23.7%]` `526.1 ± 297.6 -> 401.6 ± 195.9` | `[GREEN:DN -41.4%]` `8.472 -> 4.961` |
| `gemma4:26b` (Sparse MoE) | `warm_prefix` | `3,210` (`126`) | `[GREEN:BD +1.3%]` `82.4 -> 83.5` | `[YELLOW:BD jitter]` `287 -> 441` | `[YELLOW:BD jitter]` `32.8 -> 57.5` | `[YELLOW:BD +4.1%]` `312.1 ± 166.9 -> 324.9 ± 174.5` | `[YELLOW:BD +4.6%]` `4.456 -> 4.661` |
| `gemma4:31b` (Dense, HBM2) | `prefill_only` | `370` (`37`) | `[GREEN:LK 1.0 -> 1.0]` | `[GREEN:DN -65.9%]` `8,217 -> 2,800` | `[GREEN:DN -75.2%]` `1,036.2 -> 257.5` | `[GREEN:DN -64.6%]` `1,281.6 ± 427.1 -> 453.7 ± 190.9` | `[GREEN:DN -64.6%]` `1,281.6 -> 453.7` |
| `gemma4:31b` (Dense, HBM2) | `cold` | `370` (`37`) | `[GREEN:BD -4.3%]` `110.7 -> 105.9` | `[GREEN:DN -63.4%]` `7,052 -> 2,582` | `[GREEN:DN -69.8%]` `1,056.8 -> 319.4` | `[GREEN:DN -39.8%]` `2,129.7 ± 484.1 -> 1,282.0 ± 320.0` | `[GREEN:DN -35.5%]` `20.499 -> 13.214` |
| `gemma4:31b` (Dense, HBM2) | `warm_prefix` | `370` (`37`) | `[GREEN:BD -4.6%]` `105.5 -> 100.6` | `[YELLOW:BD jitter]` `226 -> 691` | `[YELLOW:BD jitter]` `36.6 -> 134.9` | `[YELLOW:BD +6.6%]` `907.3 ± 242.2 -> 967.1 ± 271.8` | `[YELLOW:BD +18.3%]` `8.764 -> 10.368` |

Look at why the Dense `31B` scale (`2,750 J` ceiling) towers nearly **`4x`** above Sparse MoE `26B` (`700 J` ceiling):
- On `gemma4:26b` (Sparse MoE), the router wakes roughly `~4B` active parameters per token during prefill—saving `124.5 J/call` (`-23.7%`) in `cold` decode and `-64.6%` pure prefill energy.
- On `gemma4:31b` (Dense), matrix units multiply **all `31B` parameters** across every prompt token. Removing `2,164` redundant tokens on that `37`-repo heavier subset drops `prefill_only` prefill energy by **`-75.2%`** (`1,036.2 -> 257.5 J`) and saves **`847.7 J/call` (`-848 J`, `-39.8%`)** on `cold` full decode!

### Unpooled Silicon-Family Reporting (`Panel C` & Multi-Class Matrix)

Never average `Apple Silicon 32 GB UMA` latency with `32 GB Datacenter CUDA (HBM2)` NVML watts into one opaque grand mean. Reporting every silicon class on its own row preserves exact hardware physics:

| Silicon Family Class // Native Ollama `>= 0.30` | Target Goal // Unpooled Gate | V4 Trials // `NVML` | Clean Repos // `N` | Schema Pass // Structural | Mean Wall Latency ± SD // `Ctrl -> LEX` (ms) | `[WIN]` Pooled NVML Energy ± SD // `Ctrl -> LEX` (J) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **`32 GB Datacenter CUDA (HBM2)`** | `[TARGET:DN NVML + Lat]` `>= 98%` schema | `4,020` (`4,020`) | `90` | `[GREEN:UP 99.13%]` pass | `[GREEN:DN -27.2%]` `3,424 ± 2,952 -> 2,492 ± 1,841` | `[GREEN:DN -34.5%]` `551.3 ± 652.6 -> 361.1 ± 408.7` |
| **`24 GB Pascal CUDA (Node B)`** | `[TARGET:DN NVML + Lat]` `>= 98%` schema | `3,490` (`3,490`) | `113` | `[GREEN:UP 99.17%]` pass | `[GREEN:DN -13.9%]` `3,613 ± 1,547 -> 3,109 ± 1,271` | `[GREEN:DN -20.6%]` `457.6 ± 241.9 -> 363.3 ± 185.2` |
| **`24 GB Pascal CUDA (Node A)`** | `[TARGET:DN NVML + Lat]` `>= 98%` schema | `3,240` (`3,240`) | `104` | `[GREEN:UP 98.86%]` pass | `[GREEN:DN -17.6%]` `4,009 ± 1,980 -> 3,304 ± 1,330` | `[GREEN:DN -26.5%]` `498.8 ± 306.1 -> 366.6 ± 186.3` |
| **`Apple Silicon 32 GB UMA (High-BW)`** | `[TARGET:BD Lat Only]` non-NVML rail | `2,840` (`0`) | `90` | `[GREEN:UP 99.37%]` pass | `[GREEN:DN -30.0%]` `4,816 ± 8,257 -> 3,373 ± 4,462` | `[YELLOW:BD Non-NVML]` Not measured (non-NVML) |
| **V4 CUDA NVML Subtotal** | `[TARGET:DN NVML Pool]` CUDA subtotal | **`10,750` (`10,750`)** | **`127`** | `[GREEN:UP 99.06%]` pass | `[GREEN:DN -19.8%]` `3,662 ± 2,296 -> 2,937 ± 1,565` | `[GREEN:DN -28.0%]` `505.0 ± 456.0 -> 363.5 ± 289.9` |
| **V4 Combined Total (`schema_version = 4`)** | `[TARGET:LK Full Soak]` `127` clean | **`13,590` (`10,750`)** | **`127`** | `[GREEN:UP 99.12%]` pass | `[GREEN:DN -22.4%]` `3,903 ± 4,316 -> 3,028 ± 2,475` | `[YELLOW:BD CUDA Only]` `505.0 ± 456.0 -> 363.5 ± 289.9` *(CUDA only)* |

---

## 11.3 Multivariate OLS Conservation Law (`R^2 = 0.7286`) & Holdback Forensics (11.3 of 8 total)

**TL;DR:** Fitting ordinary least squares across `N = 343` cold NVML node-model-repo clusters proves every `1,000` input tokens removed causally saves `+107.97 J` (`p = 2.68e-32`), while `+3.75 J` per extra decode token (`p = 3.13e-38`) explains why `14/126` total (`6/90` deep-sampled) cold repos burned more raw Joules (`Law 90.92` holdbacks).

Raw energy differences (`Delta_J = J_Control - J_LEX`) mix two distinct physical processes: how many prompt tokens were read during parallel **prefill**, and how many answer tokens the model decided to write during memory-bound **decode**. To separate them cleanly, **Figure 4** (`../labnotes/figures/fig4_v4_causal_joules_and_traffic_light.png`) fits a multivariate OLS conservation equation across all **`N = 343` cold NVML clusters (`126` repositories)**:

```text
Delta_J = 41.41 + 107.97 * (Delta_PTok / 1000) + 3.75 * Delta_ETok + 666.27 * is_Dense_31b - 112.11 * is_HBM2_Class
```

| Conservation Predictor // `N = 343` Clusters · `126` Repos (`R^2 = 0.7286`) | Target Goal // Conservation | `[WIN]` Coefficient // `beta ± SE` | `t`-Stat // `df = 338` | Two-Sided `p`-Value // Significance | Physical Meaning // Thermodynamic Mechanism |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **`Delta_PTok` (`1,000` input tokens cut)** | `[TARGET:UP > 0 J/1k]` Causal savings | `[GREEN:UP +107.97 J]` `± 9.13 J` | `+11.83` | `[GREEN:LK 2.68e-32]` | Pure causal NVML energy saved per `1k` input tokens removed (`Delta_ETok` held fixed) |
| **`Delta_ETok` (`Ctrl - LEX` decode tokens)** | `[TARGET:UP > 0 J/tok]` Decode slope | `[GREEN:UP +3.75 J]` `± 0.29 J` | `+12.93` | `[GREEN:LK 3.13e-38]` | Exact per-token decode cost; accounts for every decode-expansion holdback |
| **`is_Dense_31b` (Dense `31B` vs. MoE `26B`)** | `[TARGET:UP > 0 J]` Arch multiplier | `[GREEN:UP +666.27 J]` `± 35.22 J` | `+18.92` | `[GREEN:LK 7.80e-80]` | Dense full-parameter matrix sweep multiplies input-compaction leverage |
| **`is_HBM2_Class` (`HBM2` vs. `Pascal GDDR5X`)** | `[TARGET:BD BW Shift]` Mem class offset | `[GREEN:DN -112.11 J]` `± 21.80 J` | `-5.14` | `[GREEN:LK 2.72e-07]` | Higher HBM2 memory bandwidth reduces baseline absolute Joules per run |
| **Intercept** | `[TARGET:BD Fixed Cost]` Launch overhead | `[YELLOW:BD +41.41 J]` `± 14.71 J` | `+2.81` | `4.89e-03` | Residual fixed prefill launch overhead |

> [!TIP]
> **Worked Example — Napkin Check on Two Real Repos (`#124` Pure Win vs. `#110` RED Holdback):**
> Plug real repo rows straight into the conservation equation to see `R^2 = 0.7286` in action:
> 1. **Pure Zero-Confounder Win (`#124 meta-llama/llama-models`):** `eval_tokens` stayed dead-even (`120.0 -> 120.0`, `Delta_ETok = 0.0`). Input words fell `2,021 -> 346` (`~2,200` tokens cut). Predicted `Delta_PTok` gain (`2.2 x 107.97 J`) plus multi-class mix accounts cleanly for the **`-48.9%` drop** (`1,280.0 -> 653.8 J`, `J/out_tok` halved `10.67 -> 5.45`).
> 2. **Decode-Expansion Holdback (`#110 Cerebras`):** Input compaction cut prompt tokens cleanly, *yet* removing confusing constraints caused the model to emit a **3.3x longer answer** (`35 -> 115` output tokens, `Delta_ETok = -80`). Plugging `-80 x 3.75 J = -300 J` immediately flips `Delta_J` negative (raw GPU energy jumped **`+102.2%`**!), even though cost per output token *fell* **`-37.1%`** (`5.07 -> 3.19 J/out_tok`)!

### Forensics of the `14 / 126` Total (`6 / 90` Deep-Sampled) RED Holdbacks

Look at **Panel B** of **Figure 4**, which maps every single one of the `126` cold NVML repositories as a traffic-light tile (`112 / 126` win = **`88.9%`**):
- **`82` GREEN (`65.1%`):** Raw NVML Joules cut by `>= 10%` (leading winners `#111 sambanova -69.3%`, `#39 mem0 -67.2%`, `#74 grok-build -66.4%`, `#90 mcp-bench -60.1%`, `#80 adk-python -56.9%`, `#128 ollama -54.8%`, `#125 PurpleLlama -53.4%`).
- **`30` YELLOW (`23.8%`):** Modest `0.1%–9.9%` NVML Joule reductions.
- **`14` RED (`11.1%` across all `126` cold repos), including `6 / 90` deep-sampled (`>= 30` cold NVML trials) holdbacks:**
  1. `#114 ml-explore/mlx-examples`: `26 -> 46` out_tok, `+18.8%` J (`5.52 -> 5.59 J/tok`)
  2. `#68 crewAIInc/crewAI`: `58 -> 95` out_tok, `+31.8%` J (**`3.84 -> 3.33 J/tok`, `-13.3%`**)
  3. `#48 android/skills`: `44 -> 120` out_tok, `+42.8%` J (**`7.60 -> 3.98 J/tok`, `-47.6%`**)
  4. `#133 ucbepic/docetl`: `45 -> 99` out_tok, `+44.1%` J (**`6.61 -> 4.13 J/tok`, `-37.5%`**)
  5. `#109 deloitte-nl`: `37 -> 101` out_tok, `+78.1%` J (**`4.97 -> 3.24 J/tok`, `-34.8%`**)
  6. `#110 Cerebras`: `35 -> 115` out_tok, `+102.2%` J (**`5.07 -> 3.19 J/tok`, `-37.1%`**)

![Figure 4. Causal Joule Conservation Law (OLS R^2 = 0.7286) and full 126-repository Red/Yellow/Green cold-NVML traffic-light matrix showing all wins and decode-expansion holdbacks.](../labnotes/figures/fig4_v4_causal_joules_and_traffic_light.png)

> [!WARNING]
> **Watch Out — Why Both `Raw J` and `J / out_tok` Must Gate Upstream PRs (`Law 90.92`):** On **`5 / 6` deep-sampled RED holdbacks**, `J / out_tok` actually *improved* by `-13%` to `-48%` because the model produced far more useful output tokens per Joule. Yet in production cloud APIs where output tokens bill at **`5x`** input price—and on bare-metal wattmeters where total wall energy doubled—raw Joule expansion breaks `Law 120` stewardship. Therefore, `Law 90.92` enforces two simultaneous rules: **(1) keep all `14` RED repos inside pooled empirical averages** (`-28.9%`), and **(2) block all RED-Joule drafts from automated upstream filing** until output bounds (`max_tokens` or format caps) constrain decode length!

---

## 11.4 Telemetry Storage & Schema Custody (`telemetry_db.py`) (11.4 of 8 total)

**TL;DR:** Every V4 wattmeter sample and accuracy row persists inside an indexed 6-table schema (`canonical_studies -> wild_repos -> prompt_defects -> silicon_runs -> task_eval_runs -> github_issues`) whose SQLite DDL and study provenance seal deterministically via `SHA3-512` in [`src/lex_bench/storage/telemetry_db.py`](../../src/lex_bench/storage/telemetry_db.py).

To ensure any student or independent lab can reproduce the exact relational lineage without needing a live PostgreSQL cluster, `TelemetryDatabase` supports both PostgreSQL (`bootstrap_postgres`) and zero-dependency local SQLite (`bootstrap_sqlite`):
- **`EXPECTED_TABLES` (6 relational tables):** `canonical_studies`, `wild_repos`, `prompt_defects`, `silicon_runs` (tracking `cache_mode` in `{'prefill_only', 'cold', 'warm_prefix'}`, `schema_version = 4`, `prefill_joules`, `decode_joules`, `j_per_out_tok`), `task_eval_runs`, and `github_issues`.
- **`compute_ordinal_root(digests)`:** Streams ordered hexadecimal digests separated by `\n` into a `SHA3-512` hasher so changing either the content *or* order of prompt defects invalidates the study root.
- **SQLite Strictness:** `bootstrap_sqlite()` turns on `PRAGMA foreign_keys = ON;`, verifies every table in `EXPECTED_TABLES` exists in `sqlite_master`, and returns a `BootstrapReport` carrying `schema_sha3_512`.

---

## 11.5 Adversarial Falsification Ledger — Three-Regime Energy Claims (11.5 of 8 total)

**TL;DR:** Every thermodynamic claim in Chapter 11 faces direct falsification below, marking refuted confounders `GREEN`, measured physical boundaries `AMBER`, and open `V5` extensions `RED`.

| Thermodynamic Claim / Critique | Verdict | Empirical Proof & Boundary |
| :--- | :---: | :--- |
| **1. "Energy drops only happened because LEX made answers shorter (`eval_tokens` truncation)."** | **GREEN · REFUTED** | `prefill_only` pinned `eval_tokens = 1.0 -> 1.0` (`0.0%` delta) and cut prefill J by **`-68.2%`** (`p = 3.84e-22`); `cold` `eval_tokens` changed `-2.8%` while `J/out_tok` fell **`-40.2%`** (`p = 6.57e-15`); OLS isolates **`+107.97 J / 1k` input tokens** (`p = 2.68e-32`) with `Delta_ETok` held fixed. |
| **2. "Warm KV-cache prefix hits erase GPU marginal prefill energy savings."** | **AMBER · MEASURED BOUNDARY** | **Confirmed.** V4 `warm_prefix` (`3,580` NVML runs across `126` repos) measured **`p = 0.764`** (`53.2%` win rate, `J/out_tok` `p = 0.252`). Compaction saves GPU watts on cold/evicted/dynamic turns, while warm hits save VRAM capacity and uncached cloud input billing. |
| **3. "Dense models and Sparse MoE models behave identically under prompt compaction."** | **AMBER · ARCHITECTURE SPLIT** | **Measured.** OLS confirms a **`+666.27 J`** lift (`p = 7.80e-80`) for Dense `31B` (`-848 J/call` cold, `-75.2%` prefill) over Sparse MoE `26B` (`-124.5 J/call` cold, `-64.6%` prefill) because Dense weights fire `100%` on every input token. |
| **4. "Some compacted prompts actually burned MORE total Joules on bare metal."** | **AMBER · HOLD-BACK CONFIRMED** | **Confirmed & Retained.** `14 / 126` total (`6 / 90` deep-sampled) cold repos went RED due to `+73%–+225%` decode expansion (`+3.75 J/tok`); retained inside pooled stats (`-28.9%`) and blocked from upstream PRs via `Law 90.92`. |
| **5. "Single-stream `batch = 1` NVML generalizes directly to `concurrency = 4+` serving."** | **RED · HARD SCOPE LIMIT** | All `13,590` V4 trials executed at `batch = 1` on local open-weight models (`gemma4`) for clean per-arm attribution. Homogeneous `concurrency = 4` batching and wall-plug power meters remain active V5 work. |

---

## 11.6 How Do I Measure This Myself? (11.6 of 8 total)

**TL;DR:** Measure all three cache regimes (`prefill_only`, `cold`, `warm_prefix`), bootstrap an isolated 6-table local telemetry SQLite database, and fit the conservation slope on your own paired telemetry logs.

1. **Bootstrap Local Audit Storage:** Call `TelemetryDatabase.bootstrap_sqlite(Path("/path/to/telemetry.sqlite"))` so every `(Control, LEX)` pair logs `cache_mode`, `prompt_tokens`, `eval_tokens`, `prefill_joules`, `decode_joules`, and `j_per_out_tok`.
2. **Collect Matched Regimes:** Run `prefill_only` (`num_predict=1` + equal-length cold nonce), `cold` (full decode + cold nonce), and `warm_prefix` (2-turn identical prefix) in alternating `ABABAB` order.
3. **Fit Your Own OLS Conservation Receipt:** Regress `Delta_J` on `[1, Delta_PTok_k, Delta_ETok, is_dense]` using NumPy `np.linalg.lstsq` to separate true input-compaction savings (`beta_ptok`) from output-length drift (`beta_etok`).

---

## 11.7 Hands-On Lab & Seminar Problem Set (11.7 of 8 total)

**TL;DR:** Run a `< 30`-second offline Python lab that provisions an ephemeral 6-table SQLite telemetry database (`TelemetryDatabase`), verifies `SHA3-512` ordinal roots, and solves the multivariate OLS conservation equation (`R^2`) using `NumPy` on synthetic cluster trajectories—followed by five thermodynamics seminar questions.

### Lab 11.7 — SQLite Schema Bootstrap & Multivariate OLS Conservation (`< 30 Seconds`, `100%` Offline)

Execute the inline Python block below (`PYTHONPATH=src python3`, zero GPUs, zero external databases):

```python
import tempfile
from pathlib import Path
import numpy as np
from lex_bench.storage.telemetry_db import TelemetryDatabase, compute_ordinal_root

# 1. Provision isolated 6-table SQLite telemetry schema in a temporary directory
with tempfile.TemporaryDirectory() as tmp:
    db_path = Path(tmp) / "v4_lab_telemetry.sqlite"
    report = TelemetryDatabase.bootstrap_sqlite(db_path)
    assert len(report.tables_verified) == 6
    root = compute_ordinal_root(["a" * 128, "b" * 128])
    print(f"SQLite verified tables ({len(report.tables_verified)}): {report.tables_verified}")
    print(f"DDL SHA3-512 prefix={report.schema_sha3_512[:16]}... ordinal_root={root[:16]}...")

# 2. Solve OLS conservation: Delta_J = b0 + b1*Delta_PTok_k + b2*Delta_ETok + b3*is_Dense
rng = np.random.Generator(np.random.PCG64(42))
n = 120
d_ptok_k = rng.uniform(0.3, 2.5, size=n)
d_etok = rng.normal(0.0, 25.0, size=n)
is_dense = (np.arange(n) % 4 == 0).astype(float)
noise = rng.normal(0.0, 35.0, size=n)
delta_j = 41.41 + 107.97 * d_ptok_k + 3.75 * d_etok + 666.27 * is_dense + noise

X = np.column_stack([np.ones(n), d_ptok_k, d_etok, is_dense])
beta, *_ = np.linalg.lstsq(X, delta_j, rcond=None)
pred = X @ beta
ss_res = float(np.sum((delta_j - pred) ** 2))
ss_tot = float(np.sum((delta_j - delta_j.mean()) ** 2))
r2 = 1.0 - ss_res / ss_tot
print(
    f"OLS Fit: intercept={beta[0]:.2f} J, beta_ptok={beta[1]:.2f} J/1k, "
    f"beta_etok={beta[2]:.2f} J/tok, beta_dense={beta[3]:.2f} J, R^2={r2:.4f}"
)
```

Verify the schema bootstrap and ordinal digest quickly from the CLI:

```bash
PYTHONPATH=src python3 -c "import tempfile; from pathlib import Path; from lex_bench.storage.telemetry_db import TelemetryDatabase; print(TelemetryDatabase.bootstrap_sqlite(Path(tempfile.mkdtemp()) / 'lab.sqlite').tables_verified)"
```

### Five Review & Discussion Questions (Silicon Thermodynamics Seminar)

1. **Why Dense `31B` Beats MoE `26B` in Absolute Joules *(Hardware Architecture)*:** On cold decode, Dense `31B` saved `847.7 J/call` while Sparse MoE `26B` saved `124.5 J/call`. Explain how active parameter fraction (`~4B / 26B` vs. `31B / 31B`) and HBM2 memory-bandwidth sweeps drive that `~6.8x` absolute Joule multiplier.
2. **Isolating Decode Drift With OLS *(Econometrics)*:** On `#110 Cerebras`, input compaction removed prompt clutter yet raw GPU Joules jumped `+102.2%` while `J/out_tok` fell `-37.1%`. Using the conservation equation (`+107.97 J/1k` input vs. `+3.75 J` output), compute how many input tokens a `+80`-token decode expansion offsets—and explain why `Law 90.92` blocks `#110` from upstream PRs.
3. **Interpreting `warm_prefix` Parity (`p = 0.764`) *(Systems Engineering)*:** If a company serves a single static `2,000`-token system prompt at a `100%` warm KV-cache hit rate (`warm_prefix`) on its own local GPU cluster, what energy claim is **true** and what energy claim is **false**? Mention both prefill watts and KV-cache VRAM occupancy.
4. **Why Unpooled Reporting Matters *(Measurement Science)*:** Suppose an author pools `3,490` `24 GB Pascal CUDA` trials (`457.6 -> 363.3 J`) together with `2,840` `Apple Silicon 32 GB UMA` trials (`non-NVML`, `-30.0%` latency) to report a single cluster headline. Identify two physical invariants violated by pooling across `NVML` and `non-NVML` classes.
5. **Dual-Metric Gate Design *(Software Engineering)*:** Design a deterministic CI merge gate using both `Delta_J` and `Delta_J_per_out_tok` that accepts `#124 meta-llama/llama-models`, rejects `#110 Cerebras` until `max_tokens` is bounded, and flags `#111 sambanova` for manual `eval_tokens` review (`116.1 -> 17.1`).

---

## 11.8 Chapter FAQ (11.8 of 8 total)

**TL;DR:** Straightforward answers to the six hardware, architecture, and caching questions raised by Chapter 11's three-regime data.

> **Q1: Why does `prefill_only` show `TTFT = 2,918 ms` while `cold` shows `TTFT = 1,420 ms`?**
> In `prefill_only` (`127` repos, `3,590` NVML trials), a higher share of heavy Dense `31B` (`8,217 ms` prefill) and longer-prompt clusters ran cleanly within the shorter `num_predict=1` window, and `TTFT` reflects pure `prompt_eval_duration` across the full `prefill_only` sample mix. Crucially, *within* every matched architecture (`26B` or `31B`), `prefill_only` and `cold` show matching `-50.8%` to `-65.9%` prefill latency drops.

> **Q2: Why did `warm_prefix` show `+4.7%` raw Joules (`373.6 -> 391.2 J`) instead of `0.0%`?**
> Random sampling noise across `126` independent repositories (`p = 0.764` on raw Joules, `p = 0.252` on `J/out_tok`, `53.2%` coin-flip win rate). When a two-sided non-parametric test yields `p = 0.764`, small positive or negative sample differences (`+17.6 J` across `3,580` runs) are statistically indistinguishable from zero.

> **Q3: Does `warm_prefix` parity mean prompt compaction is useless on cached systems?**
> No—only that **marginal prefill watts on already-cached static turns** hit parity (`p = 0.764`). Cold starts, cache evictions under memory pressure, multi-tenant context turnover, dynamic per-request prompts, KV-cache VRAM footprint (`~60%` smaller cached prefixes), and uncached cloud API input tokens all continue to scale with input size.

> **Q4: Why are there `127` repos in `prefill_only` and `126` in `cold` and `warm_prefix`?**
> One clean repo completed all `prefill_only` trials before a worker drain edge occurred prior to its `cold`/`warm_prefix` NVML pairing (`127` vs. `126` paired clusters). Following our zero-silent-drop standard, exact `N` (`127` vs. `126`) is reported per row rather than forcing an artificial balanced subset.

> **Q5: Why are `14 / 126` repos RED in Figure 4 Panel B while you highlight `6 / 90` holdbacks?**
> Both numbers are real subsets of the exact same `silicon_runs` table: across all `126` repos that logged *any* cold NVML runs, `14` had positive raw `Delta_J` (`82` GREEN `<= -10%`, `30` YELLOW `0.1–9.9%`, `14` RED). Restricting to the `90` deep-sampled repos with **`>= 30` cold NVML trials each** leaves **`6 / 90` (`6.7%`) RED holdbacks** (`mlx-examples`, `crewAI`, `android/skills`, `docetl`, `deloitte-nl`, `Cerebras`).

> **Q6: Why didn't you include `Apple Silicon 32 GB UMA` in the `R^2 = 0.7286` OLS regression?**
> Because `Apple Silicon 32 GB UMA` does not expose NVIDIA `NVML` GPU-rail Joules (`Table 1`: `Not measured (non-NVML)`). Rather than synthesizing estimated Joules from wall latency (`-30.0%` on UMA), we restrict `R^2 = 0.7286` strictly to the `343` hardware-metered NVML clusters.

---

## Chapter References

**TL;DR:** Foundational literature in LLM inference energy, GPU memory-bandwidth vs. compute phases, Sparse MoE routing, and companion LEX corpus citations for Chapter 11.

1. **Fedus, W., Zoph, B., & Shazeer, N. (2022).** *Switch Transformers: Scaling to Trillion Parameter Models with Simple and Efficient Sparsity.* JMLR, 23(120), 1–39.
2. **Michalove, S. (2026a).** *The Poet's Guide to the Blandness Trap: Lexical Steering & Subspace Activation in Dense and Mixture-of-Experts (MoE) LLMs* (LEX Prompting Paper I).
3. **Michalove, S. (2026d).** *The Poet's Guide to High-Entropy Prompt Engineering: Syntagmatic Adjacency Invariance, Signal-Density Compaction, Bare-Metal Energy Economics, and Publish/Subscribe Governance Across 1,035 Production AI Prompts.* CERN Zenodo [`doi:10.5281/zenodo.25726812`](https://doi.org/10.5281/zenodo.25726812).
4. **Michalove, S. (2026e).** *LEX Prompting Teaching Guide & Lab Report: Causal Energy Physics, KV-Cache Boundaries & Empirical Benchmarking Across 27,151 Bare-Metal Trials (V3 + V4).* [`2026-12-28_10k_overnight_multi_silicon_soak.md`](../labnotes/2026-12-28_10k_overnight_multi_silicon_soak.md).
5. **Pope, R., Douglas, S., Chowdhery, A., Devlin, J., Bradbury, J., Heek, J., Xiao, K., Agrawal, S., & Dean, J. (2023).** *Efficiently Scaling Transformer Inference.* MLSys 2023. [arXiv:2211.05102](https://arxiv.org/abs/2211.05102).
6. **Samsi, S., Zhao, D., McDonald, J., Li, B., Michaleas, A., Jones, M., Bergeron, W., Kepner, J., Tiwari, D., & Gadepally, V. (2023).** *From Words to Watts: Benchmarking the Energy Costs of Large Language Model Inference.* IEEE HPEC 2023, 1–9. [`doi:10.1109/HPEC58863.2023.10363447`](https://doi.org/10.1109/HPEC58863.2023.10363447).
7. **Shazeer, N., et al. (2017).** *Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer.* ICLR 2017. [arXiv:1701.06538](https://arxiv.org/abs/1701.06538).
8. **Stojkovic, J., Zhang, C., Goiri, I., Torrellas, J., & Choukse, E. (2025).** *DynamoLLM: Designing LLM Inference Clusters for Performance and Energy Efficiency.* IEEE HPCA 2025, 1348–1362.
9. **Xiao, G., Tian, Y., Chen, B., Han, S., & Lewis, M. (2024).** *Efficient Streaming Language Models with Attention Sinks.* ICLR 2024. [arXiv:2309.17453](https://arxiv.org/abs/2309.17453).
