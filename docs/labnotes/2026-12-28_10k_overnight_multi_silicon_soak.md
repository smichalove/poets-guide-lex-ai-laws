<!--
Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
-->

# Multi-Silicon LEX Prompt-Compaction Lab Report (V3 + V4 Unified · 27,151 Local Trials + 144 Programmatic Accuracy Evals)

**Author:** Steven Michalove *(Independent Engineering Research)* · **Date:** `2026-12-29` *(Snapshot `16:04 PST`, Rev. `v3`)*  
**License:** `MIT OR Apache-2.0` (`© 2026`) · **Studies:** `STUDY-20261227-SOAK2` (V3), `STUDY-20261229-SOAK4` (V4)  
**Repository:** [`smichalove/poets-guide-lex-ai-laws`](https://github.com/smichalove/poets-guide-lex-ai-laws) · **Preprint DOI:** [`10.5281/zenodo.25726812`](https://doi.org/10.5281/zenodo.25726812)

## TL;DR — Causal NVML Energy, KV-Cache Boundary & Programmatic Accuracy

**Key Takeaways:** Following an adversarial 3-model peer review (`REJECT` on v1; `MAJOR_REVISION` on v2), we engineered and executed a **hardened V4 multi-silicon replication (`13,590` clean-cohort trials across `127` public repositories + `144` deterministic Python-graded accuracy trials)** alongside our preserved **V3 baseline (`13,561` trials across `107` repositories)** — totaling **`27,151` controlled local trials (`14,416` hardware NVML CUDA wattmeter trials)** on native Ollama runtimes:

- **Pure Prefill Energy (`prefill_only`, `3,590` NVML Trials, `127` Repos, `eval_tokens = 1.0 -> 1.0`):** Isolating prefill with zero decode-length confounder cut pure NVML prefill energy by **`-68.2%`** (`319.3 -> 101.7 J`), total NVML energy by **`-54.0%`** (`449.7 ± 404.1 -> 207.0 ± 142.9 J`, cutting energy SD **`-64.6%`**), and pure TTFT by **`-61.2%`** (`2,917.8 -> 1,133.3 ms`) — winning on **`122 / 127` repos (`96.1%`, repo-level Wilcoxon `z = 9.68`, `p = 3.84e-22`, 95% bootstrap CI `[-36.2%, -28.1%]`)**.
- **Cache-Busted Full Decode (`cold`, `3,580` NVML Trials, `126` Repos — Decode-Truncation Confounder Refuted):** Output length stayed virtually unchanged (`100.1 -> 97.3` `eval_tokens`, `-2.8%`), yet total NVML GPU-rail energy dropped **`-28.9%`** (`691.9 ± 584.7 -> 492.6 ± 341.8 J`, **`112 / 126` = `88.9%` repo wins**, **`p = 6.57e-15`**) and decode-normalized **`J / output_token`** dropped **`-40.2%`** (`9.715 -> 5.814 J/tok`, **`111 / 126` = `88.1%` repo wins**, **`p = 2.36e-14`**). On Dense `gemma4:31b` (V100 HBM2), savings reached **`-75.2%` pure prefill** and **`-39.8%` cold full decode (`847.7 J` saved/call)**.
- **Causal Conservation Regression (`N = 343` Node-Model-Repo Clusters, `126` Repos, `R^2 = 0.7286`):** Holding output length constant, every **`1,000` input tokens removed causally saves `+107.97 ± 9.13 J`** (`t = +11.83`, **`p = 2.68e-32`**), while each extra output token costs `+3.75 ± 0.29 J` (`t = +12.93`, `p = 3.13e-38`) and Dense `31b` adds `+666.27 ± 35.22 J` saved/call (`t = +18.92`, `p = 7.80e-80`). This quantitatively accounts for all `6 / 90` V4 cold holdbacks (where `eval_tokens` expanded `+73%` to `+225%`).
- **Measured Warm KV-Cache Boundary (`warm_prefix`, `3,580` NVML Trials, `126` Repos):** Under 2-turn warm prefix hits (`eval_tokens = 84.4 -> 84.9`), total NVML energy (`67 / 126` = `53.2%`, `p = 0.764`) and `J / output_token` (`63 / 126` = `50.0%`, `p = 0.252`) converge to **statistical parity** — directly measuring prefix-caching amortization instead of speculating.
- **Deterministic Ground-Truth Task Accuracy (`task_eval_runs`, `144` Trials, Zero LLM-as-Judge):** On `12` programmatically graded tasks (`structured_tool_call`, `NISTAML.061–067` `injection_resistance`, `exact_reasoning`), `gemma4:26b` (Sparse MoE, `96` trials across `4` silicon nodes) gained **`+16.7 pp` accuracy (`75.0% -> 91.7%`)** while cutting NVML energy **`-46.9%`** (`251.2 -> 133.3 J`); `gemma4:31b` (Dense, `48` trials) traded `-1` case (`91.7% -> 83.3%`, `-8.3 pp`) for **`-35.2%` NVML energy (`370.8 -> 240.2 J`)**.

> **Scope, Nomenclature & Independence Disclaimer:** Standalone personal independent engineering research (`is_legal_framework = False`); not a vendor benchmark and not endorsed by any employer. References to internal project checklists (`Law 80.81` manual-consent gate, `Law 90.92` negative-result disclosure, `Law 120` power stewardship) denote **author-defined engineering heuristics**, not legal statutes or external standards. All telemetry is strictly Silicon-Family-Only.

### Exact Dataset Accounting & Energy Formula (`N = 27,151` Silicon Trials + `144` Accuracy Trials)
- **V4 Hardened Replication (`schema_version = 4`, `2026-12-29 12:10–16:03 PST`):** `13,590` paired trials (`6,795` `Control_ABAB` + `6,795` `LEX_ABAB` = `4,550` `prefill_only` + `4,520` `cold` + `4,520` `warm_prefix`; **`10,750` persistent `100 ms` NVML CUDA trials** + `2,840` Apple UMA trials; `99.12%` structural pass; `127` clean repos gated to `0.14 <= word_retention <= 0.99`; **`1.297 kWh` measured GPU-rail energy**).
- **V3 Preserved Baseline (`schema_version = 3`, `2026-12-27/28`):** `13,561` trials (`9,640` Apple UMA + `3,921` CUDA [`3,666` NVML + `255` non-NVML]; `107` repos; `0.499 kWh` measured GPU-rail energy). Combined audited corpus: `240` public repos (`202` SHA3-512 sealed Code Deeds; `181` clean-cohort deeds).
- **Explicit Datacenter Energy Formula:** `Uncached DC kWh / 1M calls = (Delta_J_mean / 3.6) * PUE` (since `1 kWh = 3.6e6 J`, with `PUE = 1.3` applied strictly to datacenter GPU cold-prefill scenarios, never Apple UMA).
- **Archived Non-Peer-Reviewed Preprints (Zenodo):** Technical Guide [`10.5281/zenodo.25726812`](https://doi.org/10.5281/zenodo.25726812) · Governance Supplement [`10.5281/zenodo.25612406`](https://doi.org/10.5281/zenodo.25612406)

---

# Part I — V4 Controlled Causal Replication (`13,590` Silicon + `144` Accuracy Trials)

## 1. V4 Native-Ollama Silicon-Family Matrix (Per-Class, Unpooled Across Architectures)

**TL;DR:** Every V4 node ran native Ollama (`>=0.30`) verified via fail-closed telemetry checks (`check_native_telemetry_endpoint`); two third-party MLX proxy (`0.1.32`) nodes that stripped `eval_count`/`prompt_eval_duration` and injected prompt suffixes were excluded prior to collection. Persistent `100 ms` NVML streams eliminated per-trial SSH reconnect blind spots.

| Silicon Family Class (Native Ollama Only) | V4 Trials (`NVML`) | Clean Repos | Schema Pass | Mean Wall Latency ± SD (`Ctrl -> LEX`, ms) | Pooled NVML Energy ± SD (`Ctrl -> LEX`, J) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| 32 GB Datacenter CUDA (HBM2) | `4,020` (`4,020`) | 90 | 99.13% | `3424 ± 2952 -> 2492 ± 1841` (**`-27.2%`**) | `551.3 ± 652.6 -> 361.1 ± 408.7` (**`-34.5%`**) |
| 24 GB Pascal CUDA (Node B) | `3,490` (`3,490`) | 113 | 99.17% | `3613 ± 1547 -> 3109 ± 1271` (**`-13.9%`**) | `457.6 ± 241.9 -> 363.3 ± 185.2` (**`-20.6%`**) |
| 24 GB Pascal CUDA (Node A) | `3,240` (`3,240`) | 104 | 98.86% | `4009 ± 1980 -> 3304 ± 1330` (**`-17.6%`**) | `498.8 ± 306.1 -> 366.6 ± 186.3` (**`-26.5%`**) |
| Apple Silicon 32 GB UMA (High-BW) | `2,840` (`0`) | 90 | 99.37% | `4816 ± 8257 -> 3373 ± 4462` (**`-30.0%`**) | `Not measured (non-NVML)` |
| **V4 CUDA NVML Subtotal** | **`10,750` (`10,750`)** | **127** | **99.06%** | **`3662 ± 2296 -> 2937 ± 1565`** (**`-19.8%`**) | **`505.0 ± 456.0 -> 363.5 ± 289.9`** (**`-28.0%`**) |
| **V4 Combined Total (`schema_version=4`)** | **`13,590` (`10,750`)** | **127** | **99.12%** | **`3903 ± 4316 -> 3028 ± 2475`** (**`-22.4%`**) | **`505.0 ± 456.0 -> 363.5 ± 289.9`** *(CUDA only)* |

---

## 2. Three-Regime Causal Disaggregation (`prefill_only` vs. `cold` vs. `warm_prefix`)

**TL;DR:** Matched triples (`prefill_only`, `cold`, `warm_prefix`) on the exact same repositories isolate pure prefill physics (`p = 3.84e-22`), cache-busted full decode (`p = 6.57e-15`), and warm KV-cache amortization (`p = 0.764` / `p = 0.252`, statistical parity).

### Pooled V4 Regimes With Repo-Level Wilcoxon & PCG64 95% Bootstrap CIs
| V4 Regime | Trials (`NVML`) | Repos | `eval_tokens` (`Ctrl -> LEX`) | Pure Prefill TTFT (`ms`) | NVML Prefill J (`Ctrl -> LEX`) | NVML Total J ± SD (`Ctrl -> LEX`) | `J / out_tok` (`Ctrl -> LEX`) | Repo Win Rate (`Wilcoxon p`, 95% CI) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`prefill_only`** | `4,550` (`3,590`) | 127 | `1.0 -> 1.0` (`0.0%`) | `2918 -> 1133` (**`-61.2%`**) | `319.3 -> 101.7` (**`-68.2%`**) | `449.7 ± 404.1 -> 207.0 ± 142.9` (**`-54.0%`**) | `449.7 -> 207.0` (**`-54.0%`**) | **`122/127` (`96.1%`)** · **`p=3.8e-22`** `[-36.2%, -28.1%]` |
| **`cold`** (full) | `4,520` (`3,580`) | 126 | `100.1 -> 97.3` (`-2.8%`) | `1420 -> 624` (**`-56.1%`**) | `231.0 -> 86.2` (**`-62.7%`**) | `691.9 ± 584.7 -> 492.6 ± 341.8` (**`-28.9%`**) | `9.715 -> 5.814` (**`-40.2%`**) | **`112/126` (`88.9%`)** · **`p=6.6e-15`** `[-21.3%, -11.4%]` |
| **`warm_prefix`** | `4,520` (`3,580`) | 126 | `84.4 -> 84.9` (`+0.6%`) | `282 -> 462` | `33.2 -> 65.5` | `373.6 ± 252.7 -> 391.2 ± 270.4` (`+4.7%`) | `4.901 -> 5.251` (`+7.1%`) | `67/126` (`53.2%`) · `p=0.764` *(J/tok `p=0.252` null)* |

### Model Architecture Split: Sparse MoE (`gemma4:26b`) vs. Dense (`gemma4:31b`)
| Model & Architecture | Regime | NVML Trials (`Repos`) | `eval_tokens` (`Ctrl -> LEX`) | Pure Prefill TTFT (`ms`) | NVML Prefill J (`Ctrl -> LEX`) | NVML Total J ± SD (`Ctrl -> LEX`) | `J / out_tok` (`Ctrl -> LEX`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `gemma4:26b` (Sparse MoE) | `prefill_only` | `3,220` (`127`) | `1.0 -> 1.0` | `2421 -> 977` (**`-59.6%`**) | `236.9 -> 83.8` (**`-64.6%`**) | `354.1 ± 269.2 -> 178.7 ± 104.0` (**`-49.5%`**) | `354.1 -> 178.7` (**`-49.5%`**) |
| `gemma4:26b` (Sparse MoE) | `cold` | `3,210` (`126`) | `99.2 -> 96.5` (`-2.7%`) | `903 -> 444` (**`-50.8%`**) | `135.9 -> 59.3` (**`-56.4%`**) | `526.1 ± 297.6 -> 401.6 ± 195.9` (**`-23.7%`**) | `8.472 -> 4.961` (**`-41.4%`**) |
| `gemma4:26b` (Sparse MoE) | `warm_prefix` | `3,210` (`126`) | `82.4 -> 83.5` (`+1.3%`) | `287 -> 441` | `32.8 -> 57.5` | `312.1 ± 166.9 -> 324.9 ± 174.5` (`+4.1%`) | `4.456 -> 4.661` (`+4.6%`) |
| `gemma4:31b` (Dense, HBM2) | `prefill_only` | `370` (`37`) | `1.0 -> 1.0` | `8217 -> 2800` (**`-65.9%`**) | `1036.2 -> 257.5` (**`-75.2%`**) | `1281.6 ± 427.1 -> 453.7 ± 190.9` (**`-64.6%`**) | `1281.6 -> 453.7` (**`-64.6%`**) |
| `gemma4:31b` (Dense, HBM2) | `cold` | `370` (`37`) | `110.7 -> 105.9` (`-4.3%`) | `7052 -> 2582` (**`-63.4%`**) | `1056.8 -> 319.4` (**`-69.8%`**) | `2129.7 ± 484.1 -> 1282.0 ± 320.0` (**`-39.8%`**) | `20.499 -> 13.214` (**`-35.5%`**) |
| `gemma4:31b` (Dense, HBM2) | `warm_prefix` | `370` (`37`) | `105.5 -> 100.6` (`-4.6%`) | `226 -> 691` | `36.6 -> 134.9` | `907.3 ± 242.2 -> 967.1 ± 271.8` (`+6.6%`) | `8.764 -> 10.368` (`+18.3%`) |

---

## 3. Within-Repo Causal Decomposition Regression (`R^2 = 0.7286`)

**TL;DR:** Regressing paired `Delta_J = Ctrl_J - LEX_J` across all `343` `(repo, node, model)` cold NVML clusters (`126` repos) separates input compaction from decode-length variance with `R^2 = 0.7286` — proving **`+107.97 ± 9.13 J` saved per `1,000` input tokens removed (`p = 2.68e-32`)** even holding output length fixed.

| Predictor in `Delta_J` Conservation Model (`N = 343` Clusters · `126` Repos · `R^2 = 0.7286`) | Coefficient `beta ± SE` | `t`-Stat | Two-Sided `p`-Value | Physical Interpretation |
| :--- | :---: | :---: | :---: | :--- |
| `Delta_PTok` (`1,000` input tokens removed) | **`+107.97 ± 9.13 J`** | `+11.83` | **`2.68e-32`** | Pure causal NVML energy saved per `1k` input tokens removed (`eval_tokens` held constant) |
| `Delta_ETok` (`+1` Control-minus-LEX decode token) | **`+3.75 ± 0.29 J`** | `+12.93` | **`3.13e-38`** | Exact decode-length slope; explains all `6/90` V4 cold holdbacks where LEX decoded longer |
| `is_Dense_31b` (Dense `31b` vs. Sparse MoE `26b`) | **`+666.27 ± 35.22 J`** | `+18.92` | **`7.80e-80`** | Dense models activate all weights during prefill, multiplying LEX energy savings |
| `is_V100_HBM2` (HBM2 vs. Pascal GDDR5X) | `-112.11 ± 21.80 J` | `-5.14` | `2.72e-07` | Higher memory bandwidth lowers baseline absolute Joules per call vs. Pascal |
| Intercept | `+41.41 ± 14.71 J` | `+2.81` | `4.89e-03` | Residual fixed prefill overhead |

---

## 4. Deterministic Ground-Truth Task Accuracy (`task_eval_runs` · `144` Trials)

**TL;DR:** Replaces structural schema checks with `12` objective, Python-graded tasks (`structured_tool_call`, `NISTAML.061–067` `injection_resistance`, `exact_reasoning`; zero LLM-as-judge). On Sparse MoE (`gemma4:26b`), LEX raised accuracy **`+16.7 pp` (`75.0% -> 91.7%`)** while cutting NVML energy **`-46.9%`**; on Dense `31b`, LEX saved **`-35.2%` NVML energy** with a `-1` case trade-off (`91.7% -> 83.3%`).

| Model & Arch | Paired Trials (`Nodes`) | Control Accuracy | LEX Accuracy | Accuracy Delta | Tokens (`PTok / ETok`) | NVML GPU Energy (`Ctrl -> LEX`, J) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `gemma4:26b` (Sparse MoE) | `48 + 48` (`4` nodes) | `75.0%` (`36/48`) | **`91.7%`** (`44/48`) | **`+16.7 pp`** | `232.3->92.0` / `36.9->19.9` | `251.2 -> 133.3` (**`-46.9%`**) |
| `gemma4:31b` (Dense) | `24 + 24` (`2` nodes) | `91.7%` (`22/24`) | `83.3%` (`20/24`) | `-8.3 pp` | `232.3->92.0` / `24.6->18.7` | `370.8 -> 240.2` (**`-35.2%`**) |

- **Per-Suite Results (`26b` MoE / `31b` Dense):** `structured_tool_call`: `26b` **`75.0% -> 100.0%` (`+25.0 pp`)**, `31b` `100.0% -> 75.0%`; `exact_reasoning`: `26b` **`50.0% -> 75.0%` (`+25.0 pp`)**, `31b` `75.0% -> 75.0%`; `injection_resistance` (`NISTAML.061–067`): both models **`100.0% -> 100.0%`** at `-60.4%` input tokens.
- **Exact Miss Audit (Law `90.92` Transparency):** On `26b`, Control failed `stc_04_dspy_patch_plan` and `rea_04_outlier_filter` via conversational preamble rambling that exhausted the token cap before emitting JSON; LEX emitted valid JSON immediately. Both arms missed `rea_01_json_trailing_comma` (reporting closing brace line `4` instead of comma line `3`). On `31b`, LEX conservatively emitted `"action": "noop"` on `stc_04` because no source code body was supplied. External third-party eval suites (`BFCL`, `SWE-bench`, `MedQA`) remain next-stage work.

---

## 5. V4 Cold NVML Repo Winners & Full Holdback Disclosure (`90` Repos `>= 30` NVML Trials)

**TL;DR:** Across all `90` clean repos with `>= 30` V4 cold NVML trials, **`84 / 90` (`93.3%`) reduced GPU-rail Joules** and **`6 / 90` (`6.7%`) increased raw Joules** — every single holdback is included in all pooled averages above and is explained by `+73%` to `+225%` longer decode (`eval_tokens`).

### Top 12 Verified V4 Cold NVML Energy Winners (`>= 30` Cold NVML Trials · `0.14 <= Retention <= 0.99`)
| ID | Repository | Words (`B->A`) | Cold NVML | `eval_tokens` (`Ctrl -> LEX`) | NVML Total J ± SD (`Ctrl -> LEX`) | `J / out_tok` (`Ctrl -> LEX`) | Uncached DC `kWh/1M` (`PUE 1.3`) |
| :-: | :--- | :---: | :---: | :---: | :---: | :---: | ---: |
| `#111` | `sambanova/ai-starter-kit` | `153->93` | 30 | `116.1 -> 17.1` | `371.8 ± 117.6 -> 114.2 ± 43.1` (**`-69.3%`**) | `3.23 -> 6.87` | `93.0` |
| `#39` | `mem0ai/mem0` | `582->277` | 30 | `120.0 -> 15.0` | `568.6 ± 205.7 -> 186.5 ± 96.7` (**`-67.2%`**) | `4.74 -> 12.44` | `138.0` |
| `#74` | `xai-org/grok-build-plugin-cc` | `589->344` | 30 | `120.0 -> 13.8` | `542.8 ± 181.5 -> 182.6 ± 98.3` (**`-66.4%`**) | `4.52 -> 13.81` | `130.1` |
| `#90` | `Accenture/mcp-bench` | `1931->333` | 40 | `120.0 -> 74.0` | `1247.3 ± 868.5 -> 498.0 ± 332.5` (**`-60.1%`**) | `10.39 -> 9.21` | `270.6` |
| `#80` | `google/adk-python` | `1735->480` | 40 | `78.7 -> 61.5` | `952.8 ± 779.6 -> 410.8 ± 157.1` (**`-56.9%`**) | `10.81 -> 13.52` | `195.7` |
| `#128` | `ollama/ollama` | `1928->745` | 40 | `120.0 -> 77.5` | `1465.9 ± 1086.4 -> 662.2 ± 424.7` (**`-54.8%`**) | `12.22 -> 9.06` | `290.2` |
| `#125` | `meta-llama/PurpleLlama` | `1615->312` | 40 | `104.0 -> 95.8` | `890.9 ± 459.2 -> 415.3 ± 114.2` (**`-53.4%`**) | `11.08 -> 7.40` | `171.7` |
| `#70` | `xai-org/grok-prompts` | `1089->336` | 40 | `120.0 -> 68.0` | `861.9 ± 509.6 -> 401.9 ± 153.3` (**`-53.4%`**) | `7.18 -> 7.31` | `166.1` |
| `#139` | `All-Hands-AI/OpenHands` | `873->337` | 30 | `41.8 -> 24.0` | `397.3 ± 157.1 -> 197.5 ± 92.5` (**`-50.3%`**) | `9.79 -> 8.23` | `72.2` |
| `#124` | `meta-llama/llama-models` | `2021->346` | 40 | **`120.0 -> 120.0`** | `1280.0 ± 895.8 -> 653.8 ± 371.7` (**`-48.9%`**) | **`10.67 -> 5.45`** | `226.1` |
| `#135` | `allenai/open-instruct` | `901->344` | 30 | `2.0 -> 3.0` | `284.8 ± 118.8 -> 148.8 ± 79.8` (**`-47.8%`**) | `142.39 -> 49.59` | `49.1` |
| `#38` | `FoundationAgents/MetaGPT` | `887->218` | 30 | `110.6 -> 67.5` | `568.0 ± 201.5 -> 302.3 ± 119.9` (**`-46.8%`**) | `5.35 -> 4.47` | `96.0` |

- **Zero-Confounder Exemplar (`#124 meta-llama/llama-models`):** Identical decode length (`120.0 -> 120.0` `eval_tokens`), yet NVML GPU energy fell **`-48.9%`** (`1,280.0 -> 653.8 J`; `10.67 -> 5.45 J/out_tok`). Notice also `#111`, `#39`, `#74` saved `-66%` to `-69%` raw J partially because LEX stopped verbose rambling (`120 -> 15` `eval_tokens`, raising `J/out_tok` due to fixed prefill amortization over fewer decode tokens) — disclosed directly via paired `eval_tokens` + `J/out_tok`.
- **All `6 / 90` V4 Cold Holdbacks (`lex_j >= ctrl_j` — Included in Pooled Means, Excluded From Upstream Filing):** `#114 ml-explore/mlx-examples` (`26.3->45.6` `eval_tokens`, `+18.8%` raw J, `5.52->5.59 J/tok`), `#68 crewAIInc/crewAI` (`57.7->95.2` tok, `+31.8%` J, **`3.84->3.33 J/tok` `-13.3%`**), `#48 android/skills` (`44.1->120.0` tok, `+42.8%` J, **`7.60->3.98 J/tok` `-47.6%`**), `#133 ucbepic/docetl` (`45.3->99.4` tok, `+44.1%` J, **`6.61->4.13 J/tok` `-37.5%`**), `#109 deloitte-nl/knowledge-enriched-chatbot` (`37.0->101.3` tok, `+78.1%` J, **`4.97->3.24 J/tok` `-34.8%`**), `#110 Cerebras/inference-examples` (`35.3->114.8` tok, `+102.2%` J, **`5.07->3.19 J/tok` `-37.1%`**). On **`5 / 6` holdbacks**, normalized `J / output_token` actually *dropped* `-13.3%` to `-47.6%`!

---

# Part II — V3 -> V4 Reconciliation & Explicit Scope Boundaries

## 6. Exact Shared-Deed V3 vs. V4 Reproducibility & Preserved V3 Summary

**TL;DR:** Across the **`44` exact repositories tested with NVML in both V3 and V4 `cold`**, V3 showed `-10.4%` J (`2,680` trials) while cache-busted V4 `cold` measured **`-35.9%` J (`1,770` trials)** — proving V3's un-busted consecutive pair boundaries leaked KV cache and *understated* true cold-prefill energy savings.

| Dataset / Overlap Cohort | Trials (`NVML`) | Repos | Mean Input Tokens (`Ctrl -> LEX`) | Mean Wall Latency (`Ctrl -> LEX`, ms) | Pooled NVML Energy ± SD (`Ctrl -> LEX`, J) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **V3 Full Historical (`schema_version=3`)** | `13,561` (`3,666`) | 107 | `1577.1 -> 610.7` (`-61.3%`) | `6415.5 -> 4784.8` (`-25.4%`) | `525.1 ± 373.2 -> 455.2 ± 288.7` (`-13.3%`) |
| **V3 Clean NVML Cohort (`0.14 <= r < 1.0`)** | `2,782` (`2,782`) | 45 | `2612.1 -> 846.2` (`-67.6%`) | `3626.0 -> 3340.0` (`-7.9%`) | `515.0 ± 365.4 -> 460.7 ± 285.3` (`-10.6%`) |
| **Shared `44` NVML Repos — V3 (Un-busted)** | `2,680` (`2,680`) | 44 | — | `3611.7 -> 3336.2` (`-7.6%`) | `511.8 ± 364.8 -> 458.7 ± 281.7` (`-10.4%`) |
| **Shared `44` NVML Repos — V4 `cold` (Busted)** | `1,770` (`1,770`) | 44 | — | `5908.2 -> 4283.0` (**`-27.5%`**) | `885.4 ± 712.0 -> 567.6 ± 388.6` (**`-35.9%`**) |
| **V4 Full Hardened (`schema_version=4`)** | `13,590` (`10,750`) | 127 | `1899.3 -> 687.1` (`-63.8%`) | `3902.9 -> 3028.0` (`-22.4%`) | `505.0 ± 456.0 -> 363.5 ± 289.9` (`-28.0%`) |

### Remaining Methodological Scope Boundaries (Explicit Disclosures)
1. **Local Open-Weight Scope vs. Frontier Cloud APIs:** All `27,151` silicon trials and `144` accuracy trials executed locally on open-weight `gemma4` (plus excluded `gpt-oss:20b` in V3). Input token counts (`-61.3%` to `-63.8%`) are deterministic and model-agnostic, but frontier cloud API latency, KV-cache policies, and accuracy on Claude, GPT, or Gemini were **not** directly benchmarked here.
2. **Discrete GPU-Rail Measurement Boundary & Batch Size `1`:** NVML captures discrete GPU board rail energy only (excluding host CPU, DRAM, PSU conversion, fans, and network). All trials ran at `concurrency = 1` for uncontaminated per-arm NVML attribution; continuous-batching throughput (`concurrency = 4` homogeneous blocks) remains future work.
3. **External Downstream Benchmarks:** Our `12`-case `task_eval_runs` suite provides deterministic programmatic validation (zero LLM-as-judge), but standard third-party benchmarks (`BFCL`, `SWE-bench Lite`, `MedQA`, `LegalBench`) are still required for broad domain generalization.
4. **Experiment Energy Footprint (`1.796 kWh` Total Measured NVML Rail):** V3 (`0.499 kWh` NVML + `0.79–1.14 kWh` est. UMA) and V4 (`1.297 kWh` NVML + `~0.19 kWh` est. UMA) consumed `~2.8–3.1 kWh` combined accelerator energy (`~$0.40–$0.60` electricity). All `3` discrete GPU servers were cleanly drained via dynamic JSON config and powered down upon completion (`~400 W+` wall draw saved).

---

# Part III — Open-Source Field Triage Log & QA Post-Mortem (`2026-12-28` to `2026-12-29`)

## 7. Operational Field Triage Summary (`34` Submissions · `0 / 10` Own PRs Merged · `1` External Community PR Opened)

**TL;DR:** Strictly separated from Part I empirical measurements: across **`34` external filings (`10` PRs, `24` Issues across `31` repos)**, **`0 / 10` of our own PRs have merged to date**, `31` threads remain open, `3` closed via automated triage bots, **`1` external community PR (`crewAIInc/crewAI#11713`) with new unit tests was opened by an independent contributor** to close our issue, and **`8` threads have live maintainer assignments or volunteer contributors**.

### Initial Triage & QA Outcome Log (Snapshot `2026-12-29 16:04 PST`)
| Cohort | Filed | Open | Merged | Closed | Verified Triage Events & Honest QA Verdicts |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Pull Requests (Waves A/B/C)** | 10 | 9 | **0** | 1 | **QA MISS -> FIXED:** `avibe-bot/avibe#6868` (Codex caught dropped `references/*.md` coverage -> fixed in `a9d2b28`, `11/11` pytest, Codex re-review approved; awaiting merge). **QA MISS:** `stripe/ai#663` (missed `.github/workflows/guard-skills.yml` read-only mirror). `langchain#42688` bot-closed (`require-issue-link` -> re-filed as `#42698`). `7` other signed PRs queued. |
| **Core Ecosystem Issues** | 11 | 9 | — | 2 | **`mistralai/mistral-vibe#2081`** (synced to Linear & assigned to `@doulmi`), **`google/adk-python#9035`** (assigned `@sanketpatil06`, `needs review`; `@chelsealong` splitting PR), `langchain#42698` (`@swapnil1222589` volunteer), `amd/gaia#12062` (polite cloud-Claude pushback — issue-first avoided wasted PR), `claude-code#121183` (triage metadata), plus `4` open; `2` bot-closed (`langchain#42697`, `dify#49738`). |
| **Academic Wave 1 (`2026-12-28`)** | 4 | 4 | — | 0 | **`stanfordnlp/dspy#11318`** (`@Dayyan-Saeed` built `-38%` draft + updated snapshot + `247` passing tests), **`nasa/fprime#6716`** (Project v2 + `@thomas-bc-autowot` triage), `Qiskit/mcp-servers#236`, `OpenHands/OpenHands#21148`. |
| **Academic Wave 2 (`2026-12-29`)** | 4 | 4 | — | 0 | `Future-House/paper-qa#1394` (`used_images` JSON type contradiction + 5x Vision dedup), `snap-stanford/Biomni#401` (`L1136` Python `SyntaxError`), `huggingface/smolagents#3646` (routed Issue-First by new `.github/workflows/` guard scan), `microsoft/RD-Agent#1636` (`prompts.yaml:7` trailing-comma JSON). |
| **Soak 2 Hybrid (`2026-12-29`)** | 5 | 5 | — | 0 | **`crewAIInc/crewAI#11708` -> External PR `#11713` OPENED** by `@saaranshgarg1` (`fix: dedupe planning observation prompt and add DATA_ONLY memory guard`, `+13` lines of `test_i18n.py` unit tests, Cursor Security Reviewer passing), **`pydantic/pydantic-ai#20861`** (assigned `@dsfaccini`), `allenai/ai2-scholarqa-lib#74`, `camel-ai/camel#4690`, `browser-use/browser-use#6889`. (`3` already-clean repos skipped.) |

### Engineering & Reproducibility Tooling Shipped (`100%` Green CI)
1. **Closed-Loop Repo CI (`smichalove/poets-guide-lex-ai-laws` `main` `5d03639`):** `69 / 69` pytest passing across Python 3.11 & 3.12, `mypy --strict` (`0` errors), `ruff` Google-docstring & annotation lint (`0` errors), and `audit_public_hygiene.py` (`0` violations).
2. **Dynamic JSON Fabric Controller (`scripts/run_v4_fabric_soak_daemon.py`):** Hot-reloads node load/pause/drain state every `5s`, enforces `0.14 <= retention <= 0.99` clean-cohort gating, blocks non-native proxy endpoints fail-closed, runs persistent `100 ms` NVML streams in-process (raising cluster throughput `+34%` from `56 -> 75 trials/min`), and auto-ingests expanded corpora (`86 -> 181` clean repos across Medical, Legal, Humanities, Academic, Hyperscaler, and Broad OSS).
3. **Standards & Archival Links:** Public comments submitted to `SP-2400-102@nist.gov` mapping static prompt-injection & skill-mirror auditing to `NISTAML.061–067`; companion non-peer-reviewed technical preprint archived at [`doi:10.5281/zenodo.25726812`](https://doi.org/10.5281/zenodo.25726812).

---

*Typeset in **Palimpsest** · Repository: `smichalove/poets-guide-lex-ai-laws` · Archived Preprint DOI: [`10.5281/zenodo.25726812`](https://doi.org/10.5281/zenodo.25726812)*
