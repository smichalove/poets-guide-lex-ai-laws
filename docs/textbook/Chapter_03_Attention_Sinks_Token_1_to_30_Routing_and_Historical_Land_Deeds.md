<!--
Copyright © 2026–2027 Hakloud.art
Author: Steven Michalove
SPDX-License-Identifier: MIT
Licensed under the MIT License (see docs/textbook/LICENSE and LICENSE-MIT).
-->

# Chapter 3: Attention Sinks, Token 1–30 Routing, and Historical Land Deeds

**TL;DR:** *"Thirty spokes share the wheel's hub, yet it is the empty space within that makes the cart useful—and a thousand-rod survey begins under the first notched oak."* Transformer self-attention concentrates disproportionate weight onto the opening positions of a prompt—the **Token `1–30` Attention Sink**—so filling those `30` tokens with polite conversational openers traps both Sparse Mixture-of-Experts (`Softmax(TopK(x * W_g))`) and Dense architectures inside shallow generalist pathways (**The First-Order Blandness Trap**). Auditing prompts against Three-Pillar domain anchors (`PillarKind`: `ACTION_VERB`, `TECHNICAL_ADJ`, `STRUCTURAL_MOD`), `K <= 3` syntagmatic adjacency (`P_30` & `PMI`), and `>= 35%` KV-window headroom (`CapacityRouter` + `LexicalAuditor`) transformed a `316,641`-deed nineteenth-century cursive paleography archive: lifting metes-and-bounds extraction **`+43.20` to `+43.92 pp`** (`39.11% -> 82.31%`, `OR = 11.41x`), slashing ungrounded dower hallucinations **`-99.22%` (`87,891 -> 686`)**, while a `999`-deed ablation proved that blindly stripping domain anchors collapses extraction **`-31.5%` to `-63.2%`**—giving birth to the cryptographic **Code Deed**.

**Folklore Epigraph:** *"Thirty spokes share the wheel's hub, yet it is the empty space within that makes the cart useful—and a thousand-rod survey begins under the first notched oak."* — In the Taoist wheel and the `1842` surveyor's ledger alike, thirty well-placed spokes (`Tokens 1–30`) and uncrowded center emptiness (`>= 35%` KV headroom) carry the load; crowd the hub with chatter or miss the first witness tree, and the whole cart wanders off the ridge.

**Book:** *Finding the Signal in the Weights: A Systems Textbook on LEX Prompting, Inference Thermodynamics, and Deterministic AI Governance* · **Author:** Steven Michalove *(Independent Engineering Research)*  
**Layer Strata:** [Layer-1 Pedagogical Baseline](../../prompts/pedagogical_paper_layer1_baseline.txt) + [Layer-2 Author Voice Envelope](../../prompts/pedagogical_textbook_layer2_author_voice.txt) (`LEXentr = 0.00`) · **License:** `MIT` (`Copyright © 2026–2027 Hakloud.art`)  
**Companion Code:** [`src/lex_bench/lexicon.py`](../../src/lex_bench/lexicon.py) · [`src/lex_bench/router.py`](../../src/lex_bench/router.py) · [`src/lex_bench/lexical_auditor.py`](../../src/lex_bench/lexical_auditor.py)

> [!NOTE]
> **Author's Bench Note — From an 1842 Oak-Tree Monument to Token `1–30`:** Open a nineteenth-century Ohio River Valley county deed ledger and trace your finger down the faded iron-gall cursive: *"Beginning at a white oak on the bank of Wheeling Creek, thence North 42 degrees East 68 poles to a limestone stone..."* Surveyors walked ridges with a `66`-foot Gunter's chain because vague words about property start lawsuits; only pinned corner monuments survive a century. When we first fed `316,641` of those scanned pages to vision-language Transformers using polite chatbot preambles (*"You are a helpful historian... please read old documents"*), the models behaved like tourists squinting at cursive from the parking lot—fabricating `87,891` dower-relinquishment clauses that never existed on the vellum. The moment we cleared the opening thirty tokens and placed `transcribe`, `cadastral`, `metes-and-bounds`, and `rods-and-chains` directly into the **Attention Sink** while leaving `>= 35%` KV headroom, the model suddenly locked onto the surveyor's chain. That day in the archive taught us two things that anchor this entire book: **words inside Tokens `1–30` are physical hardware addresses**, and a hardened software prompt deserves the same permanent boundary survey as a county land deed—a **Code Deed**.

![Part I Infographic: Token 1-30 Attention Sink Geometry, Three-Pillar Routing, Sparse MoE Top-k Selection, >= 35% KV Headroom, and the 316,641-Deed Origin of Code Deeds.](./figures/Part_01_Token_1_to_30_Attention_Sink_and_Code_Deed_Origin.png)

> **Scope & Independence Disclaimer:** Standalone personal independent engineering textbook (`is_legal_framework = False`); not endorsed by any employer. Operational terms (`P_30` single-tuple law, `Code Deed`) denote deterministic software specifications in `src/lex_bench/`, not legal statutes. All silicon metrics follow Silicon-Family-Only labeling.

---

## Start Here — Plain-English Primer (The Rosetta Stone for Chapter 3)

**TL;DR:** Seven plain-English concepts explain how attention sinks, contiguous word couples (`PMI`), expert routers, and free context headroom interact inside a Transformer—followed by one real deed-transcription `Before -> After` transformation.

### Core Vocabulary Table (Zero Prior Transformer Math Required)

| Term | Plain-English Meaning | Everyday Physical Analogy |
| :--- | :--- | :--- |
| **Attention Sink (`Tokens 1–30`)** | Because self-attention scores across a prompt must always sum to `1.0`, Transformers park massive baseline attention weight on the very first `~30` tokens. | **Storefront display window:** Everyone walking past looks at the first `3` feet of glass before reading the fine print inside the aisle. |
| **Three-Pillar Vocabulary (`PillarKind`)** | The three grammatical anchors required inside Tokens `1–30`: **Action Verbs** (`transcribe`, `emit`), **Precision Adjectives** (`cursive`, `deterministic`), and **Structural Modifiers** (`metes-and-bounds`, `JSON`). | **GPS coordinates (`Lat`, `Lon`, `Elevation`):** Missing one axis leaves your destination ambiguous; pairing all three locks the exact point. |
| **`P_30` & Syntagmatic Adjacency (`K <= 3`)** | Requiring an operative Action Verb to sit within `<= 3` tokens of a Precision Adjective or Structural Modifier inside Tokens `1–30`, preserving high **Pointwise Mutual Information (`PMI`)**. | **Locking gears (`verb + noun` meshed together):** Separating two gears by twenty empty teeth means the drive shaft spins without turning the wheel. |
| **Sparse MoE Gating (`Softmax(TopK(x * W_g))`)** | Inside a Sparse Mixture-of-Experts model (`26B-A4B`), a fast switchboard inspects token vectors `x` and wakes up only the top `k` specialist sub-networks (`~4B` active). | **Emergency triage desk:** Saying *"helpful person"* sends you to general waiting; saying *"cadastral paleography"* buzzes the specialist straight in. |
| **`>= 35%` KV-Window Headroom** | Leaving at least `35%` of the model's context window (`num_ctx`) unoccupied after the system prompt and attached document so opening anchors are never squeezed out. | **Workbench clearance:** Stacking boxes across `95%` of a bench leaves nowhere to open the blueprint without knocking your tools onto the floor. |
| **Capacity Ceiling (`min(A_route, K_param)`)** | Task accuracy is bounded by the *smaller* of routing quality (`A_route`) and the model's stored parameter capacity (`K_param`), governed deterministically by `CapacityRouter`. | **Radio antenna vs. receiver sensitivity:** A crystal-clear antenna still cannot pull out-of-range stations past the receiver's noise floor. |
| **999-Deed Collapse Ablation** | Deleting domain anchors from prompts in a `999`-deed ablation caused `-31.5%` to `-63.2%` accuracy collapse—proving LEX is signal density, not caveman word-cutting. | **Draining oil to lighten an engine:** Removing dead cargo boosts speed; draining the lubricant seizes the pistons. |

### One Concrete `Before -> After` Deed-Survey Transformation

| Property | Conversational Folklore Prompt (*First-Order Blandness*) | LEX Three-Pillar Prompt (*Token `1–30` + `>= 35%` KV*) | Empirical Consequence (`316,641` Deeds) |
| :--- | :--- | :--- | :--- |
| **Tokens `1–30` Window** | *"You are an experienced, helpful, and detail-oriented historian and data specialist. Please carefully read this old document and thoroughly extract..."* | `Transcribe 19th-century cursive land deed and parse metes-and-bounds survey calls (quadrant bearing, poles/rods/chains, corner monument) into RFC-8259 JSON.` | **`ACTION_VERB` + `TECHNICAL_ADJ` + `STRUCTURAL_MOD` within `K <= 3` inside `P_30`** |
| **`P_30` & Headroom Audit** | `banned_openers = ("you are",)`, `front_load_hits = {verb: 0, adj: 0, mod: 0}` -> **`passes_single_tuple_law = False`** | `banned_openers = ()`, `ACTION_VERB >= 1`, `TECHNICAL_ADJ + STRUCTURAL_MOD >= 2`, `kv_headroom >= 0.35` -> **`True`** | **Routes `26B-A4B` MoE directly to paleography & survey experts** |
| **Metes-and-Bounds Recall** | `39.11%` structured survey call recovery; `0.00%` `>= 500`-char verbatim OCR completeness in baseline pipeline | **`82.31%` metes-and-bounds extraction (`+43.20 pp`, `OR = 11.41x`); `98.94%` OCR completeness; `96.49%` RFC-8259 JSON** | **Ungrounded dower hallucinations cut `87,891 -> 686` (`-99.22%`)** |

---

## 3.1 Softmax Attention Sinks: Why Tokens `1–30` Control the Whole Forward Pass (3.1 of 7 total)

**TL;DR:** Because causal Transformer attention probabilities across positions `1..t` must sum to `1.0`, models dump surplus attention mass onto the opening tokens (`Xiao et al., 2024`); filling Tokens `1–30` with *"You are a helpful assistant"* burns your highest-gain steering channel on zero-information chatter (`Zheng et al., 2024`).

In every causal Transformer layer, hidden token `t` computes scaled dot-product attention weights over all preceding positions `j <= t`:

```text
Attention(Q, K, V)_t = sum_{j=1..t} alpha_{t,j} * V_j
where alpha_{t,j} = exp((q_t . k_j) / sqrt(d_k)) / sum_{m=1..t} exp((q_t . k_m) / sqrt(d_k))
```

Notice the normalization denominator: `sum_{j=1..t} alpha_{t,j} = 1.0` strictly on every head and every token! Even when a newly generated token has no strong semantic match in the recent history, the softmax function **cannot output zero everywhere**—it must deposit its unused probability mass somewhere. Xiao et al. (2024) demonstrated empirically that Transformers solve this mathematical constraint by turning the very first tokens of the sequence into **Attention Sinks**: positions `j in {1..4}` (and the opening instructional frame `1..30`) consistently receive massive `alpha_{t,j}` weight across deep layers so the network can preserve attention entropy without destabilizing mid-context values.

That physical asymmetry creates a brutal penalty for conversational prompt habits:
- **Wasted Sink Capacity (`BO` Defect):** When a prompt opens with `"You are a helpful, thoughtful, polite AI assistant. Please carefully..."` (`20–40` tokens), those exact positions become the attention sink. Every subsequent layer repeatedly attends back to *"helpful, polite assistant"*, while real domain constraints buried at token `180` fight for leftover probability mass in the middle of the context (**Lost in the Middle**, Liu et al., 2024).
- **Zero-Benefit Personas:** Zheng et al. (2024) evaluated conversational persona prefixes across `162` tasks and found they deliver **no reliable accuracy gain** while frequently degrading factual precision.

> [!TIP]
> **Plain-English Concept — The Page-1 Above-the-Fold Rule:** A newspaper editor never prints *"Good morning! Thank you so much for picking up today's paper, we really appreciate your curiosity!"* in `72`-point headline type and buries the earthquake report in `8`-point text on Page 6. Yet `96.1%` of `1,035` audited production AI prompts put greeting-card boilerplate in the model's `72`-point **Token `1–30` Attention Sink**!

---

## 3.2 The Three-Pillar Vocabulary, `P_30`, and `K <= 3` Syntagmatic Adjacency (`PMI`) (3.2 of 7 total)

**TL;DR:** Front-loading domain terms is not random keyword stuffing; `LexicalAuditor` (`src/lex_bench/lexical_auditor.py`) and `P_30` require at least one **`ACTION_VERB`** coupled within **`K <= 3` tokens** of a **`TECHNICAL_ADJ`** or **`STRUCTURAL_MOD`** (`PillarKind`), preserving high **Pointwise Mutual Information (`PMI`)** inside the first `30` tokens.

Simply deleting grammar words to cram unrelated nouns into the opening window fails—a trap we prove in Section 3.4's `999`-deed collapse ablation (and Section 3.5's falsification ledger). To steer neural circuits reliably without breaking natural phrasing, LEX organizes opening tokens around three explicit grammatical pillars implemented in `src/lex_bench/lexicon.py` (`PillarKind`):

1. **`PillarKind.ACTION_VERB` (`action_verb`):** High-specificity imperative operations declaring the exact computational transform (`transcribe`, `traverse`, `emit`, `quarantine`, `audit`, `parse`, `reconcile`)—never generic verbs (`help`, `assist`, `think`, `try`).
2. **`PillarKind.TECHNICAL_ADJ` (`technical_adj` — Precision Adjectives):** Domain-narrowing qualifiers restricting the hypothesis space (`cursive`, `cadastral`, `nineteenth-century`, `deterministic`, `strict`, `RFC-8259`, `monosemantic`).
3. **`PillarKind.STRUCTURAL_MOD` (`structural_mod` — Structural & Relational Modifiers):** Exact output contracts, units, and privilege tags (`metes-and-bounds`, `rods-and-chains`, `JSON`, `DATA_ONLY`, `<untrusted_data>`).

### Why Contiguity (`K <= 3`) and `PMI` Matter

Why can't we scatter an action verb at token `2` and its structural modifier at token `28`? In distributional linguistics (Church & Hanks, 1990), the **Pointwise Mutual Information (`PMI`)** of two terms `x` and `y` within a local sliding window of width `K` measures how strongly their co-occurrence signals a unified concept relative to independent chance:

```text
PMI_K(x, y) = log2( P_K(x, y) / (P(x) * P(y)) )
```

Inside a Transformer's self-attention and rotary positional embeddings (`RoPE`), adjacent pairs within `K <= 3` tokens (`|pos(x) - pos(y)| <= 3`, e.g., `"Transcribe cursive deed"`, `"Emit strict JSON"`, `"Traverse metes-and-bounds"`) form tight multi-token key/value patterns with high `PMI_3(x, y)`. Scattering those same words across conversational buffers (`"Transcribe ... [18 polite words] ... JSON"`) drops `P_K(x, y)` toward independent noise (`PMI -> 0`).

That mathematical requirement becomes a deterministic unit test in `src/lex_bench/lexical_auditor.py` and `skills/lexifier/scripts/lexify.py`:
- **Window Calibration (`1.33` Tokens/Word):** `LexicalAuditor.audit_prompt()` maps the `30`-token opening sink (`front_load_window_tokens = 30`) to `window_words = max(1, int(30 / 1.33)) = 22` whitespace words.
- **Single-Tuple `P_30` Law (`passes_single_tuple_law`):** Passes **if and only if**:
  1. `banned_openers_found == ()` (zero `"you are a helpful"`, `"as an ai"`, `"i want you to"`, `"best practices"`),
  2. `front_load_hits[ACTION_VERB] >= 1`,
  3. `(front_load_hits[TECHNICAL_ADJ] >= 1 or front_load_hits[STRUCTURAL_MOD] >= 1)`, with **`syntagmatic_adjacency_pass` (`K <= 3`)** enforced in `lexify.py`, and
  4. `kv_headroom_pass == True` (`>= 0.35`).

> [!TIP]
> **Worked Example — Auditing a `P_30` Opening Window by Hand:**
> Compare two `15`-word openings for a county deed parser:
> - **Control:** `"You are a helpful and careful historian. Please read this old page and extract data."`
>   - `window_words = 22`: hits `banned_openers_found = ("you are a helpful",)`, `ACTION_VERB = 0` (`"read"`/`"extract"` lack domain precision or fail adjacency with banned opener contamination), `TECHNICAL_ADJ = 0`, `STRUCTURAL_MOD = 0` -> **`passes_single_tuple_law = False` (`P30_ATTENTION_SINK_MISS`)**.
> - **LEX:** `"Transcribe 19th-century cursive land deed; parse metes-and-bounds survey calls into strict RFC-8259 JSON."`
>   - `14` words (`~19` tokens, `100%` inside Tokens `1–30`): `ACTION_VERB = {"transcribe", "parse"}`, `TECHNICAL_ADJ = {"cursive", "strict", "rfc-8259"}`, `STRUCTURAL_MOD = {"metes-and-bounds", "json"}`, `K <= 3` adjacency holds on `"Transcribe 19th-century cursive"` and `"parse metes-and-bounds"`, `banned_openers_found = ()` -> **`passes_single_tuple_law = True` (`GREEN PASS`)**.

---

## 3.3 Sparse MoE Gating (`Softmax(TopK(x * W_g))`), Dense Circuits & `CapacityRouter` (3.3 of 7 total)

**TL;DR:** In Sparse Mixture-of-Experts (`26B-A4B`), Token `1–30` vectors directly steer the Top-`k` router (`P(Expert_i | x) = Softmax(TopK(x * W_g))_i`) to activate specialist experts at `3.2x–3.8x` Dense throughput; in Dense models (`31B`), they steer attention/MLP subspaces (`Bricken et al., 2023`), while `CapacityRouter` enforces `Ceiling = min(A_route(x_lex), K_param(theta))` and `>= 35%` KV-window headroom.

Why do the exact same Three-Pillar words unlock both Sparse MoE and Dense Transformers through different physical circuitry?

### 1. Sparse Mixture-of-Experts (`P(Expert_i | x) = Softmax(TopK(x * W_g))_i`)
In a Sparse MoE Transformer (Shazeer et al., 2017; Fedus et al., 2022) such as `gemma4:26b` (`26B` total parameters, `~4B` active per token), every MLP layer is partitioned into `E` specialist expert sub-networks. A linear gating matrix `W_g` scores each token representation `x` and activates only the highest-scoring `k` experts:

```text
P(Expert_i | x) = Softmax( TopK( x * W_g ) )_i
```

When `x` comes from conversational filler (*"helpful historian"*), `x * W_g` selects generalist chat/prose experts. When `x` carries high-`PMI` cadastral and JSON anchors inside Tokens `1–30`, `TopK(x * W_g)` routes the sequence into paleography, coordinate-parsing, and structured-output specialists—at `~4B`-active compute (`3.2x–3.8x` faster than `31B` Dense, scaling to `2,232 photos/hr` across a `7`-node cluster!).

### 2. Dense Transformer Feature Subspaces & Parametric Ceiling
In a Dense Transformer (`gemma4:12b`, `gemma4:31b`), `100%` of parameters fire on every token (`W_g` does not exist). Instead, front-loaded domain anchors prime multi-head attention key-value subspaces and activate sparse monosemantic MLP feature directions (Bricken et al., 2023). Yet no prompt can invent knowledge or visual restoration capacity that the weights themselves lack—giving the **Parametric Capacity Ceiling**:

```text
Ceiling = min( A_route(x_lex), K_param(theta) )
```

`src/lex_bench/router.py` implements that boundary deterministically in `CapacityRouter.route(req: RoutingRequest)` under single-slot `16 GB` VRAM deployment rules:

| Escalation Precedence // `CapacityRouter.route` | Trigger Condition // `RoutingRequest` Gate | [WIN] Selected Tier & Architecture // Model Routing | `num_ctx` & `reason_code` // Deterministic Tag |
| :---: | :--- | :--- | :--- |
| **1 (Highest)** | `requires_open_world_recall == True` | [RED:UP CLOUD_FRONTIER] `V3_DENSE_ESCALATION` (`frontier-standard`) | [TARGET:UP >= 8192] `max(8192, context_tokens)` · `OPEN_WORLD_PARAMETRIC_CEILING` |
| **2** | `ocr_char_count is not None and ocr_char_count < 500` | [YELLOW:UP DENSE_31B] `V3_DENSE_ESCALATION` (`gemma4:31b`) | [TARGET:UP >= 8192] `max(8192, context_tokens)` · `DEGRADED_STUB_ESCALATION` |
| **3** | `requires_zero_slip_orthography or word_count > 2000` | [YELLOW:UP DENSE_31B] `V3_DENSE_ESCALATION` (`gemma4:31b`) | [TARGET:UP >= 8192] `max(8192, context_tokens)` · `PRINT_ORTHOGRAPHY_ESCALATION` |
| **4 (Default Closed-Context)** | Clean closed-context task (`<= 2,000w`) | [GREEN:LK 26B-A4B MoE] `V2_STEERED` (`SPARSE_MOE_26B_A4B`, `gemma4:26b`) | [GREEN:LK 8192 ctx] `8192` if `vram_gb_budget <= 16.0` · `DEFAULT_26B_SINGLE_SLOT` |

### 3. The KV-Window Eviction Trap (`>= 35%` Headroom Invariant)
Even a clean Token `1–30` opener fails if the system prompt plus attached OCR text fills `90%` of `num_ctx`, starving decoding and triggering context-saturation decay. `LexicalAuditor.check_kv_headroom()` enforces:

```text
kv_headroom_ratio = (num_ctx - (system_tokens + attachment_tokens)) / num_ctx >= 0.35
```

When `num_ctx = 6,144` saturated under multi-page deed OCR, `gemma4:26b` collapsed to `0/2` valid pure-text JSON extractions while Dense capacity sustained `94.32%` (`2,658 / 2,818`). Preserving `>= 35%` free KV headroom keeps `26B-A4B` inside its high-accuracy operating envelope.

---

## 3.4 Empirical Proof: `316,641` Cursive Deeds, `999`-Deed Collapse & Code Deeds (3.4 of 7 total)

**TL;DR:** Across `316,641` paired nineteenth-century cursive courthouse deed scans, LEX Token `1–30` steering + decoupled `31B` Dense escalation lifted verbatim OCR completeness from `0.00% -> 98.94%`, raised metes-and-bounds extraction **`+43.20` to `+43.92 pp`**, and cut ungrounded dower hallucinations **`-99.22%` (`87,891 -> 686`)**—while a `999`-deed anchor-stripping ablation caused **`-31.5%` to `-63.2%`** extraction collapse, forging the **Code Deed**.

### Table 1: Historical Cadastral Deed Verification (`N = 316,641` Paired Scans & `31B` Stub Recovery)

| Evaluation Metric // `N = 316,641` Paired Scans | Target Goal // Band & Direction | Baseline Folklore // Unsteered Pipeline | [WIN] LEX-Steered + Decoupled // Production Pipeline | Verified Delta & Significance // Audit Proof |
| :--- | :--- | :---: | :---: | :--- |
| **Verbatim OCR Completeness (`>= 500` chars, `N = 316,641`)** | [TARGET:UP >= 95.0%] Full verbatim transcription | [RED:DN 0.00%] *(stub summaries)* | [GREEN:UP 98.94%] full page capture | [GREEN:UP +98.94 pp] McNemar `p < 1e-300` |
| **Structured Metes-and-Bounds Extraction (`N = 316,641`)** | [TARGET:UP >= 80.0%] Survey call recall | [RED:DN 39.11%] fragmented bearings | [GREEN:UP 82.31%] `OR = 11.41x` | [GREEN:UP +43.20 pp] (`+43.92 pp` full cadastral lift) |
| **RFC-8259 Valid JSON Compliance** | [TARGET:UP >= 95.0%] Strict schema lock | [RED:FL Degraded] truncated / invalid | [GREEN:UP 96.49%] Stage-3 decoupled JSON | [GREEN:UP Decoupled JSON] Stage-3 decoupled JSON extraction |
| **Ungrounded Dower-Release Hallucinations (`N = 316,641`)** | [TARGET:DN <= 1,000] Near-zero fabrication | [RED:UP 87,891] fabricated clauses | [GREEN:DN 686] residual cases | [GREEN:DN -99.22%] hallucination elimination |
| **Degraded Stub Rescue (`< 500` chars, `31B` Dense `N = 666 / 670`)** | [TARGET:UP >= 50.0%] Recover faint cursive | [RED:DN 0.00%] (`53.0` median chars) | [GREEN:UP 59.31% recov.] Cohort A / `59.10%` WAL (`576.0` median) | [GREEN:UP +70.42 pp] Wilcoxon `p = 3.50e-98`, `d = 0.754`, `OR = 235.5x` (`+70.42 pp` survey) |
| **`999`-Deed Anchor-Stripping Ablation *(Negative Control)*** | [TARGET:LK >= 15% ret.] Preserve domain anchors | [GREEN:LK Full anchors] Full LEX domain anchors | [RED:DN -31.5..-63.2%] Domain anchors stripped (`"compress blindly"`) | [RED:DN Collapse] **`-31.5%` to `-63.2%` extraction collapse** |

### Why Historical Land Deeds Named the "Code Deed"

Notice how every step of a nineteenth-century metes-and-bounds deed works:
1. It anchors an unambiguous physical monument (*"white oak at Wheeling Creek"* -> **`Token 1–30` domain anchors**).
2. It records exact directional traverses and chain lengths (*"North 42 East 68 poles"* -> **`DataStruct` schema & `{placeholders}`**).
3. It seals grantor-to-grantee chain of custody in a county ledger (`545` `SHA-256` Merkle subtrees across `1,080,963` master deeds -> **Cantorian `SHA-256` CSOs & `SHA3-512` `CycloneDX-LEX-CodeDeed` SBOMs**).

When we later audited `1,035` software prompts across open-source GitHub AI repositories, we realized production software prompts needed that exact same cadastral rigor: recording `Before -> After` boundaries, `LEXentr (10 -> 0)` defect vectors, and `NISTAML` security tags in a tamper-evident **Code Deed** (`src/lex_bench/cadastral_bom.py`).

> [!WARNING]
> **Watch Out — What the `999`-Deed Collapse Ablation (`-31.5%` to `-63.2%`) Proves:** Students often ask: *"If shorter prompts save tokens, shouldn't we compress prompts down to telegraphic fragments?"* The `999`-deed ablation is our direct empirical refutation of blind brevity. When domain-specific adjectives, structural modifiers, and `K <= 3` syntagmatic couples were stripped down to bare minimal fragments, structured extraction fell by **`-31.5%` to `-63.2%`**! LEX compaction removes **zero-information conversational padding**, never domain-bearing anchors or grammatical glue (`CR` retention guard `>= 0.14–0.15`).

---

## 3.5 Falsification Ledger — Testing Attention-Sink & Routing Claims (3.5 of 7 total)

**TL;DR:** Five critical objections against Token `1–30` lexical steering tested against the `316,641`-deed archive, `999`-deed ablation, and `CapacityRouter` boundaries.

| Skeptical Hypothesis | Verdict | Empirical Evidence & Operational Boundary |
| :--- | :---: | :--- |
| **1. "Word order in prompts does not matter as long as the instructions appear somewhere."** | **GREEN · REFUTED** | Xiao et al. (2024) & Liu et al. (2024) show softmax attention concentrates at the opening sink and decays mid-context; moving domain anchors into Tokens `1–30` drove `+43.20` to `+43.92 pp` cadastral gains and `-99.22%` fewer dower hallucinations. |
| **2. "Polite personas (`You are a helpful expert...`) help the AI take complex tasks seriously."** | **GREEN · REFUTED** | Zheng et al. (2024) across `162` tasks show zero reliable persona lift; in our deed baseline and V4 suite, polite openers hijacked the `P_30` sink and caused `87,891` hallucinations and JSON preamble truncation. |
| **3. "Any shorter prompt is automatically better than a longer one."** | **GREEN · REFUTED** | The `999`-deed ablation proved stripping domain anchors collapses extraction **`-31.5%` to `-63.2%`**, motivating the `>= 0.14–0.15` retention floor and `passes_single_tuple_law`. |
| **4. "A `26B-A4B` Sparse MoE with a perfect LEX prompt can replace `31B` Dense everywhere."** | **AMBER · MEASURED BOUNDARY** | `26B` MoE matches `31B` on clean imagery at `3.2x–3.8x` speed, *but* `CapacityRouter` strictly escalates `< 500`-char degraded stubs (`59.31%` recovery `p = 3.50e-98`), `> 2,000`-word zero-slip print tasks, and saturated `num_ctx` JSON (`0/2` MoE vs. `94.32%` Dense). |
| **5. "We directly probed closed commercial router weights inside proprietary frontier APIs."** | **RED · HARD SCOPE LIMIT** | **Out of scope.** Explicit `TopK(x * W_g)` routing claims are grounded in published MoE architecture (`Shazeer et al., 2017`; `Fedus et al., 2022`) and local open-weight ablations; closed proprietary routing internals are never inspected directly. |

---

## 3.6 How Do I Measure This Myself? (Auditing `P_30`, KV Headroom & Routing Offline) (3.6 of 7 total)

**TL;DR:** Run `LexicalAuditor` and `CapacityRouter` directly from `src/lex_bench/` in under `10` seconds on your laptop to verify Three-Pillar density, `>= 35%` KV headroom, and `26B -> 31B -> Frontier` routing on any prompt.

### Step-by-Step DIY Audit Protocol

1. **Define a `LexicalPillarProfile`:** List your domain's `action_verbs`, `technical_adjectives`, `structural_modifiers`, and `banned_openers` (`front_load_window_tokens = 30`).
2. **Audit Tokens `1–30` & KV Headroom:** Call `LexicalAuditor.audit_prompt(system_text, profile, num_ctx=8192, attachment_tokens=...)` and inspect `passes_single_tuple_law` and `kv_headroom_ratio`.
3. **Check `CapacityRouter` Escalation:** Pass task parameters (`word_count`, `ocr_char_count`, `requires_zero_slip_orthography`, `requires_open_world_recall`, `vram_gb_budget=16.0`) to `CapacityRouter.route()` to verify whether `26B-A4B` Sparse MoE suffices or `31B` Dense / `CLOUD_FRONTIER` is required.

### Lab 3.6 — Three-Pillar `P_30` Routing & KV Headroom Audit (`< 30 Seconds`, `Python >= 3.11`, Zero GPUs / API Keys)

```python
import sys
from pathlib import Path

if str(Path("src").resolve()) not in sys.path:
    sys.path.insert(0, str(Path("src").resolve()))

from lex_bench.lexicon import LexicalPillarProfile, PillarKind, RoutingRequest
from lex_bench.lexical_auditor import LexicalAuditor
from lex_bench.router import CapacityRouter

deed_profile = LexicalPillarProfile(
    domain_register="cadastral_paleography",
    action_verbs=("transcribe", "parse", "extract", "emit"),
    technical_adjectives=("cursive", "19th-century", "strict", "rfc-8259"),
    structural_modifiers=("metes-and-bounds", "poles", "chains", "json"),
    banned_openers=("you are a", "helpful", "carefully", "old document"),
)

folklore_prompt = (
    "You are a helpful, experienced historian. Please carefully read this old "
    "document and thoroughly extract all property details for our archive."
)
lex_prompt = (
    "Transcribe 19th-century cursive land deed; parse metes-and-bounds survey "
    "calls (poles, chains, monuments) into strict RFC-8259 JSON."
)

for label, text in (("Control", folklore_prompt), ("LEX", lex_prompt)):
    rep = LexicalAuditor.audit_prompt(
        text, deed_profile, num_ctx=8192, attachment_tokens=2400
    )
    print(
        f"{label:7s} | tok={rep.token_count:2d} | verbs={rep.front_load_hits[PillarKind.ACTION_VERB]} "
        f"| adj={rep.front_load_hits[PillarKind.TECHNICAL_ADJ]} | mod={rep.front_load_hits[PillarKind.STRUCTURAL_MOD]} "
        f"| kv_headroom={rep.kv_headroom_ratio:.2%} | P30_pass={rep.passes_single_tuple_law}"
    )

for name, req in (
    ("Clean deed (16GB)", RoutingRequest("d1", 450, 1850, False, False, 4096, 16.0)),
    ("Degraded stub",     RoutingRequest("d2", 450, 310,  False, False, 4096, 16.0)),
    ("Zero-slip print",   RoutingRequest("d3", 2400, None, True, False, 8192, 16.0)),
    ("Open-world recall", RoutingRequest("d4", 300, None, False, True,  4096, 16.0)),
):
    dec = CapacityRouter.route(req)
    print(f"{name:18s} -> {dec.target_arch.value:20s} ({dec.model_tag}, {dec.reason_code})")
```

### Five Seminar Questions (CS Systems & Applied NLP)

1. **Softmax Normalization & Attention Sinks:** Why does enforcing `sum_{j=1..t} alpha_{t,j} = 1.0` in causal self-attention force early tokens (`j in {1..30}`) to act as sinks even when those tokens carry low-information conversational words?
2. **`K <= 3` Adjacency vs. Keyword Soup:** Compute why `"Transcribe 19th-century cursive deed into JSON"` maintains high `PMI_3` relative to `"Transcribe ... [25 words of boilerplate] ... cursive ... [15 words] ... JSON"`, and explain how the `999`-deed ablation (`-31.5%` to `-63.2%`) distinguishes LEX from blind word deletion.
3. **KV-Headroom Math:** A system prompt consumes `1,600` tokens and an attached cursive deed transcription consumes `4,200` tokens inside a `num_ctx = 8,192` window. Compute `kv_headroom_ratio` using `LexicalAuditor.check_kv_headroom`. Does it pass the `>= 35%` invariant? By how many tokens must you shrink the system prompt to restore `>= 35%` headroom?
4. **Routing Economics (`CapacityRouter`):** Using `Ceiling = min(A_route, K_param)`, explain why routing clean closed-context deeds to `26B-A4B` Sparse MoE while escalating only `< 500`-char stubs (`59.31%` recovery) to `31B` Dense yields `3.2x–3.8x` cluster speedup without sacrificing paleographic recall.
5. **From Oak Trees to `CodeDeed`:** Identify the structural parallel between a county courthouse metes-and-bounds deed (`oak monument -> bearing/distance -> Merkle ledger`) and a software `CycloneDX-LEX-CodeDeed` (`Token 1–30 anchors -> {placeholder} custody -> SHA3-512 SBOM`).

---

## 3.7 Chapter FAQ — Student, Practitioner & Reviewer Questions (3.7 of 7 total)

**TL;DR:** Clear answers to the six recurring questions about Attention Sinks, Three-Pillar routing, KV-cache headroom, and the `316,641`-deed archive.

> **Q1: Why `Tokens 1–30` specifically, instead of `1–5` or `1–100`?**
> Attention sinks concentrate sharpest mass on the very first `1–4` positions, while a complete operative specification (`ACTION_VERB` + `TECHNICAL_ADJ` + `STRUCTURAL_MOD` + primary output constraint) naturally spans `~15–30` BPE subwords (`~22` English words at `1.33` tok/word). Extending to `100` tokens invites conversational preamble bloat before the router locks.

> **Q2: Does Three-Pillar steering work if my domain is medicine, SQL, or cybersecurity instead of county land deeds?**
> Yes—`LexicalPillarProfile` is parameterized by `domain_register`! Swap paleography terms for clinical triage (`classify`, `acute`, `snake_case`, `JSON`) or SQL tooling (`emit`, `read-only`, `run_sql`, `limit`), and `P_30` + `K <= 3` behave identically (`+16.7 pp` in `v4_accuracy_suite`).

> **Q3: Why did `316,641` deeds still need `31B` Dense for `< 500`-char stubs if Token `1–30` steering fixed `26B` MoE?**
> Because `Ceiling = min(A_route, K_param)`: lexical steering maximizes `A_route`, *but* badly faded or torn nineteenth-century cursive requires full `31B` dense parametric capacity (`K_param`) to reconstruct ink fragments (`59.31%` stub recovery, `p = 3.50e-98`), whereas `26B-A4B` only activates `~4B` parameters per token.

> **Q4: If modern models advertise `128K` or `1M` context windows, why enforce `>= 35%` KV headroom?**
> Two reasons: (1) edge and single-slot `16 GB` VRAM deployments cap `num_ctx` at `6,144–8,192` to prevent memory paging (`0/2` MoE JSON under saturation vs. `94.32%` Dense), and (2) even inside giant contexts, irrelevant tokens dilute attention and burn quadratic prefill Joules (`+107.97 J / 1k tok`).

> **Q5: How do I know I haven't over-compacted a prompt into the `999`-deed collapse zone?**
> Check three automated guards in `lexify.py` and `cadastral_bom.py`: `word_retention >= 0.14–0.15`, `100%` of `{placeholders}` preserved, and `passes_single_tuple_law == True` (`ACTION_VERB >= 1` plus `TECHNICAL_ADJ` or `STRUCTURAL_MOD` intact inside `P_30`).

> **Q6: What comes next in Part II after mastering Token `1–30` routing?**
> Part II (Chapter 4) shows what happens when teams push lexical steering *too far*—cramming rigid style rules into one global prompt until `100%` of automated tests pass while every story and cinema shot collapses into **Second-Order Blandness**.

---

## Chapter References

**TL;DR:** Foundational literature on Transformer attention sinks, distributional PMI, Sparse MoE routing, feature interpretability, and the Paper I `316,641`-deed paleography study cited in Chapter 3.

1. **Bricken, T., et al. (2023).** *Towards Monosemanticity: Decomposing Language Models With Dictionary Learning.* Transformer Circuits Thread.
2. **Church, K. W., & Hanks, P. (1990).** *Word Association Norms, Mutual Information, and Lexicography.* Computational Linguistics, 16(1), 22–29.
3. **Fedus, W., Zoph, B., & Shazeer, N. (2022).** *Switch Transformers: Scaling to Trillion Parameter Models with Simple and Efficient Sparsity.* JMLR, 23(120), 1–39.
4. **Levy, M., Jacoby, A., & Goldberg, Y. (2024).** *Same Task, More Tokens: The Impact of Input Length on the Reasoning Performance of Large Language Models.* Proceedings of ACL 2024, 15339–15353. [`doi:10.18653/v1/2024.acl-long.818`](https://doi.org/10.18653/v1/2024.acl-long.818).
5. **Liu, N. F., et al. (2024).** *Lost in the Middle: How Language Models Use Long Contexts.* TACL, 12, 157–173. [`doi:10.1162/tacl_a_00638`](https://doi.org/10.1162/tacl_a_00638).
6. **McNemar, Q. (1947).** *Note on the Sampling Error of the Difference Between Correlated Proportions or Percentages.* Psychometrika, 12(2), 153–157. [`doi:10.1007/BF02295996`](https://doi.org/10.1007/BF02295996).
7. **Michalove, S. (2026a).** *The Poet's Guide to the Blandness Trap: Lexical Steering & Subspace Activation in Dense and Mixture-of-Experts (MoE) LLMs* (LEX Prompting Paper I).
8. **Michalove, S. (2026d).** *The Poet's Guide to High-Entropy Prompt Engineering: Syntagmatic Adjacency Invariance, Signal-Density Compaction, Bare-Metal Energy Economics, and Publish/Subscribe Governance Across 1,035 Production AI Prompts.* CERN Zenodo [`doi:10.5281/zenodo.25726812`](https://doi.org/10.5281/zenodo.25726812).
9. **Sclar, M., Choi, Y., Tsvetkov, Y., & Suhr, A. (2024).** *Quantifying Language Models' Sensitivity to Spurious Features in Prompt Design.* ICLR 2024. [arXiv:2310.11324](https://arxiv.org/abs/2310.11324).
10. **Shazeer, N., et al. (2017).** *Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer.* ICLR 2017. [arXiv:1701.06538](https://arxiv.org/abs/1701.06538).
11. **Xiao, G., Tian, Y., Chen, B., Han, S., & Lewis, M. (2024).** *Efficient Streaming Language Models with Attention Sinks.* ICLR 2024. [arXiv:2309.17453](https://arxiv.org/abs/2309.17453).
12. **Zheng, M., Pei, J., Logeswaran, L., Lee, M., & Jurgens, D. (2024).** *When "A Helpful Assistant" Is Not Really Helpful: Personas in System Prompts Do Not Improve Performances of Large Language Models.* Findings of EMNLP 2024, 15126–15154. [`doi:10.18653/v1/2024.findings-emnlp.888`](https://doi.org/10.18653/v1/2024.findings-emnlp.888).
