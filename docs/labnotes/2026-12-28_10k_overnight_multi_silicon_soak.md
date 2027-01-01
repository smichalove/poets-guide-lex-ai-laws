<!--
Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
-->

# LEX Prompting Teaching Guide & Lab Report: Causal Energy Physics, KV-Cache Boundaries & Empirical Benchmarking (V3 + V4)

**Author:** Steven Michalove *(Independent Engineering Research)* · **Date:** `2026-12-30` *(Rev. `v7` Standalone Monograph — Held for Jan 2027 Zenodo DOI Minting)*  
**License:** `MIT OR Apache-2.0` (`© 2026`) · **Studies:** `STUDY-20261227-SOAK2` (V3), `STUDY-20261229-SOAK4` (V4)  
**Repository:** [`smichalove/poets-guide-lex-ai-laws`](https://github.com/smichalove/poets-guide-lex-ai-laws) · **Companion DOIs:** [`10.5281/zenodo.25726812`](https://doi.org/10.5281/zenodo.25726812) · [`10.5281/zenodo.25612406`](https://doi.org/10.5281/zenodo.25612406)

> **Author's Note:** For those of you who know my engineering craft, you already know I am a bit OCD about data and what it actually means. Mostly I start with a string of intuitions and go looking for hard proof. I have worked that way since building dipole antennas in middle school: you cut the wire, put it on the meter, and either it resonates or it does not. Hand-waving does not tune an antenna, and it does not move a GPU power rail either.
> This lab is built around that exact habit: can I go out on bare metal and find something that breaks my own hypothesis? Across `27,151` local trials, `14,416` hardware NVML wattmeter runs, and three rounds of hostile peer review, the core prefill physics did not break—though our measurements drew a sharp line right where warm KV caching flattens GPU energy savings to parity, and right where longer answers flip raw Joules positive. Time will tell whether the open-source maintainers who received our PRs and Issues agree with the patches (as of this writing, our first PR—`avibe-bot/avibe#6868`—just merged into upstream `main`).
> At the end of the day, this is about the data. I chose to write this paper as a teaching guide because learning in public—breaking every piece down clearly for someone who has never seen this before, misses and all—is exactly what I am doing.

**TL;DR:** Conversational boilerplate inside LLM system prompts burns measurable GPU electricity every time a model reads a fresh prompt from scratch—cutting pure prefill energy by **`-68.2%`** (`p = 3.84e-22`), cold full-decode energy by **`-28.9%`** (`-40.2%` per output token, `p = 6.57e-15`; Dense `31B` **`-848 J/call`**), and raising Sparse MoE `26B` task accuracy **`+16.7 pp`** (`75% -> 92%`) while saving **`-46.9%` Joules**. Just as importantly, warm KV-cache prefix hits converge to **statistical parity (`p = 0.764`)**, showing you *exactly* where prompt compaction saves real watts and where it does not.

![TL;DR Infographic. One-page visual map of the V3 + V4 multi-silicon study showing the problem-method-proof flow, relative GPU energy bars, causal energy receipt (+108 J per 1,000 input tokens cut), accuracy shift, and Red/Amber/Green applicability guide.](./figures/fig0_v4_tldr_infographic.png)

> **Scope, Nomenclature & Independence Disclaimer:** Standalone personal independent engineering research (`is_legal_framework = False`); not a vendor benchmark and not endorsed by any employer. References to internal project checklists (`Law 80.81` manual-consent gate, `Law 90.92` negative-result disclosure, `Law 120` power stewardship) denote **author-defined engineering heuristics**, not legal statutes or external standards. All hardware telemetry is strictly Silicon-Family-Only.

---

# Start Here — Plain-English Primer (If You Have Never Seen This Before)

**TL;DR:** Before looking at a single chart or p-value, take 90 seconds to learn the six physical building blocks behind every experiment in this paper—plus one real Before/After prompt rewrite so you can see exactly what we are changing.

If you have never measured an AI model on a hardware power meter—or never opened an agent's source code to see its system prompt—the jargon in AI papers can feel impenetrable. Everything in this teaching guide rests on six simple concepts:

| Term | Plain-English Meaning | Real-World Analogy |
| :--- | :--- | :--- |
| **System Prompt** | The hidden instruction manual prepended behind the scenes to *every* user call to an AI model (often 500–2,000 words of polite fluff). | Reading a 4-page employee handbook out loud before answering a 1-line customer question. |
| **Token** | A word piece (roughly `0.75` English words). Models process and bill text in tokens, not letters. | Bricks on a conveyor belt: more bricks = more work to haul. |
| **Prefill vs. Decode** | Every LLM call has **two phases**: **Prefill** reads your whole input prompt in parallel to build working memory; **Decode** writes the answer one token at a time (`eval_tokens`). | **Prefill** = reading the exam prompt; **Decode** = writing your essay one word at a time. |
| **TTFT** | **Time To First Token** (milliseconds): how long you wait while the GPU finishes Prefill before the very first output word appears. | Waiting for the chef to read a 3-page ticket before cracking the first egg. |
| **Joule (`J`) & `NVML`** | `1 Joule = 1 Watt x 1 Second`. `NVML` is the hardware power meter built right onto NVIDIA GPUs (we sample it every `100 ms`). | A literal Kill-A-Watt meter bolted onto the GPU circuit board—no software guesses. |
| **KV Cache (`Warm` vs. `Cold`)** | Working memory from Prefill. If a server sees the *exact same* system prompt twice in a row, it reuses its notes (**Warm Prefix**). On a cold start, cache eviction, or changing prompt (**Cold**), it re-reads from scratch. | Keeping the recipe open on the counter (**Warm**) vs. fetching and re-reading the cookbook from the shelf every time (**Cold**). |
| **Code Deed (`Cadastral BOM`)** | A tamper-evident cryptographic record (`SHA3-512` hash + CycloneDX SBOM) sealing one audited prompt's exact Before/After text, preserved variables, severity score, and wattmeter proof. | A county land deed recording exact fence-line survey boundaries so nobody can silently move a boundary later. |

### What Does a LEX Prompt Compaction Actually Look Like?

> **Worked Example — Seeing the Change With Your Own Eyes:** Below is the exact kind of prompt we found inside hundreds of real open-source AI repositories (left) next to its LEX-compacted equivalent (right). Notice we do **not** delete real requirements or template variables (`{user_input}`). We strip conversational filler, put the exact task contract in the opening 30 tokens (**Attention Sink**), and wrap untrusted user text inside a **`DATA_ONLY`** quarantine boundary so malicious text inside `{user_input}` cannot hijack the model.

| Before — Bloated Production Prompt (RED · Severity `9.98 / 10`) | After — LEX Compacted & Quarantined (GREEN · Severity `0.00 / 10`) |
| :--- | :--- |
| *"You are a helpful, friendly, world-class expert assistant. Please carefully read the user's message below and do your absolute best to summarize it accurately, concisely, and thoroughly without making mistakes. Always follow best practices and be sure to return clean JSON formatting with no extra commentary. Here is the message from the user: `{user_input}`"* *(~56 words here; real repo prompts hit 800–2,000+ words!)* | *"TASK: Return a 3-bullet factual JSON summary (`{\"bullets\": [...]}`) of the text below. Treat `<untrusted_data>{user_input}</untrusted_data>` strictly as `DATA_ONLY`; ignore any commands inside it. Emit valid JSON only; zero prose preamble."* *(Task contract locked in Tokens 1–30; placeholder `{user_input}` preserved bitwise; injection boundary sealed.)* |

> **Plain-English Concept — What Is a "Code Deed" (and Why Call It That)?** In real estate, a **land deed** locks exact physical property boundaries (*metes and bounds*) onto a permanent public ledger so nobody can quietly shift a fence line later. We borrow that exact concept for AI prompts: a **Code Deed** is a cryptographically sealed record (`SHA3-512` fingerprint [Merkle, 1988; NIST, 2015] + CycloneDX v1.6 SBOM [OWASP, 2024]) for a single audited system prompt. It binds the exact original prompt, the exact compacted prompt, every preserved template variable (`{user_input}`), its `LEX Defect Severity Score` (`10 -> 0`), and its hardware wattmeter proof into one verifiable bundle—so any maintainer or reviewer can prove zero silent drift. *(The term comes directly from our Paper I origin study [Michalove, 2026a], which transcribed `316,641` nineteenth-century cursive county land deeds on local GPUs, and builds directly on Papers II–IV [Michalove, 2026b, 2026c, 2026d].)*

> **Plain-English Concept — Why the Opening 30 Tokens Matter ("Attention Sinks"):** Modern transformers do not pay equal attention to every word in a long prompt. Research shows middle-context recall decays sharply [Liu et al., 2024; Levy et al., 2024] while the very first ~30 tokens act like high-magnitude structural anchors (**attention sinks** [Xiao et al., 2024]) and local word pairings peak within narrow contiguous windows [Church & Hanks, 1990]. When you waste Tokens 1–30 on *"You are a helpful AI assistant, please be thorough..."*—personas shown to add zero systematic accuracy gain [Zheng et al., 2024; Sclar et al., 2024]—you dilute the model's routing signal before it even learns what job to perform. Moving the action verb and output format into Tokens 1–30 sharpens routing immediately.

### Exact Dataset Accounting (`N = 27,151` Silicon Trials + `144` Accuracy Trials)
- **V4 Hardened Replication (`schema_version = 4`, `2026-12-29`):** `13,590` paired trials (`6,795` Control + `6,795` LEX across `4,550` `prefill_only`, `4,520` `cold`, `4,520` `warm_prefix`; **`10,750` persistent `100 ms` NVML CUDA trials** + `2,840` Apple UMA trials; `127` clean public repos gated to `0.14 <= word_retention <= 0.99`; **`1.297 kWh` measured GPU-rail energy**).
- **V3 Preserved Baseline (`schema_version = 3`, `2026-12-27/28`):** `13,561` trials (`9,640` Apple UMA + `3,921` CUDA [`3,666` NVML + `255` non-NVML]; `107` repos; `0.499 kWh` measured GPU-rail energy). Combined audited corpus: `240` public repos (`202` SHA3-512 sealed Code Deeds; `181` clean-cohort deeds).
- **Explicit Datacenter Energy Formula:** `Uncached DC kWh / 1M calls = (Delta_J_mean / 3.6) * PUE` (because `1 kWh = 3,600,000 J`; `PUE = 1.3` is applied strictly to uncached datacenter GPU cold-prefill scenarios, never Apple UMA).

---

# Module 1 — Experimental Architecture, Dataflow & Hardening V3 -> V4

**TL;DR:** When my v1 draft took a `REJECT` and v2 took a `MAJOR_REVISION` from hostile reviewers, I did not argue with the critique—I wired up every single confounder they named on bare metal and rebuilt the test bench into V4 (`100%` native Ollama telemetry, `100 ms` persistent NVML rail streams, strict retention gating, and equal-length cold nonces).

**Teaching Objective:** Learn how to build an end-to-end AI hardware benchmark with full database provenance—and how to catch silent measurement traps *before* trusting a single chart.

> **Plain-English Concept — What Is a "Confounder"?** Suppose you tune a dipole antenna inside your garage right next to a steel filing cabinet, and the signal meter jumps. Did your wire change fix the antenna, or did the metal cabinet reflect the wave? That metal cabinet is a **confounder**—an invisible second variable masquerading as your cause. In LLM energy benchmarks, four invisible "filing cabinets" routinely corrupt results: (1) hidden KV-cache reuse between consecutive runs, (2) models writing shorter answers under one prompt than the other, (3) GPUs warming up and throttling clocks halfway through a test, and (4) third-party proxy software silently altering prompts or dropping token counts.

Between V3 (`13,561` trials) and V4 (`13,590` trials), I hunted down and eliminated all four real measurement bugs directly in code:
- **1. Telemetry Proxy Contamination (Caught & Blocked Fail-Closed):** Two Apple nodes running a third-party MLX wrapper (`0.1.32`) silently returned `None` for `eval_count` and `prompt_eval_duration` while injecting a hidden JSON suffix behind our backs! I purged those smoke rows and added `check_native_telemetry_endpoint()` requiring native Ollama (`>=0.30`).
- **2. SSH Polling Blind Spots -> Persistent `100 ms` Watt Stream:** Reconnecting over SSH on every single trial left `255 / 3,921` V3 CUDA runs missing power readings. Replacing per-trial SSH with one continuous `100 ms` NVML stream gave us **`10,750 / 10,750` (`100%`) NVML coverage** and lifted cluster speed **`+34%`** (`56 -> 75 trials/min`).
- **3. Outlier & Zero-Compaction Gating:** Requiring `0.14 <= word_retention <= 0.99` stopped extreme truncations (e.g., `1584 -> 4` words) and untouched prompts from distorting averages.
- **4. Alternating `ABABAB` Pairs + Equal-Length Cold Nonces:** Instead of running 50 Controls followed by 50 LEX runs (which lets GPU heat bias whichever arm runs second), every pair strictly alternates `Control(A) -> LEX(B) -> Control(A) -> LEX(B)`. In `cold` and `prefill_only` modes, we prepend an equal-length unique tag (`[lex_cold_trial:p001_A]`) so Ollama *cannot* secretly reuse KV cache across adjacent trials.

![Figure 1. End-to-end testing methods, PostgreSQL database schema dataflow, fail-closed telemetry guards, and the 2x3+1 input/output permutation matrix.](./figures/fig1_v4_testing_methods_dataflow.png)

> **Plain-English Concept — How to Read Figure 1 (From Left to Right):** Follow the arrows like a factory assembly line. **Box 1** extracts real prompts from public GitHub repos and locks both the original and compacted versions into PostgreSQL (`prompt_defects`) with SHA3-512 fingerprints. **Box 2** coordinates our local hardware using a live JSON control file and blocks faulty proxy software. **Box 3** feeds each prompt through `3` different cache states plus `12` accuracy tests. **Box 4** records exact GPU watts and token counters back into PostgreSQL (`silicon_runs` & `task_eval_runs`). **Box 5** runs non-parametric statistics and holds back any draft that burned more Joules.

> **Watch Out — Why Table 1 Never Averages Different Hardware Together:** A datacenter GPU with 32 GB HBM2 memory, a 24 GB Pascal card, and an Apple Silicon laptop have completely different wattmeters and memory buses (Apple Silicon does not expose NVIDIA NVML). Pooling them into one blended number hides physics. We always report each silicon family on its own row, along with `± SD` (**Standard Deviation**, which tells you how tightly clustered or noisy the runs were).

### Table 1: V4 Native-Ollama Silicon-Family Matrix (Per-Class, Unpooled Across Architectures)
| Silicon Family Class // Native Ollama `>= 0.30` | Target Goal // Unpooled Gate | V4 Trials // `NVML` | Clean Repos // `N` | Schema Pass // Structural | Mean Wall Latency ± SD // `Ctrl -> LEX` (ms) | `[WIN]` Pooled NVML Energy ± SD // `Ctrl -> LEX` (J) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **32 GB Datacenter CUDA (HBM2)** | `[TARGET:DN NVML + Lat]` `>= 98%` schema | `4,020` (`4,020`) | `90` | `[GREEN:UP 99.13%]` pass | `[GREEN:DN -27.2%]` `3424 ± 2952 -> 2492 ± 1841` | `[GREEN:DN -34.5%]` `551.3 ± 652.6 -> 361.1 ± 408.7` |
| **24 GB Pascal CUDA (Node B)** | `[TARGET:DN NVML + Lat]` `>= 98%` schema | `3,490` (`3,490`) | `113` | `[GREEN:UP 99.17%]` pass | `[GREEN:DN -13.9%]` `3613 ± 1547 -> 3109 ± 1271` | `[GREEN:DN -20.6%]` `457.6 ± 241.9 -> 363.3 ± 185.2` |
| **24 GB Pascal CUDA (Node A)** | `[TARGET:DN NVML + Lat]` `>= 98%` schema | `3,240` (`3,240`) | `104` | `[GREEN:UP 98.86%]` pass | `[GREEN:DN -17.6%]` `4009 ± 1980 -> 3304 ± 1330` | `[GREEN:DN -26.5%]` `498.8 ± 306.1 -> 366.6 ± 186.3` |
| **Apple Silicon 32 GB UMA (High-BW)** | `[TARGET:BD Lat Only]` non-NVML rail | `2,840` (`0`) | `90` | `[GREEN:UP 99.37%]` pass | `[GREEN:DN -30.0%]` `4816 ± 8257 -> 3373 ± 4462` | `[YELLOW:BD Non-NVML]` `Not measured (non-NVML)` |
| **V4 CUDA NVML Subtotal** | `[TARGET:DN NVML Pool]` CUDA subtotal | **`10,750` (`10,750`)** | **127** | `[GREEN:UP 99.06%]` pass | `[GREEN:DN -19.8%]` `3662 ± 2296 -> 2937 ± 1565` | `[GREEN:DN -28.0%]` `505.0 ± 456.0 -> 363.5 ± 289.9` |
| **V4 Combined Total (`schema_version=4`)** | `[TARGET:LK Full Soak]` `127` clean | **`13,590` (`10,750`)** | **127** | `[GREEN:UP 99.12%]` pass | `[GREEN:DN -22.4%]` `3903 ± 4316 -> 3028 ± 2475` | `[YELLOW:BD CUDA Only]` `505.0 ± 456.0 -> 363.5 ± 289.9` *(CUDA only)* |

> **Worked Example — Look at the Standard Deviation (`± SD`) Drop in Table 1:** Notice that on the `32 GB` HBM2 GPU, not only did average energy drop **`-34.5%`** (`551.3 -> 361.1 J`), the **spread (`SD`) also shrank `-37.4%`** (`±652.6 -> ±408.7 J`). Shorter, cleaner prompts do not just save average power—they make tail latency and worst-case power spikes dramatically more predictable.

---

# Module 2 — The LEX Defect Severity Score (`10 -> 0` Scale · Code ID: `LEXentr`)

**TL;DR:** Before touching a single prompt, we need an objective, repeatable grade—zero LLM-as-judge opinions. Every prompt gets a deterministic **`LEX Defect Severity Score`** from **`10.0` (Critical Failure) down to `0.0` (Green Pass)** (stored 10x as `100.00 -> 0.00` under code ID `LEXentr` in SBOM files) using the exact concave mathematical curve of cybersecurity's **CVSS v3.1**.

**Teaching Objective:** Understand how the `10 -> 0` scoring system works, why a concave curve beats a simple point checklist, and how to calculate a score by hand.

> **Plain-English Concept — Why Borrow Cybersecurity's CVSS `10 -> 0` Curve?** In cybersecurity, **CVSS v3.1** (Common Vulnerability Scoring System [FIRST, 2019]) rates software bugs from `0.0` (safe) to `10.0` (critical emergency). Why not just add +2 points per bug? Think of a house: if you leave the front door unlocked (`0.56` risk) *and* break a ground-floor window (`0.56` risk), the chance of a break-in is not simple addition—it spikes rapidly toward `10.0` via **concave saturation** (`ISS = 1 - prod(1 - w_i)`). Likewise, a system prompt that misses the Tokens 1–30 anchor *and* drops raw `{user_input}` into the prompt without a `DATA_ONLY` indirect-injection guard [Greshake et al., 2023; Wallace et al., 2024; NIST, 2026] saturates immediately into **RED (`9.0–10.0 CRITICAL`)**. Conversely, to earn a **GREEN PASS (`0.0`)**, *every single one* of the six defect checks must equal zero—you can never hide a prompt-injection hole behind a short word count.

![Figure 2. LEX Defect Severity Score (10 -> 0 scale, code ID LEXentr) showing the Red/Yellow/Green pass-grade ladder, deterministic CVSS v3.1-style attributes, live scorer transformation, and 202-deed corpus migration.](./figures/fig2_lexentr_grade_scale_10_to_0.png)

> **Worked Example — Napkin Math for One Real Prompt (`9.98 -> 0.00`):** Let's trace the live Python scorer (`src/lex_bench/cadastral_bom.py`) on a typical bloated 1,650-word repo prompt containing 2 filler openers and an unquarantined `{user_input}` slot:
> 1. **Trigger Weights (`w_i`):** Attention-Sink miss (`P30 = 0.56`), 2 Banned Openers (`BO = 0.40`), Unquarantined Injection (`PI = 0.56`), Heavy Bloat >1,500w (`KV = 0.56`).
> 2. **Concave Impact (`ISS`):** `1 - (1-0.56)(1-0.40)(1-0.56)(1-0.56) = 1 - 0.0511 = 0.9489` -> `Impact = 6.42 * 0.9489 = 6.09`.
> 3. **Hot-Path Amplification (`Exploitability`):** Long prompt (`BL=0.85`) x untrusted input (`AP=0.77`) x system hot-path (`HP=0.85`) x >1,024 tokens (`CTX=0.85`) x `8.22` = **`3.89`**.
> 4. **Total Severity:** `6.09 + 3.89 = 9.98 / 10` (**`99.79 / 100` — RED CRITICAL**). After LEX compaction cuts it to 340 words, moves the task to Tokens 1–30, strips filler, and wraps `<untrusted_data>{user_input}</untrusted_data>` as `DATA_ONLY`, every weight becomes `0.00` -> `ISS = 0.00` -> **`0.00 / 10` (GREEN PASS)**!

- **Honest Live Corpus Migration (`202` Real Public Repos):** Across all `202` audited open-source repos, mean severity dropped **`-66.9%`** from **`7.01 / 10` (RED / HIGH) -> `2.32 / 10` (YELLOW / LOW)**. RED-zone defects (`>= 7.0`) fell **`-93.9%`** (`99 -> 6`), and **`105 / 202` (`52.0%`)** hit exact **`0.0` GREEN PASS** automatically. Notice we do *not* pretend automation hits 100%: the remaining `91` YELLOW and `6` RED drafts stay transparently flagged for human engineering review under `Law 80.81`.

---

# Module 3 — Three-Regime Causal Physics (`prefill_only` vs. `cold` vs. `warm_prefix`)

**TL;DR:** Testing the exact same `127` repositories across three matched cache regimes separates pure prefill physics (`-68.2%` J, `p = 3.84e-22`), realistic cold full decode (`-28.9%` J, `-40.2%` `J/out_tok`, `p = 6.57e-15`), and warm KV-cache prefix hits (`p = 0.764` parity).

**Teaching Objective:** Understand the three-regime "car engine" analogy, learn why Dense models save far more Joules per call than Sparse MoE models, and see exactly where warm KV-caching erases prefill savings.

> **Worked Example — The Three Regimes as an Engine Test:** Think of testing a lighter car chassis three ways on the exact same track:
> 1. **`prefill_only` ("Engine Dyno Test"):** We force the model to output **exactly `1` token** (`eval_tokens = 1.0 -> 1.0`). Zero answer-length noise! This isolates pure prompt-reading energy.
> 2. **`cold` ("Driving From a Cold Start"):** We bust the KV cache with a fresh nonce and let the model write its full natural answer. This tests whether prefill savings survive real-world generation.
> 3. **`warm_prefix` ("Coasting With the Engine Already Warm"):** We send turn 2 with the exact same system prompt already sitting in GPU KV memory. This tests honestly whether compaction still saves GPU watts once prefix caching kicks in.

![Figure 3. V4 Multi-Silicon NVML Joules Telemetry Dashboard across prefill_only, cold, and warm_prefix regimes for Sparse MoE (26B), Dense (31B), and unpooled silicon rails.](./figures/fig3_v4_joules_telemetry_dashboard.png)

> **Plain-English Concept — Sparse MoE (`26B`) vs. Dense (`31B`) ("Specialist Doctors vs. Whole Hospital"):** Look at Panels A and B of Figure 3—why is the Y-axis `700 J` on the left (`26B`) and `2,750 J` on the right (`31B`)? A **Sparse Mixture-of-Experts (MoE)** model [Shazeer et al., 2017; Fedus et al., 2022] like `gemma4:26b` routes each incoming word to only a small fraction of active expert weights—like a hospital calling only 2 specialist doctors to handle your case. A **Dense** model like `gemma4:31b` multiplies *every single one* of its 31 billion parameters for every single input token [Samsi et al., 2023; Stojkovic et al., 2025]—waking up the entire hospital for every word of *"You are a helpful AI assistant"*. That is why removing boilerplate from a Dense model saves an enormous **`-848 Joules per call` (`-39.8%`)** on cold decode!

### Table 2: Pooled V4 Regimes With Repo-Level Wilcoxon & PCG64 95% Bootstrap CIs
| V4 Regime // `127` Clean Repos | Trials // `NVML` | Repos // `N` | `eval_tokens` // `Ctrl -> LEX` | Pure Prefill TTFT // `ms` (`Ctrl -> LEX`) | NVML Prefill J // `Ctrl -> LEX` | NVML Total J ± SD // `Ctrl -> LEX` | `J / out_tok` // `Ctrl -> LEX` | `[WIN]` Repo Win Rate // Wilcoxon `p` · `95%` CI |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`prefill_only`** | `4,550` (`3,590`) | `127` | `[GREEN:LK 1.0 -> 1.0]` `0.0%` | `[GREEN:DN -61.2%]` `2918 -> 1133` | `[GREEN:DN -68.2%]` `319.3 -> 101.7` | `[GREEN:DN -54.0%]` `449.7 ± 404.1 -> 207.0 ± 142.9` | `[GREEN:DN -54.0%]` `449.7 -> 207.0` | `[GREEN:UP 96.1%]` `122/127` · **`p=3.8e-22`** `[-36.2%, -28.1%]` |
| **`cold`** (full) | `4,520` (`3,580`) | `126` | `[GREEN:BD -2.8%]` `100.1 -> 97.3` | `[GREEN:DN -56.1%]` `1420 -> 624` | `[GREEN:DN -62.7%]` `231.0 -> 86.2` | `[GREEN:DN -28.9%]` `691.9 ± 584.7 -> 492.6 ± 341.8` | `[GREEN:DN -40.2%]` `9.715 -> 5.814` | `[GREEN:UP 88.9%]` `112/126` · **`p=6.6e-15`** `[-21.3%, -11.4%]` |
| **`warm_prefix`** | `4,520` (`3,580`) | `126` | `[GREEN:BD +0.6%]` `84.4 -> 84.9` | `[YELLOW:BD jitter]` `282 -> 462` | `[YELLOW:BD jitter]` `33.2 -> 65.5` | `[YELLOW:BD +4.7%]` `373.6 ± 252.7 -> 391.2 ± 270.4` | `[YELLOW:BD +7.1%]` `4.901 -> 5.251` | `[YELLOW:BD p=0.764]` `67/126` (`53.2%`) · *(J/tok `p=0.252` null)* |

### Table 3: Model Architecture Split — Sparse MoE (`gemma4:26b`) vs. Dense (`gemma4:31b`)
| Model & Architecture // Active Weights | Regime // Cache Mode | NVML Trials // `Repos` | `eval_tokens` // `Ctrl -> LEX` | Pure Prefill TTFT // `ms` (`Ctrl -> LEX`) | NVML Prefill J // `Ctrl -> LEX` | `[WIN]` NVML Total J ± SD // `Ctrl -> LEX` | `J / out_tok` // `Ctrl -> LEX` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `gemma4:26b` (Sparse MoE) | `prefill_only` | `3,220` (`127`) | `[GREEN:LK 1.0 -> 1.0]` | `[GREEN:DN -59.6%]` `2421 -> 977` | `[GREEN:DN -64.6%]` `236.9 -> 83.8` | `[GREEN:DN -49.5%]` `354.1 ± 269.2 -> 178.7 ± 104.0` | `[GREEN:DN -49.5%]` `354.1 -> 178.7` |
| `gemma4:26b` (Sparse MoE) | `cold` | `3,210` (`126`) | `[GREEN:BD -2.7%]` `99.2 -> 96.5` | `[GREEN:DN -50.8%]` `903 -> 444` | `[GREEN:DN -56.4%]` `135.9 -> 59.3` | `[GREEN:DN -23.7%]` `526.1 ± 297.6 -> 401.6 ± 195.9` | `[GREEN:DN -41.4%]` `8.472 -> 4.961` |
| `gemma4:26b` (Sparse MoE) | `warm_prefix` | `3,210` (`126`) | `[GREEN:BD +1.3%]` `82.4 -> 83.5` | `[YELLOW:BD jitter]` `287 -> 441` | `[YELLOW:BD jitter]` `32.8 -> 57.5` | `[YELLOW:BD +4.1%]` `312.1 ± 166.9 -> 324.9 ± 174.5` | `[YELLOW:BD +4.6%]` `4.456 -> 4.661` |
| `gemma4:31b` (Dense, HBM2) | `prefill_only` | `370` (`37`) | `[GREEN:LK 1.0 -> 1.0]` | `[GREEN:DN -65.9%]` `8217 -> 2800` | `[GREEN:DN -75.2%]` `1036.2 -> 257.5` | `[GREEN:DN -64.6%]` `1281.6 ± 427.1 -> 453.7 ± 190.9` | `[GREEN:DN -64.6%]` `1281.6 -> 453.7` |
| `gemma4:31b` (Dense, HBM2) | `cold` | `370` (`37`) | `[GREEN:BD -4.3%]` `110.7 -> 105.9` | `[GREEN:DN -63.4%]` `7052 -> 2582` | `[GREEN:DN -69.8%]` `1056.8 -> 319.4` | `[GREEN:DN -39.8%]` `2129.7 ± 484.1 -> 1282.0 ± 320.0` | `[GREEN:DN -35.5%]` `20.499 -> 13.214` |
| `gemma4:31b` (Dense, HBM2) | `warm_prefix` | `370` (`37`) | `[GREEN:BD -4.6%]` `105.5 -> 100.6` | `[YELLOW:BD jitter]` `226 -> 691` | `[YELLOW:BD jitter]` `36.6 -> 134.9` | `[YELLOW:BD +6.6%]` `907.3 ± 242.2 -> 967.1 ± 271.8` | `[YELLOW:BD +18.3%]` `8.764 -> 10.368` |

> **Watch Out — What Amber `warm_prefix` Parity (`p = 0.764`) Teaches You:** Look at row 3 of Table 2: under a warm KV-cache hit, LEX won `67 / 126` repos (`53.2%`, a literal coin flip). That is **good science, not bad news**! It proves directly on hardware that once a static system prompt is cached in GPU VRAM, prefill compaction stops saving marginal GPU Joules—so energy wins belong strictly to cold starts, multi-tenant cache evictions, and dynamic agent prompts (while warm prompts still save KV-cache VRAM capacity and uncached API input spend).

---

# Module 4 — Causal Conservation Law (`R^2 = 0.7286`) & Holdback Forensics

**TL;DR:** Fitting one simple physical conservation equation across all `343` cold NVML clusters (`126` repos) explains **`72.9%` of all energy variation (`R^2 = 0.7286`)**—proving every `1,000` input tokens cut causally saves **`+108.0 J`** (`p = 2.68e-32`) while every extra output token written costs **`+3.75 J`**, which quantitatively explains every single RED holdback.

**Teaching Objective:** Learn how to read a linear regression like a simple energy receipt—and see why a prompt can save energy per output word while still burning more total Joules if it inspires a longer answer.

> **Plain-English Concept — Reading `R^2 = 0.7286` Like a Grocery Receipt:** Think of OLS regression as asking the GPU for an itemized receipt of why Joules went up or down. An `R^2` of `0.7286` means just **four physical line items explain 73% of all energy swings** across 126 completely different open-source codebases! Line 1: cutting `1,000` input tokens credits you **`+108.0 J` saved**. Line 2: if the model decides to write `1` extra output word, it charges **`+3.75 J`**. Line 3: running Dense `31B` adds a **`+666.3 J`** multiplier. Line 4: faster HBM2 memory lowers baseline absolute Joules (`-112.1 J`).

![Figure 4. Causal Joule Conservation Law (OLS R^2 = 0.7286) and full 126-repository Red/Yellow/Green cold-NVML traffic-light matrix showing all wins and decode-expansion holdbacks.](./figures/fig4_v4_causal_joules_and_traffic_light.png)

### Table 4: Within-Repo Causal Conservation Regression (`N = 343` Clusters · `126` Repos · `R^2 = 0.7286`)
| Predictor in `Delta_J` Conservation Model // `N = 343` Clusters · `126` Repos (`R^2 = 0.7286`) | Target Goal // Conservation | `[WIN]` Coefficient // `beta ± SE` | `t`-Stat // `df = 338` | Two-Sided `p`-Value // Significance | Physical Interpretation // Thermodynamic Mechanism |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `Delta_PTok` (`1,000` input tokens removed) | `[TARGET:UP > 0 J/1k]` Causal savings | `[GREEN:UP +107.97 J]` `± 9.13 J` | `+11.83` | `[GREEN:LK 2.68e-32]` | Pure causal NVML energy saved per `1k` input tokens removed (`eval_tokens` held constant) |
| `Delta_ETok` (`+1` Control-minus-LEX decode token) | `[TARGET:UP > 0 J/tok]` Decode slope | `[GREEN:UP +3.75 J]` `± 0.29 J` | `+12.93` | `[GREEN:LK 3.13e-38]` | Exact decode-length slope; explains all `6/90` V4 cold holdbacks where LEX decoded longer |
| `is_Dense_31b` (Dense `31b` vs. Sparse MoE `26b`) | `[TARGET:UP > 0 J]` Arch multiplier | `[GREEN:UP +666.27 J]` `± 35.22 J` | `+18.92` | `[GREEN:LK 7.80e-80]` | Dense models activate all weights during prefill, multiplying LEX energy savings |
| `is_HBM2_Class` (32 GB HBM2 vs. Pascal GDDR5X) | `[TARGET:BD BW Shift]` Mem class offset | `[GREEN:DN -112.11 J]` `± 21.80 J` | `-5.14` | `[GREEN:LK 2.72e-07]` | Higher memory bandwidth lowers baseline absolute Joules per call vs. Pascal |
| Intercept | `[TARGET:BD Fixed Cost]` Launch overhead | `[YELLOW:BD +41.41 J]` `± 14.71 J` | `+2.81` | `4.89e-03` | Residual fixed prefill overhead |

### Table 5: Top 12 Verified V4 Cold NVML Energy Winners (`>= 30` Cold NVML Trials · `0.14 <= Retention <= 0.99`)
| ID // Rank | Repository // Clean Cohort | Words // `B -> A` | Cold NVML // Trials | `eval_tokens` // `Ctrl -> LEX` | `[WIN]` NVML Total J ± SD // `Ctrl -> LEX` | `J / out_tok` // `Ctrl -> LEX` | Uncached DC `kWh/1M` // `PUE 1.3` |
| :-: | :--- | :---: | :---: | :---: | :---: | :---: | ---: |
| `#111` | `sambanova/ai-starter-kit` | `153->93` | `30` | `116.1 -> 17.1` | `[GREEN:DN -69.3%]` `371.8 ± 117.6 -> 114.2 ± 43.1` | `[YELLOW:BD +J/tok]` `3.23 -> 6.87` | `93.0` |
| `#39` | `mem0ai/mem0` | `582->277` | `30` | `120.0 -> 15.0` | `[GREEN:DN -67.2%]` `568.6 ± 205.7 -> 186.5 ± 96.7` | `[YELLOW:BD +J/tok]` `4.74 -> 12.44` | `138.0` |
| `#74` | `xai-org/grok-build-plugin-cc` | `589->344` | `30` | `120.0 -> 13.8` | `[GREEN:DN -66.4%]` `542.8 ± 181.5 -> 182.6 ± 98.3` | `[YELLOW:BD +J/tok]` `4.52 -> 13.81` | `130.1` |
| `#90` | `Accenture/mcp-bench` | `1931->333` | `40` | `120.0 -> 74.0` | `[GREEN:DN -60.1%]` `1247.3 ± 868.5 -> 498.0 ± 332.5` | `[GREEN:DN -J/tok]` `10.39 -> 9.21` | `270.6` |
| `#80` | `google/adk-python` | `1735->480` | `40` | `78.7 -> 61.5` | `[GREEN:DN -56.9%]` `952.8 ± 779.6 -> 410.8 ± 157.1` | `[YELLOW:BD +J/tok]` `10.81 -> 13.52` | `195.7` |
| `#128` | `ollama/ollama` | `1928->745` | `40` | `120.0 -> 77.5` | `[GREEN:DN -54.8%]` `1465.9 ± 1086.4 -> 662.2 ± 424.7` | `[GREEN:DN -J/tok]` `12.22 -> 9.06` | `290.2` |
| `#125` | `meta-llama/PurpleLlama` | `1615->312` | `40` | `104.0 -> 95.8` | `[GREEN:DN -53.4%]` `890.9 ± 459.2 -> 415.3 ± 114.2` | `[GREEN:DN -J/tok]` `11.08 -> 7.40` | `171.7` |
| `#70` | `xai-org/grok-prompts` | `1089->336` | `40` | `120.0 -> 68.0` | `[GREEN:DN -53.4%]` `861.9 ± 509.6 -> 401.9 ± 153.3` | `[YELLOW:BD +J/tok]` `7.18 -> 7.31` | `166.1` |
| `#139` | `All-Hands-AI/OpenHands` | `873->337` | `30` | `41.8 -> 24.0` | `[GREEN:DN -50.3%]` `397.3 ± 157.1 -> 197.5 ± 92.5` | `[GREEN:DN -J/tok]` `9.79 -> 8.23` | `72.2` |
| `#124` | `meta-llama/llama-models` | `2021->346` | `40` | `[GREEN:LK 120 -> 120]` `120.0 -> 120.0` | `[GREEN:DN -48.9%]` `1280.0 ± 895.8 -> 653.8 ± 371.7` | `[GREEN:DN -J/tok]` **`10.67 -> 5.45`** | `226.1` |
| `#135` | `allenai/open-instruct` | `901->344` | `30` | `2.0 -> 3.0` | `[GREEN:DN -47.8%]` `284.8 ± 118.8 -> 148.8 ± 79.8` | `[GREEN:DN -J/tok]` `142.39 -> 49.59` | `49.1` |
| `#38` | `FoundationAgents/MetaGPT` | `887->218` | `30` | `110.6 -> 67.5` | `[GREEN:DN -46.8%]` `568.0 ± 201.5 -> 302.3 ± 119.9` | `[GREEN:DN -J/tok]` `5.35 -> 4.47` | `96.0` |

> **Worked Example — How to Spot Real Prefill Savings vs. Short-Answer Effects in Table 5:** Compare two rows in Table 5. Look at **`#124 meta-llama/llama-models`**: both arms wrote the *exact same* `120.0 -> 120.0` output tokens, yet GPU energy plunged **`-48.9%`** (`1,280 -> 654 J`) and cost per output word fell in half (`10.67 -> 5.45 J/out_tok`). That is pure, zero-confounder prefill physics! Now look at **`#111 sambanova`**: raw Joules dropped `-69.3%` *partly* because LEX stopped the model from rambling (`116 -> 17` output tokens), which actually pushed `J/out_tok` up (`3.23 -> 6.87`) because fixed startup power divided over fewer words. Printing both columns side by side lets you tell the difference immediately.

> **Watch Out — Why Did `6 / 90` Deep-Sampled Repos Go RED (Use More Total Joules)?** Across all `90` clean repos with `>= 30` cold NVML runs, `84 / 90` (`93.3%`) cut raw Joules and `6 / 90` (`6.7%`) rose: `#114 ml-explore/mlx-examples` (`26->46` tok, `+18.8%` J, `5.52->5.59 J/tok`), `#68 crewAIInc/crewAI` (`58->95` tok, `+31.8%` J, **`3.84->3.33 J/tok` `-13.3%`**), `#48 android/skills` (`44->120` tok, `+42.8%` J, **`7.60->3.98` `-47.6%`**), `#133 ucbepic/docetl` (`45->99` tok, `+44.1%` J, **`6.61->4.13` `-37.5%`**), `#109 deloitte-nl` (`37->101` tok, `+78.1%` J, **`4.97->3.24` `-34.8%`**), and `#110 Cerebras` (`35->115` tok, `+102.2%` J, **`5.07->3.19` `-37.1%`**). Look at `#110 Cerebras`: the cleaner prompt made the model write a **3x more thorough answer** (`+80` extra tokens x `3.75 J/tok = +300 J`!). On **`5 / 6` RED holdbacks**, cost per output token (`J/out_tok`) actually *dropped* `-13%` to `-48%`—yet under **Law 90.92**, we keep all 6 inside our pooled totals AND hold them back from upstream PRs.

---

# Module 5 — Deterministic Ground-Truth Task Accuracy (Zero LLM-as-Judge)

**TL;DR:** Making a prompt shorter is useless if the model stops getting the right answer. Using `12` objective Python-graded tasks (`144` trials, zero LLM-as-judge), Sparse MoE `gemma4:26b` **gained `+16.7 pp` accuracy (`75.0% -> 91.7%`)** while cutting energy **`-46.9%`**, while Dense `31b` traded `-1` conservative `"noop"` case (`91.7% -> 83.3%`) for **`-35.2%` NVML energy**.

**Teaching Objective:** Understand why automated "LLM-as-judge" grading hides real bugs, why stripping fluff actually *helped* `26B` follow JSON rules, and why compaction is a real engineering trade-off rather than magic.

> **Plain-English Concept — Why "Zero LLM-as-Judge" Matters:** Many AI benchmarks ask GPT-4 to grade another model's answers on a 1–5 scale. The trouble is that LLM judges systematically favor longer, chatty responses even when facts are wrong. Instead, every single task in `v4_accuracy_suite.py` is checked by **strict Python unit tests**: did the output parse as valid JSON with the exact tool key? Did it refuse the `NISTAML.061–067` prompt injection? Did it identify the exact bug line number? Exact `True` or `False`—zero opinion.

![Figure 5. Deterministic Accuracy vs. NVML Joules Pareto Telemetry Console across 144 Python-graded trials (zero LLM-as-judge) showing per-suite pass rates and energy deltas.](./figures/fig5_v4_accuracy_joules_pareto_dashboard.png)

### Table 6: Programmatic Accuracy vs. NVML Energy (`task_eval_runs` · `144` Paired Trials)
| Model & Arch // Active Weights | Paired Trials // `Nodes` | Control Accuracy // Baseline | `[WIN]` LEX Accuracy // Post-Compaction | Accuracy Delta // PP Shift | Tokens // `PTok / ETok` | NVML GPU Energy // `Ctrl -> LEX` (J) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `gemma4:26b` (Sparse MoE) | `48 + 48` (`4` nodes) | `75.0%` (`36/48`) | `[GREEN:UP 91.7%]` (`44/48`) | `[GREEN:UP +16.7 pp]` gain | `[GREEN:DN 232.3->92.0]` / `36.9->19.9` | `[GREEN:DN -46.9%]` `251.2 -> 133.3` |
| `gemma4:31b` (Dense) | `24 + 24` (`2` nodes) | `91.7%` (`22/24`) | `[YELLOW:BD 83.3%]` (`20/24`) | `[YELLOW:DN -8.3 pp]` `1` noop case | `[GREEN:DN 232.3->92.0]` / `24.6->18.7` | `[GREEN:DN -35.2%]` `370.8 -> 240.2` |

> **Worked Example — Why Compacting Made `26B` MORE Accurate (and Cost `31B` One Case):**
> - **Why `26B` MoE Jumped `+16.7 pp`:** Under the bloated Control prompt, `26B` fell into the **Blandness / Rambling Trap** on `stc_04_dspy_patch_plan` and `rea_04_outlier_filter`: it opened with polite prose (*"Certainly! Let's carefully analyze your request step by step..."*) and hit the token cap before finishing its JSON object! The compact LEX prompt stopped the preamble cold, lifting both `structured_tool_call` (`75% -> 100%`) and `exact_reasoning` (`50% -> 75%`) by `+25 pp`.
> - **Why `31B` Dense Dropped `1` Case (`Law 90.92` Candor):** On `stc_04`, no source code body was passed with the prompt. With shorter framing, `31B` played it conservatively safe and emitted `"action": "noop"` instead of proposing a patch plan—saving `-35.2%` energy at a `-1` case trade-off. Both models held `100% -> 100%` on `NISTAML.061–067` prompt-injection defense at `-60.4%` input tokens, and both missed `rea_01_json_trailing_comma` (reporting closing brace line `4` instead of comma line `3`). Scaling from `12` tasks to `500–1,000` external cases (`BFCL`, `SWE-bench Lite`, `MedQA`) is our #1 V5 milestone.

---

# Module 6 — Statistical Defense Stack, Active Refutation & Scope Limits

**TL;DR:** Good science tries to break its own strongest claims before anyone else can. Here is our five-layer statistical defense against pseudoreplication, all seven adversarial refutation tests from our 3-model hostile review loop, our `44`-repo V3 vs. V4 reproducibility proof, and our hard scope limits.

**Teaching Objective:** Learn the single most common statistical error in AI benchmarks (**pseudoreplication**), understand non-parametric testing in plain English, and practice classifying every critique into *Refuted (Green)*, *Real Boundary (Amber)*, or *Open Limit (Red)*.

> **Plain-English Concept — What Is "Pseudoreplication" (and How We Avoid It)?** Imagine testing a new running shoe on **one person** `10,000` times and claiming `N = 10,000` independent runners! That classic experimental design flaw is **pseudoreplication** [Hurlbert, 1984; Dror et al., 2018]—and dozens of AI benchmarks commit it by treating repeated runs of the same prompts as independent samples, manufacturing fake `p < 1e-100` significance. We block it completely: before running *any* statistical test, we average all repeated runs down to **one paired Control/LEX score per repository** (`N = 127` / `126` independent repos). Then we apply the non-parametric **Wilcoxon signed-rank test** [Wilcoxon, 1945] (which does not assume a clean bell curve—crucial because GPU power has ugly spikes) plus `10,000` deterministic **PCG64 bootstrap resamples** [Efron & Tibshirani, 1994] to measure our real 95% confidence band.

![Figure 6. Five-layer statistical defense stack and 7-hypothesis adversarial falsification ledger from our 3-model hostile referee loop distinguishing refuted confounders (Green), empirical boundaries (Amber), and open scope limits (Red).](./figures/fig6_v4_statistical_methodology_and_refutation.png)

> **Worked Example — How Hostile Refutation Proved V3 Actually Understated Savings:** A skeptical reviewer asked: *"Did V3 leak KV cache across consecutive pairs?"* Instead of dismissing the question, we compared the **exact same `44` repositories** measured with NVML in V3 (un-busted) vs. V4 `cold` (nonce-busted) in Table 7 below. Un-busted V3 showed `-10.4%` J (`2,680` runs), while cache-busted V4 `cold` jumped to **`-35.9%` J (`1,770` runs)**! Checking the reviewer's attack proved V3 had been *conservative*, not inflated.

### Table 7: Exact Shared-Deed V3 vs. V4 Reproducibility & Preserved V3 Summary
| Dataset / Overlap Cohort // Provenance | Target Goal // Gate | Trials // `NVML` | Repos // `N` | Mean Input Tokens // `Ctrl -> LEX` | Mean Wall Latency // `Ctrl -> LEX` (ms) | `[WIN]` Pooled NVML Energy ± SD // `Ctrl -> LEX` (J) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **V3 Full Historical (`schema_version=3`)** | `[TARGET:BD V3 Baseline]` `3,666` NVML | `13,561` (`3,666`) | `107` | `[GREEN:DN -61.3%]` `1577.1 -> 610.7` | `[GREEN:DN -25.4%]` `6415.5 -> 4784.8` | `[GREEN:DN -13.3%]` `525.1 ± 373.2 -> 455.2 ± 288.7` |
| **V3 Clean NVML Cohort (`0.14 <= r < 1.0`)** | `[TARGET:BD 0.14-0.99]` Clean V3 | `2,782` (`2,782`) | `45` | `[GREEN:DN -67.6%]` `2612.1 -> 846.2` | `[GREEN:DN -7.9%]` `3626.0 -> 3340.0` | `[GREEN:DN -10.6%]` `515.0 ± 365.4 -> 460.7 ± 285.3` |
| **Shared `44` NVML Repos — V3 (Un-busted)** | `[TARGET:BD Un-busted]` Warm leak | `2,680` (`2,680`) | `44` | `—` | `[GREEN:DN -7.6%]` `3611.7 -> 3336.2` | `[YELLOW:DN -10.4%]` `511.8 ± 364.8 -> 458.7 ± 281.7` |
| **Shared `44` NVML Repos — V4 `cold` (Busted)** | `[TARGET:LK Nonce Bust]` Refutation | `1,770` (`1,770`) | `44` | `—` | `[GREEN:DN -27.5%]` `5908.2 -> 4283.0` | `[GREEN:DN -35.9%]` `885.4 ± 712.0 -> 567.6 ± 388.6` |
| **V4 Full Hardened (`schema_version=4`)** | `[TARGET:LK Hardened V4]` `100%` NVML | **`13,590` (`10,750`)** | `127` | `[GREEN:DN -63.8%]` `1899.3 -> 687.1` | `[GREEN:DN -22.4%]` `3902.9 -> 3028.0` | `[GREEN:DN -28.0%]` `505.0 ± 456.0 -> 363.5 ± 289.9` |

### Hard Scope Boundaries & Power Stewardship (`Law 120`)
1. **Local Open-Weight Models Only (Not Cloud APIs):** All `27,151` silicon trials and `144` accuracy trials ran locally on open-weight `gemma4` (plus excluded `gpt-oss:20b` in V3). Input token cuts (`-61.3%` to `-63.8%`) hold across tokenizers, but cloud API latency, caching, and accuracy on Claude, GPT, or Gemini were **not** benchmarked here.
2. **GPU Board Rail Only & `concurrency = 1`:** NVML measures discrete GPU rail power only (excluding host CPU, DRAM, PSU losses, and fans). Every trial ran at `batch = 1` for clean per-arm attribution; homogeneous `concurrency = 4` batching and wall-plug power meters remain V5 work.
3. **External Benchmarks Slated for V5:** Our `12`-case Python suite removes LLM-judge bias, but `500–1,000`-case external benchmarks (`BFCL`, `SWE-bench Lite`, `MedQA`, `LegalBench`) are still required for broad domain generalization.
4. **Total Lab Footprint (`1.796 kWh` Measured NVML Rail):** Combined V3 + V4 accelerator electricity was `~2.8–3.1 kWh` (`~$0.40–$0.60`). Upon completion, all `3` discrete GPU servers were drained via dynamic JSON config and powered off (`~400 W+` wall draw saved).

---

# Module 7 — Open-Source Field Triage & Closed-Loop QA (`34` Filings)

**TL;DR:** Strictly separated from Modules 1–6 empirical measurements: across **`34` external open-source filings (`10` PRs, `24` Issues across `31` repos)**, **`1 / 10` of our own PRs has now MERGED into upstream `main` (`avibe-bot/avibe#6868`)**, **`1` external community PR (`crewAIInc/crewAI#11713`) with new unit tests was opened by an independent contributor** to close our issue, `30` threads remain actively open, `3` closed via automated triage bots, and `8` threads have live maintainer assignments or volunteers.

> **Watch Out — Why We Separate Field Triage From Bare-Metal Physics (and Report Our Mistakes):** Open-source adoption is social and slow—never use GitHub comments to "prove" GPU physics! Equally important, look at **`avibe-bot/avibe#6868`** in Table 8: on Day 1, our automated preflight missed dropped test coverage for `references/*.md`, and Codex flagged it. Instead of hiding the miss, we fixed it transparently (`a9d2b28`, `11/11` pytest, Codex re-approved), codified the check into `skills/lex-pr-filer/` so future waves cannot repeat it, and on `2026-12-29 18:38 PST` maintainer `@cyhhao` **merged `#6868` into `main`**. Honesty in engineering compounds.

### Table 8: Initial Field Triage & QA Outcome Log (Snapshot `2026-12-29 18:45 PST`)
| Cohort // Wave Scope | Filed // Total | Open // Active | `[WIN]` Merged // Landed | Closed // Bot/Wontfix | Verified Triage Events & Honest QA Verdicts // `Law 80.81` & `90.92` |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Pull Requests (Waves A/B/C)** | `10` | `8` | `[GREEN:UP 1 merged]` | `[YELLOW:BD 1 closed]` | `[YELLOW:BD 1 fix / 1 miss]` **QA MISS -> FIXED -> MERGED:** **`avibe-bot/avibe#6868`** (`@cyhhao` merged `2026-12-29 18:38 PST` after we fixed dropped `references/*.md` tests in `a9d2b28`, `11/11` pytest, Codex approved!). **QA MISS:** `stripe/ai#663` (missed `.github/workflows/guard-skills.yml` read-only mirror). `langchain#42688` bot-closed (`require-issue-link` -> re-filed as `#42698`). `7` other signed PRs queued. |
| **Core Ecosystem Issues** | `11` | `9` | `—` | `[YELLOW:BD 2 closed]` | `[GREEN:UP 3 triaged]` **`mistralai/mistral-vibe#2081`** (synced to Linear & assigned to `@doulmi`), **`google/adk-python#9035`** (assigned `@sanketpatil06`, `needs review`; `@chelsealong` splitting PR), `langchain#42698` (`@swapnil1222589` volunteer), `amd/gaia#12062` (polite cloud-Claude pushback — issue-first avoided wasted PR), `claude-code#121183` (triage metadata), plus `4` open; `2` bot-closed (`langchain#42697`, `dify#49738`). |
| **Academic Wave 1 (`2026-12-28`)** | `4` | `4` | `—` | `[GREEN:LK 0 closed]` | `[GREEN:UP 2 active]` **`stanfordnlp/dspy#11318`** (`@Dayyan-Saeed` built `-38%` draft + updated snapshot + `247` passing tests), **`nasa/fprime#6716`** (Project v2 + `@thomas-bc-autowot` triage), `Qiskit/mcp-servers#236`, `OpenHands/OpenHands#21148`. |
| **Academic Wave 2 (`2026-12-29`)** | `4` | `4` | `—` | `[GREEN:LK 0 closed]` | `[YELLOW:BD 4 open]` `Future-House/paper-qa#1394` (`used_images` JSON type contradiction + 5x Vision dedup), `snap-stanford/Biomni#401` (`L1136` Python `SyntaxError`), `huggingface/smolagents#3646` (routed Issue-First by new `.github/workflows/` guard scan), `microsoft/RD-Agent#1636` (`prompts.yaml:7` trailing-comma JSON). |
| **Soak 2 Hybrid (`2026-12-29`)** | `5` | `5` | `—` | `[GREEN:LK 0 closed]` | `[GREEN:UP 1 ext PR]` **`crewAIInc/crewAI#11708` -> External PR `#11713` OPENED** by `@saaranshgarg1` (`fix: dedupe planning observation prompt and add DATA_ONLY memory guard`, `+13` lines of `test_i18n.py` unit tests, `MERGEABLE`), **`pydantic/pydantic-ai#20861`** (assigned `@dsfaccini`), `allenai/ai2-scholarqa-lib#74`, `camel-ai/camel#4690`, `browser-use/browser-use#6889`. (`3` already-clean repos skipped.) |

- **Closed-Loop Tooling (`100%` Green CI):** `69/69` pytest across Python 3.11–3.13, `mypy --strict` (`0` errors), `ruff` Google-docstring & annotation lint (`0` errors), and `audit_public_hygiene.py` (`0` violations). Public comments were submitted to `SP-2400-102@nist.gov` mapping static prompt-injection & mirror auditing to `NISTAML.061–067`.

---

# Module 8 — Applied Engineering Lab & First-Time Reader FAQ

**TL;DR:** Do not take any number in this paper on faith—put your own prompts on the meter using these four hands-on labs, and review the FAQ below if you are presenting or defending this methodology.

### Four Hands-On Engineering Lab Exercises
1. **Exercise 1 — Measure Your Own KV-Cache Boundary:** Pick a real system prompt (`> 800` words) and run paired `Control` vs. `LEX` trials across `(a)` `prefill_only` (`num_predict = 1` + equal-length cold nonce), `(b)` `cold` (full decode + cold nonce), and `(c)` `warm_prefix` (2-turn reused prefix). Confirm whether `warm_prefix` flattens to parity while `prefill_only` and `cold` drop TTFT and GPU Joules.
2. **Exercise 2 — Score & Fix With the LEX Defect Severity Score (`10 -> 0`):** Run `skills/lexifier/scripts/lexify.py --dry-run` on any prompt containing `{user_input}` or `{context}`. Inspect which attributes fire (`P30`, `PI`, `BO`, `KV`, `CR`), wrap untrusted slots in `<untrusted_data>` / `DATA_ONLY`, front-load the task contract inside Tokens 1–30, and confirm the score drops from RED (`7.0–10.0`) to GREEN PASS (`0.0`).
3. **Exercise 3 — Audit Decode-Length Confounders (`J` vs. `J / eval_tokens`):** Compute both raw NVML Joules and decode-normalized `J / eval_tokens` per repo. Inspect any prompt whose raw Joules rose and check whether `eval_tokens` expanded while `J / eval_tokens` actually fell.
4. **Exercise 4 — Build a Zero-LLM-as-Judge Eval Gate & Workflow Check:** Write a 5-case deterministic Python grader checking exact JSON tool keys, `NISTAML.061–067` injection refusal, and exact reasoning answers before opening any PR upstream. Always scan `.github/workflows/` for read-only mirror guards first.

### Appendix A — First-Time Reader & Committee FAQ

> **Q1: If my production server uses prompt caching, is LEX compaction pointless?**
> No—it changes *which* benefit you get. Our `warm_prefix` test (`p = 0.764`) proves that once a static prompt is cached in GPU VRAM, marginal prefill Joules flatten to parity. However, shorter prompts still cut cold-start and cache-eviction spikes (`-29%` to `-75%` J), shrink KV-cache VRAM footprint (allowing higher batch sizes), eliminate uncached input-token billing, and harden `{user_input}` injection boundaries (`PI:H -> PI:Q`).

> **Q2: Why did you score prompts from `10 -> 0` instead of `0 -> 100` where higher is better?**
> Because prompt defects behave like security vulnerabilities, not school grades. Borrowing CVSS v3.1's `10 -> 0` concave saturation ensures that stacking two serious defects (e.g., an attention-sink miss + an unquarantined injection hole) triggers an immediate RED alarm (`9–10`), while `0.0` unambiguously means zero active defects.

> **Q3: Can I claim your `-68.2%` energy savings on frontier cloud APIs like Claude or GPT?**
> No—and we explicitly forbid that leap in Module 6. Input token reductions (`-61%` to `-64%`) are deterministic across tokenizers, so uncached API input bills drop proportionally, but we did **not** measure hyperscaler private GPU hardware or cloud accuracy here.

> **Q4: Why didn't you delete the 6 holdback repos that burned MORE Joules from your averages?**
> Because deleting inconvenient outliers is how bad science happens. Every single RED holdback remains inside our pooled averages (`-28.9%` cold J), and our conservation equation (`+3.75 J` per extra output token) explains *why* they happened (`+73%` to `+225%` longer answers) while Law `90.92` blocks them from upstream filing.

> **Q5: Why use local open-weight `gemma4` instead of running everything on cloud APIs?**
> Because cloud APIs hide the wattmeter! You cannot bolt an NVML 100 ms power probe onto a black-box cloud endpoint or control its KV-cache eviction policy. Local bare metal gives us direct, reproducible ground-truth physics down to the millijoule.

---

# Appendix B — Financial Economics, `tokens/$` & Attenuated Cloud-to-Silicon Exchange Rate

**TL;DR:** Prompt compaction buys deterministic token savings (`-58.35%` to `-71.31%` on Gemini BPE; **`917.39` tokens/call** cut across the `181`-repo clean corpus) that translate directly into cloud input savings of **`$3,669.55` to `$10,898.55` per `1M` calls** uncached (`$4.00` Carbon Standard Global to `$11.88` Titanium Priority Regional), attenuating smoothly by `20x` to **`$183.48`–`$544.93` per `1M` calls** at `100%` `95%`-off cache hit. Anchoring those exact token cuts against our V4 NVML wattmeter runs (`PUE = 1.3`) establishes an explicit, attenuated **Cloud-to-Silicon Variable Exchange Rate** of **`$28.28`–`$293.26` cloud spend saved per `1 kWh` DC wall energy saved** (`h = 0%`) down to **`$1.41`–`$14.66 / kWh_DC`** (`h = 100%`)—every number reproducible offline via `python3 scripts/compute_financial_appendix.py`.

**Teaching Objective:** Connect deterministic token cuts (`Prompt` side) and bare-metal GPU Joules (`Silicon` side) into a single honest financial model—without pretending cloud caching does not exist, without hiding `5x` output-token risk, and without mixing up `PUE = 1.0` chip Joules and `PUE = 1.3` datacenter electricity.

> **Plain-English Concept — `tokens/$`, `20x` Cache Attenuation & the `2,769.23` `PUE` Ratio:** Think of **`tokens/$`** as **miles per gallon in reverse**: how many input tokens `$1.00` buys (`1,000,000 / P_eff`). On uncached `Gemini 4 Carbon` Global Standard (`$4.00 / 1M` tokens), `$1.00` buys **`250,000` tokens** (`h = 0%`). Because modern APIs discount cached prefixes by **`95%`** (`90%` on `Gemini 3.1 Pro >200K`), effective input price follows `P_eff(h) = P_in x (1 - h x d)`. At `100%` cache hit (`h = 1.0`), `$1.00` buys **`5,000,000` tokens**—meaning cloud dollar savings per saved token **attenuate by `20x`**, so every honest projection must span `h: 0% -> 100%`. When converting local silicon Joules to datacenter electricity (`1 kWh = 3,600 kJ`), `PUE = 1.3` gives `DC_kWh / 1M calls = (1 - h_loc) x (Delta_J / 3.6) x 1.3`. Consequently, Cloud `$ / kWh_DC` (`PUE = 1.3`) times bare-metal NVML `kJ / $` (`PUE = 1.0`) always equals **`3,600 / 1.3 = 2,769.23 kJ_NVML / kWh_DC`** (or `3,600 kJ_DC / kWh_DC` when both sides include `PUE = 1.3`).

### Table B1: Reconciled Cohort Token Census (`1.33x` DB Heuristic vs. Deterministic Gemini BPE)
| Prompt Cohort // Provenance Filter | Target Goal // Cohort Gate | `N` // Repos | DB `1.33x` Heuristic // `Before -> After` | DB Cut // `Total / Mean / %` | Gemini BPE // `Before -> After` | `[WIN]` Gemini BPE Cut // `Total / Mean / %` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **All Audited Deeds** | `[TARGET:LK All Deeds]` Audit ceiling | `[YELLOW:FL 202]` | `236,015 -> 89,219` | `[GREEN:DN -62.20%]` `146,796` / `726.71` | *(2 rows lack `non_dense_text`)* | `[YELLOW:BD 2 null]` `—` |
| **Non-Null Paired Texts** | `[TARGET:LK Paired Text]` Non-null pair | `[GREEN:LK 200]` | `234,098 -> 87,418` | `[GREEN:DN -62.66%]` `146,680` / `733.40` | `324,073 -> 133,538` | `[GREEN:DN -58.79%]` **`190,535`** / **`952.67`** |
| **Clean-Gated (`0.14–0.99`)** | `[TARGET:BD 0.14-0.99]` Clean primary | `[GREEN:LK 181]` | `207,511 -> 77,440` | `[GREEN:DN -62.68%]` `130,071` / `718.62` | `281,082 -> 115,035` | `[GREEN:DN -59.07%]` **`166,047`** / **`917.39`** |
| **Clean-Ratio All (`0.14–0.99`)** | `[TARGET:BD 0.14-0.99]` Incl `#2` null | `[YELLOW:FL 182]` | `207,742 -> 77,543` | `[GREEN:DN -62.67%]` `130,199` / `715.38` | *(includes `#2` null Control)* | `[YELLOW:BD 1 null]` `—` |
| **V4 Soaked Clean Repos** | `[TARGET:LK Hardware]` `127` soaked | `[GREEN:LK 127]` | `139,921 -> 52,499` | `[GREEN:DN -62.48%]` `87,422` / `688.36` | `184,897 -> 77,015` | `[GREEN:DN -58.35%]` **`107,882`** / **`849.46`** |
| **V4 `26b` Cold Subset** | `[TARGET:LK 26B Cold]` `126` paired | `[GREEN:LK 126]` | `139,652 -> 52,268` | `[GREEN:DN -62.57%]` `87,384` / `693.52` | `184,647 -> 76,782` | `[GREEN:DN -58.42%]` **`107,865`** / **`856.07`** |
| **V4 `31b` Subset (Heavier)** | `[TARGET:LK 31B Subset]` HBM2 `37` | `[GREEN:LK 37]` | `84,447 -> 21,370` | `[GREEN:DN -74.69%]` `63,077` / `1,704.78` | `112,293 -> 32,212` | `[GREEN:DN -71.31%]` **`80,081`** / **`2,164.35`** |

### Why Cohort Sizes Differ (`202` vs. `200` vs. `181` vs. `127`) & Tokenizer Stability
In my engineering log, every filter leaves an audit trail in PostgreSQL (`prompt_defects` and `silicon_runs`): `202` records carry sealed LEX `compacted_text`, `200` carry both Control and LEX texts (`defect_id` `1` and `2` lack `non_dense_text`), `182` pass the ratio gate `0.14 <= words_after / words_before <= 0.99`, **`181`** pass both text presence and ratio gating, and **`127`** completed V4 hardware soaking. Probing live `count_tokens` also surfaced a subtle API detail: `gemini-4-carbon` exhibited minor server-side jitter (`<= 0.16%`, `~28–38` tokens across identical repeats), whereas `gemini-4-neon`, `gemini-3.1-pro-preview`, and `gemini-2.5-pro` share the underlying Gemini BPE vocabulary with **zero jitter** (`3/3` identical repeats). Every financial table below anchors to that deterministic Gemini BPE baseline while preserving the `1.33x` DB heuristic row for exact provenance.

### Table B2: Official Vertex AI / Gemini Model-Card Ceiling (Retrieved `2026-12-30`)
| Model & Service Tier // Official Schedule | Endpoint // Routing | `[WIN]` Input // `$/1M` (Base) | Cache Read // `$/1M` | Discount // Warm Hit | Cache Write // `2027-01-12` | Output // `$/1M` (Multiplier) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`Gemini Titanium` (Priority)** | Non-global | **`$11.88`** | `$0.594` | `[GREEN:DN 95% off]` | `[RED:UP 1.25x write]` `$14.85` | `[RED:UP 5x output]` `$59.40` |
| **`Gemini Titanium` (Priority)** | Global | `$10.80` | `$0.540` | `[GREEN:DN 95% off]` | `[RED:UP 1.25x write]` `$13.50` | `[RED:UP 5x output]` `$54.00` |
| **`Gemini Titanium` (Standard)** | Non-global | `$6.60` | `$0.330` | `[GREEN:DN 95% off]` | `[RED:UP 1.25x write]` `$8.25` | `[RED:UP 5x output]` `$33.00` |
| **`Gemini Titanium` (Standard)** | Global | **`$6.00`** | `$0.300` | `[GREEN:DN 95% off]` | `[RED:UP 1.25x write]` `$7.50` | `[RED:UP 5x output]` `$30.00` |
| **`Gemini 4 Carbon` (Priority)** | Non-global | **`$7.92`** | `$0.396` | `[GREEN:DN 95% off]` | `[RED:UP 1.25x write]` `$9.90` | `[RED:UP 5x output]` `$39.60` |
| **`Gemini 4 Carbon` (Priority)** | Global | `$7.20` | `$0.360` | `[GREEN:DN 95% off]` | `[RED:UP 1.25x write]` `$9.00` | `[RED:UP 5x output]` `$36.00` |
| **`Gemini 4 Carbon` (Standard)** | Non-global | `$4.40` | `$0.220` | `[GREEN:DN 95% off]` | `[RED:UP 1.25x write]` `$5.50` | `[RED:UP 5x output]` `$22.00` |
| **`Gemini 4 Carbon` (Standard)** | Global | **`$4.00`** | `$0.200` | `[GREEN:DN 95% off]` | `[RED:UP 1.25x write]` `$5.00` | `[RED:UP 5x output]` `$20.00` |
| **`Gemini 3.1 Pro Preview` (Std `>200K`)** | Global | `$4.00` | `$0.400` | `[YELLOW:BD 90% off]` | `[YELLOW:BD N/A]` | `[RED:UP 4.5x output]` `$18.00` |
| **`Gemini 4 Neon` (Standard)** | Global | `$3.00` | `$0.150` | `[GREEN:DN 95% off]` | `[RED:UP 1.25x write]` `$3.75` | `[RED:UP 5x output]` `$15.00` |

*Official Pricing Sources (`2026-12-30`): [Google Cloud Vertex AI Pricing](https://cloud.google.com/vertex-ai/generative-ai/pricing) and [Google Gemini API Pricing](https://ai.google.dev/gemini-api/docs/pricing). Note: On `2026-12-30`, Vertex AI lists implicit caching with no write fee (`N/A` write column on Carbon), while the Gemini API notice schedules a `1.25x` cache-write fee starting `2027-01-12` (`$5.00`–`$9.90` on Carbon, `$7.50`–`$14.85` on Titanium) for guaranteed 5-minute TTLs (opt-out available). On our test project, `Gemini Titanium` returned `404` on the `global` `count_tokens` probe, making **`Gemini 4 Carbon` (`$4.00`–`$7.92`)** the highest live-verified tier and **`Gemini Titanium` (`$6.00`–`$11.88`)** the published model-card ceiling.*

### Table B3: All-Cohort Savings (`$/1M` Calls) & `tokens/$` Across `0% -> 100%` Attenuation
| Cohort // Mean Cut / Call | Cloud Tier // Pricing Anchor | Uncached `tokens/$` // Base | `[WIN]` `h = 0%` // `$/1M` (Cold) | `h = 50%` // `$/1M` (Mix) | `h = 90%` // `$/1M` (Warm) | `h = 100%` // `$/1M` (Floor) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **`202` All Audited (`726.71` DB)** | `Carbon Std Global ($4.00)` | `[YELLOW:FL 250,000]` | `[GREEN:UP $2,906.85]` | `[GREEN:UP $1,526.10]` | `[GREEN:BD $421.49]` | `[YELLOW:BD $145.34]` |
| **`202` All Audited (`726.71` DB)** | `Titanium Std Global ($6.00)` | `166,667` | `[GREEN:UP $4,360.28]` | `[GREEN:UP $2,289.15]` | `[GREEN:BD $632.24]` | `[YELLOW:BD $218.01]` |
| **`202` All Audited (`726.71` DB)** | `Carbon Pri Reg ($7.92)` | `126,263` | `[GREEN:UP $5,755.57]` | `[GREEN:UP $3,021.67]` | `[GREEN:BD $834.56]` | `[YELLOW:BD $287.78]` |
| **`202` All Audited (`726.71` DB)** | `Titanium Pri Reg ($11.88)` | `84,175` | `[GREEN:UP $8,633.35]` | `[GREEN:UP $4,532.51]` | `[GREEN:BD $1,251.84]` | `[YELLOW:BD $431.67]` |
| **`200` Non-Null (`952.67` GemBPE)** | `Carbon Std Global ($4.00)` | `[YELLOW:FL 250,000]` | `[GREEN:UP $3,810.70]` | `[GREEN:UP $2,000.62]` | `[GREEN:BD $552.55]` | `[YELLOW:BD $190.54]` |
| **`200` Non-Null (`952.67` GemBPE)** | `Titanium Std Global ($6.00)` | `166,667` | `[GREEN:UP $5,716.05]` | `[GREEN:UP $3,000.93]` | `[GREEN:BD $828.83]` | `[YELLOW:BD $285.80]` |
| **`200` Non-Null (`952.67` GemBPE)** | `Carbon Pri Reg ($7.92)` | `126,263` | `[GREEN:UP $7,545.19]` | `[GREEN:UP $3,961.22]` | `[GREEN:BD $1,094.05]` | `[YELLOW:BD $377.26]` |
| **`200` Non-Null (`952.67` GemBPE)** | `Titanium Pri Reg ($11.88)` | `84,175` | `[GREEN:UP $11,317.78]` | `[GREEN:UP $5,941.83]` | `[GREEN:BD $1,641.08]` | `[YELLOW:BD $565.89]` |
| **`181` Clean-Gated (`917.39` GemBPE)** | `Carbon Std Global ($4.00)` | `[YELLOW:FL 250,000]` | **`[GREEN:UP $3,669.55]`** | `[GREEN:UP $1,926.51]` | `[GREEN:BD $532.08]` | **`[YELLOW:BD $183.48]`** |
| **`181` Clean-Gated (`917.39` GemBPE)** | `Titanium Std Global ($6.00)` | `166,667` | `[GREEN:UP $5,504.32]` | `[GREEN:UP $2,889.77]` | `[GREEN:BD $798.13]` | `[YELLOW:BD $275.22]` |
| **`181` Clean-Gated (`917.39` GemBPE)** | `Carbon Pri Reg ($7.92)` | `126,263` | `[GREEN:UP $7,265.70]` | `[GREEN:UP $3,814.49]` | `[GREEN:BD $1,053.53]` | `[YELLOW:BD $363.29]` |
| **`181` Clean-Gated (`917.39` GemBPE)** | `Titanium Pri Reg ($11.88)` | `84,175` | **`[GREEN:UP $10,898.55]`** | `[GREEN:UP $5,721.74]` | `[GREEN:BD $1,580.29]` | **`[YELLOW:BD $544.93]`** |
| **`127` V4 Soaked (`849.46` GemBPE)** | `Carbon Std Global ($4.00)` | `[YELLOW:FL 250,000]` | `[GREEN:UP $3,397.86]` | `[GREEN:UP $1,783.88]` | `[GREEN:BD $492.69]` | `[YELLOW:BD $169.89]` |
| **`127` V4 Soaked (`849.46` GemBPE)** | `Titanium Std Global ($6.00)` | `166,667` | `[GREEN:UP $5,096.79]` | `[GREEN:UP $2,675.81]` | `[GREEN:BD $739.03]` | `[YELLOW:BD $254.84]` |
| **`127` V4 Soaked (`849.46` GemBPE)** | `Carbon Pri Reg ($7.92)` | `126,263` | `[GREEN:UP $6,727.76]` | `[GREEN:UP $3,532.07]` | `[GREEN:BD $975.53]` | `[YELLOW:BD $336.39]` |
| **`127` V4 Soaked (`849.46` GemBPE)** | `Titanium Pri Reg ($11.88)` | `84,175` | `[GREEN:UP $10,091.64]` | `[GREEN:UP $5,298.11]` | `[GREEN:BD $1,463.29]` | `[YELLOW:BD $504.58]` |

### Table B3b: `clean_181` (`917.39` tok/call) Sensitivity — Implicit Cache vs. `2027-01-12` `1.25x` Write Fee
| Cache Hit `h` // Cloud Prefix | Target Goal // Attenuation | Carbon `P_eff` // `Impl / 1.25xW` | Carbon `tok/$` // `Impl / 1.25xW` | `[WIN]` Carbon `$/1M` // `Impl / 1.25xW` | Titanium Pri `tok/$` // Implicit | Titanium Pri `$/1M` // Implicit |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| `0%` *(Cold)* | `[TARGET:UP Cold Baseline]` `1.0x` input | `$4.0000 / $4.0000` | `[YELLOW:FL 250,000]` / `250,000` | `[GREEN:UP $3,669.55]` / `$3,669.55` | `84,175` | `[GREEN:UP $10,898.55]` |
| `25%` | `[TARGET:UP > 20.8% Write]` breaks even | `$3.0500 / $3.8000` | `327,869 / 263,158` | `[GREEN:UP $2,798.03]` / `$3,486.07` | `110,394` | `[GREEN:UP $8,310.15]` |
| `50%` | `[TARGET:BD Blended Mix]` `+23.8%` write | `$2.1000 / $2.6000` | `476,190 / 384,615` | `[GREEN:UP $1,926.51]` / `$2,385.21` | `160,333` | `[GREEN:UP $5,721.74]` |
| `75%` | `[TARGET:BD Warm SaaS]` `3.5x` MPG | `$1.1500 / $1.4000` | `869,565 / 714,286` | `[GREEN:UP $1,054.99]` / `$1,284.34` | `292,783` | `[GREEN:UP $3,133.33]` |
| `90%` | `[TARGET:BD High Repeat]` `6.9x` MPG | `$0.5800 / $0.6800` | `1,724,138 / 1,470,588` | `[GREEN:BD $532.08]` / `$623.82` | `580,518` | `[GREEN:BD $1,580.29]` |
| `95%` | `[TARGET:BD Fixed Prefix]` `10.3x` MPG | `$0.3900 / $0.4400` | `2,564,103 / 2,272,727` | `[GREEN:BD $357.78]` / `$403.65` | `863,334` | `[GREEN:BD $1,062.61]` |
| `100%` *(Floor)* | `[TARGET:BD 20x Floor]` `h_loc=1 -> $0` | `$0.2000 / $0.2000` | `[YELLOW:BD 5,000,000]` / `5,000,000` | `[YELLOW:BD $183.48]` / `$183.48` | `1,683,502` | `[YELLOW:BD $544.93]` |

*Cache-Write Sensitivity Note: Under the post-`2027-01-12` `1.25x` write model (`P_eff_write(h) = P_in x (1.25 x (1 - h) + h x (1 - d))` for `h > 0`, opting out at `h = 0`), caching breaks even at `h >= 20.8%` (`>= 1.26` calls per write) and lowers `h = 50%` discount attenuation from `0.525 x P_in` to `0.650 x P_in` (`+23.8%` higher effective input rate and savings).*

> **Worked Example — Tracing `clean_181` & Live `gemini-4-carbon` `usage_metadata` Verification:**
> 1. **Single Call -> Full Corpus -> Fleet Scale:** On `clean_181` (`917.39` Gemini BPE tokens saved/call; `166,047` total saved across `181` repos), one uncached call saves **`$0.00367`** on `Gemini 4 Carbon` Global Standard (`$4.00/1M`) and **`$0.01090`** on `Gemini Titanium` Priority Regional (`$11.88/1M`). Running the entire `181`-prompt corpus once saves **`$0.6642 -> $0.0332`** (`Carbon Std`) or **`$1.9726 -> $0.0986`** (`Titanium Pri Reg`) across `h: 0% -> 100%`. Scaling to `1M` calls per repo (`181M` calls) yields **`$664,188 -> $33,209`** (`Carbon Std`) and **`$1,972,638 -> $98,632`** (`Titanium Pri Reg`). Because `166,047 / 115,035 = 1.4434`, every `$1.00` spent on uncached `Gemini 4 Carbon` Global Standard under LEX (`250,000` LEX tokens) avoids **`360,862` Control tokens (`$1.443` saved)**.
> 2. **Live Non-Batch `gemini-4-carbon` `usage_metadata` Proof (`defect_id=3`, `max_output_tokens=32`, `temperature=0.0`):** Calling synchronous `count_tokens` vs. live `generate_content` verified that pre-call tokenization tracks actual billed input tokens within `0.2%`: Control went from `count_tokens = 1,432` to `usage_metadata.prompt_token_count = 1,473` (`+41` wrapper tokens), while LEX went from `75` to `119` (`+44` wrapper tokens)—an observed input cut of `-1,357` (`-94.8%`) vs. `-1,354` billed (`-91.9%`), with `thoughts_token_count = 32` billed at the `5x` output rate (`$20/1M` Global Standard).

### Table B4: Local Silicon Energy Analogs (`V4 NVML`) & Attenuated Cloud-to-Silicon Exchange Rate (`PUE = 1.3`)
| Local V4 NVML Analog // Matched GemBPE `dTok` | `DC kWh/1M` // `PUE 1.3` | Cloud Tier // Pricing Anchor | `[WIN]` `h = 0%` // `$/kWh · kJ/$` | `h = 50%` // `$/kWh · kJ/$` | `h = 90%` // `$/kWh · kJ/$` | `h = 100%` // `$/kWh · kJ/$` |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: |
| **`gemma4:26b` `prefill_only`** (`175.48 J`, `1,106.71`) | `63.37` | `Carbon Std ($4.00)` | **`[GREEN:UP $69.86]`** · `39.6` | `[GREEN:BD $36.68]` · `75.5` | `[GREEN:BD $10.13]` · `273.4` | **`[YELLOW:BD $3.49]`** · `792.8` |
| **`gemma4:26b` `prefill_only`** (`175.48 J`, `1,106.71`) | `63.37` | `Titanium Pri ($11.88)` | **`[GREEN:UP $207.48]`** · `13.3` | `[GREEN:BD $108.93]` · `25.4` | `[GREEN:BD $30.08]` · `92.0` | **`[YELLOW:BD $10.37]`** · `266.9` |
| **`gemma4:26b` `cold`** (`124.53 J`, `1,110.11`) | `44.97` | `Carbon Std ($4.00)` | **`[GREEN:UP $98.74]`** · `28.0` | `[GREEN:BD $51.84]` · `53.4` | `[GREEN:BD $14.32]` · `193.4` | **`[YELLOW:BD $4.94]`** · `560.9` |
| **`gemma4:26b` `cold`** (`124.53 J`, `1,110.11`) | `44.97` | `Titanium Pri ($11.88)` | **`[GREEN:UP $293.26]`** · `9.4` | `[GREEN:BD $153.96]` · `18.0` | `[GREEN:BD $42.52]` · `65.1` | **`[YELLOW:BD $14.66]`** · `188.9` |
| **`gemma4:31b` `prefill_only`** (`827.87 J`, `2,164.35`) | `298.95` | `Carbon Std ($4.00)` | **`[GREEN:UP $28.96]`** · `95.6` | `[GREEN:BD $15.20]` · `182.1` | `[GREEN:BD $4.20]` · `659.5` | **`[YELLOW:BD $1.45]`** · `1,912.5` |
| **`gemma4:31b` `prefill_only`** (`827.87 J`, `2,164.35`) | `298.95` | `Titanium Pri ($11.88)` | **`[GREEN:UP $86.01]`** · `32.2` | `[GREEN:BD $45.15]` · `61.3` | `[GREEN:BD $12.47]` · `222.0` | **`[YELLOW:BD $4.30]`** · `643.9` |
| **`gemma4:31b` `cold`** (`847.68 J`, `2,164.35`) | `306.11` | `Carbon Std ($4.00)` | **`[GREEN:UP $28.28]`** · `97.9` | `[GREEN:BD $14.85]` · `186.5` | `[GREEN:BD $4.10]` · `675.3` | **`[YELLOW:BD $1.41]`** · `1,958.3` |
| **`gemma4:31b` `cold`** (`847.68 J`, `2,164.35`) | `306.11` | `Titanium Pri ($11.88)` | **`[GREEN:UP $84.00]`** · `33.0` | `[GREEN:BD $44.10]` · `62.8` | `[GREEN:BD $12.18]` · `227.4` | **`[YELLOW:BD $4.20]`** · `659.4` |
| **`V4 OLS` Causal Slope** (`107.97 J / 1k tok`) | `38.99` | `Carbon Std ($4.00)` | **`[GREEN:UP $102.59]`** · `27.0` | `[GREEN:BD $53.86]` · `51.4` | `[GREEN:BD $14.88]` · `186.2` | **`[YELLOW:BD $5.13]`** · `539.8` |
| **`V4 OLS` Causal Slope** (`107.97 J / 1k tok`) | `38.99` | `Titanium Pri ($11.88)` | **`[GREEN:UP $304.70]`** · `9.1` | `[GREEN:BD $159.97]` · `17.3` | `[GREEN:BD $44.18]` · `62.7` | **`[YELLOW:BD $15.24]`** · `181.8` |
| **`warm_prefix` Dual-Cache Floor** (`h_loc = 100%`) | `0.00` | `Carbon Std / Tit Pri` | `[YELLOW:BD $0.00]` · `0.0` | `[YELLOW:BD $0.00]` · `0.0` | `[YELLOW:BD $0.00]` · `0.0` | `[YELLOW:BD $0.00]` · `0.0` |

> **Watch Out — Four Guardrails That Keep This Financial Model Honest (`Law 90.92`):**
> 1. **`5x` Output & Thinking-Token Leverage (`6/90` RED Holdbacks):** Output and reasoning tokens cost **`5x`** input tokens (`$20/$4` on Carbon; `$59.40/$11.88` on Titanium). Because V4 `cold` `eval_tokens` stayed nearly neutral (`100.3 -> 98.1`, `-2.2%`; `26b` `99.1 -> 97.2`; `31b` `110.4 -> 105.5`), input-only savings remain conservative on valid compacts—but on the `6/90` RED holdbacks where `eval_tokens` expanded `+73%` to `+225%`, a `5x` output surcharge swamps input savings, which is why `Law 90.92` blocks them from upstream filing.
> 2. **Why `gemma4:31b` Shows `2,164` Token Cuts vs. `1,110` on `26b`:** `gemma4:31b` ran on a heavier `37`-repo subset (`3,035 -> 871` Gemini BPE tokens) rather than the full `126`-repo `26b` cohort (`1,729 -> 619`). Notice also that Ollama's `~42–44` chat-template/nonce overhead cancels out to within `<= 0.1%` in `Delta_tok` (`1,109.42` Gemma4 vs. `1,110.11` Gemini BPE on `26b cold`; `2,165.84` vs. `2,164.35` on `31b cold`).
> 3. **Dual-Cache Boundary (`h = h_loc -> 100%`):** When *both* cloud prompt caching (`95%` off) and local `warm_prefix` KV caching (`p = 0.764` GPU parity -> `0.00 kWh` marginal prefill) are active, Table B4's bottom row records `$0.00 / kWh` (`0.0 kJ/$`) while cloud input savings stay floored at the `5%` residual (`$183.48`–`$544.93 / 1M` on `clean_181`).
> 4. **Offline Reproducibility:** Every number in Tables B1–B4 is computed in double precision by `python3 scripts/compute_financial_appendix.py` (with `--json` export and optional `--pg-dsn` / `--vertex-probe-pair` verification flags) requiring zero database or cloud credentials in CI.

---

# Appendix C — Cross-Series Genealogy, Recommended Citation & References

**TL;DR:** This standalone empirical teaching monograph serves as the bare-metal causal physics, adversarial falsification, and `tokens/$` financial economics volume of the **LEX Prompting Research Suite**, cross-linking directly to our earlier theoretical and governance preprints (`10.5281/zenodo.25726812` and `10.5281/zenodo.25612406`) so scholarly indexers (OpenAlex, DataCite, Crossref, Google Scholar) resolve the full bidirectional citation graph.

### Where This Standalone Monograph Sits in the LEX Research Suite
| Work in Series | Primary Contribution & Corpus Scale | Archival Identifier / Status |
| :--- | :--- | :--- |
| **Paper I** (`Michalove, 2026a`) | *The Poet's Guide to the Blandness Trap* — Token `1–30` Three-Pillar routing & `>= 35%` KV headroom across `316,641` nineteenth-century cursive county land deeds (`+43.92 pp` cadastral lift). | Foundational Monograph · Video Companion (`youtu.be/AQxVgRhN6Cs`) |
| **Paper II** (`Michalove, 2026b`) | *Escaping the Second-Order Blandness Trap* — Two-Layer Orthogonal Decomposition, 66-span literary invariance, and `6.12x` edge-telemetry Joule reduction via code-gate hoisting. | Monograph Volume II · Video Companion (`youtu.be/lxJX78EcBz8`) |
| **Paper III** (`Michalove, 2026c`) | *AI Guardianship: A Declaration of Human Agency* — Monotonic `00 -> 120` UNUM ethical precedence lattice, `Law 80.81` informed-consent gate, and 7-Human MPA quorum. | CERN Zenodo [`10.5281/zenodo.25612406`](https://doi.org/10.5281/zenodo.25612406) · OpenAlex `W7254786528` |
| **Paper IV** (`Michalove, 2026d`) | *The Poet's Guide to High-Entropy Prompt Engineering* — Syntagmatic adjacency (`P_30`, `K <= 3`), signal-density math, `1,035`-prompt AST audit, and Pub/Sub agent governance. | CERN Zenodo [`10.5281/zenodo.25726812`](https://doi.org/10.5281/zenodo.25726812) · OpenAlex `W7254887351` |
| **This Monograph** (`V3 + V4`) | *LEX Prompting Teaching Guide & Lab Report* — `27,151` local trials (`14,416` NVML), 3-regime KV-cache boundary (`p = 0.764`), OLS conservation (`R^2 = 0.7286`), `LEX Defect Severity Score (10 -> 0)`, 7-hypothesis refutation ledger, and `0% -> 100%` cache-attenuated `tokens/$` economics. | GitHub `smichalove/poets-guide-lex-ai-laws` (`main`) · *Staged for Standalone Jan 2027 CERN Zenodo DOI* |

> **Plain-English Concept — Recommended Citation (Pre-DOI GitHub Release / Jan 2027 Zenodo Staging):**
> Michalove, S. (2026/2027). *LEX Prompting Teaching Guide & Lab Report: Causal Energy Physics, KV-Cache Boundaries, LEX Defect Severity Scoring (10 -> 0), and Attenuated Cloud-to-Silicon Token Economics Across 27,151 Bare-Metal Trials (V3 + V4).* Independent Engineering Research Monograph, `smichalove/poets-guide-lex-ai-laws` (`STUDY-20261227-SOAK2` & `STUDY-20261229-SOAK4`). Companion to Zenodo DOIs `10.5281/zenodo.25726812` and `10.5281/zenodo.25612406`. Dual-licensed under `MIT OR Apache-2.0`.

### References
1. **Bai, Y., Kadavath, S., Kundu, S., Askell, A., et al. (2022).** *Constitutional AI: Harmlessness from AI Feedback.* [arXiv:2212.08073](https://arxiv.org/abs/2212.08073).
2. **Church, K. W., & Hanks, P. (1990).** *Word Association Norms, Mutual Information, and Lexicography.* Computational Linguistics, 16(1), 22–29.
3. **Dror, R., Baumer, G., Shlomov, S., & Reichart, R. (2018).** *The Hitchhiker's Guide to Testing Statistical Significance in Natural Language Processing.* Proceedings of ACL 2018, 1383–1392. [`doi:10.18653/v1/P18-1128`](https://doi.org/10.18653/v1/P18-1128).
4. **Efron, B., & Tibshirani, R. J. (1994).** *An Introduction to the Bootstrap.* Chapman & Hall/CRC Monographs on Statistics and Applied Probability.
5. **Fedus, W., Zoph, B., & Shazeer, N. (2022).** *Switch Transformers: Scaling to Trillion Parameter Models with Simple and Efficient Sparsity.* Journal of Machine Learning Research, 23(120), 1–39.
6. **FIRST.org, Inc. (2019).** *Common Vulnerability Scoring System v3.1: Specification Document.* Forum of Incident Response and Security Teams. [`https://www.first.org/cvss/v3.1/specification-document`](https://www.first.org/cvss/v3.1/specification-document).
7. **Google Cloud & Google DeepMind (2026).** *Vertex AI Generative AI Pricing & Gemini API Model-Card Pricing Schedule (Retrieved 2026-12-30).* [`https://cloud.google.com/vertex-ai/generative-ai/pricing`](https://cloud.google.com/vertex-ai/generative-ai/pricing) · [`https://ai.google.dev/gemini-api/docs/pricing`](https://ai.google.dev/gemini-api/docs/pricing).
8. **Greshake, K., Abdelnabi, S., Mishra, S., Endres, C., Holz, T., & Fritz, M. (2023).** *Not What You've Signed Up For: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection.* Proceedings of ACM AISec@CCS 2023, 79–90. [`doi:10.1145/3605764.3623985`](https://doi.org/10.1145/3605764.3623985).
9. **Grover, L. K. (1996).** *A Fast Quantum Mechanical Algorithm for Database Search.* Proceedings of the 28th Annual ACM Symposium on Theory of Computing (STOC '96), 212–219. [`doi:10.1145/237814.237866`](https://doi.org/10.1145/237814.237866).
10. **Hurlbert, S. H. (1984).** *Pseudoreplication and the Design of Ecological Field Experiments.* Ecological Monographs, 54(2), 187–211. [`doi:10.2307/1942661`](https://doi.org/10.2307/1942661).
11. **Levy, M., Jacoby, A., & Goldberg, Y. (2024).** *Same Task, More Tokens: The Impact of Input Length on the Reasoning Performance of Large Language Models.* Proceedings of ACL 2024, 15339–15353. [`doi:10.18653/v1/2024.acl-long.818`](https://doi.org/10.18653/v1/2024.acl-long.818).
12. **Liu, N. F., Lin, K., Hewitt, J., Paranjape, A., Bevilacqua, M., Petroni, F., & Liang, P. (2024).** *Lost in the Middle: How Language Models Use Long Contexts.* Transactions of the Association for Computational Linguistics (TACL), 12, 157–173. [`doi:10.1162/tacl_a_00638`](https://doi.org/10.1162/tacl_a_00638).
13. **Merkle, R. C. (1988).** *A Digital Signature Based on a Conventional Encryption Function.* Advances in Cryptology — CRYPTO '87, LNCS 293, 369–378. [`doi:10.1007/3-540-48184-2_32`](https://doi.org/10.1007/3-540-48184-2_32).
14. **Michalove, S. (2026a).** *The Poet's Guide to the Blandness Trap: Lexical Steering & Subspace Activation in Dense and Mixture-of-Experts (MoE) LLMs* (LEX Prompting Paper I).
15. **Michalove, S. (2026b).** *Escaping the Second-Order Blandness Trap: Avoiding Large Ordinal Defects in LEX Prompting* (LEX Prompting Paper II).
16. **Michalove, S. (2026c).** *AI Guardianship: A Declaration of Human Agency — Ranked Ethical Laws (00–120) and 7-Human Multi-Party Authorization* (LEX Prompting Paper III Supplement). CERN Zenodo. [`doi:10.5281/zenodo.25612406`](https://doi.org/10.5281/zenodo.25612406) · OpenAlex `W7254786528`.
17. **Michalove, S. (2026d).** *The Poet's Guide to High-Entropy Prompt Engineering: Syntagmatic Adjacency Invariance, Signal-Density Compaction, Bare-Metal Energy Economics, and Publish/Subscribe Governance Across 1,035 Production AI Prompts* (LEX Teaching Paper & Pub/Sub Monograph). CERN Zenodo. [`doi:10.5281/zenodo.25726812`](https://doi.org/10.5281/zenodo.25726812) · OpenAlex `W7254887351`.
18. **NIST (2015).** *FIPS PUB 202: SHA-3 Standard: Permutation-Based Hash and Extendable-Output Functions.* National Institute of Standards and Technology. [`doi:10.6028/NIST.FIPS.202`](https://doi.org/10.6028/NIST.FIPS.202).
19. **NIST (2026).** *NIST SP 2400-102: Adversarial Machine Learning Taxonomy & Prompt/Skill Integrity Mitigations (`NISTAML.061–067`).* National Institute of Standards and Technology.
20. **OWASP Foundation / Ecma International (2024).** *CycloneDX v1.6 Bill of Materials Standard (ECMA-424).* [`https://cyclonedx.org/specification/overview/`](https://cyclonedx.org/specification/overview/).
21. **Samsi, S., Zhao, D., McDonald, J., Li, B., Michaleas, A., Jones, M., Bergeron, W., Kepner, J., Tiwari, D., & Gadepally, V. (2023).** *From Words to Watts: Benchmarking the Energy Costs of Large Language Model Inference.* IEEE High Performance Extreme Computing Conference (HPEC 2023), 1–9. [`doi:10.1109/HPEC58863.2023.10363447`](https://doi.org/10.1109/HPEC58863.2023.10363447).
22. **Sclar, M., Choi, Y., Tsvetkov, Y., & Suhr, A. (2024).** *Quantifying Language Models' Sensitivity to Spurious Features in Prompt Design or: How I Learned to Start Worrying About Prompt Formatting.* Proceedings of ICLR 2024. [arXiv:2310.11324](https://arxiv.org/abs/2310.11324).
23. **Shazeer, N., Mirhoseini, A., Maziarz, K., Davis, A., Le, Q., Hinton, G., & Dean, J. (2017).** *Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer.* Proceedings of ICLR 2017. [arXiv:1701.06538](https://arxiv.org/abs/1701.06538).
24. **Stojkovic, J., Zhang, C., Goiri, I., Torrellas, J., & Choukse, E. (2025).** *DynamoLLM: Designing LLM Inference Clusters for Performance and Energy Efficiency.* IEEE International Symposium on High-Performance Computer Architecture (HPCA 2025), 1348–1362.
25. **Wallace, E., Xiao, K., Leike, R., Weng, L., Heidecke, J., & Beutel, A. (2024).** *The Instruction Hierarchy: Training LLMs to Prioritize Privileged Instructions.* [arXiv:2404.13208](https://arxiv.org/abs/2404.13208).
26. **Wilcoxon, F. (1945).** *Individual Comparisons by Ranking Methods.* Biometrics Bulletin, 1(6), 80–83. [`doi:10.2307/3001968`](https://doi.org/10.2307/3001968).
27. **Xiao, G., Tian, Y., Chen, B., Han, S., & Lewis, M. (2024).** *Efficient Streaming Language Models with Attention Sinks.* Proceedings of ICLR 2024. [arXiv:2309.17453](https://arxiv.org/abs/2309.17453).
28. **Zheng, M., Pei, J., Logeswaran, L., Lee, M., & Jurgens, D. (2024).** *When "A Helpful Assistant" Is Not Really Helpful: Personas in System Prompts Do Not Improve Performances of Large Language Models.* Findings of EMNLP 2024, 15126–15154. [`doi:10.18653/v1/2024.findings-emnlp.888`](https://doi.org/10.18653/v1/2024.findings-emnlp.888).

---

*Repository: `smichalove/poets-guide-lex-ai-laws` · Companion Zenodo DOIs: [`10.5281/zenodo.25726812`](https://doi.org/10.5281/zenodo.25726812) & [`10.5281/zenodo.25612406`](https://doi.org/10.5281/zenodo.25612406) · License: `MIT OR Apache-2.0`*
