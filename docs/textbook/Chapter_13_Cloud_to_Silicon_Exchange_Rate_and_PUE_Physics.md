<!--
Copyright © 2026–2027 Hakloud.art
Author: Steven Michalove
SPDX-License-Identifier: MIT
Licensed under the MIT License (see docs/textbook/LICENSE and LICENSE-MIT).
-->

# Chapter 13: The Cloud-to-Silicon Exchange Rate and PUE Physics

**TL;DR:** *"Water flows effortlessly to the lowest valley while turning every millwheel along the stream—know the exact turn of the wheel, and silver coins and river current speak one tongue."* Converting prompt token reductions into credible financial and thermodynamic proofs requires an exact, drop-free ledger bridging software tokenizers, cloud billing APIs, and bare-metal GPU wattmeters. Across the `202 -> 200 -> 181 -> 127` repository cohort audit, `clean_181` cuts `917.39` deterministic Gemini BPE tokens/call (`-59.07%`), matching live Vertex AI `usage_metadata.prompt_token_count` within **`0.2%`** (`-1,357` pre-call vs. `-1,354` billed) after isolating `<= 0.16%` endpoint tokenizer jitter. Coupling those token savings to `10,750` V4 NVML wattmeter trials at datacenter `PUE = 1.3` (`DC_kWh_1M = (1 - h_loc) * (Delta_J / 3.6) * 1.3`) establishes the exact **Cloud-to-Silicon Exchange Identity** `(USD / kWh_DC) * (kJ_NVML / USD) = 3,600 / 1.3 = 2,769.23 kJ_NVML / kWh_DC` on every non-zero row—spanning **`$28.28` to `$304.70 / kWh_DC` cold**, attenuating `20x` to **`$1.41` to `$15.24 / kWh_DC` at `100%` cloud cache hit**, and collapsing honestly to **`$0.00` at the dual-cache floor (`h_loc = 100%`)**, all verified offline in IEEE-754 double precision by `scripts/compute_financial_appendix.py`.

**Folklore Epigraph:** *"Water flows effortlessly to the lowest valley while turning every millwheel along the stream—know the exact turn of the wheel, and silver coins and river current speak one tongue."* — Cloud token invoices and bare-metal kilowatt-hours are not separate worlds; they are opposite faces of the same wheel (`2,769.23 kJ_NVML / kWh_DC` at `PUE 1.3`), attenuating together as cached water glides freely down the chute.

**Book:** *Finding the Signal in the Weights: A Systems Textbook on LEX Prompting, Inference Thermodynamics, and Deterministic AI Governance* · **Part V:** *Token Economics & The Cloud-to-Silicon Variable Exchange Rate* · **Author:** Steven Michalove *(Independent Engineering Research)*  
**Layer Strata:** [Layer-1 Pedagogical Baseline](../../prompts/pedagogical_paper_layer1_baseline.txt) + [Layer-2 Author Voice Envelope](../../prompts/pedagogical_textbook_layer2_author_voice.txt) (`LEXentr = 0.00`) · **License:** `MIT` (`Copyright © 2026–2027 Hakloud.art`)  
**Companion Code:** [`scripts/compute_financial_appendix.py`](../../scripts/compute_financial_appendix.py) · [`tests/test_financial_appendix.py`](../../tests/test_financial_appendix.py)

> [!NOTE]
> **Author's Bench Note — Calibrating the Shunt Before Reading the Dial:** Every electrical engineer eventually learns not to trust two meters that use different scales until you tie them together across a precision shunt resistor. On a radio bench, volts and amperes only turn into real watts when you account for power factor and cable loss; guessing "about ten times" hides half the physics. Early in this research, I noticed an identical measurement gap between AI finance teams and AI hardware teams. Finance teams talked exclusively in *dollars per million tokens*, while systems teams measured *GPU Joules per call* on NVML rails—and neither side had an exact dimensional bridge connecting the two currencies across cache misses and datacenter cooling overhead. Chapter 13 builds that shunt resistor cleanly in double-precision arithmetic so every token saved in your editor maps transparently to both a line item on a cloud invoice and a physical kilowatt-hour at the datacenter wall.

![Figure 7. Financial Economics, tokens/$ and Attenuated Cloud-to-Silicon Exchange Rate across 0% to 100% cache-hit rates and V4 NVML silicon analogs.](../labnotes/figures/fig7_financial_methodology_exchange_rate.png)

> **Scope & Independence Disclaimer:** Standalone personal independent engineering research (`is_legal_framework = False`); not vendor pricing guidance and not endorsed by any employer. Operational checklists (`Law 80.81`, `Law 90.92`, `Law 120`) denote author-defined engineering heuristics, not legal statutes. All hardware benchmarks are reported strictly by Silicon-Family class.

---

## Start Here — Plain-English Primer

**TL;DR:** Learn the six core financial-physics terms connecting tokenizer word pieces, cloud invoice meters, datacenter cooling multipliers (`PUE`), and bare-metal GPU Joules—followed by one concrete `Before -> After` accounting trace.

### Core Vocabulary Rosetta Stone

| Term | Plain-English Meaning | Real-World Analogy |
| :--- | :--- | :--- |
| **Cohort Audit (`202 -> 200 -> 181 -> 127`)** | Tracking every single repository excluded at each quality filter so zero inconvenient rows vanish silently. | **Bank ledger reconciliation:** Every voided check is listed by number rather than torn out of the checkbook. |
| **Tokenizer Jitter** | Tiny (`<= 0.16%`) run-to-run variation in token counts observed on a non-deterministic cloud endpoint, versus `0%` jitter on locked BPE baselines. | **Spring scale vs. deadweight balance:** Locking to a calibrated brass weight prevents drift from nudging every measurement. |
| **Power Usage Effectiveness (`PUE`)** | Ratio of total datacenter wall electricity (IT racks + chillers + UPS + fans) divided by IT equipment electricity (`1.3` = `30%` cooling/facility overhead). | **Gross shipping weight vs. net cargo:** Moving `1.0` ton of freight still burns fuel hauling `0.3` tons of refrigerated trailer. |
| **`tokens/$` ("Reverse MPG")** | Input tokens purchased per `$1.00` (`1,000,000 / P_eff`). Higher `tokens/$` lowers the cash saved per trimmed token. | **Fuel economy in reverse:** When gas drops `95%` to a nickel a gallon, `$1.00` buys `20x` more miles—and fixing a small leak saves `20x` less cash. |
| **Cloud-to-Silicon Exchange Rate (`$/kWh_DC`)** | How many avoided cloud input dollars correspond to `1 kWh` of saved datacenter wall electricity (`PUE = 1.3`) on matched local silicon. | **Espresso shop vs. wall outlet:** Comparing a `$6.00` cafe receipt against `$0.03` of kitchen electricity separates hardware utility cost from cloud service margin. |
| **Conservation Identity (`2,769.23`)** | Exact algebraic product `(USD / kWh_DC) * (kJ_NVML / USD) = 3,600 / PUE` (`2,769.23` at `PUE = 1.3`) holding identically on every active row. | **Unit-conversion invariant (`12 in/ft * 1 ft/12 in = 1`):** Dollars cancel out, leaving only the physical ratio between bare-metal Joules and wall kWh. |

### Concrete `Before -> After` Accounting Trace (`defect_id = 3` Live Vertex AI Probe)

| Measurement Stage | Bloated Control Prompt | LEX-Compacted Prompt | Exact Delta & Verification |
| :--- | :---: | :---: | :--- |
| **Pre-Call `count_tokens` (Gemini BPE)** | `1,432` tokens | `75` tokens | **`-1,357` tokens (`-94.8%`)** predicted offline/pre-call |
| **Live `usage_metadata.prompt_token_count`** | `1,473` billed (`+41` wrapper) | `119` billed (`+44` wrapper) | **`-1,354` billed (`-91.9%`)** — **`0.2%` discrepancy** (`+41` vs. `+44` cancels!) |
| **Live `thoughts_token_count` (`5x` Rate)** | `32` reasoning tokens | `32` reasoning tokens | Billed at `5x` output rate (`$20.00 / 1M` Carbon Std Global) |
| **Local `26B` Cold Silicon Analog (`PUE 1.3`)** | `526.1 J` (`1,771.3` Gem4 tok) | `401.6 J` (`661.8` Gem4 tok) | **`-124.53 J/call` -> `44.97 kWh_DC / 1M`** (`$98.74 / kWh_DC` on Carbon Std cold) |

---

## 13.1 Zero-Silent-Drop Cohort Audit (`202 -> 200 -> 181 -> 127`) and Tokenizer Stability (13.1 of 8 total)

**TL;DR:** Every filter between `202` audited public deeds and `127` hardware-soaked repositories leaves an explicit PostgreSQL audit trail (`202 -> 200 -> 181 -> 127`), reconciling the legacy `1.33x` word heuristic (`-62.68%`) against deterministic Gemini BPE tokenization (`917.39` tokens/call cut, `-59.07%`) while isolating `<= 0.16%` live endpoint jitter.

In empirical systems research, the fastest way to lose credibility with a reviewer is a "disappearing denominator"—quoting `N = 202` in your abstract, `N = 181` in your cost model, and `N = 127` in your wattmeter table without explaining where the other `75` rows went. Inside PostgreSQL `lex_telemetry.prompt_defects` and `silicon_runs` (mirrored as immutable dataclass snapshots inside `COHORT_SNAPSHOTS` in [`scripts/compute_financial_appendix.py`](../../scripts/compute_financial_appendix.py)), every row reduction obeys a deterministic, auditable predicate:

1. **`all_202_heuristic` (`N = 202`):** Complete audited deed ledger carrying sealed LEX `compacted_text` (`236,015 -> 89,219` estimated tokens at `1.33x` words; `726.71` mean cut, `-62.20%`). Two initial bootstrap records (`defect_id = 1` and `2`) lack stored `non_dense_text` Control baselines.
2. **`nonnull_200_gemini_bpe` (`N = 200`):** Exact paired records holding non-null Control and LEX text (`324,073 -> 133,538` Gemini BPE tokens; `190,535` total saved, `952.67` mean cut, `-58.79%`).
3. **`clean_181_gemini_bpe` (`N = 181`, Primary Financial Cohort):** Applies the pre-registered ratio gate `0.14 <= (words_after / words_before) <= 0.99` alongside non-null pairing (note `clean_182_heuristic` includes row `#2` where `non_dense_text` is null). Across `181` clean repositories, input volume drops from `281,082` to `115,035` Gemini BPE tokens—saving **`166,047` total tokens (`917.39` tokens/call, `-59.07%`)**.
4. **`v4_127_gemini_bpe` (`N = 127`) & `v4_26b_cold_126` (`N = 126`):** The subset of clean-gated repositories that completed full V4 native-Ollama `100 ms` hardware soaking (`184,897 -> 77,015` Gemini BPE tokens; `849.46` mean cut, `-58.35%`; `126` completed `cold` and `warm_prefix` runs after one long-tail prompt timed out under strict soak walls).
5. **`v4_31b_37_gemini_bpe` (`N = 37`):** The heavier prompt subset executed on `32 GB` HBM2 datacenter CUDA silicon running Dense `gemma4:31b` (`112,293 -> 32,212` Gemini BPE tokens; `2,164.35` mean cut, `-71.31%`).

| Cohort Identifier // Provenance Filter | Target Goal // Cohort Gate | `N` // Repos | `1.33x` Heuristic // `Before -> After` | Heuristic Cut // `Mean / %` | Gemini BPE // `Before -> After` | `[WIN]` Gemini BPE Cut // `Total / Mean / %` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `all_202_heuristic` | `[TARGET:LK All Deeds]` Audit ceiling | `[YELLOW:FL 202]` | `236,015 -> 89,219` | `[GREEN:DN -62.20%]` `726.71` mean | *(2 rows lack Control text)* | — |
| `nonnull_200` | `[TARGET:LK Paired Text]` Non-null pair | `[GREEN:LK 200]` | `234,098 -> 87,418` | `[GREEN:DN -62.66%]` `733.40` mean | `324,073 -> 133,538` | `[GREEN:DN -58.79%]` `190,535` / `952.67` |
| **`clean_181` *(Primary)*** | `[TARGET:BD 0.14-0.99]` Clean primary | `[GREEN:LK 181]` | `207,511 -> 77,440` | `[GREEN:DN -62.68%]` `718.62` mean | `281,082 -> 115,035` | `[GREEN:DN -59.07%]` **`166,047`** / **`917.39`** |
| `v4_127` *(Soaked)* | `[TARGET:LK Hardware]` `127` soaked | `[GREEN:LK 127]` | `139,921 -> 52,499` | `[GREEN:DN -62.48%]` `688.36` mean | `184,897 -> 77,015` | `[GREEN:DN -58.35%]` `107,882` / `849.46` |
| `v4_26b_cold_126` | `[TARGET:LK 26B Cold]` `126` paired | `[GREEN:LK 126]` | `139,652 -> 52,268` | `[GREEN:DN -62.57%]` `693.52` mean | `184,647 -> 76,782` | `[GREEN:DN -58.42%]` `107,865` / `856.07` |
| `v4_31b_37` *(Heavier)* | `[TARGET:LK 31B Subset]` HBM2 `37` | `[GREEN:LK 37]` | `84,447 -> 21,370` | `[GREEN:DN -74.69%]` `1,704.78` mean | `112,293 -> 32,212` | `[GREEN:DN -71.31%]` `80,081` / `2,164.35` |

### Why Live Probing Caught `<= 0.16%` Tokenizer Jitter and Verified `0.2%` Billing Accuracy

Notice two empirical calibration checks embedded in `verify_pg_snapshots()` and `run_vertex_probe()` inside `compute_financial_appendix.py`:
- **Why Heuristic `1.33x` Understated Raw Tokens While Overstating Percentage:** Code-heavy system prompts contain punctuation, JSON braces, YAML colons, and snake_case identifiers that split into roughly `1.45`–`1.60` BPE subwords per whitespace word rather than `1.33`. Consequently, moving from the `1.33x` heuristic to exact Gemini BPE increased the *measured* `clean_181` token cut from `718.62` to **`917.39` tokens/call (`+27.7%` larger cash base)** even though the percentage drop shifted from `-62.68%` to `-59.07%`.
- **Discovering `<= 0.16%` Endpoint Jitter:** Calling `client.models.count_tokens()` three identical times in succession on `gemini-4-carbon` returned minor server-side variance (`~28`–`38` tokens across the corpus, `<= 0.16%`), whereas `gemini-4-neon`, `gemini-3.1-pro-preview`, and `gemini-2.5-pro` share the identical Gemini BPE vocabulary with **`0.00%` jitter (`3/3` identical repeats)**. All snapshot constants lock to that zero-jitter Gemini BPE baseline.
- **Live `usage_metadata` Verification (`0.2%` Agreement):** On a synchronous non-batch `generate_content` pair (`defect_id = 3`, `temperature = 0.0`, `max_output_tokens = 32`) targeting `gemini-4-carbon`, pre-call `count_tokens` reported `1,432 -> 75` (`-1,357` tokens) while live billed `usage_metadata.prompt_token_count` reported `1,473 -> 119` (**`-1,354` billed tokens**). Both arms absorb a symmetric `+41` to `+44` token chat-template wrapper that cancels out in `Delta_tok` within `3 / 1,357 = 0.22%` (`~0.2%`), while `thoughts_token_count = 32` billed strictly at the `5x` output rate (`$20.00 / 1M` Global Standard).

> [!TIP]
> **Plain-English Concept — Why Chat-Template Wrappers Cancel Out in `Delta_tok`:** When you send a prompt to a cloud API, the server wraps your text in invisible role delimiters (`<|start_of_turn|>user ...`) costing roughly `41` to `44` extra billed tokens on *every* request. Because both the bloated prompt (`1,432 + 41 = 1,473`) and the compacted prompt (`75 + 44 = 119`) pay that fixed ~`42`-token envelope, subtracting Control minus LEX cancels the wrapper almost identically (`-1,357` vs. `-1,354`).

---

## 13.2 Cloud Attenuation Mathematics and the `tokens/$` Purchasing-Power Curve (13.2 of 8 total)

**TL;DR:** Prompt caching attenuates uncached input dollar savings smoothly by `20x` as `h` sweeps from `0% -> 100%` (`P_eff(h) = P_in * (1 - 0.95 * h)`), while post-`2027-01-12` explicit `1.25x` cache writes shift the break-even threshold to `h >= 20.8%` (`>= 1.26` reads per write).

Let `P_in` denote the published uncached input price (`$/1M` tokens), `d` in `[0.0, 1.0)` the provider's cached-read discount (`0.95` on Gemini Titanium and Gemini 4 tiers, `0.90` on Gemini 3.1 Pro Preview), and `h` in `[0.0, 1.0]` the steady-state fraction of input prefix tokens hitting warm cloud cache.

1. **Implicit Caching Price (`include_write_surcharge = False`):**
   ```text
   P_eff(h) = P_in * (1.0 - h * d)
   ```
   On `Gemini 4 Carbon` Global Standard (`P_in = $4.00`, `d = 0.95`), `P_eff(0.0) = $4.00` and `P_eff(1.0) = $0.20` (`4.00 / 0.20 = 20.0x` attenuation). On `Gemini Titanium` Non-Global Priority (`P_in = $11.88`, `d = 0.95`), `P_eff(0.0) = $11.88` and `P_eff(1.0) = $0.594`.

2. **Explicit `1.25x` Write Amortization (`include_write_surcharge = True`):**
   For workflows opting into guaranteed 5-minute TTL explicit caching (scheduled `2027-01-12`, charging `1.25 * P_in` on misses while allowing `h = 0.0` opt-out at `1.0 * P_in`):
   ```text
   P_eff_write(0.0) = P_in
   P_eff_write(h)   = P_in * (1.25 * (1.0 - h) + h * (1.0 - d))    for h in (0.0, 1.0]
   ```
   Setting `P_eff_write(h) <= P_in` solves directly for the break-even hit rate:
   `1.25 - 1.25*h + 0.05*h <= 1.0  =>  1.20*h >= 0.25  =>  h >= 0.25 / 1.20 = 0.20833...` (**`20.8%`**, or `1.26` total calls per cache write). Notice that at `h = 0.50`, `P_eff_write(0.50) = 0.650 * P_in` versus `0.525 * P_in` under implicit caching—increasing effective token rates and compaction savings by `0.650 / 0.525 = +23.81%`.

3. **Purchasing Power (`tokens/$`) & Avoided Cloud Spend (`USD_saved_1M`):**
   ```text
   tokens/$ = 1,000,000 / P_eff(h)
   USD_saved_1M(h) = (1,000,000 * Delta_tok / 1,000,000) * P_eff(h) = Delta_tok * P_eff(h)
   ```
   Notice the exact arithmetic simplification: `1,000,000` calls multiplied by `Delta_tok` tokens per call divided by `1,000,000` tokens per billing unit equals `Delta_tok * P_eff(h)` identically with zero rounding drift!

| Cache Hit Rate `h` // Cloud Prefix | Target Goal // Attenuation | `Carbon Std` `P_eff` // `Impl / 1.25xW` | `Carbon Std` `tokens/$` // Implicit | `[WIN]` `clean_181` `Carbon Std` // Saved / `1M` | `Titanium Pri` `tokens/$` // Implicit | `clean_181` `Titanium Pri` // Saved / `1M` |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| `0%` *(Cold)* | `[TARGET:UP Cold Baseline]` `1.0x` input | `$4.0000 / $4.0000` | `[YELLOW:FL 250,000]` `1.0x` | `[GREEN:UP $3,669.55]` / `$3,669.55` | `84,175` | `[GREEN:UP $10,898.55]` |
| `25%` | `[TARGET:UP > 20.8% Write]` breaks even | `$3.0500 / $3.8000` | `327,869` | `[GREEN:UP $2,798.03]` / `$3,486.07` | `110,394` | `[GREEN:UP $8,310.15]` |
| `50%` | `[TARGET:BD Blended Mix]` `+23.8%` write | `$2.1000 / $2.6000` | `476,190` | `[GREEN:UP $1,926.51]` / `$2,385.21` | `160,333` | `[GREEN:UP $5,721.74]` |
| `75%` | `[TARGET:BD Warm SaaS]` `3.5x` MPG | `$1.1500 / $1.4000` | `869,565` | `[GREEN:UP $1,054.99]` / `$1,284.34` | `292,783` | `[GREEN:UP $3,133.33]` |
| `90%` | `[TARGET:BD High Repeat]` `6.9x` MPG | `$0.5800 / $0.6800` | `1,724,138` | `[GREEN:BD $532.08]` / `$623.82` | `580,518` | `[GREEN:BD $1,580.29]` |
| `95%` | `[TARGET:BD Fixed Prefix]` `10.3x` MPG | `$0.3900 / $0.4400` | `2,564,103` | `[GREEN:BD $357.78]` / `$403.65` | `863,334` | `[GREEN:BD $1,062.61]` |
| `100%` *(Floor)* | `[TARGET:BD 20x Floor]` `h_loc=1 -> $0` | `$0.2000 / $0.2000` | `[YELLOW:BD 5,000,000]` `20x` | `[YELLOW:BD $183.48]` / `$183.48` | `1,683,502` | `[YELLOW:BD $544.93]` (`h_loc=1 -> $0.00`) |

---

## 13.3 Exact `PUE = 1.3` Coupling and the `2,769.23` Conservation Identity (13.3 of 8 total)

**TL;DR:** Coupling local V4 NVML Joules saved per call (`Delta_J`) to datacenter wall electricity (`PUE = 1.3`) yields `DC_kWh_1M = (1 - h_loc) * (Delta_J / 3.6) * 1.3`, locking every exchange-rate row to the exact identity `(USD / kWh_DC) * (kJ_NVML / USD) = 3,600 / 1.3 = 2,769.23 kJ_NVML / kWh_DC`.

How do we connect cloud billing dollars cleanly to physical electrical work measured by `100 ms` GPU NVML rails? We derive the conversion in four exact steps with zero hidden fudge factors:

1. **Physical Work Conversion (`Joules -> kWh` at the GPU Rail):**
   `1 Watt-hour = 3,600 Joules`, so `1 kWh = 3,600,000 Joules` (`3,600 kJ`). Across `1,000,000` invocations saving `Delta_J` bare-metal Joules per call, GPU rail electricity saved is `(1,000,000 * Delta_J) / 3,600,000 = Delta_J / 3.6` kWh.
2. **Datacenter Cooling & Local KV-Cache Attenuation (`PUE = 1.3`, `h_loc`):**
   Multiplying IT rail energy by datacenter Power Usage Effectiveness (`PUE = 1.3`, representing `30%` chillers, power distribution, and UPS conversion overhead) and attenuating by local KV-cache warm-prefix hit rate `h_loc` in `[0.0, 1.0]` gives:
   ```text
   DC_kWh_1M(h_loc) = (1.0 - h_loc) * (Delta_J / 3.6) * 1.3
   ```
   When `h_loc = 1.0` (`warm_prefix` KV parity measured at `p = 0.764`), `DC_kWh_1M(1.0) = 0.00 kWh` exactly.
3. **Matched Cloud-to-Silicon Variable Exchange Rate:**
   For each V4 NVML analog (`gemma4:26b` `prefill_only` and `cold`; `gemma4:31b` `prefill_only` and `cold`; and the `V4 OLS` causal slope `107.97 J / 1k` tokens), we match its exact trial-weighted Gemini BPE token cut `Delta_tok` (verified within `<= 0.1%` of Gemma4 BPE tokens: `1,109.42` vs. `1,110.11` on `26b cold`; `2,165.84` vs. `2,164.35` on `31b cold`) and compute:
   ```text
   USD_per_kWh_DC(h, h_loc)  = USD_saved_1M(h) / DC_kWh_1M(h_loc)
   kJ_NVML_per_USD(h, h_loc) = ((1.0 - h_loc) * Delta_J * 1,000.0) / USD_saved_1M(h)
   ```
4. **Proof of the Exact `2,769.23` Algebraic Identity:**
   Multiply the two metrics together whenever `DC_kWh_1M > 0` and `USD_saved_1M > 0`:
   ```text
   (USD / kWh_DC) * (kJ_NVML / USD)
     = [ USD_saved_1M / ((1 - h_loc) * (Delta_J / 3.6) * PUE) ] * [ ((1 - h_loc) * Delta_J * 1,000) / USD_saved_1M ]
     = (3.6 * 1,000) / PUE
     = 3,600 / 1.3
     = 2,769.2307692307695 kJ_NVML / kWh_DC
   ```
   Every single term depending on `h`, `h_loc`, `P_in`, `Delta_tok`, and `Delta_J` cancels out! That exact invariant (`2,769.230769...` within `rel_tol = 1e-9`) serves as a built-in checksum in `tests/test_financial_appendix.py` catching any unit-conversion or formula bug across all `8` analogs and `10` pricing tiers.

> [!TIP]
> **Worked Example — Checking the Exchange Rate by Hand (`gemma4:26b cold` on `Carbon Std` vs. `gemma4:31b cold` on `Titanium Pri`):**
> - **`gemma4:26b` `cold` (`Delta_J = 124.5338 J`, `Delta_tok = 1,110.11` GemBPE) on `Carbon Std` (`$4.00 / 1M`):**
>   - `DC_kWh_1M = (124.5338 / 3.6) * 1.3 = 44.9705 kWh_DC`.
>   - At `h = 0%` (`$4.00`): `USD_saved_1M = 1,110.11 * 4.00 = $4,440.44` -> **`$4,440.44 / 44.9705 = $98.74 / kWh_DC`** and `124,533.8 / 4,440.44 = 28.05 kJ_NVML / $`. Check product: `98.7412 * 28.0454 = 2,769.23`!
>   - At `h = 100%` (`$0.20`): `USD_saved_1M = $222.02` -> **`$4.94 / kWh_DC`** and `560.91 kJ_NVML / $` (`20.0x` ratio preserved!).
> - **`gemma4:31b` `cold` (`Delta_J = 847.6818 J`, `Delta_tok = 2,164.35` GemBPE) on `Titanium Pri` (`$11.88 / 1M`):**
>   - `DC_kWh_1M = (847.6818 / 3.6) * 1.3 = 306.1073 kWh_DC`.
>   - At `h = 0%`: `USD_saved_1M = $25,712.50` -> **`$84.00 / kWh_DC`** (`32.97 kJ_NVML / $`); at `h = 100%`: **`$4.20 / kWh_DC`** (`659.35 kJ_NVML / $`).
> - **`V4 OLS` Causal Slope (`107.97 J` per `1,000` tokens):**
>   - `DC_kWh_1M = (107.97 / 3.6) * 1.3 = 38.9892 kWh_DC`.
>   - At `h = 0%`: **`$102.59 / kWh_DC`** (`Carbon Std`) to **`$304.70 / kWh_DC`** (`Titanium Pri`), attenuating `20x` to **`$5.13`**–**`$15.24 / kWh_DC`** at `h = 100%`.

| Local V4 NVML Silicon Analog // `GemBPE dTok` | Target Goal // Identity `2,769.23` | `DC kWh/1M` // `PUE 1.3` | Cloud Tier // Anchor Pair | `[WIN]` `h = 0%` // `$/kWh · kJ/$` | `h = 50%` // `$/kWh · kJ/$` | `h = 90%` // `$/kWh · kJ/$` | `h = 100%` // `$/kWh · kJ/$` |
| :--- | :--- | :---: | :--- | :---: | :---: | :---: | :---: |
| **`gemma4:26b` `prefill_only`** (`175.48 J`, `1,106.71`) | `[TARGET:LK PUE 1.3]` `2,769.23 kJ/kWh` | `63.37` | `Carbon Std` / `Titanium Pri` | `[GREEN:UP $69.86-$207]` **`$69.86`** / **`$207.48`** | `[GREEN:BD $36.68-$109]` `$36.68` / `$108.93` | `[GREEN:BD $10.13-$30]` `$10.13` / `$30.08` | `[YELLOW:BD $3.49-$10.4]` **`$3.49`** / **`$10.37`** |
| **`gemma4:26b` `cold`** (`124.53 J`, `1,110.11`) | `[TARGET:LK PUE 1.3]` `2,769.23 kJ/kWh` | `44.97` | `Carbon Std` / `Titanium Pri` | `[GREEN:UP $98.74-$293]` **`$98.74`** / **`$293.26`** | `[GREEN:BD $51.84-$154]` `$51.84` / `$153.96` | `[GREEN:BD $14.32-$43]` `$14.32` / `$42.52` | `[YELLOW:BD $4.94-$14.7]` **`$4.94`** / **`$14.66`** |
| **`gemma4:31b` `prefill_only`** (`827.87 J`, `2,164.35`) | `[TARGET:LK PUE 1.3]` `2,769.23 kJ/kWh` | `298.95` | `Carbon Std` / `Titanium Pri` | `[GREEN:UP $28.96-$86]` **`$28.96`** / **`$86.01`** | `[GREEN:BD $15.20-$45]` `$15.20` / `$45.15` | `[GREEN:BD $4.20-$12.5]` `$4.20` / `$12.47` | `[YELLOW:BD $1.45-$4.3]` **`$1.45`** / **`$4.30`** |
| **`gemma4:31b` `cold`** (`847.68 J`, `2,164.35`) | `[TARGET:LK PUE 1.3]` `2,769.23 kJ/kWh` | `306.11` | `Carbon Std` / `Titanium Pri` | `[GREEN:UP $28.28-$84]` **`$28.28`** / **`$84.00`** | `[GREEN:BD $14.85-$44]` `$14.85` / `$44.10` | `[GREEN:BD $4.10-$12.2]` `$4.10` / `$12.18` | `[YELLOW:BD $1.41-$4.2]` **`$1.41`** / **`$4.20`** |
| **`V4 OLS` Causal Slope** (`107.97 J`, `1,000.00`) | `[TARGET:LK PUE 1.3]` `2,769.23 kJ/kWh` | `38.99` | `Carbon Std` / `Titanium Pri` | `[GREEN:UP $102.6-$305]` **`$102.59`** / **`$304.70`** | `[GREEN:BD $53.86-$160]` `$53.86` / `$159.97` | `[GREEN:BD $14.88-$44]` `$14.88` / `$44.18` | `[YELLOW:BD $5.13-$15.2]` **`$5.13`** / **`$15.24`** |
| **`warm_prefix` Dual-Cache Floor** (`h_loc = 1.0`) | `[TARGET:BD KV Parity]` `Law 90.92` (`p=0.764`) | `0.00` | `Carbon Std` / `Titanium Pri` | `[YELLOW:BD $0.00]` `0.0 kJ/$` | `[YELLOW:BD $0.00]` `0.0 kJ/$` | `[YELLOW:BD $0.00]` `0.0 kJ/$` | `[YELLOW:BD $0.00]` `0.0 kJ/$` |

---

## 13.4 Architecture and IEEE-754 Invariants of `compute_financial_appendix.py` (13.4 of 8 total)

**TL;DR:** [`scripts/compute_financial_appendix.py`](../../scripts/compute_financial_appendix.py) stores all cohort and wattmeter baselines in frozen `MappingProxyType` snapshots, enforces strict IEEE-754 finiteness and domain bounds (`math.isfinite`), guards division by zero at `h_loc = 1.0`, and isolates optional `psycopg2` and `google.genai` drivers inside lazy imports so offline CI runs with zero external dependencies.

Good scientific calculators never allow `NaN` propagation, silent `ZeroDivisionError`, or hidden database dependencies to slip into downstream financial reports. Inspect the four defensive invariants enforced inside `compute_financial_appendix.py` and verified by `tests/test_financial_appendix.py`:

1. **Frozen Snapshot Immutability:** Every cohort (`PromptCohortStats`), wattmeter analog (`LocalEnergyAnalog`), and pricing tier (`CloudPricingTier`) is a `@dataclass(frozen=True, slots=True)` stored inside tuples and `MappingProxyType` dictionaries (`COHORT_BY_NAME`, `ANALOG_BY_NAME`, `TIER_BY_NAME`). Downstream functions cannot accidentally mutate a pricing tier mid-schedule.
2. **Strict IEEE-754 Domain Validation (`math.isfinite`):** `effective_input_price()`, `tokens_per_dollar()`, `cloud_savings_per_1m_calls()`, and `dc_kwh_per_1m_calls()` reject `NaN`, `inf`, `base_price_per_1m <= 0.0`, `pue <= 0.0`, `cache_hit_rate` outside `[0.0, 1.0]`, and `cache_discount` outside `[0.0, 1.0)` with explicit `ValueError`.
3. **Fail-Safe Dual-Cache Zero Guard:** Inside `compute_exchange_schedule()`, when `local_warm_hit_rate == 1.0` (`dc_kwh == 0.0`), both `usd_per_dc_kwh` and `kj_nvml_per_usd` clamp cleanly to `0.0` instead of raising `ZeroDivisionError` or producing `inf`.
4. **Lazy Driver Isolation & `rel_tol = 1e-9` Live Cross-Checks:** Optional `psycopg2` (`verify_pg_snapshots`) and `google.genai` (`run_vertex_probe`) are imported lazily only when `--pg-dsn` or `--vertex-*` flags are supplied. Live database cross-checks verify every analog field (`nvml_trials`, `repos`, `gemma_tokens_*`, `joules_*`, `delta_joules`, `prefill_delta_joules`) within `math.isclose(..., rel_tol=1e-9, abs_tol=1e-9)`.

> [!WARNING]
> **Watch Out — Do Not Mix `gemma4:31b` and `gemma4:26b` Cohort Denominators Without Disclosure:** Notice that `gemma4:31b` shows a `$28.28 / kWh_DC` cold exchange rate while `gemma4:26b` shows `$98.74 / kWh_DC`. Two physical effects operate simultaneously: first, Dense `31B` fires `100%` of its weights per token (`6.8x` more `Delta_J` saved per call: `847.68 J` vs. `124.53 J`); second, `gemma4:31b` ran on a heavier `37`-repo subset (`2,164.35` token cut) rather than the full `126`-repo `26b` subset (`1,110.11` token cut). Dividing by `Delta_J` and matching each analog to its exact trial-weighted Gemini BPE `Delta_tok` prevents cohort mismatch from corrupting the exchange rate.

---

## 13.5 Falsification Ledger (13.5 of 8 total)

**TL;DR:** Every mathematical assumption in the Cloud-to-Silicon Exchange model has been stress-tested against live telemetry, endpoint variance, and edge bounds; below is what survived (`GREEN`), what requires explicit operational discounting (`AMBER`), and what sits outside scope (`RED`).

| Counter-Claim / Attack | Verdict | Empirical Evidence & Code Enforcement |
| :--- | :---: | :--- |
| **1. "Using the `1.33x` word heuristic exaggerates dollar savings compared to real cloud BPE tokenizers."** | **GREEN · REFUTED** | Exact Gemini BPE tokenization (`clean_181`) measured **`917.39` tokens/call saved** vs. `718.62` under the `1.33x` heuristic—so the heuristic actually *understated* real BPE token cuts by `21.7%`. |
| **2. "Pre-call `count_tokens` misses chat-template wrappers and therefore misprices live Vertex AI invoices."** | **GREEN · REFUTED** | Live `gemini-4-carbon` `usage_metadata` verified `-1,354` billed prompt tokens vs. `-1,357` pre-call `count_tokens` (**`0.2%` match**) because `+41` vs. `+44` wrapper overhead cancels in `Delta_tok`. |
| **3. "A single `0.16%` endpoint jitter invalidates offline deterministic tables."** | **GREEN · REFUTED** | `gemini-4-neon`, `gemini-3.1-pro-preview`, and `gemini-2.5-pro` yield `0.00%` jitter (`3/3` repeats) on the shared Gemini BPE vocabulary, isolating `<= 0.16%` jitter strictly to `gemini-4-carbon` endpoint variance. |
| **4. "Dual-caching (`h -> 1.0`, `h_loc -> 1.0`) collapses both cloud savings and silicon kWh to zero."** | **AMBER · MEASURED BOUNDARY** | `h_loc = 1.0` collapses local silicon savings cleanly to `0.00 kWh/1M` (`$0.00 / kWh_DC`), while cloud input retains its `5%` residual (`$183.48–$544.93 / 1M` on `clean_181`) plus uncached `5x` output savings. |
| **5. "Our `$/kWh_DC` exchange rate directly measures the proprietary server power of hosted cloud TPUs/GPUs."** | **RED · HARD SCOPE LIMIT** | **Explicitly out of scope.** Bare-metal NVML Joules come strictly from local open-weight models (`gemma4:26b` / `31b`, `batch = 1`, GPU board rail); cloud figures reflect deterministic token billing rates paired with local silicon analogs. |

---

## 13.6 How Do I Measure This Myself? (13.6 of 8 total)

**TL;DR:** Reproduce every cohort, attenuation curve, and `2,769.23` identity check offline in 5 seconds, then plug your own API `usage_metadata` and PUE assumptions into the Python snippet below.

1. **Run the Canonical Offline Generator & Unit Suite:**
   ```bash
   python3 scripts/compute_financial_appendix.py
   python3 scripts/compute_financial_appendix.py --json > /path/to/financial_appendix.json
   PYTHONPATH=src pytest -v tests/test_financial_appendix.py
   ```
2. **Audit Your Own Workload Across Cache & PUE Parameters:** Paste the self-contained calculator below to check any custom prompt cut (`delta_tok`), local silicon measurement (`delta_j`), datacenter `pue`, and cache-hit rates (`h_cloud`, `h_local`).

```python
def measure_cloud_silicon_exchange(
    delta_tok: float,
    delta_j: float,
    base_input_usd_per_1m: float = 4.00,
    cache_discount: float = 0.95,
    h_cloud: float = 0.25,
    h_local: float = 0.0,
    pue: float = 1.3,
    use_write_fee: bool = False,
) -> dict[str, float]:
    """Compute exact P_eff, tokens/$, USD/1M, DC kWh/1M, $/kWh_DC, and kJ/USD."""
    if use_write_fee and h_cloud > 0.0:
        p_eff = base_input_usd_per_1m * (1.25 * (1.0 - h_cloud) + h_cloud * (1.0 - cache_discount))
    else:
        p_eff = base_input_usd_per_1m * (1.0 - h_cloud * cache_discount)
    usd_saved_1m = delta_tok * p_eff
    dc_kwh_1m = (1.0 - h_local) * (delta_j / 3.6) * pue
    usd_per_kwh = (usd_saved_1m / dc_kwh_1m) if dc_kwh_1m > 0.0 else 0.0
    kj_per_usd = (((1.0 - h_local) * delta_j * 1000.0) / usd_saved_1m) if (dc_kwh_1m > 0.0 and usd_saved_1m > 0.0) else 0.0
    return {
        "p_eff_per_1m": round(p_eff, 4),
        "tokens_per_dollar": round(1_000_000.0 / p_eff, 2),
        "usd_saved_1m": round(usd_saved_1m, 2),
        "dc_kwh_1m": round(dc_kwh_1m, 4),
        "usd_per_dc_kwh": round(usd_per_kwh, 2),
        "kj_nvml_per_usd": round(kj_per_usd, 2),
        "identity_check": round(usd_per_kwh * kj_per_usd, 2),
    }

print(measure_cloud_silicon_exchange(delta_tok=1110.11, delta_j=124.53375, h_cloud=0.0))
```

---

## 13.7 Inline `< 30s` Offline Python Lab & Seminar Questions (13.7 of 8 total)

**TL;DR:** Run the 15-line offline verification lab below directly against `scripts/compute_financial_appendix.py` to confirm all IEEE-754 invariants, `20x` attenuation ratios, and `1.25x` write-fee break-even curves in `< 5` seconds without cloud keys or GPUs.

### Lab 13.7 — Verify Cohort Arithmetic, `20x` Attenuation & the `2,769.23` Identity Offline

```bash
python3 - <<'PY'
import math
import sys
sys.path.insert(0, "scripts")
import compute_financial_appendix as fa

c181 = fa.COHORT_BY_NAME["clean_181_gemini_bpe"]
assert c181.count == 181 and c181.delta_tokens == 166047
print(f"clean_181 mean cut = {c181.mean_delta_tokens:.2f} tok/call ({c181.pct_cut:.2f}%)")

carbon = fa.TIER_BY_NAME["Gemini 4 Carbon (Standard, Global)"]
a26 = fa.ANALOG_BY_NAME["gemma4_26b_cold"]
sched = fa.compute_exchange_schedule(a26, carbon, hit_rates=(0.0, 0.25, 0.50, 0.90, 1.0))
for row in sched:
    prod = row.usd_per_dc_kwh * row.kj_nvml_per_usd
    assert math.isclose(prod, 3600.0 / 1.3, rel_tol=1e-9)
    print(f"h={row.cache_hit_rate:>4.0%} | P_eff=${row.effective_input_per_1m:.4f} | "
          f"$/1M=${row.usd_saved_per_1m_calls:>7.2f} | $/kWh_DC=${row.usd_per_dc_kwh:>5.2f} | "
          f"kJ/$={row.kj_nvml_per_usd:>5.1f} | prod={prod:.2f}")

# Verify 1.25x write break-even at h = 0.20833...
for h in (0.20, 0.2084, 0.50):
    pw = fa.effective_input_price(carbon.input_per_1m, h, 0.95, include_write_surcharge=True)
    print(f"write_surcharge h={h:.4f} -> P_eff=${pw:.4f} (base=${carbon.input_per_1m:.2f})")
PY
```

### Five Seminar & Problem-Set Questions

1. **Cohort Reconciliation Audit:** In Table 1, why does `clean_181_gemini_bpe` contain `181` rows while `clean_182_heuristic` contains `182` rows, and why did moving from `1.33x` word estimation (`718.62`) to exact Gemini BPE (`917.39`) increase the dollar savings estimate per million calls by `+27.7%`?
2. **Proving the `2,769.23` Identity:** Derive `(USD / kWh_DC) * (kJ_NVML / USD) = 3,600 / PUE` algebraically from first principles, and explain why raising facility `PUE` from `1.3` to `1.5` lowers `USD / kWh_DC` even when cloud billing savings per call remain identical.
3. **Cache-Write Break-Even Algebra:** Derive the exact explicit cache-write break-even hit rate `h* = 0.25 / (0.25 + d)` for arbitrary cached-read discount `d` in `(0, 1)`, and compute `h*` when `d = 0.90` (`Gemini 3.1 Pro Preview`) versus `d = 0.95` (`Gemini 4 Carbon`).
4. **Live Wrapper Cancellation:** In our live `gemini-4-carbon` probe (`1,432 -> 75` pre-call vs. `1,473 -> 119` billed), why did `+41` vs. `+44` chat-template wrapper tokens produce only a `0.2%` discrepancy on `Delta_tok` despite shifting the post-compaction absolute ratio (`75 -> 119`, `+58.7%`)? What happens to percentage savings claims on ultra-short `< 30`-token prompts?
5. **Dual-Cache Boundary Analysis:** Explain why `compute_exchange_schedule()` sets `usd_per_dc_kwh = 0.0` when `local_warm_hit_rate = 1.0`, even though `usd_saved_per_1m_calls` remains `$183.48`–`$544.93` on `clean_181` at `h_cloud = 1.0`.

---

## 13.8 Chapter FAQ (13.8 of 8 total)

**TL;DR:** Clear answers to the five technical questions most commonly asked by systems engineers and financial auditors inspecting `compute_financial_appendix.py` and Figure 7.

> **Q1: Why use `PUE = 1.3` instead of `1.0` or `1.6`?**
> `1.3` reflects modern enterprise datacenter PUE fleets (versus `1.1` hyperscale peak-efficiency facilities and `1.5`–`1.6` legacy enterprise closets). Parameterizing `pue` explicitly in `dc_kwh_per_1m_calls(..., pue=1.3)` lets any site swap in its measured facility PUE—moving the conservation identity cleanly to `3,600 / PUE`.

> **Q2: Why didn't you run `count_tokens` or `generate_content` across all `200` repos inside Vertex AI?**
> `count_tokens` ran deterministically across the Gemini BPE vocabulary for all `200` paired repos (`324,073 -> 133,538` tokens), while live `generate_content` billing verification ran as a non-batch single-pair probe (`defect_id = 3`) strictly to confirm that pre-call tokenization tracks `usage_metadata.prompt_token_count` (`0.2%` match) and `thoughts_token_count` billing without burning unnecessary energy or cloud spend.

> **Q3: Why did `Gemini Titanium` return `404` on the live `global` `count_tokens` probe?**
> Model availability varies by regional project provisioning; because `Gemini Titanium` was unprovisioned on our test project endpoint, we verified live `usage_metadata` billing on `Gemini 4 Carbon` (`$4.00`–`$7.92 / 1M`) and treated `Gemini Titanium` (`$6.00`–`$11.88 / 1M`) transparently as the published official model-card ceiling.

> **Q4: How can `kj_nvml_per_usd` *increase* by `20x` as cache hits go from `0% -> 100%`?**
> Read the units carefully: `kJ_NVML / USD` is bare-metal kilojoules divided by cloud dollars saved. When `h_cloud = 100%` discounts cloud prices `20x` (`$4.00 -> $0.20`), each `$1.00` of cloud savings corresponds to `20x` more input tokens—and therefore `20x` more local GPU kilojoules if local silicon is running uncached (`h_local = 0`). Once local silicon also hits warm KV cache (`h_local = 1.0`), `kJ_NVML / USD` drops cleanly to `0.0`.

> **Q5: Why guard `tokens_per_dollar` and `effective_input_price` against `NaN` and `inf` when inputs are static snapshots?**
> Because `compute_financial_appendix.py` is designed to be imported by downstream CFO spreadsheets, CI tests, and custom FinOps calculators. Enforcing strict IEEE-754 finiteness and domain checks at every boundary guarantees zero silent `NaN` leakage into executive reports.

---

## Chapter References

**TL;DR:** Primary empirical, financial, and hardware-power literature grounding Chapter 13's cohort audit, tokenizer stability check, and `PUE = 1.3` Cloud-to-Silicon exchange rate.

1. **Google Cloud & Google DeepMind (2026).** *Vertex AI Generative AI Pricing & Gemini API Model-Card Pricing Schedule (Retrieved 2026-12-30).* [`https://cloud.google.com/vertex-ai/generative-ai/pricing`](https://cloud.google.com/vertex-ai/generative-ai/pricing) · [`https://ai.google.dev/gemini-api/docs/pricing`](https://ai.google.dev/gemini-api/docs/pricing).
2. **IEEE (2019).** *IEEE Standard for Floating-Point Arithmetic (IEEE Std 754-2019).* [`doi:10.1109/IEEESTD.2019.8766229`](https://doi.org/10.1109/IEEESTD.2019.8766229).
3. **Michalove, S. (2026d).** *The Poet's Guide to High-Entropy Prompt Engineering: Syntagmatic Adjacency Invariance, Signal-Density Compaction, Bare-Metal Energy Economics, and Publish/Subscribe Governance Across 1,035 Production AI Prompts.* CERN Zenodo [`doi:10.5281/zenodo.25726812`](https://doi.org/10.5281/zenodo.25726812).
4. **Michalove, S. (2026e).** *LEX Prompting Teaching Guide & Lab Report: Causal Energy Physics, KV-Cache Boundaries & Empirical Benchmarking Across 27,151 Bare-Metal Trials (V3 + V4).* [`docs/labnotes/2026-12-28_10k_overnight_multi_silicon_soak.md`](../labnotes/2026-12-28_10k_overnight_multi_silicon_soak.md).
5. **Samsi, S., Zhao, D., McDonald, J., Li, B., Michaleas, A., Jones, M., Bergeron, W., Kepner, J., Tiwari, D., & Gadepally, V. (2023).** *From Words to Watts: Benchmarking the Energy Costs of Large Language Model Inference.* IEEE HPEC 2023, 1–9. [`doi:10.1109/HPEC58863.2023.10363447`](https://doi.org/10.1109/HPEC58863.2023.10363447).
6. **Stojkovic, J., Zhang, C., Goiri, I., Torrellas, J., & Choukse, E. (2025).** *DynamoLLM: Designing LLM Inference Clusters for Performance and Energy Efficiency.* IEEE HPCA 2025, 1348–1362. [`doi:10.1109/HPCA61900.2025.00102`](https://doi.org/10.1109/HPCA61900.2025.00102).
7. **The Green Grid (2012).** *PUE: A Comprehensive Examination of the Metric.* White Paper #49, Ashrae / The Green Grid.
