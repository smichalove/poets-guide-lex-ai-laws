<!--
Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
-->

# Financial Economics, `tokens/$` & Attenuated Cloud-to-Silicon Exchange Rate Methodology

**TL;DR:** This standalone methodology note explains—step by step, with zero hidden assumptions—how the LEX Prompting Teaching Monograph ([21-Page PDF (Google Drive)](https://drive.google.com/file/d/1h6RyZXpnzlfKtFwlK2-S0VdNUPy4hYlT/view?usp=sharing) · [Zenodo Reader](https://zenodo.org/records/25878091/preview/LEX_Lab_Notes_2027.pdf) · [Markdown](./labnotes/2026-12-28_10k_overnight_multi_silicon_soak.md#appendix-b--financial-economics-tokens--attenuated-cloud-to-silicon-exchange-rate)) converts deterministic prompt-token reductions (`917.39` Gemini BPE tokens/call cut across `181` clean public repositories, verified within **`0.2%`** against live Vertex AI `usage_metadata`) into **cache-attenuated cloud input savings (`$3,669.55`–`$10,898.55` per `1M` calls cold -> `$183.48`–`$544.93` at `100%` `95%`-off cache hit)** and pairs them with bare-metal V4 NVML wattmeter runs (`PUE = 1.3`) to produce an exact, offline-reproducible **Cloud-to-Silicon Variable Exchange Rate (`$28.28`–`$304.70 / kWh_DC` cold -> `$1.41`–`$15.24 / kWh_DC` warm)**.

### Visual Summary — Two Views of the Same Verified Numbers

- **Executive / MBA / CFO View (15-Second Boardroom Brief):**
  ![Figure 8. Executive Financial Brief — The Business Case for Prompt Compaction (MBA / CFO View): -59% paid prompt input, before/after cloud invoices, cache-discounted operating profiles, and three CFO decision guardrails.](./labnotes/figures/fig8_financial_executive_mba_brief.png)

- **Engineering / Economist View (Exact Attenuation Curve & `$/kWh_DC` Exchange Rate):**
  ![Figure 7. Financial Economics, tokens/$ and Attenuated Cloud-to-Silicon Exchange Rate across 0% to 100% cache-hit rates and V4 NVML silicon analogs.](./labnotes/figures/fig7_financial_methodology_exchange_rate.png)

> **Scope & Independence Disclaimer:** Standalone personal independent engineering research (`is_legal_framework = False`); not vendor pricing guidance and not endorsed by any employer. Every number in this document is reproducible offline in IEEE-754 double precision via `python3 scripts/compute_financial_appendix.py` (`75/75` pytest passing; `0` public-hygiene violations).

---

## Plain-English Primer (How to Read This Model in 60 Seconds)

- **`tokens/$` ("Reverse Miles Per Gallon"):** How many input tokens `$1.00` buys (`1,000,000 / P_eff`). On uncached `Gemini 4 Carbon` Global Standard (`$4.00 / 1M`), `$1.00` buys `250,000` tokens. When prompt caching cuts read rates by `95%` (`$0.20 / 1M`), `$1.00` buys `5,000,000` tokens—so dollar savings per trimmed token **attenuate by `20x`** as cache hits rise from `0% -> 100%`.
- **Why Anchor on the Most Expensive Model-Card Tier?** Anchoring on the official top-of-card Vertex AI / Gemini ceiling (`Gemini Titanium` at `$6.00` Std Global to `$11.88` Priority Non-Global per 1M input; live-verified `Gemini 4 Carbon` at `$4.00`–`$7.92`) gives a transparent upper-bound ceiling that attenuates linearly downward for every cheaper model and every higher cache-hit rate—eliminating cherry-picked single-point ROI headlines.
- **Exact `PUE = 1.3` Energy-Exchange Identity:** Converting bare-metal GPU Joules (`1 kWh = 3,600 kJ`) into datacenter wall electricity at `PUE = 1.3` yields `DC_kWh / 1M calls = (1 - h_loc) * (Delta_J / 3.6) * 1.3`. On every single row of the exchange table, `(Cloud $/kWh_DC) * (Bare-Metal kJ_NVML/$) = 3,600 / 1.3 = 2,769.23 kJ_NVML / kWh_DC` identically.

---

## Step-by-Step 6-Stage Methodology

### Stage 1 — Reconcile Every Prompt Cohort Without Silent Drops (Table B1)
Starting from live PostgreSQL `lex_telemetry.prompt_defects`, every cohort filter leaves a verifiable audit trail rather than silently dropping records:

| Prompt Cohort | `N` | DB `1.33x` Heuristic (`Before -> After`) | DB Cut (`Mean / %`) | Gemini BPE (`Before -> After`) | Gemini BPE Cut (`Total / Mean / %`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **All Audited Deeds** | 202 | `236,015 -> 89,219` | `726.71` / `-62.20%` | *(2 rows lack `non_dense_text`)* | — |
| **Non-Null Paired Texts** | 200 | `234,098 -> 87,418` | `733.40` / `-62.66%` | `324,073 -> 133,538` | `190,535` / **`952.67`** / **`-58.79%`** |
| **Clean-Gated (`0.14–0.99`)** *(Primary)* | **181** | `207,511 -> 77,440` | `718.62` / `-62.68%` | `281,082 -> 115,035` | **`166,047`** / **`917.39`** / **`-59.07%`** |
| **V4 Soaked Clean Repos** | 127 | `139,921 -> 52,499` | `688.36` / `-62.48%` | `184,897 -> 77,015` | `107,882` / `849.46` / `-58.35%` |
| **V4 `26b` Cold Subset** | 126 | `139,652 -> 52,268` | `693.52` / `-62.57%` | `184,647 -> 76,782` | `107,865` / `856.07` / `-58.42%` |
| **V4 `31b` Subset (Heavier)** | 37 | `84,447 -> 21,370` | `1,704.78` / `-74.69%` | `112,293 -> 32,212` | `80,081` / `2,164.35` / `-71.31%` |

- **Tokenizer Jitter Discovery:** Probing live `count_tokens` surfaced `<= 0.16%` server-side jitter (`~28–38` tokens across identical repeats) on `gemini-4-carbon`, while `gemini-4-neon`, `gemini-3.1-pro-preview`, and `gemini-2.5-pro` share the exact Gemini BPE vocabulary with **`0%` jitter (`3/3` identical repeats)**. All financial tables lock to that deterministic Gemini BPE baseline while preserving the `1.33x` DB heuristic row for provenance.

### Stage 2 — Verify Pre-Call Tokenization Against Live Vertex AI Billing (`usage_metadata`)
Using synchronous (non-batch) `google.genai.Client` on `gemini-4-carbon` (`defect_id=3`, `max_output_tokens=32`, `temperature=0.0`), we verified that pre-call `count_tokens` tracks actual billed `usage_metadata.prompt_token_count` within **`0.2%`**:
- **Control:** `count_tokens = 1,432` -> billed `prompt_token_count = 1,473` (`+41` wrapper tokens).
- **LEX:** `count_tokens = 75` -> billed `prompt_token_count = 119` (`+44` wrapper tokens).
- **Net Input Delta:** `-1,357` pre-call (`-94.8%`) vs. **`-1,354` billed (`-91.9%`)** — chat-template wrapper overhead cancels out cleanly in `Delta_tok`.
- **Thinking-Token Billing Verified:** `thoughts_token_count = 32` billed at the `5x` output rate (`$20 / 1M` on Carbon Global Standard).

### Stage 3 — Official `2026-12-30` Model-Card Ceiling & Attenuation Equations (Tables B2–B3b)
Published rates from [Google Cloud Vertex AI Pricing](https://cloud.google.com/vertex-ai/generative-ai/pricing) and [Google Gemini API Pricing](https://ai.google.dev/gemini-api/docs/pricing) (retrieved `2026-12-30`):

| Model & Service Tier | Endpoint | Input (`$/1M`) | Cache Read (`$/1M`) | Discount (`d`) | Cache Write (`2027-01-12`) | Output (`$/1M`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`Gemini Titanium` (Priority)** *(Ceiling)* | Non-global | **`$11.88`** | `$0.594` | `95%` | `$14.85` (`1.25x`) | `$59.40` |
| **`Gemini Titanium` (Standard)** | Global | **`$6.00`** | `$0.300` | `95%` | `$7.50` (`1.25x`) | `$30.00` |
| **`Gemini 4 Carbon` (Priority)** *(Live)* | Non-global | **`$7.92`** | `$0.396` | `95%` | `$9.90` (`1.25x`) | `$39.60` |
| **`Gemini 4 Carbon` (Standard)** *(Live)* | Global | **`$4.00`** | `$0.200` | `95%` | `$5.00` (`1.25x`) | `$20.00` |
| **`Gemini 4 Neon` (Standard)** | Global | `$3.00` | `$0.150` | `95%` | `$3.75` (`1.25x`) | `$15.00` |

*(On our test project, `Gemini Titanium` returned `404` on the `global` `count_tokens` probe, making **`Gemini 4 Carbon` (`$4.00`–`$7.92`)** the highest live-verified tier and **`Gemini Titanium` (`$6.00`–`$11.88`)** the published model-card ceiling.)*

**Exact Attenuation Equations (`h` = cloud cache-hit rate in `[0.0, 1.0]`, `d = 0.95`):**
- **Implicit Caching (Zero Write Fee):** `P_eff(h) = P_in * (1 - h * d)`
- **Post-`2027-01-12` `1.25x` Explicit Cache-Write Fee (`h > 0`, opt-out at `h = 0`):** `P_eff_write(h) = P_in * (1.25 * (1 - h) + h * (1 - d))` (breaks even at `h >= 20.8%`, raising `h = 50%` effective rate and savings `+23.8%` from `0.525` to `0.650 * P_in`).
- **Purchasing Power:** `tokens/$ = 1,000,000 / P_eff(h)`
- **Cloud Input Savings per `1M` Calls:** `USD_saved_1M(h) = Delta_tok_mean * P_eff(h)`

**Primary `clean_181` (`917.39` GemBPE tok/call) Sensitivity Schedule:**

| Cache Hit `h` | Carbon `P_eff` (`Impl / 1.25xW`) | Carbon `tokens/$` (`Impl`) | Carbon `$/1M` (`Impl / 1.25xW`) | Titanium Pri `tokens/$` | Titanium Pri `$/1M` (`Impl`) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| `0%` *(Cold)* | `$4.00 / $4.00` | `250,000` | **`$3,669.55`** / `$3,669.55` | `84,175` | **`$10,898.55`** |
| `25%` | `$3.05 / $3.80` | `327,869` | `$2,798.03` / `$3,486.07` | `110,394` | `$8,310.15` |
| `50%` | `$2.10 / $2.60` | `476,190` | `$1,926.51` / `$2,385.21` | `160,333` | `$5,721.74` |
| `75%` | `$1.15 / $1.40` | `869,565` | `$1,054.99` / `$1,284.34` | `292,783` | `$3,133.33` |
| `90%` | `$0.58 / $0.68` | `1,724,138` | `$532.08` / `$623.82` | `580,518` | `$1,580.29` |
| `95%` | `$0.39 / $0.44` | `2,564,103` | `$357.78` / `$403.65` | `863,334` | `$1,062.61` |
| `100%` *(Floor)* | `$0.20 / $0.20` | `5,000,000` | **`$183.48`** / `$183.48` | `1,683,502` | **`$544.93`** |

### Stage 4 — Couple Cloud `$` to Local V4 NVML Silicon Analogs (Table B4)
For each measured V4 NVML cohort (`10,750` persistent `100 ms` CUDA wattmeter trials), we match trial-weighted local Gemma4 BPE token cuts directly against Gemini BPE token cuts (agreeing within `<= 0.1%`: `1,109.42` vs. `1,110.11` on `26b cold`; `2,165.84` vs. `2,164.35` on `31b cold`) and compute:
- `DC_kWh_1M = (1 - h_loc) * (Delta_J_mean / 3.6) * 1.3`
- `$/kWh_DC(h) = USD_saved_1M(h) / DC_kWh_1M`
- `kJ_NVML/$(h) = (Delta_J_mean * 1,000) / USD_saved_1M(h)`

| Local V4 NVML Analog (Matched GemBPE `dTok`) | `DC kWh/1M` (`PUE 1.3`) | Cloud Tier | `h = 0%` (`$/kWh · kJ/$`) | `h = 50%` (`$/kWh · kJ/$`) | `h = 100%` (`$/kWh · kJ/$`) |
| :--- | :---: | :--- | :---: | :---: | :---: |
| **`gemma4:26b` `prefill_only`** (`175.48 J`, `1,106.71`) | `63.37` | `Carbon Std` / `Titanium Pri` | **`$69.86`** / **`$207.48`** (`39.6` / `13.3`) | `$36.68` / `$108.93` | **`$3.49`** / **`$10.37`** |
| **`gemma4:26b` `cold`** (`124.53 J`, `1,110.11`) | `44.97` | `Carbon Std` / `Titanium Pri` | **`$98.74`** / **`$293.26`** (`28.0` / `9.4`) | `$51.84` / `$153.96` | **`$4.94`** / **`$14.66`** |
| **`gemma4:31b` `prefill_only`** (`827.87 J`, `2,164.35`) | `298.95` | `Carbon Std` / `Titanium Pri` | **`$28.96`** / **`$86.01`** (`95.6` / `32.2`) | `$15.20` / `$45.15` | **`$1.45`** / **`$4.30`** |
| **`gemma4:31b` `cold`** (`847.68 J`, `2,164.35`) | `306.11` | `Carbon Std` / `Titanium Pri` | **`$28.28`** / **`$84.00`** (`97.9` / `33.0`) | `$14.85` / `$44.10` | **`$1.41`** / **`$4.20`** |
| **`V4 OLS` Causal Slope** (`107.97 J / 1k tok`) | `38.99` | `Carbon Std` / `Titanium Pri` | **`$102.59`** / **`$304.70`** (`27.0` / `9.1`) | `$53.86` / `$159.97` | **`$5.13`** / **`$15.24`** |
| **`warm_prefix` Dual-Cache Floor** (`h_loc = 100%`) | `0.00` | `Carbon Std` / `Titanium Pri` | `$0.00` · `0.0` | `$0.00` · `0.0` | `$0.00` · `0.0` |

### Stage 5 — Four Built-In Law `90.92` Honesty Guardrails
1. **`5x` Output & Thinking-Token Leverage:** Output/reasoning tokens cost `5x` input (`$20/$4` Carbon; `$59.40/$11.88` Titanium). Valid V4 compacts held `eval_tokens` near-neutral (`-2.2%`), keeping input-only savings conservative; all `6/90` RED holdbacks where decode expanded `+73%` to `+225%` would lose money under `5x` output billing and stay blocked from upstream filing.
2. **Dual-Cache Floor (`h = h_loc = 100%`):** When local `warm_prefix` KV hits (`p = 0.764` parity) eliminate marginal GPU prefill energy, silicon savings drop cleanly to `0.00 kWh/1M` (`$0.00/kWh_DC`) while cloud input billing retains its `5%` cache-read residual (`$183.48`–`$544.93/1M` on `clean_181`).
3. **Cohort Weight Transparency:** Explicitly discloses that `gemma4:31b` ran on a heavier `37`-repo subset (`2,164` tok cut) vs. `gemma4:26b`'s `126`-repo cohort (`1,110` tok cut).
4. **Zero Cloud Hardware Extrapolation:** Local NVML Joules measure open-weight bare-metal silicon only; cloud API token savings are deterministic across tokenizers, not claims about private hyperscaler wattmeters.

### Stage 6 — One-Command Offline & Live Verification
```bash
# 100% offline double-precision reproduction (zero DB or cloud keys required)
python3 scripts/compute_financial_appendix.py
python3 scripts/compute_financial_appendix.py --json

# Offline unit tests + public hygiene gate
PYTHONPATH=src pytest -q tests/test_financial_appendix.py
python3 scripts/audit_public_hygiene.py

# Optional live cross-check against local PostgreSQL lex_telemetry
python3 scripts/compute_financial_appendix.py --pg-dsn "$LEX_TELEMETRY_DSN"
```

---

*Companion to the [21-Page V3+V4 Teaching Monograph PDF (Google Drive)](https://drive.google.com/file/d/1h6RyZXpnzlfKtFwlK2-S0VdNUPy4hYlT/view?usp=sharing) · [Zenodo PDF Reader](https://zenodo.org/records/25878091/preview/LEX_Lab_Notes_2027.pdf) · Repository: `smichalove/poets-guide-lex-ai-laws` · License: `MIT OR Apache-2.0`*
