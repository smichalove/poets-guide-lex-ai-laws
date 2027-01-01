<!--
Copyright © 2026–2027 Hakloud.art
Author: Steven Michalove
SPDX-License-Identifier: MIT
Licensed under the MIT License (see docs/textbook/LICENSE and LICENSE-MIT).
-->

# Chapter 5: Two-Layer Orthogonal Decomposition and Syntagmatic Invariance

**TL;DR:** *"Shape clay into a vessel; it is the empty space within that holds the tea—and when the uncarved block is split into splinters, the vessel loses its spirit."* Escaping both First-Order conversational mush and Second-Order black-and-white homogenization requires **`TwoLayerComposer`**: decoupling an immutable, content-neutral **Layer-1 Mechanical Hygiene spec (`Layer1HygieneSpec`, `<= 400` words, zero framing bleed)** from a beat-scoped **Layer-2 Intent Payload (`Layer2IntentPayload`)** carrying optics, prosodic tempo, and character polarity. Pairing that orthogonal split with **`SingleTupleCompactor`** (`Arm C`: `-41.7%` system words `655 -> 382`, `-32.3%` prompt tokens `1,529.3 -> 1,035.3`) lifted Veo 3.1 Stage-1 compliance from **`0/12` to `12/12` (`p = 0.00049`)** while preserving `>= 35%` KV headroom. Across a 10-chapter novel steered by **`66` adjacency-intact poetic and song-lyric spans** (`CSO-CEDAR-BLUFF-10CH`), Two-Layer Syntagmatic Invariance excised **`-80.0%` of AI cliches (`p = 0.0078`)**, recovered **`+7.45` words of sentence-length breath IQR (`p = 0.0156`)**, and preserved **`72/72` (`100.0%`) factual fidelity**, while **`ThirdOrderDeCrutcher`** purged cross-worker mood crutches and exposed the **Book-Length Orthography Boundary** (`31B` Dense `0.00%` spelling slips vs. `26B-A4B` Sparse MoE `~0.08%`).

**Folklore Epigraph:** *"Shape clay into a vessel; it is the empty space within that holds the tea—and when the uncarved block is split into splinters, the vessel loses its spirit."* — Layer 1 forms the quiet clay walls (`<= 400` words, free of mood or camera decrees) so Layer 2's open interior can restore full surround-sound depth and color beat by beat, while keeping `66` poetic spans unbroken honors the uncarved block instead of sweeping language into bag-of-words sawdust.

**Book:** *Finding the Signal in the Weights: A Systems Textbook on LEX Prompting, Inference Thermodynamics, and Deterministic AI Governance* · **Part II:** Orthogonal Layers & Second-Order Blandness  
**Author:** Steven Michalove *(Independent Engineering Research)* · **License:** `MIT` (`Copyright © 2026–2027 Hakloud.art`)  
**Companion Modules:** [`layers.py`](../../src/lex_bench/layers.py) · [`compactor.py`](../../src/lex_bench/compactor.py) · [`decrutch.py`](../../src/lex_bench/decrutch.py) · [`lexicon.py`](../../src/lex_bench/lexicon.py)

> [!NOTE]
> **Author's Bench Note — Foundation Footings, Stage Lighting, and Mortise-and-Tenon Joinery:** If you build a wooden house, you pour reinforced concrete footings once under the perimeter—level, square, and completely indifferent to whether the room upstairs will become a sunlit conservatory or a quiet darkroom. You never bolt theatrical gel lights straight into the concrete slab, because the moment you do, every room in the house turns the exact same color.
>
> And when a shipwright shapes curved cedar ribs by hand, nobody feeds those timbers into a chipper to press MDF particleboard just because unordered sawdust packs neatly into a bucket. You keep the contiguous grain fibers joined across the mortise-and-tenon joint so the wood holds tension across seasons. In prompt engineering, **Two-Layer Orthogonal Decomposition** is separating concrete footings (`Layer1HygieneSpec`) from room-by-room lighting (`Layer2IntentPayload`); **Syntagmatic Adjacency Invariance** is keeping high-`PMI` multi-word spans bolted intact instead of shredding poetry into an unordered vocabulary list; and **`ThirdOrderDeCrutcher`** is the shop foreman walking down ten parallel benches at five o'clock to catch ten carvers who independently reached for the exact same brass handle.

![Part II Architecture Overview. Contrasting First-Order vs. Second-Order Blandness, Two-Layer Orthogonal Decomposition, Syntagmatic Adjacency Invariance, and Deterministic Code-Gate Hoisting.](./figures/Part_02_Two_Layer_Orthogonality_and_Code_Gate_Hoisting.png)

> **Scope & Independence Disclaimer:** Standalone personal independent engineering textbook and lab curriculum (`is_legal_framework = False`); not a vendor benchmark and not endorsed by any employer. All hardware results are reported strictly by Silicon-Family class (`NVIDIA Blackwell-class GPU`, `Apple Silicon unified-memory class`).

---

## Start Here — Plain-English Primer (The Rosetta Stone for Chapter 5)

**TL;DR:** Master eight engineering abstractions—from orthogonal Layer-1/Layer-2 separation and Single-Tuple Compaction to Pointwise Mutual Information (`PMI`), Third-Order De-Crutching, and the Book-Length Orthography Boundary—paired with one concrete `Before -> After` refactor.

### Core Vocabulary Table (Zero Prior ML Background Required)

| Term | Plain-English Meaning | Everyday Physical Metaphor |
| :--- | :--- | :--- |
| **Layer 1 (`Layer1HygieneSpec`)** | The small (`<= 400`-word), immutable `system` prompt enforcing mechanical safety, factual retention, and zero AI cliches—strictly forbidden from dictating scene mood or camera distance. | **Reinforced building foundation:** Identical, level, and sturdy under every room, while telling you zero opinions about paint colors. |
| **Layer 2 (`Layer2IntentPayload`)** | The per-beat or per-chapter `user` payload carrying local camera optics, prosodic tempo, character polarity, and verbatim factual anchors. | **Room-by-room theatrical lighting & furnishing:** Swaps warm candle shadow for bright afternoon sun without touching the slab underneath. |
| **Single-Tuple Compaction (`Arm C`)** | Trimming bloated multi-register instructions down to one clean domain register (`<= 400` words) while keeping depth-matched examples and `>= 35%` KV headroom. | **Filing a cluttered `12`-line wrench drawer down to `3` precision sockets:** You grab the right tool faster and stop dropping bolts. |
| **Foreign-Column Stripping** | Filtering an input record through an explicit column `allowlist` before injecting it into Layer 2 so stray columns from another pipeline cannot bleed across registers. | **Kitchen allergen prep table:** Putting fish sauce in a locked pantry before baking pastry so savory notes never leak into dessert. |
| **Syntagmatic Adjacency (`PMI`)** | Keeping high-surprise word pairings and line breaks intact (`CoupledSyntagmaticSpan`) rather than splitting them into isolated unigram vocabulary words. | **Mortise-and-tenon joinery vs. sawdust:** Grinding an oak beam into woodchips preserves the total weight of wood while destroying all structural tension. |
| **Character-Polarity Lock** | Explicitly binding *which* character embodies *which* moral or physical metaphor inside Layer 2 so the model does not hand the hero's imagery to the antagonist. | **Actor blocking marks taped on a stage:** Ensures the villain never steps into the hero's spotlight by mistake. |
| **Third-Order De-Crutching** | Auditing finished outputs across parallel stateless workers to cap over-used mood crutches (`hum`, `oak`, `amber`) and catch leaked technical jargon. | **Shop foreman walking the assembly floor:** Spots that ten independent painters all used the same shade of slate gray on ten consecutive canvases. |
| **Book-Length Orthography Boundary** | The empirical threshold where a `~4B`-active Sparse MoE's `~0.08%` subword spelling slip rate turns invisible (`~0.09` slips in a `155w` shot) into `~5` typos across a `6,800w` book, requiring `31B` Dense (`0.00%`). | **Field sketchpad vs. archival engraving press:** A fast ink pen works for `150`-word postcards; a `32`-page linen-bound book demands zero smudged letters. |

### Concrete `Before -> After` Transformation (`TwoLayerComposer` + `SingleTupleCompactor`)

| Engineering Layer | Legacy Single-Layer Over-Constraint (`v1` / `v4.0`) | Orthogonal Two-Layer + Compacted (`Arm C` / `v4`) | Verified Outcome |
| :--- | :--- | :--- | :--- |
| **Layer 1 (`system`)** | `655` words mixing persona filler, `45`-item LUT menus, AND `"always 35mm three-plane"` / `"always 3–7 word clinical staccato"` | **`382` words (`-41.7%`)** in [`veo_layer1_compact.txt`](../../prompts/veo_layer1_compact.txt) / [`prose_layer1_hygiene.txt`](../../prompts/prose_layer1_hygiene.txt); `forbidden_global_operators` blocked by `load_layer1()` | **`0/12 -> 12/12` (`p = 0.00049`)**; `>= 35%` KV headroom (`~87%` free on `8192` ctx) |
| **Layer 2 (`user` Payload)** | Unfiltered CSV/table rows (`Veo Layer-2 Vector` leaking into prose); uncoupled unigram word lists; no character polarity lock | `strip_foreign_columns()` allowlist + beat-scoped `tempo_class`, `polarity_directive`, intact `CoupledSyntagmaticSpan`s, and verbatim anchors | **`-80.0%` cliches (`p = 0.0078`)**, **`+7.45w` breath IQR (`p = 0.0156`)**, **`72/72` anchors** |
| **Layer 3 (Post-Assembly Audit)** | Zero cross-chapter audit; stateless workers echo `hum` (`9x`), `oak` (`6x`), `"clinical"` (`4–7x`), and `Veo` jargon (`4x`) | `ThirdOrderDeCrutcher.audit_corpus()` enforces corpus caps + `echo_regex` with `exempt_echo_units`; `31B` Dense for `6,800w` print | **`0` non-Ch.5 `"clinical"` echoes; `0` foreign leaks; `0.00%` spelling slips** |

---

## 5.1 Orthogonal Separation: `Layer1HygieneSpec` vs. `Layer2IntentPayload` (5.1 of 8 total)

**TL;DR:** `TwoLayerComposer` physically isolates **immutable, content-neutral Layer-1 mechanical hygiene** (loaded strictly from external `.txt` files and checked against `forbidden_global_operators`) from **beat-scoped Layer-2 intent** (filtered through an explicit column `allowlist` and hashed into deterministic `SHA-256` pairs).

In Chapter 4, you proved why mixing mechanical rules (`h_sys`) with aesthetic operators (`a_global`) inside one global system prompt forces `Var_t(Style(Y_t) | h_sys, a_global) -> 0`. The fix is architectural orthogonality: move `h_sys` and `a_t` onto **separate prompt axes** so `h_sys` never competes with per-unit variation `a_t`.

Inside [`src/lex_bench/layers.py`](../../src/lex_bench/layers.py), `TwoLayerComposer` enforces that boundary in Python before an inference call ever leaves your machine:

1. **External Layer-1 Loading & Forbidden-Operator Gate (`TwoLayerComposer.load_layer1`):**
   - Refuses inline fallback strings—requires an external UTF-8 prompt file (`prompt_path.is_file()`).
   - Scans the prompt case-insensitively against `forbidden_global_operators` (for example, rejecting `"staccato"` in a prose hygiene file or `"35mm lateral dolly"` in a video plate hygiene file, raising `ValueError` immediately on breach).
   - Computes `prompt_sha256` and whitespace `word_count` into an immutable `Layer1HygieneSpec` dataclass.
2. **Upstream Schema Isolation (`TwoLayerComposer.strip_foreign_columns`):**
   - In Study II, leaving a column named `"Veo Layer-2 Vector"` inside the shared literary span table bled four technical video words (`low-luminance`, `asymmetric tension`, `hydrological`, `viscosity`) straight into domestic fiction—confirming Biber's (1988) register-isolation law.
   - `strip_foreign_columns(payload, allowlist)` filters every record strictly against an explicit `frozenset[str]` allowlist and returns both the sanitized payload and the sorted tuple of stripped foreign column names.
3. **Deterministic Two-Layer Compilation (`TwoLayerComposer.compose`):**
   - Substitutes `<<CHAPTER_HEADER>>`, `<<LAYER2_DIRECTIVE>>` (`Tempo` + `Polarity`), `<<COUPLED_INVOCATIONS>>`, `<<VERBATIM_ANCHORS>>`, and `<<SOURCE_CHAPTER_MARKDOWN>>` into [`prompts/prose_layer2_user.txt`](../../prompts/prose_layer2_user.txt).
   - Seals both rendered strings with `system_sha256`, `user_sha256`, `system_word_count`, and `compaction_ratio_vs_baseline` inside `ComposedPrompt`.

> [!TIP]
> **Plain-English Concept — Why `load_layer1` Raises `ValueError` on Aesthetic Words:** Most teams rely on code-review discipline to keep global prompts clean—*"please remember not to add camera-angle rules to `system.txt`."* Discipline fails under deadline pressure. Encoding `forbidden_global_operators=("staccato", "35mm lateral dolly", "whip pan mandatory")` inside `TwoLayerComposer.load_layer1()` turns a fragile style guideline into a unit-tested CI lock: if someone accidentally pastes a beat-level mood rule into Layer 1, the build fails before a GPU wastes a single Watt.

---

## 5.2 Single-Tuple Lexical Compaction (`SingleTupleCompactor` & Study I `Arm C`) (5.2 of 8 total)

**TL;DR:** Compressing Study I's verbose `655`-word multi-rule specification into a `382`-word single-register cinematography tuple (`Arm C`: `-41.7%` system words, `-32.3%` total prompt tokens) lifted Sparse `26B-A4B` Stage-1 compliance from `0/12` (`Arm A`) and `11/12` (`Arm B`) to **`12/12` (`100.0%`, exact Wilcoxon `p = 0.00049`)** while preserving `~87%` free KV-cache headroom on `8192`-token windows.

Once aesthetic over-constraints are stripped out of Layer 1, the remaining mechanical hygiene rules must still pack cleanly inside the **Tokens `1–30` Attention Sink** without drowning in multi-register menus or polite filler. Inside [`src/lex_bench/compactor.py`](../../src/lex_bench/compactor.py), `SingleTupleCompactor` enforces three quantitative invariants:

1. **`max_words = 400` Single-Tuple Budget:** `validate_compaction(spec, max_words=400)` verifies that the system hygiene spec fits comfortably within one tight single-register tuple (note: [`prompts/veo_layer1_compact.txt`](../../prompts/veo_layer1_compact.txt) spans `382` words including its two depth-matched exemplars).
2. **Zero Banned Conversational Openers:** Rejects `"you are an expert"`, `"please carefully"`, and `"best practices"` inside Layer 1 so attention-sink positions `1–30` stay `100%` dedicated to domain verbs (`choreograph`, `block`, `expand` in Study I; `recast`, `ground`, `cadence` in Study II).
3. **`>= 35%` KV-Cache Headroom Ratio:** Computes `(8192 - tok_count) / 8192.0 >= 0.35`, ensuring generous sliding-window attention clearance (Gemma Team, 2026) and mitigating mid-context positional attenuation (Levy et al., 2024; Liu et al., 2024).

### Empirical Effect of Single-Tuple Compaction in Study I (`CSO-WAN-ALBUM-VEO-12`)

| Model & Arm // Study I (`N = 12`) | Target Goal // Band & Direction | Sys. Words // `<= 400w` | Prompt Toks // Total Input | All Gates (`5/5`) // Pass Rate | Mean Score // `/ 5.000` | `[WIN]` Paired Delta // `95%` Boot CI | Wilcoxon `p` // vs. `Arm A` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Sparse MoE (`26B`) · `Arm A` Bland** | `[TARGET:UP 12/12]` `<= 400w` Layer-1 | `[RED:UP 655w]` +64% over | `[YELLOW:FL 1,241.8]` baseline | `[RED:DN 0.0%]` `0/12` pass | `[RED:DN 3.667]` unsteered | — | — |
| **Sparse MoE (`26B`) · `Arm B` Verbose** | `[TARGET:UP 12/12]` `<= 400w` Layer-1 | `[RED:UP 655w]` uncompacted | `[RED:UP 1,529.3]` +23% bloat | `[YELLOW:UP 91.7%]` `11/12` (`1` slip) | `[GREEN:UP 4.917]` near ceiling | `[GREEN:UP +1.250]` strong lift | `0.00098` |
| **Sparse MoE (`26B`) · `Arm C` Compact** | `[TARGET:UP 12/12]` `<= 400w` Layer-1 | `[GREEN:DN 382w]` `-41.7%` cut | `[GREEN:DN 1,035.3]` `-32.3%` vs B | `[GREEN:UP 100.0%]` `12/12` locked | `[GREEN:UP 5.000]` ceiling hit | `[GREEN:UP +1.333]` `[+1.08, +1.58]` | **`0.00049`** |
| **Dense (`31B`) · `Arm A -> Arm C`** | `[TARGET:UP 12/12]` `<= 400w` Layer-1 | `[GREEN:DN 382w]` `655 -> 382w` | `[GREEN:DN 1,035.3]` `1,242 -> 1,035` | `[GREEN:UP 100.0%]` `0/12 -> 12/12` | `[GREEN:UP 5.000]` `3.75 -> 5.00` | `[GREEN:UP +1.250]` `[+1.00, +1.50]` | **`0.00049`** |

Notice the subtle triumph on Sparse `26B-A4B`: **compacting `655` system words down to `382` words (`-41.7%`) actually *improved* `26B-A4B` reliability from `11/12` (`Arm B`) to `12/12` (`Arm C`)** by eliminating the final `G2` LUT/grain leakage! Shorter, single-register rules gave the MoE gating router cleaner routing margins across all `12` beats while cutting `~494` input tokens per scene.

> [!TIP]
> **Worked Example — Checking Single-Tuple Budget & Compaction Delta (`655 -> 382` Words):**
> Using `SingleTupleCompactor.compute_compaction_delta(baseline_text, compact_text)`:
> 1. `word_delta_pct = ((382 - 655) / 655.0) * 100.0 = (-273 / 655.0) * 100.0 = -41.68%` (`-41.7%` rounded).
> 2. Total mean prompt tokens (system + user beat) fell from `1,529.3` (`Arm B`) to `1,035.3` (`Arm C`), giving `token_delta_pct = ((1035.3 - 1529.3) / 1529.3) * 100.0 = -32.30%`.
> 3. On an `8,192`-token context window, `1,035.3` prompt tokens consume `12.6%` of the window—leaving **`87.4%` free KV headroom** (`>= 35%` pass by a wide margin) while keeping every mechanical invariant inside the top opening attention sink.

---

## 5.3 Syntagmatic Adjacency Invariance & Study II (`66` Spans, `CSO-CEDAR-BLUFF-10CH`) (5.3 of 8 total)

**TL;DR:** Voice lives in high-PMI multi-word collocations and line-break tensions (`PMI(w_i ; w_{i+1})`), not isolated unigram word bags; keeping **`66` poetic and song-lyric spans intact** inside Two-Layer beat-scoped envelopes excised **`-80.0%` of AI cliches (`p = 0.0078`)**, recovered **`+7.45` breath IQR words (`p = 0.0156`)**, and retained **`72/72` (`100.0%`) factual invariants**.

When teams try to inject an author's style into an LLM, a common mistake is running a part-of-speech tagger over reference works and handing the model an unordered list of *"favorite nouns and adjectives."* By Church & Hanks (1989), the **Pointwise Mutual Information (`PMI`)** binding two contiguous words `(w_i, w_{i+1})` is:

```text
PMI(w_i ; w_{i+1}) = log2( P(w_i, w_{i+1}) / [ P(w_i) * P(w_{i+1}) ] )
```

When you break an evocative line like `"a blueness / That speaks of beauty without depth"` or `"go away like / snow in the rain"` into isolated unigram bag-of-words tokens (`blue`, `beauty`, `depth`, `snow`, `rain`), you destroy `P(w_i, w_{i+1})` and send `PMI -> 0`. Those words drop right back into high-frequency generic priors, and the model reverts to bland essayist prose.

**Syntagmatic Adjacency Invariance** forbids splitting coupled spans. In Study II (`CSO-SIGNALS-AVID-LEX-DV`, `66` spans: `52` poetic + `14` lyric spans), each `CoupledSyntagmaticSpan` binds the verbatim multi-token span together with its `prosodic_cadence` (`ENJAMBED`, `CAESURA`, `STACCATO_PERIODS`, `ANAPHORA`), `literary_role`, and `span_sha256`. Each chapter (`CSO-CEDAR-BLUFF-10CH`, `N = 10` chapters, `5,597` source words, `72` factual ledger/dialogue/orthographic anchors) received `3–4` thematically matched spans inside `Layer2IntentPayload` paired with explicit per-chapter **tempo envelopes** (`UNDULATING_MEDITATIVE`, `DIACHRONIC_GLIDE`, `RUPTURE_CRISIS`) and **character-polarity directives**.

### Study II Empirical Trajectory (`Arm A -> v1 Global -> v3 Two-Layer -> v4 Print Final`)

| Metric // `N = 10` Chapters | Target Goal // Band & Direction | `Arm A` // Raw Original | `v1` Global // 1-Layer `31B` | `v3` 2-Layer // `26B` MoE | `v3` 2-Layer // `31B` Dense | `[WIN]` `v4` Print Final // `31B` + De-Crutch | Wilcoxon `p` // `v4/Orig` · `v4/v1` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Editorial AI Cliches / Ch** | `[TARGET:DN <= 0.50]` Minimize cliches | `[RED:FL 1.50]` 3x over ceiling | `[GREEN:DN 0.40]` `-73%` cut | `[GREEN:DN 0.40]` `-73%` cut | `[GREEN:DN 0.30]` `-80%` cut | `[GREEN:DN 0.30]` `-80.0%` vs Orig | **`0.0078`** / `1.00` |
| **Sentence-Length IQR (Breath)** | `[TARGET:UP 20–25w]` Preserve cadence | `[GREEN:BD 20.28w]` natural breath | `[RED:DN 15.78w]` `-4.50w` crushed | `[GREEN:UP 21.68w]` `+5.90w` vs `v1` | `[GREEN:UP 23.40w]` `+7.62w` vs `v1` | `[GREEN:UP 23.23w]` `+7.45w` vs `v1` | `0.154` / **`0.0156`** |
| **Overall Staccato (`<= 8w`)** | `[TARGET:DN <= 12.0%]` Avoid noir chop | `[YELLOW:FL 20.4%]` baseline chop | `[RED:UP 28.3%]` `+7.9%` noir spike | `[YELLOW:DN 13.9%]` `1.9%` above cap | `[GREEN:DN 8.6%]` smooth prose | `[GREEN:DN 8.6%]` `-19.7%` vs `v1` | **`0.0039`** / **`0.0020`** |
| **— Calm Chs vs. Ch. 5 Crisis** | `[TARGET:BD <=10 / ~25%]` Isolate fracture | `[YELLOW:FL 20/28%]` unseparated | `[RED:UP 27/33%]` global bleed | `[YELLOW:DN 12/31%]` mostly gated | `[GREEN:BD 8/25%]` crisis gated | `[GREEN:BD 8/25%]` strict beat lock | Isolated to Ch. 5 crisis |
| **Sensory Anchors (`/100w`)** | `[TARGET:UP >= 2.00]` Concrete detail | `[YELLOW:FL 1.64]` sparse detail | `[GREEN:UP 2.33]` `+42%` lift | `[GREEN:UP 2.01]` meets floor | `[GREEN:UP 2.33]` `+42%` lift | `[GREEN:UP 2.18]` `+33.2%` vs Orig | **`0.0137`** |
| **Non-Ch.5 `"clinical"` Echoes** | `[TARGET:LK 0 leaks]` Zero prompt bleed | `[GREEN:LK 0]` clean source | `[RED:UP 4 leaks]` `7` on `26B` · bleed | `[GREEN:DN 0]` `0` leaks | `[GREEN:DN 0]` `0` leaks | `[GREEN:LK 0]` `100%` excised | **`100%`** eliminated |
| **Lexical Diversity (`MATTR-50`)** | `[TARGET:BD 0.86–0.88]` Stable diversity | `[GREEN:BD 0.8689]` in band | `[GREEN:BD 0.8667]` blind to chop | `[YELLOW:DN 0.8577]` `-0.002` dip | `[GREEN:BD 0.8680]` in band | `[GREEN:BD 0.8671]` stable band | `0.770` *(invariant)* |
| **Verbatim Factual Fidelity** | `[TARGET:LK 100% (72/72)]` Exact anchor lock | `[GREEN:LK 100.0%]` `72/72` source | `[GREEN:LK 100.0%]` `72/72` intact | `[GREEN:LK 100.0%]` `72/72` intact | `[GREEN:LK 100.0%]` `72/72` intact | `[GREEN:LK 100.0%]` `72/72` locked | Dollar, tag & Danish/dialogue lock |

Look at what Layer-2 orthogonal separation accomplished between `v1` and `v4`:
- **Dynamic Range Restored:** Calm chapters (`1–4, 6, 9, 10`) breathed smoothly (`8.0%` short sentences, `0.0%` in Chapters 4, 8, 9, and 10), while Chapter 5's acute crisis beat retained `25.0%–31.0%` short-sentence fracture.
- **System-Token Echoes Eliminated:** Removing `"clinical"` from Layer 1 and authorizing fracture only inside Chapter 5's Layer-2 directive dropped non-medical `"clinical"` leaks from `4–7` down to **`0`**.
- **Polarity Fixed:** Adding explicit `polarity_directive` in Layer 2 stopped Chapter 4 from misattributing earned labor metaphors to an extractive character.

---

## 5.4 `ThirdOrderDeCrutcher` & The Book-Length Orthography Boundary (5.4 of 8 total)

**TL;DR:** Parallel stateless generation creates **Third-Order Crutch Clustering** (`hum=9x`, `oak=6x`, `amber=4x`, plus foreign metadata bleed), caught deterministically by `ThirdOrderDeCrutcher.audit_corpus()`; meanwhile, scaling from `~155`-word video plates to a `6,800`-word print book exposes the **Book-Length Orthography Boundary (`31B` Dense `0.00%` vs. `26B-A4B` `~0.08%`)**.

Once Layer 1 and Layer 2 cured First-Order and Second-Order Blandness in Study II, auditing the assembled `36`-page `v3` book revealed a **Third-Order failure mode** inherent to parallel stateless workers (Doshi & Hauser, 2024). Because Chapters `1–10` ran concurrently in independent context windows, no worker could see what mood words its sibling chapters had already spent. As a result, `31B` independently reached for identical high-affinity Pacific Northwest imagery across the corpus: `hum/humming/hummed` appeared **`9` times**, `oak` **`6` times**, `amber` **`4` times**, and `slate` **`4` times**, alongside `4` foreign metadata leaks from the unstripped `"Veo Layer-2 Vector"` column!

Inside [`src/lex_bench/decrutch.py`](../../src/lex_bench/decrutch.py), `ThirdOrderDeCrutcher.audit_corpus()` solves this in milliseconds without keeping stateful multi-chapter chat histories:
- Accepts `units: Mapping[str, str]` across all generated chapters/scenes and a sequence of `DeCrutchRule(token_or_regex, max_corpus_occurrences, exempt_unit_ids)` caps.
- Flags any motif exceeding its global book-wide cap (e.g., capping `hum*` from `9 -> 3` and `oak` from `6 -> 2`), reporting exact per-unit hit counts (`cap_violations`).
- Runs `echo_regex` across all non-exempt units (`exempt_echo_units=frozenset({"ch5"})`) to guarantee zero medical or foreign-register echoes (`cross_register_echoes`).

### The Book-Length Orthography Boundary (`31B` Dense `0.00%` vs. `26B-A4B` `~0.08%`)

Study II also uncovered a subtle hardware-allocation law separating macro stylometry from print orthography:

| Output Scale & Task // `N = 10` Chapters | Target Goal // Print Standard | `26B-A4B` Sparse MoE // `~4B` Active (`3.5x` Faster) | `[WIN]` `31B` Dense // `31B` Active (Press Pass) | Operational Engineering Rule |
| :--- | :--- | :--- | :--- | :--- |
| **Macro Literary Metrics** (`~155w` plates) | `[TARGET:UP 100% / >=20w]` Fast draft parity | `[GREEN:UP 21.68w IQR]` `100%` facts · `0.40` tells · `30.8–38.2 tok/s` | `[GREEN:UP 23.40w IQR]` `100%` facts · `0.30` tells · `8.8–9.5 tok/s` | **Equivalent for prototyping** & `~155w` camera plates (`~0.09` expected slips). |
| **Micro-Orthographic Print Spelling** (`> 6,500w`) | `[TARGET:LK 0.00% slips]` Zero print typos | `[YELLOW:UP 0.05–0.08%]` `3–5` subword slips (*"meternome"*, *"thinnc"*) | `[GREEN:LK 0.00% slips]` `0` slips across `> 12,000` words (`v1` + `v3`) | **`31B` Dense mandatory** for press-ready book typesetting (`~4.8` typos otherwise). |

> [!WARNING]
> **Watch Out — Do Not Confuse VRAM Concurrency Crashes With Model Quality:** On a `16 GB` consumer GPU (`NVIDIA Blackwell-class GPU`), running `gemma4:26b` in a **single** `num_ctx = 8192` slot achieved `30.8–38.2 tok/s` cleanly (`239.3s` across 10 chapters). Attempting to run *two* concurrent `12,288`-token context slots on `16 GB` VRAM overflowed KV memory with `HTTP 500` on Chapter 8! Always match slot concurrency to physical VRAM headroom (`>= 35%` free KV reserve) and route long-form `> 6,000`-word print passes sequentially to `31B` Dense.

---

## 5.5 Falsification Ledger (5.5 of 8 total)

**TL;DR:** Empirical falsification across Studies I and II proves that Two-Layer Decomposition and intact syntagmatic spans beat bag-of-words style lists and single-layer prompts, while bounding `26B-A4B` MoE's orthographic ceiling and `ThirdOrderDeCrutcher`'s post-hoc scope.

| Counter-Hypothesis / Skeptical Claim | Verdict | Empirical Evidence & Measured Boundary |
| :--- | :---: | :--- |
| **1. "Trimming a `655`-word system prompt down to `382` words (`-41.7%`) will drop compliance on edge cases."** | **GREEN · REFUTED** | On Sparse `26B-A4B` (`CSO-WAN-ALBUM-VEO-12`), `Arm C` (`382w`) **rose** from `11/12` (`Arm B`) to **`12/12` (`100%`, `p = 0.00049`)**, eliminating `Arm B`'s remaining LUT/grain slip. |
| **2. "Extracting a list of favorite poetic adjectives works just as well as injecting verbatim coupled spans."** | **GREEN · REFUTED** | Unigram decomposition destroys contiguous `PMI(w_i ; w_{i+1})`; keeping `66` intact spans in Two-Layer envelopes cut cliches `-80.0%` (`p = 0.0078`) and raised sensory grounding `+33.2%` (`p = 0.0137`) at `72/72` factual fidelity. |
| **3. "Two-Layer separation alone prevents cross-chapter repetition across parallel workers."** | **GREEN · REFUTED** | Even under `v3` Two-Layer envelopes, stateless parallel generation clustered `hum` (`9x`), `oak` (`6x`), `amber` (`4x`), and leaked `4` foreign metadata phrases until `ThirdOrderDeCrutcher` + upstream allowlist filtering ran. |
| **4. "`26B-A4B` Sparse MoE (`~4B` active) can replace `31B` Dense for final print book typesetting."** | **AMBER · MEASURED BOUNDARY** | `26B-A4B` matches `31B` on macro stylometry and `~155w` plates (`~0.09` expected slips) at `~3.5x` speed, **but hits a `~0.08%` subword slip rate (`5` slips in `6,550w`)** where `31B` Dense achieves `0.00%` (`> 12,000w`). |
| **5. "`ThirdOrderDeCrutcher` automatically rewrites violating prose."** | **RED · HARD SCOPE LIMIT** | `ThirdOrderDeCrutcher` is a **deterministic fail-closed auditor** (`DeCrutchReport`), not a generative rewriter; violating chapters or leaked columns must be re-run or edited cleanly before final press assembly. |

---

## 5.6 How Do I Measure This Myself? (5.6 of 8 total)

**TL;DR:** Enforce Two-Layer separation, Single-Tuple budgets, and Third-Order corpus caps on any prompt pipeline in four deterministic offline steps.

1. **Lock Layer 1 Against Aesthetic Leakage (`TwoLayerComposer.load_layer1`):** Store your global hygiene rules in an external `.txt` file (`<= 400` words), define an explicit tuple of `forbidden_global_operators` matching beat-level camera/tempo words, and fail CI if anyone checks in an aesthetic rule into Layer 1.
2. **Audit Compaction & KV Headroom (`SingleTupleCompactor.validate_compaction`):** Verify `word_count <= 400`, zero banned conversational openers, and `kv_headroom_ratio >= 0.35`.
3. **Allowlist-Filter All Layer-2 Payloads (`TwoLayerComposer.strip_foreign_columns`):** Declare a `frozenset` of permitted metadata columns before string substitution so foreign-pipeline notes never bleed into your prompt.
4. **Run `ThirdOrderDeCrutcher.audit_corpus()` Over Parallel Batch Outputs:** Register corpus-wide caps (`DeCrutchRule`) for your top `3–5` high-affinity mood words and an `echo_regex` for register-locked jargon (`clinical`, `SNR`, `dB`) with explicit `exempt_echo_units`.

---

## 5.7 Hands-On Lab & Seminar Problem Set (5.7 of 8 total)

**TL;DR:** Run a `< 10`-second offline Python lab exercising `TwoLayerComposer`, `SingleTupleCompactor`, and `ThirdOrderDeCrutcher` against the repository's real [`prompts/veo_layer1_compact.txt`](../../prompts/veo_layer1_compact.txt), [`prompts/prose_layer1_hygiene.txt`](../../prompts/prose_layer1_hygiene.txt), and [`prompts/prose_layer2_user.txt`](../../prompts/prose_layer2_user.txt) files, then answer five seminar questions.

### Lab 5.7 — Compile Two-Layer Prompts, Enforce Allowlists, and Catch Third-Order Crutches Offline (`< 10s`)

Save or pipe the following Python snippet via `PYTHONPATH=src python3 - <<'EOF' ... EOF` from the repository root (`Python >= 3.11`, zero GPUs, zero API keys):

```python
import re
from pathlib import Path
from lex_bench.compactor import SingleTupleCompactor
from lex_bench.decrutch import ThirdOrderDeCrutcher
from lex_bench.layers import TwoLayerComposer
from lex_bench.lexicon import CoupledSyntagmaticSpan, DeCrutchRule, Layer2IntentPayload

# 1. Audit Single-Tuple Compaction on Veo Layer 1 & measure 655 -> 382 delta
veo_spec = TwoLayerComposer.load_layer1(
    Path("prompts/veo_layer1_compact.txt"),
    domain_register="cinematography",
    forbidden_global_operators=("85mm portrait mandatory", "whip pan mandatory"),
)
veo_audit = SingleTupleCompactor.validate_compaction(veo_spec, max_words=450)
print(f"Veo Layer1 words={veo_audit.word_count}, tokens={veo_audit.token_count}, "
      f"kv_headroom={veo_audit.kv_headroom_ratio}, pass={veo_audit.passes_single_tuple_law}")

delta = SingleTupleCompactor.compute_compaction_delta(
    " ".join(["w"] * 655),
    " ".join(["w"] * 382),
)
print("Study I Arm B -> Arm C delta:", delta)

# 2. Prove TwoLayerComposer blocks forbidden global operators in Layer 1
prose_path = Path("prompts/prose_layer1_hygiene.txt")
try:
    TwoLayerComposer.load_layer1(
        prose_path,
        domain_register="literary_prose",
        forbidden_global_operators=("staccato",),
    )
except ValueError as exc:
    print("Blocked forbidden global operator as expected:", exc)

# 3. Strip foreign columns & compile orthogonal Layer-1 + Layer-2 prompt
prose_spec = TwoLayerComposer.load_layer1(
    prose_path,
    domain_register="literary_prose",
    forbidden_global_operators=("always use 3-7 word clinical staccato",),
)
raw_row = {
    "chapter_id": "CH04",
    "Veo Layer-2 Vector": "ASYMMETRIC_TENSION low-luminance",
    "source_text": "Gravel hissed beneath the tires as the cedar ridge darkened.",
}
kept, stripped = TwoLayerComposer.strip_foreign_columns(
    raw_row, allowlist=frozenset({"chapter_id", "source_text"})
)
print("Stripped foreign columns:", stripped)

span = CoupledSyntagmaticSpan(
    span_id="DEMO:S01",
    corpus="demo",
    work_title="Study II Span",
    verbatim_coupled_span="a blueness / That speaks of beauty without depth",
    prosodic_cadence="ENJAMBED",
    literary_role="chromatic_contrast",
    span_sha256="demo_sha256",
)
payload = Layer2IntentPayload(
    unit_id="CH04",
    beat_or_chapter_header="Chapter 4 — Highway Ridge",
    tempo_class="UNDULATING_MEDITATIVE",
    polarity_directive="Bind earned labor imagery strictly to road builders, never passive passengers.",
    coupled_spans=(span,),
    verbatim_anchors=("forty-five dollars",),
    source_payload=kept["source_text"],
    stripped_foreign_columns=stripped,
)
composed = TwoLayerComposer.compose(
    prose_spec,
    payload,
    Path("prompts/prose_layer2_user.txt"),
    baseline_word_count=900,
)
print(f"Composed system_sha256={composed.system_sha256[:16]}... ratio={composed.compaction_ratio_vs_baseline}")

# 4. Run ThirdOrderDeCrutcher across parallel chapters
chapters = {
    "ch1": "Rain fell on pale oak floorboards while the radiator hummed.",
    "ch2": "He stared at the oak grain and listened to the low hum.",
    "ch5": "Zero platelets on the clinical exam panel inside the sterile room.",
    "ch7": "The kitchen speaker hummed with clinical clarity.",
}
rules = [
    DeCrutchRule(token_or_regex=r"\bhum(?:med|ming)?\b", max_corpus_occurrences=2),
    DeCrutchRule(token_or_regex=r"\boak\b", max_corpus_occurrences=1),
]
decrutch = ThirdOrderDeCrutcher.audit_corpus(
    chapters,
    rules,
    echo_regex=re.compile(r"\b(?:clinical|sterile)\b", re.IGNORECASE),
    exempt_echo_units=frozenset({"ch5"}),
)
print("DeCrutch passes:", decrutch.passes)
print("Cap violations:", decrutch.cap_violations)
print("Cross-register echoes (non-Ch.5):", decrutch.cross_register_echoes)
```

### Five Seminar & Discussion Questions

1. **Orthogonality in Practice *(Architecture)*:** Explain why putting `"Never use clinical adjectives outside actual veterinary/hospital scenes"` inside `prose_layer1_hygiene.txt` differs mechanically from putting `"Always use 3–7 word clinical staccato ruptures"` in Layer 1. Why does the first preserve `Var_t(Style(Y_t))` while the second collapses it?
2. **Single-Tuple Compaction Paradox *(Router Physics)*:** In Study I (`CSO-WAN-ALBUM-VEO-12`), why did trimming `655` system words down to `382` (`Arm C`, `-41.7%`) eliminate the remaining Gate-G2 LUT/grain slip on Sparse `26B-A4B` (`11/12 -> 12/12`) rather than hurting adherence?
3. **Syntagmatic `PMI` vs. Bag-of-Words *(Computational Linguistics)*:** Given Church & Hanks's `PMI(w_i ; w_{i+1})`, show mathematically why replacing a `66`-span coupled poetic invocation graph with a sorted list of `150` individual adjectives and nouns erases authorial cadence and reverts output prose toward high-prior averages.
4. **Stateless Worker Blindness *(Distributed Systems)*:** Why do `10` independent worker calls sharing identical Layer-1 instructions spontaneously cluster on the same mood words (`hum=9x`, `oak=6x`) even when each chapter's Layer-2 payload is unique? Compare `ThirdOrderDeCrutcher` post-hoc gating against sequential chat-history chaining (`O(N^2)` context cost + KV drift).
5. **The `~0.08%` Orthography Boundary *(Hardware Allocation)*:** A `155`-word camera plate compiled by `26B-A4B` Sparse MoE (`~0.06%` slip rate) expects `0.09` typos, while a `6,800`-word novel expects `~4.8` typos. Calculate how many typos a `45,000`-word technical report compiled on `26B-A4B` would accumulate, and design a hybrid routing rule combining `26B-A4B` prototyping with `31B` Dense final press generation.

---

## 5.8 Chapter FAQ (5.8 of 8 total)

**TL;DR:** Straightforward answers to five common questions about Two-Layer budgets, `PMI` span selection, foreign-column stripping, and `26B` vs. `31B` deployment.

> **Q1: Why is `SingleTupleCompactor`'s default `max_words` `400`, when `prompts/prose_layer1_hygiene.txt` is longer (`~660` words with two full literary prose examples)?**
> The `400`-word Single-Tuple rule governs **pure mechanical Layer-1 instructions** (like [`pedagogical_paper_layer1_baseline.txt`](../../prompts/pedagogical_paper_layer1_baseline.txt) at `<= 400` words, or [`veo_layer1_compact.txt`](../../prompts/veo_layer1_compact.txt) at `382` words / `max_words=450` in unit tests). When a task requires two full literary prose demonstrations inside the system prompt (`Example 1` + `Example 2` in `prose_layer1_hygiene.txt`), you still verify `kv_headroom_ratio >= 0.35` (`~87%` free on `8192` ctx) and zero forbidden global mood locks.

> **Q2: If `TwoLayerComposer` puts aesthetics into Layer 2 (`user`), won't the model ignore them because Layer 2 sits further from Tokens `1–30`?**
> No—provided Layer 1 stays compact (`>= 35%` KV headroom) and opens with strong domain routing verbs in Tokens `1–30` (`Recast, ground, and cadence...` or `Choreograph, block, and expand...`). Tokens `1–30` route the model into the right specialist subspace; the compact `user` template then executes cleanly within `12%–26%` of the context window without mid-prompt attenuation.

> **Q3: Can I use `CoupledSyntagmaticSpan` on technical documentation or legal contracts, not just poetry?**
> Yes! Domain-specific technical prose relies on high-`PMI` collocations too (*"metes-and-bounds monument"*, *"domain-separated leaf prefix"*, *"ungraded linear color"*). Keeping exact multi-word technical collocations intact inside `Layer2IntentPayload` prevents models from paraphrasing them into fuzzy synonyms.

> **Q4: Why did `ThirdOrderDeCrutcher` exempt `ch5` from `echo_regex` (`"clinical"`, `"sterile"`) instead of banning those words globally?**
> Because banning `"clinical"` globally is itself Second-Order over-constraint! In Chapter 5's veterinary emergency scene, `"clinical"` and `"sterile"` are domain-accurate anchors; in Chapter 7's living room, they are leaked system noise. Unit-scoped exemption (`exempt_echo_units=frozenset({"ch5"})`) isolates precision where it belongs.

> **Q5: Does `31B` Dense's `0.00%` spelling advantage also hold for short Python/JSON code-gate outputs?**
> For short structured JSON or telemetry summaries (`<= 150` output tokens), Chapter 6 shows that `< 5B` Dense and `26B-A4B` Sparse MoE achieve **`12/12` (`100%`)** parity once deterministic rules hoist into Python (`Arm D`). The `31B` Dense advantage appears specifically on **long-form multi-kiloword prose (`> 6,000` words)** where `0.08%` subword slip rates compound into noticeable typos.

---

## Chapter References

**TL;DR:** Foundational literature in register linguistics, pointwise mutual information, RLHF homogenization, positional attention utilization, and LEX Systems Engineering cited in Chapter 5.

1. **Biber, D. (1988).** *Variation Across Speech and Writing.* Cambridge University Press. [`doi:10.1017/CBO9780511621024`](https://doi.org/10.1017/CBO9780511621024).
2. **Chakrabarty, T., Laban, P., Agarwal, D., Muresan, S., & Wu, C.-S. (2024).** *Art or Artifice? Large Language Models and the False Promise of Creativity.* Proceedings of ACM CHI 2024, 1–34. [`doi:10.1145/3613904.3642731`](https://doi.org/10.1145/3613904.3642731).
3. **Church, K. W., & Hanks, P. (1989).** *Word Association Norms, Mutual Information, and Lexicography.* Proceedings of ACL 1989, 76–83. [`doi:10.3115/981623.981633`](https://doi.org/10.3115/981623.981633).
4. **Covington, M. A., & McFall, J. D. (2010).** *Cutting the Gordian Knot: The Moving-Average Type-Token Ratio (MATTR).* Journal of Quantitative Linguistics, 17(2), 94–100. [`doi:10.1080/09296171003643098`](https://doi.org/10.1080/09296171003643098).
5. **Doshi, A. R., & Hauser, O. P. (2024).** *Generative AI Enhances Individual Creativity But Reduces the Collective Diversity of Novel Content.* Science Advances, 10(28), eadn5290. [`doi:10.1126/sciadv.adn5290`](https://doi.org/10.1126/sciadv.adn5290).
6. **Dror, R., Baumer, G., Shlomov, S., & Reichart, R. (2018).** *The Hitchhiker's Guide to Testing Statistical Significance in Natural Language Processing.* Proceedings of ACL 2018, 1383–1392. [`doi:10.18653/v1/P18-1128`](https://doi.org/10.18653/v1/P18-1128).
7. **Gemma Team (2026).** *Gemma 4 Technical Report.* [arXiv:2607.02770](https://arxiv.org/abs/2607.02770).
8. **Levy, M., Jacoby, A., & Goldberg, Y. (2024).** *Same Task, More Tokens: The Impact of Input Length on the Reasoning Performance of Large Language Models.* Proceedings of ACL 2024, 15339–15353. [`doi:10.18653/v1/2024.acl-long.818`](https://doi.org/10.18653/v1/2024.acl-long.818).
9. **Liu, N. F., et al. (2024).** *Lost in the Middle: How Language Models Use Long Contexts.* TACL, 12, 157–173. [`doi:10.1162/tacl_a_00638`](https://doi.org/10.1162/tacl_a_00638).
10. **Michalove, S. (2026a).** *The Poet's Guide to the Blandness Trap: Lexical Steering & Subspace Activation in Dense and Mixture-of-Experts (MoE) LLMs* (LEX Prompting Paper I).
11. **Michalove, S. (2026b).** *Escaping the Second-Order Blandness Trap: Avoiding Large Ordinal Defects in LEX Prompting* (LEX Prompting Paper II).
12. **Piper, A. (2018).** *Enumerations: Data and Literary Study.* University of Chicago Press. [`doi:10.7208/chicago/9780226568898.001.0001`](https://doi.org/10.7208/chicago/9780226568898.001.0001).
13. **Xiao, G., Tian, Y., Chen, B., Han, S., & Lewis, M. (2024).** *Efficient Streaming Language Models with Attention Sinks.* ICLR 2024. [arXiv:2309.17453](https://arxiv.org/abs/2309.17453).
14. **Zheng, M., Pei, J., Logeswaran, L., Lee, M., & Jurgens, D. (2024).** *When "A Helpful Assistant" Is Not Really Helpful: Personas in System Prompts Do Not Improve Performances of Large Language Models.* Findings of EMNLP 2024, 15126–15154. [`doi:10.18653/v1/2024.findings-emnlp.888`](https://doi.org/10.18653/v1/2024.findings-emnlp.888).
