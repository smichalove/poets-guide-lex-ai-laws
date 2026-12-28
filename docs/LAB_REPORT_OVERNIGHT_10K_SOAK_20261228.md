<!--
Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
-->

# Multi-Silicon Overnight LEX Soak Lab Report (10,001 Bare-Metal Samples — 2026-12-28)

## TL;DR — Key Findings

**Key Takeaways:** Based on **`10,001` bare-metal inference samples** (**`+6,860` acquired overnight** in low-watt Apple Silicon Mac Mode across **`7` anonymized silicon classes**, **`141` repositories**, **`107` SHA3-512 sealed Code Deeds**, **`79` soaked**, and **`4` US/Western models**), LEX Layer-1 compaction delivered consistent efficiency gains across all primary metrics:

- **Input Prompt Tokens:** Reduced mean input prompt tokens from **`1,439` to `625` (`-56.6%`)**.
- **Latency Savings:** Cut mean wall-clock latency from **`7,281.0 ms` to `5,369.7 ms` (`-26.3%`)**, with peak per-deed latency reductions reaching **`-63.7%`**.
- **Energy Reduction:** Lowered pooled bare-metal CUDA NVML GPU energy from **`679.0 J` to `569.1 J` (`-16.2%`, `39.7 kWh / 1M calls` at PUE `1.3`)**, with peak verified per-deed CUDA wins reaching **`-61.2%` GPU Joules** (and single-node peak `-77.5%` J / `280.8 kWh / 1M calls`).
- **Experiment Watts Used vs. OSS Platform Energy ROI (eROI):** Running all `10,001` bare-metal samples drew **`~57–75 W` average active accelerator power** across `17.6` accelerator-hours — consuming just **`1.00–1.31 kWh` total** (`0.29 kWh` measured CUDA NVML @ `146 W` + `0.71–1.02 kWh` Apple UMA @ `45–65 W`, `~$0.15–$0.25` electricity). Adopting these verified compactions across the `79` soaked OSS platforms saves **`2.5–3.7 MWh`** (edge UMA) to **`14.0 MWh`** (`250 W` datacenter GPU, PUE `1.3`) at just `1M` invocations per repo (`79M` calls) — paying back the entire experiment in **`~33k` production calls** (**`1,926x – 10,703x` Energy ROI**).
- **Forensic Reliability (`Law 90.92` Truth-in-Code):** The `gemma4` family achieved **`8,459 / 8,501` (`99.51%`)** pass rate across `8,501` runs (`gemma4:26b` improved `+0.8 pp` under LEX), while **`1,490` of `1,532` total failures (`97.3%`)** isolated to a single `gpt-oss:20b` parser/channel mismatch (`10/1500` pass). All `8` positive-Joule CUDA holdbacks are disclosed verbatim in Section 5.

> **Scope & Independence Disclaimer:** Standalone personal independent engineering research (`is_legal_framework = False`); not a vendor benchmark, not endorsed by any employer or repository owner. All tested repositories are public open-source projects, and all hardware telemetry is strictly Silicon-Family-Only.

### Study Parameters & Metadata
- **Run Completed:** `2026-12-28 11:57:05 PST` (`TARGET COMPLETE: 10,001 >= 10,000 silicon_runs`)
- **Canonical Study ID:** `STUDY-20261227-SOAK2` | **Ordinal Root (`SHA3-512`):** `ed0592b2669726f4bb686454127b9583...`
- **Experiment Energy Footprint:** `1.00–1.31 kWh` (`0.292 kWh` NVML CUDA + `0.71–1.02 kWh` Apple UMA; `~57–75 W` active accel)
- **Overall Pass Rate:** `8,469 / 10,001` (`84.68%`) — **Control:** `4,202/4,969` (`84.56%`) vs. **LEX:** `4,267/5,032` (`84.80%`)
- **`gemma4` Family Pass Rate (`12b`/`26b`/`31b`, excluding `gpt-oss:20b`):** **`8,459 / 8,501` (`99.51%`)**
- **Companion Teaching Paper (Zenodo DOI):** `10.5281/zenodo.25726812` | **AI Guardianship Declaration (Zenodo DOI):** `10.5281/zenodo.25612406`

---

## 1. Anonymized Silicon-Family Throughput & Performance Matrix

**TL;DR:** Apple Silicon unified-memory nodes delivered 100% of the `+6,860` overnight Mac-Mode samples under low-watt storm operation (`~45–65 W` active per node) while preserving full cross-architecture pairing against bare-metal CUDA NVML telemetry.

| Silicon Family Class | Total Samples | Overnight (`>=00:30`) | Deeds Soaked | Pass Rate | Mean Latency (`Ctrl -> LEX`) | NVML Energy (`Ctrl -> LEX`) |
| :--- | ---: | ---: | ---: | :---: | :---: | :---: |
| Apple Silicon 32 GB Unified-Memory Class (High-Bandwidth) | 5,060 | +4,700 | 77 | 70.2% | `9146 -> 6949 ms` (**`-24.0%`**) | `OOM (non-NVML)` |
| Apple Silicon 64 GB Unified-Memory Class | 1,500 | +840 | 75 | 99.2% | `2928 -> 1960 ms` (**`-33.0%`**) | `OOM (non-NVML)` |
| Apple Silicon 32 GB Unified-Memory Class (Standard) | 1,500 | +1,320 | 75 | 99.3% | `9264 -> 5812 ms` (**`-37.3%`**) | `OOM (non-NVML)` |
| 24 GB Pascal CUDA Class (Node B) | 870 | +0 | 25 | 100.0% | `4542 -> 3813 ms` (**`-16.0%`**) | `638.7 -> 505.9 J` (**`-20.8%`**) |
| 24 GB Pascal CUDA Class (Node A) | 814 | +0 | 22 | 100.0% | `3939 -> 3540 ms` (**`-10.1%`**) | `724.3 -> 636.9 J` (**`-12.1%`**) |
| 16 GB Blackwell Consumer CUDA Class | 257 | +0 | 9 | 100.0% | `3396 -> 3150 ms` (**`-7.2%`**) | `84.6 -> 41.8 J` (**`-50.6%`**) |

---

## 2. Pass-Rate Forensic Diagnosis (`Law 90.92` Truth-in-Code)

**TL;DR:** Slicing the `84.68%` aggregate pass rate by model and arm isolates `1,490` of `1,532` total failures to `gpt-oss:20b` (`harmony`-channel / response-extractor mismatch), while all `gemma4` models sustain **`99.51%`** reliability.

| Model (US/Western Only) | Control (`Pass / N`) | LEX (`Pass / N`) | Pass Delta | Mean Latency (`Ctrl -> LEX`) |
| :--- | :---: | :---: | :---: | :---: |
| `gemma4:26b` | `2,777/2,804` (99.0%) | `2,830/2,835` (99.8%) | **`+0.8 pp`** | `5014 -> 3608 ms` (**`-28.0%`**) |
| `gemma4:31b` | `973/973` (100.0%) | `974/984` (99.0%) | **`-1.0 pp`** | `16636 -> 12361 ms` (**`-25.7%`**) |
| `gpt-oss:20b` | `10/750` (1.3%) | `0/750` (0.0%) | **`-1.3 pp`** | `3766 -> 3325 ms` (**`-11.7%`**) |
| `gemma4:12b` | `442/442` (100.0%) | `463/463` (100.0%) | **`+0.0 pp`** | `7033 -> 4611 ms` (**`-34.4%`**) |

---

## 3. Cross-Sector Rollup & Order-of-Magnitude Cost/Energy Projections

**TL;DR:** Every major sector (Hyperscalers, Enterprise SaaS, Chip Makers, Global Consultancies, T0 Ukraine, CVE Ecosystems) achieves double-digit latency and input-token reductions.

| Industry Sector | Soaked Deeds | Samples | Mean Latency (`Ctrl -> LEX`) | Avg Tokens Saved / Call | Projected Cloud Input Savings (`$3/Mtok`, per 1M calls) |
| :--- | ---: | ---: | :---: | ---: | ---: |
| Hyperscalers & Frontier Labs | 30 | 4,140 | `7598 -> 5484 ms` (**`-27.8%`**) | `984` tok | **`$2,951`** |
| CVE & Open-Source Agent Ecosystems | 26 | 3,361 | `6638 -> 5378 ms` (**`-19.0%`**) | `598` tok | **`$1,793`** |
| Enterprise SaaS & Cloud AI | 9 | 960 | `8839 -> 5416 ms` (**`-38.7%`**) | `1,289` tok | **`$3,866`** |
| Silicon & Chip Makers | 7 | 700 | `6363 -> 5140 ms` (**`-19.2%`**) | `362` tok | **`$1,086`** |
| Global Consultancies & Enterprise OEMs | 6 | 580 | `8168 -> 5679 ms` (**`-30.5%`**) | `951` tok | **`$2,854`** |
| T0 Ukrainian Civic / Medical AI | 1 | 260 | `5140 -> 3188 ms` (**`-38.0%`**) | `95` tok | **`$284`** |

---

## 4. Top 20 Highest-ROI Verified Code Deeds (Ranked by `LEXentr` & Latency Win)

**TL;DR:** Top `>=40`-sample Code Deeds with formal `LEXentr` (`100 -> 0`) before/after scores, measured wall-time wins, two-sided Wilcoxon `p`-values, and per-1M-call accelerator-hour, energy (`PUE 1.3`), and billed token savings.

| ID | Sector | Repository | Words (`B->A`) | `LEXentr` | Runs | Wall Time (`Ctrl->LEX`) | Wilcoxon `p` | Energy / OOM (`kWh/1M` @ PUE 1.3) | Input Save (`$3/Mtok`/1M) |
| :-: | :--- | :--- | :---: | :---: | ---: | :---: | :---: | :---: | ---: |
| `#80` | Hyperscaler | `google/adk-python` | `1735->480` | `98.8->66.7` | 120 | **`-63.7%`** (`9644->3499`) | `2.91e-08` | `~100-144 kWh` (UMA, `1,707` acc-h) | `$5,007` |
| `#62` | Hyperscaler | `anthropics/knowledge-work-plugins` | `2042->502` | `98.8->66.7` | 280 | **`-20.8%`** (`6621->5247`) | `1.00e-12` | **`-16.7%` J** (`47.1 kWh` NVML) | `$6,144` |
| `#67` | CVE / OSS | `run-llama/llama_index` | `1189->1191` | `98.6->98.6` | 160 | **`-16.0%`** (`8122->6820`) | `1.76e-07` | **`-7.9%` J** (`22.8 kWh` NVML) | `$0` |
| `#93` | Enterprise | `cloudflare/agents` | `2123->365` | `97.6->53.4` | 120 | **`-53.8%`** (`13013->6016`) | `1.67e-11` | `~114-164 kWh` (UMA, `1,944` acc-h) | `$7,014` |
| `#3` | CVE / OSS | `langchain-ai/langchain` | `998->40` | `97.2->53.4` | 260 | **`-49.0%`** (`4391->2242`) | `1.00e-12` | **`-55.6%` J** (`80.6 kWh` NVML) | `$3,822` |
| `#83` | Hyperscaler | `microsoft/semantic-kernel` | `1478->480` | `97.2->81.1` | 120 | **`-29.7%`** (`8466->5952`) | `3.90e-08` | `~41-59 kWh` (UMA, `699` acc-h) | `$3,981` |
| `#91` | Enterprise | `SalesforceAIResearch/Beagle` | `1490->340` | `95.6->53.4` | 120 | **`-22.5%`** (`9481->7352`) | `6.74e-06` | `~35-50 kWh` (UMA, `592` acc-h) | `$4,587` |
| `#77` | Hyperscaler | `awslabs/mcp` | `1766->146` | `85.8->0.0` | 120 | **`-62.6%`** (`13230->4947`) | `1.67e-11` | `~135-194 kWh` (UMA, `2,301` acc-h) | `$6,462` |
| `#86` | Hyperscaler | `openai/codex` | `1534->188` | `85.8->56.2` | 120 | **`-46.8%`** (`9160->4877`) | `2.53e-09` | `~70-101 kWh` (UMA, `1,190` acc-h) | `$5,370` |
| `#73` | Hyperscaler | `xai-org/plugin-marketplace` | `2293->515` | `85.8->66.7` | 120 | **`-37.1%`** (`10871->6834`) | `4.68e-07` | `~66-95 kWh` (UMA, `1,121` acc-h) | `$7,095` |
| `#92` | Enterprise | `databricks/databricks-agent-skills` | `1617->154` | `85.8->56.2` | 120 | **`-37.0%`** (`10384->6542`) | `3.99e-06` | `~62-90 kWh` (UMA, `1,067` acc-h) | `$5,838` |
| `#37` | CVE / OSS | `unclecode/crawl4ai` | `2012->649` | `85.8->61.9` | 240 | **`-30.7%`** (`7345->5092`) | `1.11e-10` | **`-17.4%` J** (`46.4 kWh` NVML) | `$5,436` |
| `#70` | Hyperscaler | `xai-org/grok-prompts` | `1089->336` | `85.3->56.2` | 100 | **`-49.2%`** (`7325->3722`) | `7.79e-10` | `~59-85 kWh` (UMA, `1,001` acc-h) | `$3,006` |
| `#97` | Enterprise | `stripe/ai` | `2292->339` | `83.1->0.0` | 100 | **`-63.5%`** (`10203->3722`) | `6.57e-09` | `~105-152 kWh` (UMA, `1,800` acc-h) | `$7,794` |
| `#100` | Consultancy | `mckinsey/agents-at-scale-ark` | `2246->517` | `83.1->33.8` | 80 | **`-49.1%`** (`13114->6673`) | `3.71e-08` | `~105-151 kWh` (UMA, `1,789` acc-h) | `$6,900` |
| `#101` | Enterprise | `mistralai/mistral-vibe` | `2346->361` | `83.1->0.0` | 100 | **`-46.7%`** (`8948->4772`) | `1.26e-06` | `~68-98 kWh` (UMA, `1,160` acc-h) | `$7,920` |
| `#107` | Silicon | `amd/gaia` | `1907->117` | `83.1->0.0` | 100 | **`-40.5%`** (`9677->5758`) | `3.47e-09` | `~64-92 kWh` (UMA, `1,088` acc-h) | `$7,143` |
| `#90` | Consultancy | `Accenture/mcp-bench` | `1931->333` | `83.1->0.0` | 100 | **`-40.3%`** (`11285->6738`) | `2.07e-05` | `~74-107 kWh` (UMA, `1,263` acc-h) | `$6,378` |
| `#95` | Consultancy | `Accenture/mercury` | `1855->351` | `83.1->0.0` | 100 | **`-40.1%`** (`11072->6632`) | `2.91e-09` | `~72-104 kWh` (UMA, `1,233` acc-h) | `$6,003` |
| `#63` | Hyperscaler | `anthropics/claude-for-legal` | `2196->670` | `83.1->33.8` | 180 | **`-37.4%`** (`9248->5786`) | `1.00e-12` | **`-17.0%` J** (`53.2 kWh` NVML) | `$6,087` |

---

## 5. Bare-Metal NVML CUDA Energy Winners vs. `Law 90.92` Holdbacks

**TL;DR:** Out of `30` deeds with direct hardware NVML wattmeter telemetry, **`22` achieved net bare-metal GPU Joule reductions** (up to **`-61.2%` J** pooled / `-77.5%` J single-node peak), while **`8` did not save Joules** on automated drafts and are transparently held back per **Law `90.92`**.

### Verified NVML Energy Winners (Top 10)
| ID | Repository | Runs | CUDA Energy (`Ctrl -> LEX`) | Saved `kWh / 1M` (PUE `1.3`) | Latency Delta |
| :-: | :--- | ---: | :---: | ---: | :---: |
| `#39` | `mem0ai/mem0` | 120 | `473.1 -> 183.8 J` (**`-61.2%`**) | **`104.5 kWh`** | `-39.6%` |
| `#38` | `FoundationAgents/MetaGPT` | 40 | `611.4 -> 265.9 J` (**`-56.5%`**) | **`124.8 kWh`** | `-45.9%` |
| `#59` | `anthropics/claude-code` | 180 | `752.6 -> 333.6 J` (**`-55.7%`**) | **`151.3 kWh`** | `-51.8%` |
| `#3` | `langchain-ai/langchain` | 260 | `401.6 -> 178.5 J` (**`-55.6%`**) | **`80.6 kWh`** | `-49.0%` |
| `#42` | `openai/openai-agents-python` | 120 | `578.4 -> 292.4 J` (**`-49.5%`**) | **`103.3 kWh`** | `-11.5%` |
| `#51` | `knowledge-ukraine/medlocalgpt` | 260 | `641.8 -> 333.0 J` (**`-48.1%`**) | **`111.5 kWh`** | `-38.0%` |
| `#64` | `anthropics/financial-services` | 180 | `910.7 -> 740.6 J` (**`-18.7%`**) | **`61.4 kWh`** | `-30.7%` |
| `#57` | `avibe-bot/avibe` | 120 | `537.4 -> 439.5 J` (**`-18.2%`**) | **`35.3 kWh`** | `-28.6%` |
| `#37` | `unclecode/crawl4ai` | 240 | `736.2 -> 607.8 J` (**`-17.4%`**) | **`46.4 kWh`** | `-30.7%` |
| `#63` | `anthropics/claude-for-legal` | 180 | `865.5 -> 718.2 J` (**`-17.0%`**) | **`53.2 kWh`** | `-37.4%` |

### Transparent `Law 90.92` Energy Holdbacks (`lex_j >= ctrl_j` — Excluded From PR Filing)
| ID | Repository | Runs | CUDA Energy (`Ctrl -> LEX`) | Reason Held Back |
| :-: | :--- | ---: | :---: | :--- |
| `#43` | `anthropics/claude-quickstarts` | 240 | `578.8 -> 726.0 J` (`+25.4%`) | Longer decode on automated 12B draft; requires frontier rewrite + re-soak |
| `#48` | `android/skills` | 140 | `574.4 -> 697.2 J` (`+21.4%`) | Longer decode on automated 12B draft; requires frontier rewrite + re-soak |
| `#36` | `headroomlabs-ai/headroom` | 140 | `713.1 -> 776.4 J` (`+8.9%`) | Longer decode on automated 12B draft; requires frontier rewrite + re-soak |
| `#49` | `openai/openai-cookbook` | 120 | `607.3 -> 649.8 J` (`+7.0%`) | Longer decode on automated 12B draft; requires frontier rewrite + re-soak |
| `#65` | `langflow-ai/langflow` | 160 | `796.6 -> 846.6 J` (`+6.3%`) | Longer decode on automated 12B draft; requires frontier rewrite + re-soak |
| `#45` | `openai/evals` | 140 | `540.3 -> 564.9 J` (`+4.6%`) | Longer decode on automated 12B draft; requires frontier rewrite + re-soak |
| `#66` | `BerriAI/litellm` | 140 | `497.0 -> 519.6 J` (`+4.5%`) | Longer decode on automated 12B draft; requires frontier rewrite + re-soak |
| `#69` | `microsoft/autogen` | 160 | `744.3 -> 755.1 J` (`+1.4%`) | Longer decode on automated 12B draft; requires frontier rewrite + re-soak |

---

## 6. Governance & Reproducibility Audit

**TL;DR:** Zero automated external filings occurred overnight (`Law 80.81`); all `10,001` bare-metal telemetry rows are SHA-256 backed up across dual storage targets with `0` PII/SKU leaks.

- **Active Live Upstream PRs (Cryptographically SSH-Signed & `verified=true`):** `anthropics/knowledge-work-plugins#1522` (`18dcdb3`), `mckinsey/agents-at-scale-ark#4190` (`3455c60`), `knowledge-ukraine/medlocalgpt#25` (`aa6aff0`).
- **Model Origin Compliance:** 100% US/Western open-weight models (`gemma4:26b`, `gemma4:31b`, `gemma4:12b`, `gpt-oss:20b`); zero PRC/Russian models; zero external PRs against PRC/Russian repos.
- **Energy & Storm Hygiene (`Law 120`):** Overnight runs executed strictly in low-watt Apple Silicon Mac Mode with automated smart-meter/CT failover protection active throughout.
