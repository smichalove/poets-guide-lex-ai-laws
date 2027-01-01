<!--
Copyright © 2026–2027 Hakloud.art
Author: Steven Michalove
SPDX-License-Identifier: MIT
Licensed under the MIT License (see docs/textbook/LICENSE and LICENSE-MIT).
-->

# Chapter 14: Dual-Audience Engineering and MBA FinOps Modeling

**TL;DR:** *"The blacksmith speaks in hammer-heat and anvil ring; the grain merchant speaks in bushels and winter margin—yet both are pricing the same horseshoe."* A systems engineer and a CFO looking at the exact same prompt-compaction telemetry speak two different financial dialects: engineering sees Joules, TTFT latency, and cache hit ratios, whereas the boardroom sees **cloud OpEx gross-margin recovery** (`$28.28–$304.70 / kWh_DC`, **`235x–2,500x` retail `$0.12/kWh` utility power**) versus **on-premises GPU CapEx capacity headroom** (`1.4x–2.5x` concurrency deferring rack and accelerator purchases). Honest dual-audience modeling segments workloads strictly into **Dynamic RAG (`h = 0%`, `$3,670–$10,899 / 1M` calls)**, **Blended Copilots (`h = 50%`, `$1,927–$5,722 / 1M`)**, and **Static Bots (`h = 95%–100%`, `$183–$1,063 / 1M`)**, enforces the **`h >= 20.8%`** explicit `1.25x` cache-write break-even rule alongside the **`5x` output-token leverage trap**, and pairs the Engineering Exchange View ([Figure 7](../labnotes/figures/fig7_financial_methodology_exchange_rate.png)) directly with the Executive MBA/CFO Brief ([Figure 8](../labnotes/figures/fig8_financial_executive_mba_brief.png)).

**Folklore Epigraph:** *"The blacksmith speaks in hammer-heat and anvil ring; the grain merchant speaks in bushels and winter margin—yet both are pricing the same horseshoe."* — Speak only Joules upstairs and the countinghouse nods without funding the forge; promise uncached silver miracles without checking the `20.8%` cache-lease threshold or the `5x` uphill output haul, and trust breaks on the first winter ledger.

**Book:** *Finding the Signal in the Weights: A Systems Textbook on LEX Prompting, Inference Thermodynamics, and Deterministic AI Governance* · **Part V:** *Token Economics & The Cloud-to-Silicon Variable Exchange Rate* · **Author:** Steven Michalove *(Independent Engineering Research)*  
**Layer Strata:** [Layer-1 Pedagogical Baseline](../../prompts/pedagogical_paper_layer1_baseline.txt) + [Layer-2 Author Voice Envelope](../../prompts/pedagogical_textbook_layer2_author_voice.txt) (`LEXentr = 0.00`) · **License:** `MIT` (`Copyright © 2026–2027 Hakloud.art`)  
**Companion Code:** [`scripts/compute_financial_appendix.py`](../../scripts/compute_financial_appendix.py) · [`docs/textbook/Chapter_Financial_Business_Case_Saving_AI_Costs_While_Increasing_Accuracy.md`](./Chapter_Financial_Business_Case_Saving_AI_Costs_While_Increasing_Accuracy.md)

> [!NOTE]
> **Author's Bench Note — Translating Boiler-Room Gauges Into the Margin Ledger:** On an industrial steam plant floor, a boiler technician watches manifold pressure, flue temperature, and feedwater enthalpy. Walk upstairs to the plant controller's office quoting PSI and BTUs, and you get polite nods and zero budget approval—because upstairs, decisions are made in unit cost per widget, deferred boiler CapEx, and downtime risk. The reverse mistake happens just as often: an eager vendor walks upstairs with an uncached `$0`–assumption ROI deck promising `"90% AI savings!"` without ever reading the cache-hit gauge downstairs, and loses CFO trust permanently on the first quarterly AWS/GCP bill. Chapter 14 teaches you how to stand fluently in both rooms with one set of double-precision numbers: pairing Figure 7's exact engineering physics with Figure 8's executive decision sheet so neither side ever gets surprised.

![Figure 8. Executive Financial Brief — The Business Case for Prompt Compaction (MBA / CFO View): -59% paid prompt input, before/after cloud invoices, cache-discounted operating profiles, and three CFO decision guardrails.](../labnotes/figures/fig8_financial_executive_mba_brief.png)

> **Scope & Independence Disclaimer:** Standalone personal independent engineering textbook (`is_legal_framework = False`); not vendor pricing advice and not endorsed by any employer. Operational checklists (`Law 80.81`, `Law 90.92`, `Law 120`) denote author-defined engineering heuristics, not legal statutes. All hardware benchmarks are reported strictly by Silicon-Family class.

---

## Start Here — Plain-English Primer

**TL;DR:** Master the six FinOps and capital-allocation concepts that bridge GPU wattmeters to boardroom P&L and CapEx plans—plus one real `Before -> After` executive pitch showing how replacing uncached hype with honest workload segmentation wins approval.

### Core Vocabulary Rosetta Stone

| Term | Plain-English Meaning | Real-World Analogy |
| :--- | :--- | :--- |
| **Cloud OpEx vs. On-Prem CapEx** | Cloud API fees hit monthly operating expenses (`OpEx`) per token; owned GPUs sit on capital depreciation (`CapEx`) plus `$0.12/kWh` utility power (`OpEx`). | **Taxi fare vs. owning a delivery van:** Cutting wasted weight lowers taxi fare per mile immediately, whereas for your own van it lets one van run twice as many deliveries before buying a second van. |
| **Capacity Headroom (`1.4x–2.5x`)** | How many more concurrent requests an owned GPU cluster can serve when cold prefill drops `-29%` to `-68%` and KV-cache bloat shrinks `-59%`. | **Clearing double-parked trucks out of a loading dock:** You don't tear down the warehouse—throughput jumps because stalls free up faster. |
| **Workload Archetype Segmentation** | Splitting AI traffic into Dynamic RAG (`h = 0%`), Blended Copilot (`h = 50%`), and Static Bot (`h = 95–100%`) instead of blending them into one fake average. | **Separating overnight freight from local courier routes:** Pricing both at the same rate hides where margins actually live. |
| **`1.25x` Explicit Cache-Write Break-Even (`h >= 20.8%`)** | Explicit TTL caching charges `25%` extra on cache misses (`1.25x`), losing money unless hit rate `h` reaches at least `20.8%` (`>= 1.26` calls per write). | **Buying a monthly transit pass:** If you ride fewer than `21%` of commuting days, paying full fare per ride beats the pass surcharge. |
| **`5x` Output Billing Leverage** | Generating `1` output/thinking token costs `5x` an uncached input token—and `100x` a `95%`-cached input token. | **Restaurant corkage vs. kitchen entrees:** Saving `$1` on bread sticks disappears instantly if the table orders an extra `$20` dessert. |
| **Dual-Audience Visual Pairing** | Showing the Engineer Exchange Curve (`Fig 7`) and the MBA/CFO Brief (`Fig 8`) side by side from one shared calculation engine. | **Architectural blueprint + bank appraisal:** Engineers inspect structural load; finance inspects cash flow and payback—both drawn from the same parcel survey. |

### Concrete `Before -> After` Executive Pitch Transformation

| Pitch Element | Hype-Driven AI Vendor Deck (*Fails CFO Scrutiny*) | LEX Dual-Audience FinOps Brief (*Fig 7 + Fig 8*) | Boardroom Outcome |
| :--- | :--- | :--- | :--- |
| **Savings Claim** | *"Prompt compression cuts your AI spend `60%` across the board—saving `$1.3M/yr` guaranteed!"* | *"Across `181` audited prompts (`-59.07%` input), uncached `0%`-hit RAG saves **`$3,670–$10,899 / 1M`**, blended `50%` copilots save **`$1,927–$5,722 / 1M`**, and `95%`-cached static bots save **`$358–$1,063 / 1M`**."* | **Credible `95%` cache-adjusted forecast passes FinOps audit** |
| **On-Premises Pitch** | *"Save `$48/yr` on your electric bill by cutting GPU Joules!"* *(CFO laughs)* | *"At `$0.12/kWh`, electricity savings are `$5–$37 / 1M`—immaterial. The real prize is **`1.4x–2.5x` concurrency headroom**, deferring `$500K+` in new GPU/rack CapEx."* | **Unlocks infrastructure CapEx deferral approval** |
| **Risk & Quality Gate** | *"Zero downside—shorter prompts always help!"* | *"We gate `5x` output expansion (`Law 90.92`: `6/90` holdbacks blocked), require `h >= 20.8%` for explicit caching, and enforce `12–50` Python accuracy tests (`26B` `+16.7 pp`; `31B` `-1` `"noop"`)."* | **Pre-empts CISO, Staff Eng, and Audit objections** |

---

## 14.1 Two Business Cases From One Physics Engine: Cloud OpEx vs. On-Prem CapEx (14.1 of 8 total)

**TL;DR:** Cloud API billing prices saved datacenter power at `235x–2,500x` US industrial electricity (`$28.28–$304.70 / kWh_DC` vs. `$0.12 / kWh`), driving immediate cash OpEx savings; self-hosted GPU fleets see negligible electric-bill savings (`$5.40–$36.73 / 1M` calls) and instead monetize prompt compaction through **`1.4x–2.5x` concurrent capacity headroom** that defers GPU and rack CapEx.

Look again at the exchange-rate numbers derived in Chapter 13:
- On `gemma4:26b` cold (`44.97 kWh_DC / 1M` calls at `PUE = 1.3`), uncached `Gemini 4 Carbon` Global Standard saves **`$4,440.44 / 1M`** (**`$98.74 / kWh_DC`**), and `Gemini Titanium` Priority Non-Global saves **`$13,188.11 / 1M`** (**`$293.26 / kWh_DC`**).
- Compare `$28.28–$304.70 / kWh_DC` against typical US commercial/industrial power at **`$0.12 / kWh`**: cloud token prices carry a **`235x to 2,539x` markup over bare electricity** (`$28.28 / $0.12 = 235.7x`; `$304.70 / $0.12 = 2,539.2x`).

Why is that multiple so huge, and why does it split enterprise AI strategy cleanly in two?
Because when you call a hosted API, every uncached token you send includes the vendor's GPU amortization, HBM memory scarcity, networking fabric, R&D overhead, and gross margin. When you own or lease dedicated bare-metal GPUs, however, you already paid for the server and HBM memory upfront! Saving `44.97 kWh` at `$0.12 / kWh` only trims **`$5.40` per million calls** (`306.11 kWh` on `31B` trims `$36.73`)—money your CFO will not notice on a corporate electric bill.

Instead, the self-hosted CFO cares about **GPU Utilization, Concurrency, and CapEx Deferral**:
- **Cold Prefill Time-to-First-Token (`TTFT`) Drop (`-50.8%` to `-65.9%`):** In V4 (`Table 3`), compacting input prompts cut pure prefill time from `903 -> 444 ms` on `26B` (`-50.8%`) and `7,052 -> 2,582 ms` on `31B` (`-63.4%`), and cut total request wall time by `-22.4%` to `-30.0%`.
- **KV-Cache VRAM Footprint Reduction (`-59.07%` Input Tokens):** Shorter system prefixes consume less HBM KV-cache memory per active request slot, allowing higher batch sizes before spilling to host DDR5 or throttling new users.
- **Resulting Fleet Capacity Headroom (`1.4x–2.5x`):** Freeing `28%–60%` of prefill compute and per-turn KV state lets an existing 8-GPU node absorb **`1.4x–2.5x` peak request throughput** cleanly—turning an impending `$400,000–$1,200,000` cluster expansion or colocation rack-power upgrade into a zero-CapEx software fix.

| Financial Dimension // OpEx vs. CapEx | Target Goal // FinOps Metric | `[WIN]` Hosted Cloud API Team // `OpEx` Model | Dedicated / On-Prem GPU Team // `CapEx` Model |
| :--- | :--- | :--- | :--- |
| **Primary Financial Lever** | `[TARGET:UP OpEx / CapEx]` Primary ROI | `[GREEN:DN USD/1M Cut]` Direct monthly invoice reduction (`USD_saved_1M`) | `[GREEN:UP 1.4x-2.5x]` Concurrency headroom & deferred GPU CapEx |
| **Cash Value of `44.97 kWh_DC` Saved (`26B` Cold)** | `[TARGET:UP Tiered ROI]` Realized value | `[GREEN:DN $4,440-$13.2K]` `$4,440–$13,188 / 1M` (`h=0%`) -> `$222–$659 / 1M` (`h=100%`) | `[YELLOW:BD $5.40 / 1M]` utility (`$0.12/kWh`) + **avoided server expansion** |
| **Primary Waste Trap** | `[TARGET:LK Zero Traps]` Guarded cliffs | `[RED:UP 5x Out/1.25xW]` Paying `5x` output for preambles + `1.25x` write fee `< 20.8%` | `[RED:UP HBM Spill]` HBM KV-cache exhaustion (`DDR5` PCIe spill) under bloat |
| **Warm-Cache Boundary** | `[TARGET:BD Honest Floor]` Cache parity | `[YELLOW:BD 20x Atten.]` Cash savings attenuate `20x` (`1 - 0.95*h`) | `[YELLOW:BD p = 0.764]` Marginal GPU Joules flatten, **but VRAM concurrency stays** |

> [!TIP]
> **Plain-English Concept — Never Pitch Electric Bills to an On-Premises Infrastructure VP:** If your company runs self-hosted GPUs, never headline *"Save `$36` on power per million requests!"* Headline **CapEx Avoidance**: *"Cutting cold prefill latency by `51%–63%` and reclaiming `59%` of prefix KV memory increases existing cluster capacity by `1.4x–2.5x`, deferring Q3's `$600K` GPU node purchase by 9–12 months."*

---

## 14.2 Three Enterprise Workload Archetypes and Honest P&L Modeling (14.2 of 8 total)

**TL;DR:** Blending all AI endpoints into one average cache-hit rate creates bogus ROI spreadsheets. Segmenting traffic into **Dynamic RAG (`h = 0%`)**, **Blended Copilots (`h = 50%`)**, and **Static Bots (`h = 95%–100%`)** maps `clean_181` (`917.39` GemBPE tokens/call) cleanly from **`$3,670–$10,899 / 1M`** down to **`$183–$1,063 / 1M`**.

Every enterprise AI portfolio combines three structurally distinct traffic classes whose cache-hit profiles differ by an order of magnitude. Using `clean_181_gemini_bpe` (`917.39` tokens saved per call) across `Gemini 4 Carbon` Global Standard (`$4.00 / 1M`, live-verified) through `Gemini Titanium` Non-Global Priority (`$11.88 / 1M`, official ceiling):

1. **Archetype A — Dynamic RAG, Document/Deed Triage & Custom Agent Context (`h = 0%`, Cold):**
   Prompts inject per-user documents, dynamic tool schemas, retrieved chunks, or freshly assembled few-shot examples ahead of the static boundary—or run intermittently across cold workers. Under `h = 0%`, implicit caching triggers zero discount (`P_eff = P_in`), yielding **`$3,669.55` to `$10,898.55` saved per `1M` calls** (`$440,346` to `$1,307,826 / year` at `10M` calls/month). Explicit `1.25x` caching MUST stay disabled here (`opt-out`), because writing once without reuse costs `+25%` extra!
2. **Archetype B — Blended Multi-Turn Enterprise Copilots (`h = 50%`, Mixed):**
   Half of prefix turns reuse an active 5-minute TTL cache window while half arrive cold after idle timeouts, worker rebalancing, or session resets. Under implicit caching (`P_eff = 0.525 * P_in`), input savings sit at **`$1,926.51` to `$5,721.74` per `1M` calls** (`$231,181` to `$686,609 / year` at `10M/mo`). Under post-`2027-01-12` explicit `1.25x` caching (`P_eff_write(0.50) = 0.650 * P_in`), effective rates and compaction savings rise **`+23.8%`** (`$2,385.21` on Carbon Std, `$7,084.06` on Titanium Pri).
3. **Archetype C — High-Repeat Static Bots (`h = 95%–100%`, Warm Floor):**
   A single fixed customer-support or routing prompt stays hot in shared cache across steady traffic (`h = 95%` to theoretical `100%` floor). Here `95%` read discounts attenuate input cash savings by `10x–20x` down to **`$357.78–$1,062.61` per `1M` calls** at `h = 95%` (and **`$183.48–$544.93 / 1M`** at the `100%` floor). On Archetype C, **do not sell the CFO an uncached input ROI story**—the primary wins are **`5x`-priced output preamble reduction** (`100x` cached input!), higher JSON accuracy (`+16.7 pp` on `26B` MoE), and `DATA_ONLY` injection security (`NISTAML.061`).

| Workload Archetype // Traffic Profile | Target Goal // Profile Gate | Cloud Hit `h` // Regime | `Carbon Std` // `$4.00` / `1M` | `Titanium Pri` // `$11.88` / `1M` | `[WIN]` `10M` Calls/Mo // Annual Range | Primary FinOps Justification // Strategy |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **A. Dynamic RAG / Doc Triage** | `[TARGET:DN OptOut 1.25xW]` `h < 20.8%` cold | **`0%`** | `[GREEN:UP $3,669.55]` | `[GREEN:UP $10,898.55]` | `[GREEN:UP $440K-$1.31M]` `/ yr` | Pure uncached input bill + TTFT latency + `1.25x` write opt-out |
| **B. Blended Enterprise Copilot** | `[TARGET:BD Mixed TTL]` Implicit `d=0.95` | **`50%`** *(Impl)* | `[GREEN:UP $1,926.51]` | `[GREEN:UP $5,721.74]` | `[GREEN:UP $231K-$687K]` `/ yr` | Cache-attenuated input savings + `5x` output preamble removal |
| **B'. Blended Copilot (`1.25x` Write)** | `[TARGET:UP >= 20.8% Gate]` Misses at `1.25x` | **`50%`** *(Write)* | `[GREEN:UP $2,385.21]` | `[GREEN:UP $7,084.06]` | `[GREEN:UP $286K-$850K]` `/ yr` | Misses billed at `1.25x` make compact prefixes `+23.8%` more valuable |
| **C. Static Bot (`95%` Warm)** | `[TARGET:BD 5x Out + Acc]` `95%` cache read | **`95%`** | `[YELLOW:BD $357.78]` | `[YELLOW:BD $1,062.61]` | `[YELLOW:BD $43K-$128K]` `/ yr` | **`5x` output tokens (`100x` cached input)**, accuracy (`+16.7 pp`), `DATA_ONLY` |
| **C'. Theoretical `100%` Static Floor** | `[TARGET:BD 20x Floor]` Security + `5x` out | **`100%`** | `[YELLOW:BD $183.48]` | `[YELLOW:BD $544.93]` | `[YELLOW:BD $22K-$65K]` `/ yr` | Security + determinism + residual `5%` cache-read floor |

---

## 14.3 The `1.25x` Write Break-Even (`h >= 20.8%`) and `5x` Output Guardrail (14.3 of 8 total)

**TL;DR:** Turning on explicit `1.25x` cache writes below `h = 20.8%` increases your cloud bill instead of cutting it, and letting a compacted prompt add `+1` `5x`-billed output token cancels `5` uncached input tokens (or `100` cached input tokens).

### Decision Rule 1 — When Explicit `1.25x` Cache Writes Lose Money (`h < 20.8%`)

When a provider charges `1.25 * P_in` to write a prefix into an explicit 5-minute TTL cache and `0.05 * P_in` (`95%` discount) on every subsequent read, total amortized effective price across `N_calls` sharing one write (`h = (N_calls - 1) / N_calls`) is:
```text
P_eff_write(h) = P_in * (1.25 * (1.0 - h) + 0.05 * h) = P_in * (1.25 - 1.20 * h)
```
Compare `P_eff_write(h)` directly against opting out (`1.00 * P_in`):
- At `h = 0.10` (`1.11` calls per write): `1.25 - 0.12 = 1.13 * P_in` (**`+13%` MORE expensive** than uncached!)
- At **`h = 0.20833...` (`20.8%`, `1.26` calls/write)**: `1.25 - 0.25 = 1.00 * P_in` (**exact break-even**)
- At `h = 0.50` (`2.0` calls/write): `0.65 * P_in` (**`-35%` net savings** vs. uncached, though still above implicit `0.525 * P_in`)

### Decision Rule 2 — The `5x` Output & Thinking-Token Break-Even Guard

On every tier in Table B2 (`Gemini Titanium`, `Gemini 4 Carbon`, `Gemini 4 Neon`), `P_out = 5.0 * P_in`. Combining input cache attenuation with output token deltas `Delta_out = out_after - out_before` gives the **True Net Cloud Savings Formula**:
```text
Net_USD_1M = (Delta_tok_in * P_eff(h)) - (Delta_out * 5.0 * P_in)
```
Setting `Net_USD_1M > 0` yields the **maximum tolerable output expansion**:
```text
Delta_out_max = Delta_tok_in * (1.0 - 0.95 * h) / 5.0
```

> [!TIP]
> **Worked Example — Auditing a `1,000`-Token Compaction Across Both Guardrails (`Gemini 4 Carbon` `@ $4 / $20`):**
> Suppose your team compacts a `1,600 -> 600` token prompt (`Delta_tok_in = 1,000` tokens saved) across a mixed fleet:
> 1. **Cache-Write Check:** Segment A (`10M` calls/mo, dynamic RAG, `h = 12%`) vs. Segment B (`10M` calls/mo, customer copilot, `h = 65%`). Because `12% < 20.8%`, enabling `1.25x` explicit caching on Segment A would inflate its effective rate to `1.106 * $4.00 = $4.424 / 1M` (`+$424 / 1M` wasted!). You keep Segment A uncached (`opt-out`) and enable caching only on Segment B (`P_eff_write(0.65) = $1.88 / 1M`).
> 2. **`5x` Output Check:** On Segment B with implicit `h = 65%` (`P_eff = $1.53 / 1M`), `1,000` input tokens save `$1,530 / 1M` calls. How many extra output tokens can Segment B afford before turning red? `Delta_out_max = $1,530 / $20.00 = 76.5` output tokens (`76` extra words). If `5x` output expands by `+80` tokens (just like V4 holdback `#110 Cerebras`: `35 -> 115` tokens), net savings flip to **`-$70 / 1M`**, whereas keeping output neutral or shorter (`-17` tokens like `26B` in V4 accuracy) adds **`+$340 / 1M` bonus profit** (`$1,870 / 1M` total!).

---

## 14.4 Pairing the Engineer View (`Fig 7`) and the MBA/CFO Brief (`Fig 8`) (14.4 of 8 total)

**TL;DR:** Dual-audience technical leadership pairs **Figure 7** (proving the exact `0% -> 100%` mathematical curve, cohort reconciliation, and `2,769.23` silicon conservation check) with **Figure 8** (translating those exact outputs into before/after enterprise invoices, workload profiles, and three CFO decision guardrails).

Why do many engineering teams fail to get budget or priority for prompt hygiene? Because they hand an executive a raw terminal dump or a regression `t`-statistic, or worse, they invent a cartoon ROI graphic disconnected from their engineering calculator. Notice how `docs/labnotes/figures/fig7_financial_methodology_exchange_rate.png` and `docs/labnotes/figures/fig8_financial_executive_mba_brief.png` solve that communication failure structurally:
- **Both figures read from the exact same Python computation engine (`scripts/compute_financial_appendix.py`).** Every dollar amount (`$3,670`, `$1,927`, `$183`, `$10,899`, `$5,722`, `$545`) and every percentage (`-59.1%` input, `+16.7 pp` `26B` accuracy, `20x` cache attenuation) reconciles to the penny across both visuals.
- **Figure 7 (Engineering & Economist View)** answers *how* and *where* physics holds: cohort reconciliation (`202 -> 200 -> 181 -> 127`), continuous `0% -> 100%` curves for implicit vs. `1.25x` write amortization, unpooled `26B` vs. `31B` vs. `V4 OLS` exchange rates (`$/kWh_DC`), and the `warm_prefix` null boundary.
- **Figure 8 (MBA / CFO Brief)** answers *so what* in 15 seconds: `-59%` paid prompt bloat without downgrading models, annual OpEx impact across workload profiles (`0%`, `50%`, `95–100%`), on-prem GPU concurrency vs. `$0.12/kWh` electricity, and three non-negotiable CFO risk guardrails (`5x` output monitor, `h >= 20.8%` cache-write gate, and zero-LLM-judge regression tests).

> [!WARNING]
> **Watch Out — Two Ways Dual-Audience Modeling Fails in Practice:**
> 1. **Anchor Drift Between Slides:** Never round `"$3,669.55"` up to `"$4,000"` in an executive slide deck while leaving `"$3,669.55"` in the appendix table—audit committees spot mismatched numbers in seconds and suspect the whole model.
> 2. **Omitting the `Law 90.92` Holdbacks From Executive Summaries:** Even in a 15-second CFO brief, explicitly state that `6 / 90` deep-sampled prompts expanded output tokens and were held back, and that static `100%`-cached bots gain accuracy and security rather than huge input cash savings. Candor builds durable executive trust.

---

## 14.5 Falsification Ledger (14.5 of 8 total)

**TL;DR:** Stress-testing the FinOps and executive modeling assumptions against real procurement and billing failure modes separates robust decision rules (`GREEN`) from regime-dependent boundaries (`AMBER`) and disallowed extrapolations (`RED`).

| FinOps / Boardroom Counter-Claim | Verdict | Verification & Mandatory Decision Rule |
| :--- | :---: | :--- |
| **1. "Caching is free—just turn on `1.25x` explicit caching everywhere regardless of traffic pattern."** | **GREEN · REFUTED** | Algebraic proof + `test_financial_appendix.py` confirm explicit `1.25x` caching **loses money (`P_eff > P_in`) for all `h < 20.83%`**; dynamic RAG endpoints must opt out (`h = 0%`) or rely strictly on zero-write-fee implicit caching. |
| **2. "Prompt compaction cannot help self-hosted GPU economics because `$0.12/kWh` electricity savings are tiny."** | **GREEN · REFUTED** | Utility cash (`$5.40 / 1M` on `26B`) is indeed small, *but* cutting cold prefill latency (`-50.8%` to `-63.4%`) and prefix KV memory (`-59%`) unlocks **`1.4x–2.5x` fleet concurrency headroom**—directly deferring GPU hardware and rack CapEx. |
| **3. "Input token savings guarantee lower monthly cloud invoices on every prompt rewrite."** | **AMBER · MEASURED BOUNDARY** | **False if output expands!** Under the `5x` output multiplier (`100x` cached input), a `+80`-token decode expansion (`#110 Cerebras`) wipes out `400`–`1,600` input tokens saved; live monitoring of `candidates_token_count + thoughts_token_count` is mandatory. |
| **4. "One blended enterprise cache-hit assumption (`50%`) accurately models every AI microservice."** | **AMBER · MEASURED BOUNDARY** | Blending `h = 0%` RAG (`$3,670/1M`) with `h = 98%` static bots hides which services yield immediate OpEx cash vs. accuracy/security wins; FinOps models must segment traffic by `cached_content_token_count / prompt_token_count`. |
| **5. "Observed `26B` `+16.7 pp` accuracy and `1.4x–2.5x` concurrency hold identically across closed frontier cloud endpoints without local eval."** | **RED · HARD SCOPE LIMIT** | **Explicitly unverified on closed weights.** Cloud token cuts (`-59.07%`) and `usage_metadata` billing (`0.2%` match) are deterministic across BPE tokenizers, but task accuracy and throughput multipliers must be validated against your team's own deterministic Python eval suite. |

---

## 14.6 How Do I Measure This Myself? (14.6 of 8 total)

**TL;DR:** Build a complete CFO-ready FinOps scorecard for any AI service in 10 minutes by pulling three fields from live API logs (`prompt_token_count`, `cached_content_token_count`, `candidates + thoughts_token_count`) and feeding them into the workload-segmented calculator below.

1. **Pull 7 Days of Live `usage_metadata` Logs:** Compute your service's empirical `h_obs = sum(cached_content_token_count) / sum(prompt_token_count)` per endpoint (never across the whole company combined).
2. **Separate Dynamic (`h < 21%`), Blended (`21% <= h < 85%`), and Static (`h >= 85%`) Endpoints:** Disable explicit `1.25x` cache writes on any endpoint with `h_obs < 0.208`.
3. **Run the Dual-Audience Calculator Below** to emit both the Engineer/Economist line items (`P_eff`, `$/kWh_DC`) and the CFO line items (`Net $/1M`, Annual Cash, Max Safe Output Drift `Delta_out_max`):

```python
def build_cfo_scorecard(
    name: str,
    monthly_calls: int,
    delta_tok_in: float,
    delta_tok_out: float,
    h_obs: float,
    p_in: float = 4.00,
    p_out: float = 20.00,
    cache_discount: float = 0.95,
    use_explicit_write: bool = False,
) -> dict[str, float | str]:
    """Generate a dual-audience OpEx and guardrail scorecard for one AI service."""
    if use_explicit_write and h_obs > 0.0:
        p_eff = p_in * (1.25 * (1.0 - h_obs) + h_obs * (1.0 - cache_discount))
    else:
        p_eff = p_in * (1.0 - h_obs * cache_discount)
    input_usd_1m = delta_tok_in * p_eff
    output_usd_1m = -delta_tok_out * p_out
    net_usd_1m = input_usd_1m + output_usd_1m
    annual_usd = net_usd_1m * (monthly_calls * 12.0 / 1_000_000.0)
    max_safe_out_expansion = input_usd_1m / p_out
    write_verdict = "OPT_OUT_BELOW_20.8PCT" if (use_explicit_write and h_obs < 0.20833) else "OK"
    return {
        "service": name,
        "p_eff_per_1m": round(p_eff, 4),
        "net_usd_per_1m": round(net_usd_1m, 2),
        "annual_opex_usd": round(annual_usd, 2),
        "max_safe_out_expansion_tok": round(max_safe_out_expansion, 1),
        "explicit_cache_gate": write_verdict,
    }

print(build_cfo_scorecard("Dynamic-RAG-Triage", 10_000_000, 917.39, -2.2, h_obs=0.0))
print(build_cfo_scorecard("Blended-Copilot", 10_000_000, 917.39, -2.2, h_obs=0.50))
print(build_cfo_scorecard("Static-Bot", 10_000_000, 917.39, -17.0, h_obs=0.95))
```

---

## 14.7 Inline `< 30s` Offline Python Lab & Seminar Questions (14.7 of 8 total)

**TL;DR:** Simulate a realistic multi-archetype enterprise AI portfolio offline in `< 5` seconds, verifying implicit vs. `1.25x` write amortization, `5x` output sensitivity, and `10M`-call/month P&L rollups directly from `scripts/compute_financial_appendix.py`.

### Lab 14.7 — Multi-Archetype Portfolio FinOps & Sensitivity Simulation

```bash
python3 - <<'PY'
import sys
sys.path.insert(0, "scripts")
import compute_financial_appendix as fa

c181 = fa.COHORT_BY_NAME["clean_181_gemini_bpe"].mean_delta_tokens
carbon = fa.TIER_BY_NAME["Gemini 4 Carbon (Standard, Global)"]
titanium = fa.TIER_BY_NAME["Gemini Titanium (Priority, Non-global)"]

# Portfolio: 4M/mo Dynamic RAG (h=0%), 4M/mo Blended Copilot (h=50%), 2M/mo Static Bot (h=95%)
portfolio = (
    ("Dynamic RAG (h=0%)", 4.0, 0.0, 0.0),
    ("Blended Copilot (h=50%)", 4.0, 0.50, -2.2),
    ("Static Bot (h=95%)", 2.0, 0.95, -17.0),
)

for tier in (carbon, titanium):
    total_annual = 0.0
    print(f"=== {tier.name} (In=${tier.input_per_1m:.2f}, Out=${tier.output_per_1m:.2f}) ===")
    for label, m_calls, h, d_out in portfolio:
        p_eff = fa.effective_input_price(tier.input_per_1m, h, tier.cache_discount)
        in_1m = fa.cloud_savings_per_1m_calls(c181, p_eff)
        out_1m = -d_out * tier.output_per_1m
        yr_usd = (in_1m + out_1m) * m_calls * 12.0
        total_annual += yr_usd
        print(f"  {label:<24} | in=${in_1m:>8.2f}/1M | out=${out_1m:>6.2f}/1M | yr=${yr_usd:>10,.2f}")
    print(f"  TOTAL 10M/mo Annual Savings = ${total_annual:,.2f}/yr\n")
PY
```

### Five Seminar & Problem-Set Questions

1. **Multi-Service Portfolio Rollup *(Quantitative)*:** A firm runs `12M` calls/month on `Gemini 4 Carbon` Global Standard (`$4/$20`, `d = 0.95`) split evenly across three microservices (`4M/mo` at `h = 5%`, `4M/mo` at `h = 50%`, `4M/mo` at `h = 96%`). Using `clean_181` (`917.39` input tokens saved) and neutral output tokens, compute the exact blended annual OpEx savings—and compare it against the wrong estimate you would get by naively assuming `h = 0%` across all `12M` calls.
2. **Cache-Write Opt-Out Engineering:** Your platform team enabled `1.25x` explicit caching globally across all microservices, and an uncached batch-triage service (`h = 8%`) suddenly saw its bill rise. Calculate the exact effective input price multiple (`P_eff_write(0.08) / P_in`) and explain how a `20.8%` telemetry gate fixes it automatically.
3. **Why Output Preamble Cuts Outperform Input Cuts at High Cache Hits:** At `h = 95%` on `Gemini Titanium` Priority (`$11.88` input, `$0.594` cached read, `$59.40` output), calculate the exact ratio of `1` output token price to `1` effective input token price (`P_out / P_eff(0.95)`). How many effective input tokens does stopping `15` tokens of *"Certainly! Here is your summary:"* equal?
4. **CFO CapEx Deferral Pitch:** An on-premises engineering group runs `8` datacenter CUDA servers at `82%` peak utilization (`32` concurrent streams max) serving `5M` cold-prefill calls/day. Utility power is `$0.11 / kWh`. Draft a 150-word dual-audience memo explaining why `50%` prefill latency cuts (`1.4x–2.5x` concurrency) justify prioritizing prompt compaction ahead of ordering a ninth server—while stating `$0.11/kWh` utility savings honestly without exaggeration.
5. **Visual Governance (`Fig 7` vs. `Fig 8`):** Why does pairing an engineering exchange-rate plot (`Fig 7`) with a boardroom brief (`Fig 8`) built from the same double-precision Python module prevent both "under-funded engineering" and "post-deployment FinOps backlash"?

---

## 14.8 Chapter FAQ (14.8 of 8 total)

**TL;DR:** Direct answers to the five hardest questions CFOs, FinOps leads, and Staff Engineers ask when approving prompt-engineering budgets.

> **Q1: If we already hit `95%` cache hits on our customer-support bot, should we skip LEX compaction altogether?**
> No—just align the business case honestly! Input cash drops to `$358–$1,063 / 1M` at `h = 95%`, so you will not fund the project on input dollars alone. You compact that bot to **(a)** cut `5x`-priced output preamble tokens (`100x` cached input), **(b)** eliminate `DATA_ONLY` indirect prompt-injection vulnerabilities (`NISTAML.061`), and **(c)** gain higher structured-output pass rates (`75% -> 100%` JSON on `26B` MoE).

> **Q2: Why does Figure 8 cite `1.4x–2.5x` on-prem capacity headroom rather than a single exact multiplier like `2.0x`?**
> Because real-world capacity headroom depends on each workload's prefill-to-decode ratio! Pure prefill-heavy triage (`prefill_only` `-54%` to `-65%` total time, `-61%` TTFT) frees `~2.1x–2.5x` compute headroom, whereas longer decode workloads (`cold` `-22%` to `-30%` wall time) yield `~1.3x–1.4x` throughput plus extra HBM KV-cache slot headroom. Reporting the exact range (`1.4x–2.5x`) stays honest across workloads.

> **Q3: How can a `50%`-cached copilot actually save *more* money (`+23.8%`) under the `1.25x` write model than under implicit caching?**
> Because explicit caching charges `1.25x` on every cache miss! Saving `917.39` tokens avoids paying `$5.00 / 1M` (`1.25 * $4.00`) on those `50%` cache-write misses instead of `$4.00 / 1M`, lifting average avoided input rate from `$2.10` (`0.525 * $4.00`) to `$2.60` (`0.650 * $4.00`). Of course, total cloud spend is still higher under a `1.25x` write surcharge—meaning compaction becomes *more* valuable per token saved whenever write surcharges apply!

> **Q4: What if our team runs a cheaper `$0.15 / 1M` flash/lite model instead of `$4.00` Carbon or `$11.88` Titanium?**
> Every equation in Chapters 13 and 14 scales linearly by `P_model / P_anchor`. At `$0.15 / 1M` input (`$0.75 / 1M` output), uncached `clean_181` saves `$137.61 / 1M` calls (`$4,440 * 0.15 / 4.00` -> `$137.61`), which matters only at massive (`100M+` calls/mo) volume—whereas at `$0.15` tier, LEX's real prize is rescuing smaller models' accuracy (`0/12 -> 12/12` `G7` arithmetic rescue in Part II) and preventing prompt injection!

> **Q5: How do we keep finance spreadsheets synchronized when engineering updates prompts every sprint?**
> Export `python3 scripts/compute_financial_appendix.py --json` directly in CI alongside `skills/lexifier/scripts/lexify.py --sbom-out`, feeding measured `tokens_before -> tokens_after` and real production `h_obs` into one automated FinOps dashboard with zero manual spreadsheet copy-paste.

---

## Chapter References

**TL;DR:** Pricing, cloud-economics, FinOps, and LEX series citations anchoring Chapter 14's dual-audience OpEx/CapEx models.

1. **FinOps Foundation (2024).** *FinOps Framework: Cloud Cost Allocation, Unit Economics, and AI Spend Governance.* Linux Foundation.
2. **Google Cloud & Google DeepMind (2026).** *Vertex AI Generative AI Pricing & Gemini API Model-Card Pricing Schedule (Retrieved 2026-12-30).* [`https://cloud.google.com/vertex-ai/generative-ai/pricing`](https://cloud.google.com/vertex-ai/generative-ai/pricing) · [`https://ai.google.dev/gemini-api/docs/pricing`](https://ai.google.dev/gemini-api/docs/pricing).
3. **Michalove, S. (2026b).** *Escaping the Second-Order Blandness Trap: Avoiding Large Ordinal Defects in LEX Prompting* (LEX Prompting Paper II).
4. **Michalove, S. (2026d).** *The Poet's Guide to High-Entropy Prompt Engineering: Syntagmatic Adjacency Invariance, Signal-Density Compaction, Bare-Metal Energy Economics, and Publish/Subscribe Governance Across 1,035 Production AI Prompts.* CERN Zenodo [`doi:10.5281/zenodo.25726812`](https://doi.org/10.5281/zenodo.25726812).
5. **Michalove, S. (2026e).** *LEX Prompting Teaching Guide & Lab Report: Causal Energy Physics, KV-Cache Boundaries & Empirical Benchmarking Across 27,151 Bare-Metal Trials (V3 + V4).* [`docs/labnotes/2026-12-28_10k_overnight_multi_silicon_soak.md`](../labnotes/2026-12-28_10k_overnight_multi_silicon_soak.md).
6. **Stojkovic, J., Zhang, C., Goiri, I., Torrellas, J., & Choukse, E. (2025).** *DynamoLLM: Designing LLM Inference Clusters for Performance and Energy Efficiency.* IEEE HPCA 2025, 1348–1362. [`doi:10.1109/HPCA61900.2025.00102`](https://doi.org/10.1109/HPCA61900.2025.00102).
