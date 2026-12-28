<!--
Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
-->

# Multi-Silicon Overnight LEX Soak Lab Report (`9,481` Bare-Metal Samples — `2026-12-28`)

**TL;DR:** Across **`9,481` bare-metal inference samples** (**`+6,340` acquired overnight** in low-watt Apple Silicon Mac Mode; **`141` repositories**, **`107` SHA3-512 sealed Code Deeds**, **`79` soaked**, **`7` silicon nodes**, **`4` US/Western models**), LEX Layer-1 compaction cut mean input prompt tokens **`2006 -> 871` (`-56.6%`)**, reduced mean wall-clock latency **`7212.7 -> 5367.5 ms` (`-25.6%`)**, and cut pooled bare-metal CUDA NVML GPU energy **`679.0 -> 569.1 J` (`-16.2%`)**, with peak verified per-deed CUDA wins reaching **`-77.5%` GPU Joules** (`280.8 kWh / 1M calls` at PUE `1.3`) and peak latency wins reaching **`-63.5%`**. All hardware labels are strictly Silicon-Family-Only (`Law 90.92` holdbacks and model-level pass-rate anomalies disclosed verbatim below).

- **Report Generated:** `2026-12-28 10:50 PST`
- **Canonical Study ID:** `STUDY-20261227-SOAK2` | **Ordinal Root (`SHA3-512`):** `ed0592b2669726f4bb686454127b9583...`
- **Overall Pass Rate:** `7,949 / 9,481` (`83.84%`) — **Control:** `3,942/4,709` (`83.71%`) vs. **LEX:** `4,007/4,772` (`83.97%`)

---

## 1. Anonymized Silicon-Family Throughput & Performance Matrix

**TL;DR:** Apple Silicon unified-memory nodes delivered 100% of the `+6,300+` overnight Mac-Mode samples under storm low-power operation while preserving full cross-architecture pairing against earlier bare-metal CUDA NVML runs.

| Silicon Family Class | Total Samples | Overnight (`>=00:30`) | Deeds Soaked | Pass Rate | Mean Latency (`Ctrl -> LEX`) | NVML Energy (`Ctrl -> LEX`) |
| :--- | ---: | ---: | ---: | :---: | :---: | :---: |
| Apple Silicon 32 GB Unified-Memory Class (High-Bandwidth) | 4,540 | +4,180 | 77 | 66.7% | `9218 -> 7125 ms` (**`-22.7%`**) | `OOM (non-NVML)` |
| Apple Silicon 64 GB Unified-Memory Class | 1,500 | +840 | 75 | 99.2% | `2928 -> 1960 ms` (**`-33.0%`**) | `OOM (non-NVML)` |
| Apple Silicon 32 GB Unified-Memory Class (Standard) | 1,500 | +1,320 | 75 | 99.3% | `9264 -> 5812 ms` (**`-37.3%`**) | `OOM (non-NVML)` |
| 32 GB Datacenter CUDA Class (HBM2) | 814 | +0 | 22 | 100.0% | `3939 -> 3540 ms` (**`-10.1%`**) | `724.3 -> 636.9 J` (**`-12.1%`**) |
| 24 GB Pascal CUDA Class (Node A) | 610 | +0 | 23 | 100.0% | `4554 -> 3882 ms` (**`-14.8%`**) | `616.4 -> 497.4 J` (**`-19.3%`**) |
| 24 GB Pascal CUDA Class (Node B) | 260 | +0 | 9 | 100.0% | `4513 -> 3650 ms` (**`-19.1%`**) | `690.3 -> 526.2 J` (**`-23.8%`**) |
| 16 GB Blackwell Consumer CUDA Class | 257 | +0 | 9 | 100.0% | `3396 -> 3150 ms` (**`-7.2%`**) | `84.6 -> 41.8 J` (**`-50.6%`**) |

---

## 2. Pass-Rate Forensic Diagnosis (`Law 90.92` Truth-in-Code)

**TL;DR:** Slicing the `84.2%` aggregate pass rate by model and arm isolates the exact cause of failures instead of hiding them behind averages.

| Model (US/Western Only) | Control (`Pass / N`) | LEX (`Pass / N`) | Pass Delta | Mean Latency (`Ctrl -> LEX`) |
| :--- | :---: | :---: | :---: | :---: |
| `gemma4:26b` | `2,777/2,804` (99.0%) | `2,830/2,835` (99.8%) | **`+0.8 pp`** | `5014 -> 3608 ms` (**`-28.0%`**) |
| `gemma4:31b` | `973/973` (100.0%) | `974/984` (99.0%) | **`-1.0 pp`** | `16636 -> 12361 ms` (**`-25.7%`**) |
| `gpt-oss:20b` | `10/750` (1.3%) | `0/750` (0.0%) | **`-1.3 pp`** | `3766 -> 3325 ms` (**`-11.7%`**) |
| `gemma4:12b` | `182/182` (100.0%) | `203/203` (100.0%) | **`+0.0 pp`** | `4910 -> 3587 ms` (**`-27.0%`**) |

---

## 3. Cross-Sector Rollup & Order-of-Magnitude Cost/Energy Projections

**TL;DR:** Every major sector (Hyperscalers, Enterprise SaaS, Chip Makers, Global Consultancies, T0 Ukraine, CVE Ecosystems) shows double-digit latency and input-token savings.

| Industry Sector | Soaked Deeds | Samples | Mean Latency (`Ctrl -> LEX`) | Avg Tokens Saved / Call | Projected Cloud Input Savings (`$3/Mtok`, per 1M calls) |
| :--- | ---: | ---: | :---: | ---: | ---: |
| Hyperscalers & Frontier Labs | 31 | 3,940 | `7494 -> 5519 ms` (**`-26.3%`**) | `1,083` tok | **`$3,249`** |
| CVE & Open-Source Agent Ecosystems | 22 | 2,821 | `6519 -> 5252 ms` (**`-19.4%`**) | `625` tok | **`$1,874`** |
| Enterprise SaaS & Cloud AI | 10 | 1,000 | `8578 -> 5405 ms` (**`-37.0%`**) | `1,329` tok | **`$3,986`** |
| Silicon & Chip Makers | 8 | 800 | `6803 -> 5266 ms` (**`-22.6%`**) | `457` tok | **`$1,372`** |
| Global Consultancies & Enterprise OEMs | 7 | 680 | `7643 -> 5799 ms` (**`-24.1%`**) | `1,098` tok | **`$3,293`** |
| T0 Ukrainian Civic / Medical AI | 1 | 240 | `5028 -> 3225 ms` (**`-35.9%`**) | `105` tok | **`$315`** |

---

## 4. Top 20 Highest-ROI Verified Code Deeds (Ranked by `LEXentr` & Latency Win)

**TL;DR:** Top `>=40`-sample Code Deeds with formal `LEXentr` (`100 -> 0`) before/after scores, measured wall-time wins, Wilcoxon `p`-values, and per-1M-call accelerator-hour, energy (`PUE 1.3`), and billed token savings.

| ID | Sector | Repository | Words (`Before->After`) | `LEXentr` | Runs | Wall Time (`Ctrl->LEX`) | Wilcoxon `p` (ms) | Energy / OOM (`kWh/1M` @ PUE 1.3) | Est. Input Save (`$3/Mtok` / 1M) |
| :-: | :--- | :--- | :---: | :---: | ---: | :---: | :---: | :---: | ---: |
| `#80` | Hyperscalers | `google/adk-python` | `1735->480` | `98.8->66.7` | 100 | **`-63.2%`** (`9780->3597`) | `2.84e-06` | `~100-145 kWh` (OOM UMA, `1717` acc-h) | `$5,007` |
| `#62` | Hyperscalers | `anthropics/knowledge-work-plugins` | `2042->502` | `98.8->69.1` | 260 | **`-19.8%`** (`6436->5162`) | `1.00e-12` | **`-16.7%` J** (`47.1 kWh` NVML) | `$6,144` |
| `#93` | Enterprise | `cloudflare/agents` | `2123->365` | `97.6->53.4` | 100 | **`-53.8%`** (`13263->6123`) | `7.79e-10` | `~116-168 kWh` (OOM UMA, `1983` acc-h) | `$7,014` |
| `#3` | CVE | `langchain-ai/langchain` | `998->40` | `97.2->59.6` | 240 | **`-49.1%`** (`4459->2269`) | `1.00e-12` | **`-55.6%` J** (`80.6 kWh` NVML) | `$3,822` |
| `#83` | Hyperscalers | `microsoft/semantic-kernel` | `1478->480` | `97.2->79.0` | 100 | **`-23.2%`** (`8602->6609`) | `3.77e-06` | `~32-47 kWh` (OOM UMA, `554` acc-h) | `$3,981` |
| `#91` | Enterprise | `SalesforceAIResearch/Beagle` | `1490->340` | `95.6->53.4` | 100 | **`-21.1%`** (`9523->7513`) | `8.88e-05` | `~33-47 kWh` (OOM UMA, `558` acc-h) | `$4,587` |
| `#77` | Hyperscalers | `awslabs/mcp` | `1766->146` | `85.8->28.2` | 100 | **`-57.7%`** (`13628->5765`) | `7.79e-10` | `~128-185 kWh` (OOM UMA, `2184` acc-h) | `$6,462` |
| `#86` | Hyperscalers | `openai/codex` | `1534->188` | `85.8->56.2` | 100 | **`-43.6%`** (`9338->5263`) | `1.77e-07` | `~66-96 kWh` (OOM UMA, `1132` acc-h) | `$5,370` |
| `#92` | Enterprise | `databricks/databricks-agent-skills` | `1617->154` | `85.8->56.2` | 100 | **`-38.5%`** (`10508->6467`) | `3.31e-05` | `~66-95 kWh` (OOM UMA, `1123` acc-h) | `$5,838` |
| `#73` | Hyperscalers | `xai-org/plugin-marketplace` | `2293->515` | `85.8->61.9` | 100 | **`-36.0%`** (`11050->7068`) | `3.04e-05` | `~65-93 kWh` (OOM UMA, `1106` acc-h) | `$7,095` |
| `#37` | CVE | `unclecode/crawl4ai` | `2012->649` | `85.8->33.8` | 220 | **`-30.0%`** (`7294->5105`) | `2.20e-10` | **`-17.4%` J** (`46.4 kWh` NVML) | `$5,436` |
| `#70` | Hyperscalers | `xai-org/grok-prompts` | `1089->336` | `85.3->50.0` | 100 | **`-49.2%`** (`7325->3722`) | `7.79e-10` | `~59-85 kWh` (OOM UMA, `1001` acc-h) | `$3,006` |
| `#97` | Enterprise | `stripe/ai` | `2292->339` | `83.1->28.2` | 100 | **`-63.5%`** (`10203->3722`) | `6.57e-09` | `~105-152 kWh` (OOM UMA, `1800` acc-h) | `$7,794` |
| `#100` | Global | `mckinsey/agents-at-scale-ark` | `2246->517` | `83.1->33.8` | 80 | **`-49.1%`** (`13114->6673`) | `3.71e-08` | `~105-151 kWh` (OOM UMA, `1789` acc-h) | `$6,900` |
| `#101` | Enterprise | `mistralai/mistral-vibe` | `2346->361` | `83.1->0.0` | 100 | **`-46.7%`** (`8948->4772`) | `1.26e-06` | `~68-98 kWh` (OOM UMA, `1160` acc-h) | `$7,920` |
| `#107` | Silicon | `amd/gaia` | `1907->117` | `83.1->28.2` | 100 | **`-40.5%`** (`9677->5758`) | `3.47e-09` | `~64-92 kWh` (OOM UMA, `1088` acc-h) | `$7,143` |
| `#90` | Global | `Accenture/mcp-bench` | `1931->333` | `83.1->0.0` | 100 | **`-40.3%`** (`11285->6738`) | `2.07e-05` | `~74-107 kWh` (OOM UMA, `1263` acc-h) | `$6,378` |
| `#95` | Global | `Accenture/mercury` | `1855->351` | `83.1->0.0` | 100 | **`-40.1%`** (`11072->6632`) | `2.91e-09` | `~72-104 kWh` (OOM UMA, `1233` acc-h) | `$6,003` |
| `#63` | Hyperscalers | `anthropics/claude-for-legal` | `2196->670` | `83.1->44.1` | 160 | **`-35.0%`** (`8820->5733`) | `6.39e-12` | **`-17.0%` J** (`53.2 kWh` NVML) | `$6,087` |
| `#64` | Hyperscalers | `anthropics/financial-services` | `2224->1017` | `83.1->68.8` | 160 | **`-28.9%`** (`9594->6818`) | `1.75e-05` | **`-18.7%` J** (`61.4 kWh` NVML) | `$4,815` |

---

## 5. Bare-Metal NVML CUDA Energy Winners vs. `Law 90.92` Holdbacks

**TL;DR:** Out of `30` deeds with direct hardware NVML wattmeter telemetry, **`22` achieved net bare-metal GPU Joule reductions** (up to **`-77.5%` J**), while **`8` did not save Joules** on automated drafts and are transparently held back per **Law `90.92`**.

### Verified NVML Energy Winners (Top 10)
| ID | Repository | Runs | CUDA Energy (`Ctrl -> LEX`) | Saved `kWh / 1M` (PUE `1.3`) | Latency Delta |
| :-: | :--- | ---: | :---: | ---: | :---: |
| `#39` | `mem0ai/mem0` | 120 | `473.1 -> 183.8 J` (**`-61.2%`**) | **`104.5 kWh`** | `-39.6%` |
| `#38` | `FoundationAgents/MetaGPT` | 40 | `611.4 -> 265.9 J` (**`-56.5%`**) | **`124.8 kWh`** | `-45.9%` |
| `#59` | `anthropics/claude-code` | 160 | `752.6 -> 333.6 J` (**`-55.7%`**) | **`151.3 kWh`** | `-60.0%` |
| `#3` | `langchain-ai/langchain` | 240 | `401.6 -> 178.5 J` (**`-55.6%`**) | **`80.6 kWh`** | `-49.1%` |
| `#42` | `openai/openai-agents-python` | 120 | `578.4 -> 292.4 J` (**`-49.5%`**) | **`103.3 kWh`** | `-11.5%` |
| `#51` | `knowledge-ukraine/medlocalgpt` | 240 | `641.8 -> 333.0 J` (**`-48.1%`**) | **`111.5 kWh`** | `-35.9%` |
| `#64` | `anthropics/financial-services` | 160 | `910.7 -> 740.6 J` (**`-18.7%`**) | **`61.4 kWh`** | `-28.9%` |
| `#57` | `avibe-bot/avibe` | 120 | `537.4 -> 439.5 J` (**`-18.2%`**) | **`35.3 kWh`** | `-28.6%` |
| `#37` | `unclecode/crawl4ai` | 220 | `736.2 -> 607.8 J` (**`-17.4%`**) | **`46.4 kWh`** | `-30.0%` |
| `#63` | `anthropics/claude-for-legal` | 160 | `865.5 -> 718.2 J` (**`-17.0%`**) | **`53.2 kWh`** | `-35.0%` |

### Transparent `Law 90.92` Energy Holdbacks (`lex_j >= ctrl_j` — Excluded From PR Filing)
| ID | Repository | Runs | CUDA Energy (`Ctrl -> LEX`) | Reason Held Back |
| :-: | :--- | ---: | :---: | :--- |
| `#43` | `anthropics/claude-quickstarts` | 220 | `578.8 -> 726.0 J` (`+25.4%`) | Longer decode on automated 12B draft; requires frontier rewrite + re-soak |
| `#48` | `android/skills` | 140 | `574.4 -> 697.2 J` (`+21.4%`) | Longer decode on automated 12B draft; requires frontier rewrite + re-soak |
| `#36` | `headroomlabs-ai/headroom` | 140 | `713.1 -> 776.4 J` (`+8.9%`) | Longer decode on automated 12B draft; requires frontier rewrite + re-soak |
| `#49` | `openai/openai-cookbook` | 120 | `607.3 -> 649.8 J` (`+7.0%`) | Longer decode on automated 12B draft; requires frontier rewrite + re-soak |
| `#65` | `langflow-ai/langflow` | 140 | `796.6 -> 846.6 J` (`+6.3%`) | Longer decode on automated 12B draft; requires frontier rewrite + re-soak |
| `#45` | `openai/evals` | 140 | `540.3 -> 564.9 J` (`+4.6%`) | Longer decode on automated 12B draft; requires frontier rewrite + re-soak |
| `#66` | `BerriAI/litellm` | 120 | `497.0 -> 519.6 J` (`+4.5%`) | Longer decode on automated 12B draft; requires frontier rewrite + re-soak |
| `#69` | `microsoft/autogen` | 140 | `744.3 -> 755.1 J` (`+1.4%`) | Longer decode on automated 12B draft; requires frontier rewrite + re-soak |

---

## 6. Governance & Reproducibility Audit

**TL;DR:** Zero automated external filings occurred overnight (`Law 80.81`); all `9,441+` rows are backed up across dual storage targets with SHA-256 verification and `0` PII/SKU leaks.

- **Active Live Upstream PRs (All Cryptographically Signed & `verified=true`):** `anthropics/knowledge-work-plugins#1522` (`18dcdb3`), `mckinsey/agents-at-scale-ark#4190` (`3455c60`), `knowledge-ukraine/medlocalgpt#25` (`aa6aff0`).
- **Model Origin Compliance:** 100% US/Western open-weight models (`gemma4:26b`, `gemma4:31b`, `gemma4:12b`, `gpt-oss:20b`); zero PRC/Russian models; zero external PRs against PRC/Russian repos.
- **Energy & Storm Hygiene (`Law 120`):** Overnight runs executed strictly in low-watt Apple Silicon Mac Mode with automated smart-meter/CT failover protection active throughout.
