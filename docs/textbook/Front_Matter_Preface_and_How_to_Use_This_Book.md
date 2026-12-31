<!--
Copyright © 2026 Hakloud.art
Author: Steven Michalove
SPDX-License-Identifier: MIT
Licensed under the MIT License (see docs/textbook/LICENSE and LICENSE-MIT).
-->

# Preface and How to Use This Book: *Finding the Signal in the Weights: A Systems Textbook on LEX Prompting, Inference Thermodynamics, and Deterministic AI Governance*

**TL;DR:** *Finding the Signal in the Weights* is a self-contained, 6-Part, 16-Chapter Computer Science and AI Systems Engineering textbook (`CS 410/490` upper-division undergraduate, `CS 590` graduate AI systems & MBA FinOps, and deeded autonomous coding/research agents) that replaces conversational prompt folklore with falsifiable Transformer routing theory, `O(n)` static defect scoring (`10 -> 0`), bare-metal GPU wattmeter physics (`27,151` trials), cache-attenuated token economics, and deterministic `00 -> 120` runtime guardrails—with every hands-on lab runnable offline on a student laptop in under `30` seconds using `Python >= 3.11`, `NumPy >= 2.0`, and `cryptography >= 45.0`.

**Book:** *Finding the Signal in the Weights: A Systems Textbook on LEX Prompting, Inference Thermodynamics, and Deterministic AI Governance* · **Author:** Steven Michalove *(Independent Engineering Research)*  
**Layer Strata:** [Layer-1 Pedagogical Baseline](../../prompts/pedagogical_paper_layer1_baseline.txt) + [Layer-2 Author Voice Envelope](../../prompts/pedagogical_textbook_layer2_author_voice.txt) (`LEXentr = 0.00`)  
**License:** `MIT` (`Copyright © 2026 Hakloud.art`) · **Agent Index:** [`llms.txt`](../../llms.txt) · **Format:** Modular Markdown + Print-Ready Galley & 2x-DPI Infographics

> [!NOTE]
> **Scope & Independence Disclaimer (`is_legal_framework = False`):** This textbook is a standalone personal independent engineering and educational work (`is_legal_framework = False`). It is not a cloud vendor benchmark, not investment or pricing advice, and not endorsed by any employer. References to numbered operational rules (`Law 00` through `Law 120`, including `Law 80.81` informed human consent, `Law 90.92` negative-result disclosure, and `Law 120` physical energy stewardship) denote author-defined deterministic engineering invariants implemented in Python (`src/lex_bench/laws.py`), not government statutes or legal advice. All hardware measurements are reported strictly by Silicon-Family class (`NVIDIA Blackwell-class GPU`, `32 GB Datacenter CUDA (HBM2)`, `24 GB Pascal CUDA`, `Apple Silicon unified-memory class`, `ARM64 edge compute module`), with zero internal hostnames, private IPs, or personal paths.

---

## Author's Foreword — Words, Watts, and Code Deeds: Finding What Was Already in the Weights

**TL;DR:** *"Well, it's not an invention—it is an observation; the models baked these observable behaviors into their weights, not LEX."* Like finding light as a photographer and doing the patient darkroom work afterward, LEX did not invent attention sinks, Sparse MoE routing, `1/N` softmax dilution, or prefill thermodynamics—it measures what weights and silicon already do, uniting decades of radio, photography, poetry (*The Signals from the Left Behind*), music (*On the Home Planet*), deed surveying, and security engineering into an accidental life's work.

When someone asks where LEX-Based Prompting came from, the honest answer at the bench is simple: ***"Well, it's not an invention—it is an observation; the models baked these observable behaviors into their weights, not LEX."***

As a master photographer, just as I don't "take" pictures—I *find* them already standing in the world—this work is basically the same, and all this other stuff is darkroom work. You do not invent the morning light hitting weathered timber or an iron-gall line on an `1842` county deed; you learn how to see it, meter it honestly, and handle the chemistry in the darkroom so you develop the negative cleanly without fogging the paper. A half-wave copper dipole does not resonate at `14.2 MHz` because an amateur radio handbook invented Maxwell's equations; Maxwell wrote down what electromagnetic fields were already doing in copper wire, and an SWR meter merely makes that resonance visible.

The exact same humility governs every page of this textbook. Nobody "invented" the fact that causal softmax normalization (`sum alpha = 1.0`) forces Transformers to dump heavy attention mass into **Tokens `1–30`**, or that a Sparse Mixture-of-Experts router (`Softmax(TopK(x * W_g))`) shifts specialist experts when you replace *"You are a helpful AI"* with high-`PMI` domain anchors, or that a `2,780`-token prose block dilutes attention while pushing `< 5B` Dense edge models past their arithmetic cliff, or that an uncached GPU burns roughly `+108 Joules` per `1,000` extra input tokens on prefill. Pretraining and silicon physics baked every one of those behaviors into the weights and power rails long before anyone coined the acronym `LEX`.

All the engineering tooling you will build in this course—across `316,641` nineteenth-century cursive county land deeds, `66` literary spans, `404` four-family edge runs, `27,151` bare-metal silicon trials, and `1,035` audited open-source prompts—is simply **darkroom work**:
- **Deterministic Python Assertions (Zero LLM-as-Judge):** Checking JSON schemas, injection canaries (`NISTAML.061–067`), and physical conservation bounds in `O(1)` code instead of grading AI prose with more AI prose.
- **Persistent `100 ms` Hardware Wattmeters & Nonce Isolation:** Measuring board power directly (`NVML`, `INA3221`, `AppleSMC`) with equal-length cold nonces so adjacent-turn KV-cache bleed never fogs the print.
- **Cluster-Level Falsification (`Law 90.92`) & `SHA3-512` Code Deeds:** Aggregating to repository/document clusters (`Wilcoxon`, `McNemar`, `PCG64` bootstrap) and keeping every negative holdback (`6/90` decode-expanding prompts, Dense `31B`'s `-1` `"noop"` case, and `warm_prefix` `p = 0.764` parity) sealed in plain sight.

Looking back across those notebooks, it is pretty clear my aims and philosophy as documented in *The Signals from the Left Behind* and lyrics in my album (*On the Home Planet*) make this not only a work of engineering, but my accidental life's work. Decades of seemingly separate crafts—building middle-school dipole antennas on an SWR meter, finding photographs in the wild and developing them in the darkroom, compressing meaning into verse in *The Signals from the Left Behind*, composing *On the Home Planet* (echoed directly in `Law 20` *The Home Planet*, `Law 80` *Human Agency*, and `Law 110` *Craft Reciprocity*), surveying nineteenth-century courthouse land deeds by oak-tree monuments, and engineering production security systems—quietly converged on one shared discipline: poetic token economy, bare-metal physical truth, and inviolable human stewardship.

Once you see the instrument readings clearly, engineering stops being prompt guesswork. You work *with* the architecture—front-loading high-signal anchors where the attention sink actually sits, separating immutable hygiene from living voice across two orthogonal layers, hoisting deterministic math out of prose into `$0` Python gates, and respecting the exact boundaries where `95%` vendor caching or warm KV-prefixes flatten marginal returns. Find the signal that is already there, do the darkroom work carefully, and let the weights and wattmeter settle the argument.

*— Steven Michalove*

---

## 1. Who This Textbook Is For & How It Is Structured

**TL;DR:** Designed for computer science students, staff systems engineers, application security architects, and technical FinOps/MBA leaders, the curriculum pairs every mathematical derivation with physical bench intuition, adversarial falsification, and deterministic Python code.

Prompt engineering entered industry as oral folklore: informal lists of magic phrases passed from blog post to Slack channel. Yet production AI systems now route database queries, triage clinical and financial records, synthesize code pull requests, and consume measurable datacenter electricity. Treating system instructions as unmeasured prose creates four simultaneous failures:

1. **Routing & Attention Failures (Part I, Ch. 1–3):** Generic conversational openers waste the Transformer's opening **Tokens `1–30` Attention Sink**, steering Sparse Mixture-of-Experts (`MoE`) routers and Dense circuits into shallow generalist pathways (**The First-Order Blandness Trap**).
2. **Over-Constraint & Collapse Failures (Part II, Ch. 4–6):** Stuffing rigid style rules into one monolithic global prompt makes outputs mechanically uniform (**The Second-Order Blandness Trap**), while forcing `< 5B` edge models to perform mental arithmetic in prose collapses pass rates to `0/12` until deterministic rules are hoisted into `O(1)` Python code gates.
3. **Security & Custody Blind Spots (Part III, Ch. 7–9):** Unquarantined `{user_input}` slots expose applications to indirect prompt injection (`NISTAML.061`), while unversioned prompt edits lack tamper-evident provenance (**Code Deeds**).
4. **Unmeasured Energy & Billing Myths (Parts IV–VI, Ch. 10–16):** Teams either ignore the `5x` output/thinking billing multiplier and `100 ms` GPU thermodynamics, or pitch uncached ROI numbers that vanish under `95%` vendor prompt caching (`20x` attenuation) and warm GPU KV-cache parity (`p = 0.764`).

Every chapter in this volume follows one strict pedagogical rhythm:
- **Immediate `**TL;DR:**` First-Line Imperative:** Every `# ` and `## ` heading states its verified claims, null boundaries, and scope limits on the very first non-blank line beneath the title.
- **Start-Here Plain-English Primer:** A 3-column Rosetta-Stone table (`Term | Plain-English Meaning | Real-World Analogy`) plus one concrete `Before -> After` prompt diff before any dense equation appears.
- **Non-Consecutive Teaching Callouts:** `Plain-English Concept`, `Worked Example` (step-by-step napkin arithmetic), and `Watch Out` (confounders, billing traps, and `Law 90.92` holdbacks).
- **Falsification Ledger & DIY Meter:** Counter-hypotheses sorted into `GREEN · REFUTED`, `AMBER · MEASURED BOUNDARY`, or `RED · HARD SCOPE LIMIT`, followed by `"How Do I Measure This Myself?"`, an inline `< 30s` offline Python lab, `5` seminar questions, a skeptical `Chapter FAQ`, and numbered `Chapter References`.

---

## 2. How Layer-1 / Layer-2 Orthogonality Governs This Textbook Itself

**TL;DR:** To prevent a 16-chapter technical book from collapsing into Second-Order Blandness, the textbook itself is authored through two orthogonally separated prompt strata—`pedagogical_paper_layer1_baseline.txt` (structure) and `pedagogical_textbook_layer2_author_voice.txt` (voice)—both verified offline at `LEXentr = 0.00`.

In Chapter 4 and Chapter 5, you will prove empirically that cramming structural rules and stylistic voice into a single system prompt triggers **Second-Order Blandness**: compliance checks hit `100%`, yet every scene, paragraph, and chapter flattens into identical robotic cadence. Rather than violating our own theory while writing sixteen chapters, we apply **Two-Layer Orthogonal Decomposition** directly to this curriculum:

| Layer | Repository Asset | Responsibility & Constraints | Static Audit (`lexify.py`) |
| :--- | :--- | :--- | :---: |
| **Layer 1 — Structural Hygiene** | [`prompts/pedagogical_paper_layer1_baseline.txt`](../../prompts/pedagogical_paper_layer1_baseline.txt) | Enforces `DATA_ONLY` input quarantine, immediate `**TL;DR:**` first lines, Rosetta-Stone primer tables, falsification ledgers, DIY measurement sections, plain ASCII math (`->`, `<=`, `>=`, `x`, `!=`), and `Chapter FAQ` placement—with **zero** voice or metaphor directives (`<= 400` words). | **`LEXentr = 0.00` (`GREEN PASS`)** |
| **Layer 2 — Author Voice & Bench Craft** | [`prompts/pedagogical_textbook_layer2_author_voice.txt`](../../prompts/pedagogical_textbook_layer2_author_voice.txt) | Supplies physical bench metaphors (RF dipole antennas, courthouse oak-tree surveys, cinema lenses, racing hulls, `100 ms` wattmeters), rotates chapter metaphors, bans hollow AI filler (*"delve into"*, *"paradigm shift"*), and enforces `Law 90.92` candor on misses and parity boundaries (`<= 400` words). | **`LEXentr = 0.00` (`GREEN PASS`)** |

You can audit both prompt strata yourself on any laptop in two seconds using the offline lab commands in Section 4.

---

## 3. Course Syllabi & Six-Part Reading Map

**TL;DR:** Instructors can teach all `16` chapters linearly across a **15-week semester** (`CS 410/490` upper-division undergraduate or `CS 590` graduate AI systems & MBA FinOps, plus deeded autonomous coding/research agents) or select one of two focused **10-week quarter tracks** (Systems & Security vs. FinOps & AI Governance).

### 15-Week Semester Pacing (`CS 410/490` & `CS 590` + Deeded AI Agents)

| Week | Chapters | Topic & Core Analytical / Engineering Milestone | Primary Lab & Repo Modules |
| :---: | :---: | :--- | :--- |
| **1** | **Ch. 1** | Why LEX Prompting Matters (`96.1%` wild AST failure rate, four enterprise roles) | `lexify.py --dry-run` on Layer-1 & Layer-2 prompts |
| **2** | **Ch. 2** | Financial Incentives: Breaking cost-vs-accuracy (`tokens/$`, `20x` cache attenuation, `5x` output trap) | `scripts/compute_financial_appendix.py` + `v4_accuracy_suite.py` |
| **3** | **Ch. 3** | Attention Sinks, Token `1–30` Three-Pillar Routing, `PMI` & `316,641` Land Deeds | `lexicon.py`, `router.py`, `lexical_auditor.py` |
| **4** | **Ch. 4** | Over-Constraint, Recency Pendulums (`RPRI`) & Second-Order Blandness | `invariance.py`, `tracks.py` |
| **5** | **Ch. 5** | Two-Layer Orthogonal Decomposition & `66`-Span Syntagmatic Invariance | `layers.py`, `compactor.py`, `decrutch.py` |
| **6** | **Ch. 6** | Deterministic Code-Gate Hoisting (`Arm D`) & `6.12x` Edge Silicon Rescue | `gates.py`, `runner.py` |
| **7** | **Ch. 7–8** | Linear-Time `O(n)` AST Prompt Discovery & `LEXentr (10 -> 0)` + `NISTAML` | `lexifier.py`, `cadastral_bom.py` |
| **8** | **Ch. 9** | Cantorian `SHA-256` Merkle Custody & `SHA3-512` `CycloneDX-LEX-CodeDeed` SBOMs | `custody.py`, `forensics.py`, `cli.py` |
| **9** | **Ch. 10** | Instrumenting Silicon Honestly (KV-cache bleed, `100 ms` NVML & proxy traps) | `telemetry/base.py`, `adapters/mock_replay.py` |
| **10** | **Ch. 11** | Three-Regime GPU Energy Physics (`prefill_only`, `cold`, `warm_prefix` parity) | `storage/telemetry_db.py` |
| **11** | **Ch. 12** | Cluster Statistics (`Wilcoxon`, `McNemar`, `PCG64`), Accuracy & Falsification | `stats.py`, `v4_accuracy_suite.py` |
| **12** | **Ch. 13** | Cloud-to-Silicon Exchange Rate (`PUE = 1.3`, `2,769.23` identity, `$28–$305/kWh_DC`) | `scripts/compute_financial_appendix.py`, `tests/test_financial_appendix.py` |
| **13** | **Ch. 14** | Dual-Audience Engineering & MBA FinOps Modeling (OpEx vs. GPU CapEx) | `compute_financial_appendix.py --json` |
| **14** | **Ch. 15** | Ranked AI Laws (`00–120`, `15` decades w/ `3` reserved), `@lex_guardrail` & 7-Human MPA | `laws.py`, `law_arbiter.py`, `envelope.py`, `guardrail_decorator.py` |
| **15** | **Ch. 16** | `AGENTS.md` Pub/Sub Governance, `Law 80.81` PR Triage & End-to-End Capstone | `skills/lex-pr-filer/scripts/lex_pr_filer.py` |

### 10-Week Quarter Pacing Tracks (Two Modular Paths)

| Quarter Week | Track A: Systems, Security & Silicon Physics | Track B: AI Product, FinOps & Governance |
| :---: | :--- | :--- |
| **1** | Ch. 1 (Industry Shift) + Ch. 3 (Attention Sinks & `P_30`) | Ch. 1 (Industry Shift) + Ch. 2 (Financial & Accuracy Case) |
| **2** | Ch. 4 (Second-Order Blandness & `RPRI`) | Ch. 3 (Token `1–30` Routing & Land Deeds) |
| **3** | Ch. 5 (Two-Layer Orthogonality) + Ch. 6 (Code-Gate Hoisting) | Ch. 5 (Two-Layer Hygiene) + Ch. 6 (`6.12x` Code-Gate Hoisting) |
| **4** | Ch. 7 (`O(n)` AST Discovery) + Ch. 8 (`LEXentr 10 -> 0`) | Ch. 8 (`LEXentr` & `NISTAML` Risk Grading) |
| **5** | Ch. 9 (Cantorian Merkle Custody & `CodeDeed` SBOMs) | Ch. 9 (`CodeDeed` Supply-Chain Provenance) |
| **6** | Ch. 10 (Instrumentation Traps & `100 ms` NVML) | Ch. 11 (Three-Regime GPU Physics & `warm_prefix` Parity) |
| **7** | Ch. 11 (Three-Regime Physics & OLS Conservation) | Ch. 12 (Programmatic Accuracy & Falsification) |
| **8** | Ch. 12 (Cluster Statistics & Adversarial Referee Loop) | Ch. 13 (`PUE = 1.3` Cloud-to-Silicon Exchange Rate) |
| **9** | Ch. 15 (`00–120` Ranked AI Laws & `LexLawArbiter`) | Ch. 14 (Dual-Audience Engineering & MBA FinOps) |
| **10** | Ch. 16 (`Law 80.81` PR Hygiene & Capstone Audit) | Ch. 15–16 (`00–120` Governance, `Law 90.92` & OSS Capstone) |

### Complete 6-Part Chapter Directory

- **Part I — Foundations & First-Order Blandness:**
  - [Chapter 1: Why LEX Prompting Matters — From Conversational Folklore to Deterministic Systems Engineering](./Chapter_01_Why_LEX_Prompting_Matters_and_What_It_Means_for_Industry.md)
  - [Chapter 2: Financial Incentives — Saving AI Costs While Increasing Accuracy](./Chapter_02_Financial_Incentives_Saving_AI_Costs_While_Increasing_Accuracy.md)
  - [Chapter 3: Attention Sinks, Token 1–30 Routing, and Historical Land Deeds](./Chapter_03_Attention_Sinks_Token_1_to_30_Routing_and_Historical_Land_Deeds.md)
- **Part II — Orthogonal Layers & Second-Order Blandness:**
  - [Chapter 4: Over-Constraint, Recency Pendulums, and Second-Order Blandness](./Chapter_04_Over_Constraint_Recency_Pendulums_and_Second_Order_Blandness.md)
  - [Chapter 5: Two-Layer Orthogonal Decomposition and Syntagmatic Invariance](./Chapter_05_Two_Layer_Orthogonal_Decomposition_and_Syntagmatic_Invariance.md)
  - [Chapter 6: Deterministic Code-Gate Hoisting and Edge Silicon Rescue](./Chapter_06_Deterministic_Code_Gate_Hoisting_and_Edge_Silicon_Rescue.md)
- **Part III — Static Analysis, `10 -> 0` Scoring & Code Deeds:**
  - [Chapter 7: Linear-Time Polyglot Prompt Discovery and Anchor Custody](./Chapter_07_Linear_Time_Polyglot_Prompt_Discovery_and_Anchor_Custody.md)
  - [Chapter 8: The LEX Defect Severity Score (`10 -> 0`) and `NISTAML` Crosswalk](./Chapter_08_LEX_Defect_Severity_Score_10_to_0_and_NISTAML_Crosswalk.md)
  - [Chapter 9: Cantorian Merkle Custody and `CycloneDX` Code Deed SBOMs](./Chapter_09_Cantorian_Merkle_Custody_and_CycloneDX_Code_Deed_SBOMs.md)
- **Part IV — Bare-Metal Silicon Thermodynamics:**
  - [Chapter 10: Instrumenting Silicon Honestly — Eliminating Experimental Traps](./Chapter_10_Instrumenting_Silicon_Honestly_Eliminating_Experimental_Traps.md)
  - [Chapter 11: Three-Regime GPU Energy Physics and Warm-Cache Parity](./Chapter_11_Three_Regime_GPU_Energy_Physics_and_Warm_Cache_Parity.md)
  - [Chapter 12: Cluster Statistics, Programmatic Accuracy, and Adversarial Falsification](./Chapter_12_Cluster_Statistics_Programmatic_Accuracy_and_Falsification.md)
- **Part V — Cloud-to-Silicon Exchange Rate & FinOps:**
  - [Chapter 13: The Cloud-to-Silicon Exchange Rate and PUE Physics](./Chapter_13_Cloud_to_Silicon_Exchange_Rate_and_PUE_Physics.md)
  - [Chapter 14: Dual-Audience Engineering and MBA FinOps Modeling](./Chapter_14_Dual_Audience_Engineering_and_MBA_FinOps_Modeling.md)
- **Part VI — Ranked AI Laws (`00–120`) & Field Engineering:**
  - [Chapter 15: AI Guardianship — Ranked Laws `00–120` and Deterministic Guardrail Middleware](./Chapter_15_AI_Guardianship_Ranked_Laws_00_to_120_and_Guardrail_Middleware.md)
  - [Chapter 16: Pub/Sub Governance, `Law 80.81`, and Open-Source Field Engineering](./Chapter_16_PubSub_Governance_Law_80_81_and_Open_Source_Field_Engineering.md)
- **Back Matter:**
  - [Back Matter: Unified Glossary, 15-Slot UNUM Reference, and Bibliography](./Back_Matter_Unified_Glossary_and_Bibliography.md) *(plus the compiled single-scroll [Complete Edition](./Finding_the_Signal_in_the_Weights_Complete_Edition.md))*

---

## 4. Offline `< 30s` Python Lab Setup (Zero GPUs, Zero Cloud API Keys)

**TL;DR:** Every lab in Chapters `01`–`16` lives inline inside its chapter Markdown file and runs locally in under `30` seconds using `Python >= 3.11`, `NumPy >= 2.0`, and `cryptography >= 45.0`, with zero external lab directories, zero GPU hardware, and zero cloud billing keys.

### Environment Checklist

1. **Runtime:** `Python >= 3.11`, `NumPy >= 2.0`, and `cryptography >= 45.0` (plus `pytest` to verify the repository's deterministic test suite). Note that standalone [`skills/lexifier/scripts/lexify.py`](../../skills/lexifier/scripts/lexify.py) remains **Python `>= 3.10` stdlib-only** with zero third-party imports.
2. **Module Path:** Run CLI subcommands from the repository root with `PYTHONPATH=src python3 -m lex_bench.cli ...` (which works identically even when the `lex-bench` console entry point is not globally installed).
3. **Zero External Lab Folder:** All lab snippets are self-contained inside each chapter under `docs/textbook/`. Copy-paste or pipe any block straight into `python3 -` from the repository root.

### 15-Second Smoke Test (Run Before Chapter 1)

```bash
# 1. Verify Layer-1 and Layer-2 pedagogical prompts both score LEXentr == 0.00 offline
python3 skills/lexifier/scripts/lexify.py prompts/pedagogical_paper_layer1_baseline.txt --dry-run --no-ollama --json
python3 skills/lexifier/scripts/lexify.py prompts/pedagogical_textbook_layer2_author_voice.txt --dry-run --no-ollama --json

# 2. Verify the 26-scenario Cantorian Merkle root and 58.4 us Law 00-120 arbiter offline
PYTHONPATH=src python3 -m lex_bench.cli seal --pack cso_packs/lex_laws_scenarios_26 --verify-only
PYTHONPATH=src python3 -m lex_bench.cli arbitrate \
  --proposal examples/proposal_injection.json \
  --envelope examples/envelope_verified.json

# 3. Verify offline financial tables and public hygiene gates
python3 scripts/compute_financial_appendix.py
python3 scripts/audit_public_hygiene.py
```

---

## 5. Mathematical Notation, Style & Attribution Conventions

**TL;DR:** Throughout this textbook, equations use clean plain ASCII (`->`, `<=`, `>=`, `x`, `!=`, `*`) rather than raw LaTeX delimiters so every formula renders identically in terminal viewers, GitHub Markdown browsers, and screen readers.

- **Plain ASCII Operators:** Arrows are written `->`; bounds as `<=` and `>=`; multiplication in tables/prose as `x` or `*`; inequality as `!=`.
- **Dual-Scale Severity Notation:** Static prompt defects are reported on the intuitive `0.0 -> 10.0` CVSS scale (`10.0` critical -> `0.0` zero defects) alongside the stored `10x` integer-scaled **`LEXentr`** metric (`100.00 -> 0.00`).
- **Statistical Reporting Standard:** Every paired test specifies the exact cluster unit (repository or document ID, preventing Hurlbert pseudoreplication), exact test (`Wilcoxon signed-rank`, `McNemar`, or `PCG64` `seed = 42` bootstrap `95%` CI), Holm-Bonferroni correction where multiple outcomes are tested, and explicit retention of negative-Joule holdbacks (`Law 90.92`).
- **Cross-Series Citation Key:** `Michalove (2026a)` = Paper I (*The Poet's Guide to the Blandness Trap*), `Michalove (2026b)` = Paper II (*Escaping the Second-Order Blandness Trap*), `Michalove (2026c)` = Paper III (*AI Guardianship: Ranked Ethical Laws 00–120*), `Michalove (2026d)` = Paper IV (*High-Entropy Prompt Engineering & Pub/Sub Governance*), and `Michalove (2026e)` = V3+V4 Bare-Metal Silicon Teaching Monograph (`docs/labnotes/`).

---

## 6. Agent & Multi-Agent Swarm Ingestion Hook (llms.txt & AGENTS.md)

**TL;DR:** External coding agents, OSS reviewer bots, and multi-agent `/teamwork` swarms subscribe to this curriculum via `../../llms.txt` and `../../AGENTS.md`, ingest `#`/`##` `**TL;DR:**` chunks, self-verify claims through `< 30s` inline Python labs, and enforce `GREEN`/`AMBER`/`RED` Falsification Ledgers plus `Law 80.81`, `Law 90.92`, and `Law 00.03` post-quantum `DeededModelAsset` gates before mutating external state.

Autonomous coding agents, open-source review bots, and multi-agent `/teamwork` swarms read this repository differently than human semester readers: they index boundaries, tool contracts, and falsification ceilings in a single pass before touching code or opening a pull request. To prevent agent hallucination and Second-Order Blandness across multi-worker teams, this textbook exposes a deterministic four-step ingestion protocol:

1. **Subscribe at Root Discovery (`../../llms.txt` & `../../AGENTS.md`):** Every subscribing agent or swarm coordinator MUST read [`../../llms.txt`](../../llms.txt) and [`../../AGENTS.md`](../../AGENTS.md) before dispatching workers. Read-only scouts and verifier workers stay on `workspace="inherit"`, while parallel editing workers use isolated `share` or `branch` workspaces with strict file ownership boundaries.
2. **Chunk by Immediate `**TL;DR:**` Headers (`#` / `##`):** Every top-level `#` and `##` heading across Front Matter, Chapters `01–16`, and Back Matter opens immediately with a machine-scannable `**TL;DR:**` claim summary containing exact denominators (`27,151` trials, `144` accuracy evals, `1,035` wild prompts), plain-ASCII bounds (`->`, `<=`, `>=`, `x`), and explicit null limits (`warm_prefix` `p = 0.764`, `20x` cache attenuation, `h >= 20.8%` write break-even).
3. **Self-Verify via `< 30s` Inline Labs & Falsification Ledgers:** Before citing any mechanism or applying any prompt rewrite, agents execute the chapter's inline `< 30s` Python lab (`PYTHONPATH=src python3 -m lex_bench.cli ...` or `python3 skills/lexifier/scripts/lexify.py --dry-run --no-ollama`) and respect the `GREEN · REFUTED` / `AMBER · MEASURED BOUNDARY` / `RED · HARD SCOPE LIMIT` Falsification Ledger—holding back any rewrite that fails `evaluate_readiness()` or expands `5x`-billed output/thinking tokens (`6/90` `Law 90.92` holdbacks).
4. **Enforce `Law 80.81`, `Law 90.92`, and `Law 00.03` `DeededModelAsset` Gates:** Autonomous and AGI-class operations fail closed (`[CONFLICT: Law 00.03]`) unless bound to a post-quantum `FIPS 204 ML-DSA-87` `DeededModelAsset` with replayable `ctx_uid -> forensic_oid` comparative entropy attribution (`src/lex_bench/ctx_forensics.py`). Every external PR or issue remains `--dry-run` until explicit `Law 80.81` human sign-off on `git ls-files` and `scripts/audit_public_hygiene.py`.

| Swarm Role / Agent Class | Primary Entry Anchor | Workspace Mode | Mandatory Exit Gate |
| :--- | :--- | :--- | :--- |
| **Coordinator / Triage Scout** | [`../../llms.txt`](../../llms.txt) + [`../../AGENTS.md`](../../AGENTS.md) | `inherit` (read-only) | Exact scope + `Law 90.92` holdback check |
| **Prompt & Security Auditor** | Ch. `07–09` + [`skills/lexifier/SKILL.md`](../../skills/lexifier/SKILL.md) | `inherit` or `share` | `LEXentr` (`100.00 -> 0.00`) + `NISTAML.061–067` |
| **FinOps / Telemetry Verifier** | Ch. `10–14` + [`scripts/compute_financial_appendix.py`](../../scripts/compute_financial_appendix.py) | `inherit` (read-only) | `PUE = 1.3` (`2,769.23`) + `warm_prefix` parity |
| **Guardian / PR Filer** | Ch. `15–16` + [`src/lex_bench/ctx_forensics.py`](../../src/lex_bench/ctx_forensics.py) | `share` / `branch` | `Law 00.03` `DeededModelAsset` + `Law 80.81` sign-off |
