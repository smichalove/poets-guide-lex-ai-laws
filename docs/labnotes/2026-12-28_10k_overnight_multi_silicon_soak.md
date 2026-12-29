<!--
Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
-->

# Multi-Silicon LEX Prompt-Compaction Lab Report & Field Triage Log (13,561 Local Open-Weight Runs · 2026-12-28/29)

## TL;DR — Empirical Findings & Scope

**Key Takeaways:** Across **`13,561` paired local inference runs** on four open-weight models (`gemma4:26b`, `gemma4:31b`, `gemma4:12b`, `gpt-oss:20b`) spanning **`7` anonymized silicon classes**, **`141` public repositories**, and **`107 / 107` SHA3-512 sealed prompt compactions**, Layer-1 prompt compaction deterministically reduced mean input tokens by **`-61.4%`** (`1,576 -> 609` tokens) and measured local wall-clock latency by **`-25.6%`** (`6,410.1 ± 8,208.6 ms -> 4,767.4 ± 4,422.7 ms`, cutting latency SD **`-46.1%`**):

- **Direct GPU-Rail NVML Energy (`3,666` NVML Runs Across `58` Deeds):** Pooled GPU board energy fell **`-13.3%`** (`525.1 ± 373.2 J -> 455.2 ± 288.7 J`; `42/58` deeds lower, `16/58` higher). **After strictly excluding all `13` overcompacted (`<14%` word retention) and uncompacted (`>=100%`) outliers**, the **clean `45`-deed cohort (`2,782` NVML runs)** retained **`-10.6%` pooled GPU energy reduction** (`515.0 ± 365.4 J -> 460.7 ± 285.3 J`, **`-21.9%` energy SD**, `29/45` lower, `16/45` higher).
- **Schema Compliance (Not Downstream Task Accuracy):** Across `12,061` `gemma4` runs, structural/schema pass rate averaged **`98.81%`** (`11,917 / 12,061`; `gemma4:26b`: **`+1.5 pp`** [`97.8% -> 99.3%`], `gemma4:31b`: `-0.9 pp` [`99.9% -> 99.0%`], `gemma4:12b`: `+0.0 pp` [`100.0%`]). **`1,490` of `1,634` total failures (`91.2%`)** isolated to `gpt-oss:20b`'s parser/channel mismatch (`10 / 1,500` pass). Downstream task accuracy (e.g., SWE-bench, LitQA) was **not** measured here and remains to be validated on each upstream repo's eval suite.
- **Experiment Energy Footprint vs. Cache-Miss Scenario Sensitivity:** Executing all `13,561` local runs consumed **`1.29–1.64 kWh`** of accelerator energy (`0.50 kWh` measured NVML GPU rail + `0.79–1.14 kWh` estimated Apple UMA @ `45–65 W`, excluding host/PSU/fan overhead). Under an explicit **cache-miss upper-bound sensitivity scenario** (`1M` uncached calls/repo across `107` repos, `100%` adoption, ignoring prefix/KV caching and continuous batching), projected savings span `2.6–3.8 MWh` (edge UMA, no datacenter PUE) to `14.5 MWh` (`250 W` datacenter GPU at `PUE 1.3`). Production API prefix caching substantially amortizes static prefill savings.
- **Initial Field Triage Log (Separate From Empirical Validation):** Part II documents `34` external GitHub filings (`10` PRs, `24` Issues across `31` repos; **`0 / 10` PRs merged to date**, `31` open, `3` bot/triage-closed) and `6` initial triage/contributor responses, alongside an archived non-peer-reviewed preprint ([`doi:10.5281/zenodo.25726812`](https://doi.org/10.5281/zenodo.25726812)) and public comments submitted to NIST SP 2400-102 (`NISTAML.061–067`).

> **Scope, Nomenclature & Independence Disclaimer:** Standalone personal independent engineering research (`is_legal_framework = False`); not a vendor benchmark and not endorsed by any employer. References to internal project checklists (`Law 80.81` manual-consent gate, `Law 90.92` negative-result disclosure, `Law 120` power stewardship) denote **author-defined engineering heuristics**, not legal statutes or external standards. All hardware telemetry is strictly Silicon-Family-Only.

### Study Parameters & Exact Row Accounting (`N = 13,561`)
- **Dataset Reconciliation:** `13,561` total rows = `6,740` `Control_ABAB` + `6,740` `LEX_ABAB` + `60` `LEX+HoistedSig_ABAB` + `21` pilot rows = **`9,640` Apple UMA runs** + **`3,921` CUDA runs** (`3,666` with NVML `joules > 0` + `255` early consumer Blackwell runs without NVML wattmeter logging).
- **Canonical Study ID:** `STUDY-20261227-SOAK2` | **Ordinal Root (`SHA3-512`):** `ed0592b2669726f4bb686454127b9583...`
- **Hardware Soak Completed:** `2026-12-28 15:30:01 PST` · **Field Triage Snapshot:** `2026-12-29 11:08 PST`
- **Archived Non-Peer-Reviewed Preprints (Zenodo):** Technical Guide [`10.5281/zenodo.25726812`](https://doi.org/10.5281/zenodo.25726812) · Governance Supplement [`10.5281/zenodo.25612406`](https://doi.org/10.5281/zenodo.25612406)

---

# Part I — Controlled Multi-Silicon Local Benchmark (`13,561` Runs)

## 1. Anonymized Silicon-Family Throughput, Dispersion & NVML Matrix

**TL;DR:** Reconciles all `13,561` rows (`9,640` Apple UMA + `3,921` CUDA; overall CUDA schema pass rate **`98.06%`** across `3,921` runs). LEX reduced both mean latency and latency standard deviation (`± SD`) across every silicon class; direct NVML GPU-rail energy (`3,666` runs) fell `-11.8%` to `-14.8%` across the three discrete CUDA servers.

| Silicon Family Class | Total Runs (`NVML`) | Deeds | Schema Pass | Mean Latency ± SD (`Ctrl -> LEX`, ms) | GPU-Rail NVML Energy ± SD (`Ctrl -> LEX`, J) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Apple Silicon 32 GB UMA (High-BW) | `5,660` (`0`) | 106 | 73.1%* | `8601 ± 11546 -> 6536 ± 5949` (**`-24.0%`**) | `Not measured (non-NVML)` |
| Apple Silicon 64 GB UMA | `2,080` (`0`) | 104 | 99.2% | `2857 ± 1289 -> 1901 ± 672` (**`-33.5%`**) | `Not measured (non-NVML)` |
| Apple Silicon 32 GB UMA (Std) | `1,900` (`0`) | 95 | 98.9% | `9391 ± 4491 -> 5731 ± 2430` (**`-39.0%`**) | `Not measured (non-NVML)` |
| 32 GB Datacenter CUDA (HBM2) | `1,654` (`1,654`) | 54 | 98.8% | `3002 ± 1754 -> 2681 ± 1452` (**`-10.7%`**) | `468.4 ± 420.4 -> 406.9 ± 363.4` (**`-13.1%`**) |
| 24 GB Pascal CUDA (Node A) | `1,090` (`1,090`) | 46 | 97.2% | `4296 ± 1890 -> 3843 ± 1235` (**`-10.5%`**) | `569.2 ± 326.1 -> 485.2 ± 215.8` (**`-14.8%`**) |
| 24 GB Pascal CUDA (Node B) | `920` (`920`) | 42 | 97.2% | `4087 ± 1843 -> 3733 ± 1106` (**`-8.7%`**) | `573.3 ± 320.0 -> 505.0 ± 183.0` (**`-11.9%`**) |
| 16 GB Blackwell Consumer CUDA | `257` (`2`) | 9 | 100.0% | `3423 ± 1191 -> 3337 ± 2433` (`-2.5%`) | `255` non-NVML runs (`2` NVML pilot rows) |
| **Total / Pooled** | **`13,561` (`3,666`)** | **107** | **87.95%** (`98.06%` CUDA) | **`6410 ± 8209 -> 4767 ± 4423`** (**`-25.6%`**) | **`525.1 ± 373.2 -> 455.2 ± 288.7`** (**`-13.3%`**) |

*Note: Apple 32 GB UMA (High-BW) hosted all `1,500` `gpt-oss:20b` runs (`1,490` parser-channel failures); excluding `gpt-oss:20b`, its `gemma4` schema pass rate is `98.8%`.*

---

## 2. Model-Level Schema Pass Rate & Latency Dispersion

**TL;DR:** Isolating the `87.95%` aggregate pass rate (`11,927 / 13,561`) by model shows `91.2%` of failures (`1,490 / 1,634`) occurred on `gpt-oss:20b` (`harmony`-channel mismatch; excluded via `--exclude-models` in later waves). Across all `12,061` `gemma4` runs, schema pass averaged **`98.81%`** (`gemma4:26b` `+1.5 pp`, `gemma4:31b` `-0.9 pp`, `gemma4:12b` `+0.0 pp`).

| Model (Local Open-Weight) | Total Runs | Control Schema Pass | LEX Schema Pass | Pass Delta | Mean Latency ± SD (`Ctrl -> LEX`, ms) |
| :--- | ---: | :---: | :---: | :---: | :---: |
| `gemma4:26b` (Sparse MoE) | 9,179 | `4,474 / 4,574` (97.8%) | `4,572 / 4,605` (99.3%) | **`+1.5 pp`** | `4608 ± 3544 -> 3399 ± 1979` (**`-26.2%`**) |
| `gemma4:31b` (Dense) | 1,977 | `982 / 983` (99.9%) | `984 / 994` (99.0%) | **`-0.9 pp`** | `16583 ± 16214 -> 12376 ± 6843` (**`-25.4%`**) |
| `gpt-oss:20b` (Excluded) | 1,500 | `10 / 750` (1.3%) | `0 / 750` (0.0%) | `-1.3 pp` | `3766 ± 1426 -> 3325 ± 215` (`-11.7%`) |
| `gemma4:12b` (Dense) | 905 | `442 / 442` (100.0%) | `463 / 463` (100.0%) | `+0.0 pp` | `7057 ± 6145 -> 4759 ± 2278` (**`-32.6%`**) |

---

## 3. Methodological Limitations & Scope Boundaries (Explicit Disclosures)

**TL;DR:** Transparently bounds what these `13,561` local runs prove — and what they do **not** prove — addressing five core peer-review threats to validity.

1. **Construct Validity (`Schema Pass Rate != Downstream Task Accuracy`):** The `passed` predicate verifies structural/schema output compliance (non-empty valid JSON / preserved anchors / error-free completion), **not** downstream benchmark accuracy (SWE-bench, LitQA, RLM pass@1). Notice `gemma4:31b` showed a `-0.9 pp` structural pass dip (`99.9% -> 99.0%`). Validating task quality requires each upstream repository's own evaluation harness.
2. **Decode-Length Confounder (`eval_tokens` Not Logged in `v3` Schema):** The `v3` `silicon_runs` PostgreSQL table persisted `prompt_tokens`, `wall_ms`, `avg_watts`, `joules`, `tok_per_sec`, and `passed`, but did **not** persist output `eval_tokens` as a standalone column. Because decode tokens dominate total GPU Joules, both individual energy wins and the `16` positive-Joule holdbacks (`+4.6%` to `+280.4%` J) are confounded by output-length variance rather than pure prefill reduction. Future schema `v4` will log `eval_tokens` and report `J / output_token`.
3. **Local Open-Weight Scope vs. Frontier Hyperscaler APIs:** All `13,561` empirical runs in this report executed locally on `gemma4` and `gpt-oss:20b`. While input prompt token counts (`-61.4%` mean) are deterministic and model-agnostic, frontier cloud API latency, KV-cache behavior, and output determinism on Claude, GPT, or Gemini were **not** directly benchmarked in this run set.
4. **Measurement Boundary & Cache-Miss `eROI` Sensitivity:** NVML telemetry captures **discrete GPU board rail energy only** (excluding host CPU, DRAM, cooling fans, PSU conversion, and network overhead). Furthermore, `kWh / 1M calls` (`PUE 1.3` applied strictly to datacenter GPU scenarios, not local Apple UMA) and `$3/Mtok` projections represent **uncached prefill upper-bound scenarios**; production serving stacks with prefix/KV caching and continuous batching amortize static system-prompt prefill costs substantially.
5. **Compaction Outlier Quarantine (`13 / 58` NVML Deeds Excluded From Clean Winners):** Automated sweeps included `7` overcompacted drafts below our `14%` word-retention floor (including `#130 ShishirPatil/gorilla` at `1,584 -> 4` words [`0.3%` retention] and `#3 langchain` at `998 -> 40` words [`4.0%`]) and `6` uncompacted drafts where `words_after >= words_before` (including `#67 run-llama/llama_index` [`1,189 -> 1,191` words, `$0` saved] and `#42 openai/openai-agents-python` [`461 -> 463` words]). All `13` are quarantined out of our clean NVML cohort below.

---

## 4. Clean-Cohort NVML Energy Winners (`0.14 <= Retention < 1.0`) vs. Holdbacks & Outliers

**TL;DR:** Filtering strictly to valid compactions (`0.14 <= retention < 1.0`, **`45` deeds, `2,782` NVML runs**) yields **`515.0 ± 365.4 J -> 460.7 ± 285.3 J` (`-10.6%` pooled GPU-rail J, `-21.9%` energy SD)**, with **`29 / 45` deeds saving GPU Joules** and **`16 / 45` held back** (`lex_j >= ctrl_j`).

### Top 15 Verified Clean-Cohort NVML Energy Winners (`>= 60` Total Runs · `0.14 <= Retention < 1.0`)
| ID | Repository | Words (`B->A`) | Runs (`NVML`) | Wall Time ± SD (`Ctrl -> LEX`, ms) | GPU-Rail NVML (`Ctrl -> LEX`, J) | Uncached DC `kWh/1M` (`PUE 1.3`) |
| :-: | :--- | :---: | :---: | :---: | :---: | ---: |
| `#39` | `mem0ai/mem0` | `582->277` | 120 (20) | `6449 ± 5973 -> 3897 ± 3292` (`-39.6%`) | `473.1 ± 90.0 -> 183.8 ± 12.1` (**`-61.2%`**) | `104.5` |
| `#38` | `FoundationAgents/MetaGPT` | `887->218` | 100 (40) | `4104 ± 1869 -> 2427 ± 1311` (`-40.9%`) | `611.4 ± 412.7 -> 265.9 ± 123.8` (**`-56.5%`**) | `124.8` |
| `#59` | `anthropics/claude-code` | `819->267` | 220 (80) | `5672 ± 5794 -> 2766 ± 2004` (`-51.2%`) | `564.2 ± 310.7 -> 255.9 ± 123.9` (**`-54.6%`**) | `111.3` |
| `#51` | `knowledge-ukraine/medlocalgpt` | `184->105` | 260 (140) | `5140 ± 4425 -> 3188 ± 2946` (`-38.0%`) | `641.8 ± 303.4 -> 333.0 ± 280.7` (**`-48.1%`**) | `111.5` |
| `#128` | `ollama/ollama` | `1928->745` | 80 (20) | `8226 ± 6753 -> 4526 ± 2892` (`-45.0%`) | `271.7 ± 151.1 -> 155.2 ± 8.6` (**`-42.9%`**) | `42.1` |
| `#83` | `microsoft/semantic-kernel` | `1478->480` | 180 (60) | `6767 ± 7635 -> 4748 ± 6391` (`-29.8%`) | `411.0 ± 148.6 -> 264.3 ± 94.8` (**`-35.7%`**) | `53.0` |
| `#100` | `mckinsey/agents-at-scale-ark` | `2246->517` | 140 (60) | `9112 ± 14191 -> 5118 ± 4116` (`-43.8%`) | `497.9 ± 297.0 -> 375.2 ± 122.1` (**`-24.6%`**) | `44.3` |
| `#70` | `xai-org/grok-prompts` | `1089->336` | 160 (60) | `5815 ± 6009 -> 3340 ± 1659` (`-42.6%`) | `414.8 ± 161.7 -> 318.3 ± 125.6` (**`-23.3%`**) | `34.9` |
| `#64` | `anthropics/financial-services` | `2224->1017` | 220 (80) | `8641 ± 13126 -> 6089 ± 4606` (`-29.5%`) | `688.0 ± 504.0 -> 553.7 ± 283.2` (**`-19.5%`**) | `48.5` |
| `#37` | `unclecode/crawl4ai` | `2012->649` | 240 (120) | `7345 ± 10514 -> 5092 ± 3282` (`-30.7%`) | `736.2 ± 491.4 -> 607.8 ± 288.6` (**`-17.4%`**) | `46.4` |
| `#57` | `avibe-bot/avibe` | `1815->545` | 160 (60) | `7846 ± 10292 -> 5731 ± 5706` (`-27.0%`) | `455.5 ± 219.9 -> 378.0 ± 117.4` (**`-17.0%`**) | `28.0` |
| `#63` | `anthropics/claude-for-legal` | `2196->670` | 220 (80) | `8147 ± 11026 -> 5237 ± 3685` (`-35.7%`) | `638.7 ± 450.6 -> 530.6 ± 285.7` (**`-16.9%`**) | `39.0` |
| `#2` | `langgenius/dify` | `173->77` | 237 (102) | `3945 ± 1536 -> 3333 ± 1280` (`-15.5%`) | `661.0 ± 368.5 -> 549.9 ± 415.0` (**`-16.8%`**) | `40.1` |
| `#93` | `cloudflare/agents` | `2123->365` | 180 (60) | `10043 ± 15387 -> 5209 ± 3791` (`-48.1%`) | `530.6 ± 346.4 -> 441.6 ± 161.1` (**`-16.8%`**) | `32.1` |
| `#62` | `anthropics/knowledge-work-plugins` | `2042->502` | 280 (140) | `6621 ± 4831 -> 5247 ± 3662` (`-20.8%`) | `779.5 ± 464.8 -> 649.1 ± 289.3` (**`-16.7%`**) | `47.1` |

### Quarantined Outliers (`13` NVML Deeds Excluded From Clean Winners) & Energy Holdbacks (`16` Deeds)
- **Overcompacted (`<14%` word retention, `7` deeds):** `#130 ShishirPatil/gorilla` (`1584->4w`, `0.3%`, benchmark fixture — rejected), `#3 langchain-ai/langchain` (`998->40w`, `4.0%`, `-55.6%` J — manual rewrite used for upstream), `#107 amd/gaia` (`1907->117w`, `6.1%`), `#77 awslabs/mcp` (`1766->146w`, `8.3%`), `#113 Capgemini` (`1572->145w`, `9.2%`), `#92 databricks` (`1617->154w`, `9.5%`), `#86 openai/codex` (`1534->188w`, `12.3%`).
- **Uncompacted / Inflated (`words_after >= words_before`, `6` deeds):** `#67 run-llama/llama_index` (`1189->1191w`, `$0` token savings), `#42 openai/openai-agents-python` (`461->463w`), `#61 anthropics/defending-code-reference-harness` (`1931->1935w`), `#60 anthropics/claude-code-action` (`502->505w`), `#1 Shubhamsaboo/awesome-llm-apps` (`1267->1276w`), `#54 kakagawa/llm-master-ua` (`163->167w`).
- **Negative-Result Energy Holdbacks (`16 / 45` clean NVML deeds with `lex_j >= ctrl_j` — Excluded From Filing):** `#72 xai-org/grok-build` (`100.8->383.6 J`, `+280.4%`), `#135 allenai/open-instruct` (`+123.3%`), `#133 ucbepic/docetl` (`+61.7%`), `#43 anthropics/claude-quickstarts` (`+25.4%`), `#48 android/skills` (`+21.4%`), `#80 google/adk-python` (`+18.1%` on automated draft), `#101 mistralai/mistral-vibe` (`+16.4%`), `#115 adobe/skills` (`+13.4%`), `#36 headroomlabs-ai/headroom` (`+8.9%`), `#96 vercel/ai` (`+7.8%`), `#49 openai/openai-cookbook` (`+7.0%`), `#45 openai/evals` (`+4.6%`), plus `4` additional automated drafts in PostgreSQL `lex_telemetry`.

---

## 5. Cross-Sector Prefill Summary & Upper-Bound Cost Sensitivity (`107` Deeds)

**TL;DR:** Summarizes deterministic input-token deltas and local latency across all `7` repository sectors. Dollar figures reflect an **uncached `$3/Mtok` sensitivity benchmark** (not realized production spend under prompt caching).

| Industry Sector | Deeds | Local Runs | Mean Latency (`Ctrl -> LEX`, ms) | Mean Input Tokens Saved / Call | Uncached Sensitivity (`$3/Mtok`, per 1M calls) |
| :--- | ---: | ---: | :---: | ---: | ---: |
| Hyperscalers & Frontier Labs | 32 | 5,080 | `6889 -> 5024` (**`-27.1%`**) | `1,138` tok | `$3,413` |
| CVE & Open-Source Agent Ecosystems | 28 | 3,741 | `6284 -> 5121` (**`-18.5%`**) | `619` tok | `$1,856` |
| Enterprise SaaS, Creative & Cloud AI | 14 | 1,620 | `6771 -> 4623` (**`-31.7%`**) | `1,478` tok | `$4,433` |
| Academia, Quantum, Aerospace & Research | 16 | 1,120 | `4164 -> 2884` (**`-30.7%`**) | `600` tok | `$1,801` |
| Silicon & Chip Makers | 9 | 880 | `6121 -> 4832` (**`-21.1%`**) | `669` tok | `$2,008` |
| Global Consultancies & Enterprise OEMs | 7 | 860 | `7048 -> 4821` (**`-31.6%`**) | `1,563` tok | `$4,690` |
| Civic / Medical Open-Source AI | 1 | 260 | `5140 -> 3188` (**`-38.0%`**) | `95` tok | `$284` |

---

# Part II — Initial Open-Source Field Triage Log & QA Post-Mortem (`2026-12-28` to `2026-12-29`)

## 6. Field Triage Summary (`34` Submissions · `0 / 10` PRs Merged Yet · Closed-Loop QA)

**TL;DR:** Treated strictly as an operational engineering triage log (distinct from Part I empirical measurements): across **`34` external filings (`10` PRs, `24` Issues across `31` repos)**, **`0 / 10` PRs have merged to date**, `31` threads remain open (`9` PRs, `22` Issues), `3` closed via automated triage bots, and `7` threads received initial maintainer/contributor triage within `<24` hours — yielding concrete pre-flight QA fixes now codified in `skills/lex-pr-filer/`.

### Initial Triage & QA Outcome Log (Snapshot `2026-12-29 11:08 PST`)
| Cohort | Filed | Open | Merged | Closed | Verified Triage Events & Honest QA Verdicts |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Pull Requests (Waves A/B/C)** | 10 | 9 | **0** | 1 | **QA MISS -> FIXED:** `avibe-bot/avibe#6868` (Codex caught dropped `references/*.md` test coverage -> fixed in `a9d2b28`, `11/11` pytest, Codex re-review approved; awaiting merge). **QA MISS:** `stripe/ai#663` (missed `.github/workflows/guard-skills.yml` read-only mirror). `langchain#42688` bot-closed (`require-issue-link` -> re-filed as `#42698`). `7` other signed PRs (`medlocalgpt#25`, `anthropics` x3, `awslabs/mcp#5428`, `mckinsey#4190`, `MetaGPT#2262`) queued. |
| **Core Ecosystem Issues** | 11 | 9 | — | 2 | `google/adk-python#9035` (contributor `@chelsealong` volunteering split PR; routed to `@sanketpatil06` with `needs review`), `langchain#42698` (`@swapnil1222589` volunteer PR pending scope), `amd/gaia#12062` (maintainer `@kovtcharov-amd` pushed back on cloud-Claude file-access constraints — issue-first prevented wasted PR), `claude-code#121183` (triage metadata touch), plus `5` open (`mistral-vibe`, `databricks`, `mem0`, `headroom`, `crawl4ai`); `2` closed (`langchain#42697`, `dify#49738`). |
| **Academic Wave 1 (`2026-12-28`)** | 4 | 4 | — | 0 | `stanfordnlp/dspy#11318` (contributor `@Dayyan-Saeed` drafted `-38%` compaction + updated snapshot + `247` passing tests, awaiting maintainer scope), `nasa/fprime#6716` (Project v2 + human maintainer `@thomas-bc-autowot` triage), `Qiskit/mcp-servers#236`, `OpenHands/OpenHands#21148`. |
| **Academic Wave 2 (`2026-12-29`)** | 4 | 4 | — | 0 | `Future-House/paper-qa#1394` (JSON `used_images` type contradiction + 5x Vision dedup), `snap-stanford/Biomni#401` (`L1136` Python `SyntaxError` in system prompt), `huggingface/smolagents#3646` (routed Issue-First by new `.github/workflows/pr_policy_check.yml` scan), `microsoft/RD-Agent#1636` (`qlib_rd_loop/prompts.yaml:7` trailing-comma JSON). |
| **Soak 2 Hybrid (`2026-12-29`)** | 5 | 5 | — | 0 | `pydantic/pydantic-ai#20861` (assigned to `@dsfaccini`, clarified post-load multi-turn context per `#20499`/`#19170`), `allenai/ai2-scholarqa-lib#74` (plain-text vs. JSON contradiction), `crewAIInc/crewAI#11708` (duplicated failure block + `NISTAML.062` memory guard), `camel-ai/camel#4690`, `browser-use/browser-use#6889`. (`3` already-clean repos skipped.) |

### Engineering Lessons Codified From Field Triage & Adversarial Review
1. **Closed-Loop Pre-Flight QA (`skills/lex-pr-filer`):** Both Day-1 QA misses (`avibe#6868` test coverage and `stripe/ai#663` workflow mirror guard) are now automated fail-closed checks in `skills/lex-pr-filer/scripts/lex_pr_filer.py` (`61/61` pytest passing, `0` hygiene violations), preventing bot-blocked PRs in Wave 2 & Soak 2 (`smolagents`, `pydantic-ai`, `crewAI`).
2. **Adversarial Hostile-Referee Audit (`2026-12-29`):** Prior to finalizing this revision, the draft PDF was audited under an identical `192`-word `LEXentr = 0.00` adversarial referee prompt across three models (Frontier Gemini, `gemma4:31b` Dense, `gemma4:26b` MoE). All three returned `REJECT` on the initial draft, catching `3` internal numerical mismatches, `13` compaction outliers, non-standard abbreviation ambiguity, `eval_tokens` schema omission, prefix-caching amortization, and rhetorical inflation — all directly remediated in this revision.
3. **Operational Power Stewardship:** Following completion of the `13,561`-run silicon soak, all three discrete GPU compute towers were powered down (`~400 W+` wall draw saved); a single idle host (`P8` GPU state, `0%` compute) runs a `~1s` read-only GitHub check every `45` minutes with manual approval required before any external reply.
4. **Standards & Archival Links:** Public comments submitted to `SP-2400-102@nist.gov` mapping static prompt-injection & skill-mirror auditing to `NISTAML.061–067` (automated tagging live in `skills/lexifier/` & `skills/lex-pr-filer/`); companion non-peer-reviewed technical preprint archived at [`doi:10.5281/zenodo.25726812`](https://doi.org/10.5281/zenodo.25726812).

---

*Typeset in **Palimpsest** · Repository: `smichalove/poets-guide-lex-ai-laws` · Archived Preprint DOI: [`10.5281/zenodo.25726812`](https://doi.org/10.5281/zenodo.25726812)*
