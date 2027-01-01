<!--
Copyright © 2026–2027 Hakloud.art
Author: Steven Michalove
SPDX-License-Identifier: MIT
Licensed under the MIT License (see docs/textbook/LICENSE and LICENSE-MIT).
-->

# Chapter 4: Over-Constraint, Recency Pendulums, and Second-Order Blandness

**TL;DR:** *"Living in Second-Order Blandness is like watching life in flat black-and-white—or flattening a full surround-sound feature film down to a cramped tabletop speaker—every line passes inspection, yet all the color and depth of the room are gone."* Escaping First-Order Blandness by packing rigid aesthetic or formatting rules into one global system prompt (`s_lex = (h_sys, a_global)`) drives structural compliance to `100.0%` (`12/12`) while silently collapsing cross-unit expressive variance toward zero (`Var_t(Style(Y_t) | h_sys, a_global) -> 0`)—inducing **`3.8x` cosine homogenization (`0.181 -> 0.691`)**, **`2.2x–4.0x` focal pullback**, and **`-21.4%` chiaroscuro loss** in video diffusion (`CSO-WAN-ALBUM-VEO-12`), plus **`-4.50` words of prosodic breath IQR collapse** (`20.28 -> 15.78w`, `p = 0.0273`) in literary prose (`CSO-CEDAR-BLUFF-10CH`). On uncompacted `~2,780`-token multi-branch diagnostics (`CSO-RAINFOREST-TELEM-12`), that same single-layer crowding triggers a **Trailing-Exemplar Recency Pendulum (`RPRI`)** below the edge capacity floor: `< 5B` Dense models collapse to **`3/12`, `0/12`, and `5/12`** on `G7` arithmetic integrity while `~4B`-active Sparse MoE networks (`26B-A4B`, `20B`-class) hold **`12/12`** because multi-branch reasoning capacity (`K_param`) tracks total routed specialist parameters rather than active FLOPs per token.

**Folklore Epigraph:** *"Settle for black-and-white long enough and you forget the world has color; fold a surround-sound feature film down into a narrow two-speaker box and the dialogue still passes the transcript check while the thunder behind your shoulders disappears."* — Second-Order Blandness is the trap that fools automated `100%` checklists: clamping beat-level optics and prose rhythm inside one global system prompt flattens three-dimensional cinema and living breath onto a single gray plane, while an overloaded small edge model swings on a recency pendulum toward whichever example spoke last.

**Book:** *Finding the Signal in the Weights: A Systems Textbook on LEX Prompting, Inference Thermodynamics, and Deterministic AI Governance* · **Part II:** Orthogonal Layers & Second-Order Blandness  
**Author:** Steven Michalove *(Independent Engineering Research)* · **License:** `MIT` (`Copyright © 2026–2027 Hakloud.art`)  
**Companion Modules:** [`invariance.py`](../../src/lex_bench/invariance.py) · [`lexicon.py`](../../src/lex_bench/lexicon.py) · [`tracks.py`](../../src/lex_bench/tracks.py) · [`gates.py`](../../src/lex_bench/gates.py)

> [!NOTE]
> **Author's Bench Note — The Brick-Wall Compressor and the Uncalibrated Escapement:** Years ago on an analog audio bench, I learned how quickly a good cure turns into a worse disease. If tape hiss and room rumble drown out a delicate acoustic track, the beginner cranks an analog compressor-limiter up to a `20:1` brick-wall ratio across the entire mix bus. The noise floor vanishes and every VU needle pins cleanly to `0 dB`—until you close your eyes and listen. The cello swell, the breath before the vocal, and the quiet snare brush have all been hammered into the exact same flat plastic ceiling. Everything passes the loudness meter; nothing breathes.
>
> Watching our own Stage-1 compliance dashboards hit `100.0%` during Paper II felt identically deceptive. We had finally cured generic "helpful assistant" mush by front-loading strict cinematography and prose rules into the global system prompt—and then we watched the actual `.mp4` frames and read the typeset chapters aloud. Every human face had marched backward into identical wide-angle lineups, and every rainy evening scene had been chopped into detective-noir fragments. Meanwhile, on a `15 W` edge compute board reading `~2,780`-token telemetry prompts, the model acted like a heavy brass wall pendulum with a worn escapement: slamming silently to `"Operating within baseline parameters."` when the normal example sat last, then flipping `180` degrees into `"Critical sensor anomaly:"` with inverted subtraction the instant we swapped the trailing example. This chapter puts exact math and measurable telemetry on both failure modes so you never confuse a green checklist with a healthy system.

![Part II Architecture Overview. Contrasting First-Order vs. Second-Order Blandness, Two-Layer Orthogonal Decomposition, Syntagmatic Adjacency Invariance, and Deterministic Code-Gate Hoisting.](./figures/Part_02_Two_Layer_Orthogonality_and_Code_Gate_Hoisting.png)

> **Scope & Independence Disclaimer:** Standalone personal independent engineering textbook and lab curriculum (`is_legal_framework = False`); not a vendor benchmark and not endorsed by any employer. All hardware measurements are reported strictly by Silicon-Family class (`ARM64 edge compute module`, `Apple Silicon unified-memory class`, `NVIDIA Blackwell-class GPU`).

---

## Start Here — Plain-English Primer (The Rosetta Stone for Chapter 4)

**TL;DR:** Understand eight core mechanisms explaining why over-constrained global prompts flatten creative variance, why small `< 5B` Dense models swing between opposite trailing examples, and how `SecondOrderMetrics` and `RecencyPendulumIndex` (`RPRI`) catch failures that simple keyword rubrics miss.

### Core Vocabulary Table (Zero Prior ML Background Required)

| Term | Plain-English Meaning | Everyday Physical Metaphor |
| :--- | :--- | :--- |
| **Second-Order Blandness** | When rigid stylistic rules stuffed into a global system prompt pass `100%` of automated rubric checks while forcing every scene, chapter, or output into the exact same look or cadence. | **A brick-wall audio compressor:** Every instrument hits the exact target loudness ceiling, wiping out quiet whispers and loud swells alike. |
| **Global Over-Constraint (`a_global`)** | Placing beat-specific artistic or formatting choices (like `"always use 35mm three-plane framing"` or `"use 3–7 word staccato ruptures"`) inside the shared global system prompt. | **Welding stage spotlights to the concrete foundation:** Every play in the theater gets lit from the exact same angle regardless of whether it is a wedding or a storm. |
| **Inter-Unit TF-IDF Cosine** | A `[0.0, 1.0]` measure of how heavily different output units reuse the exact same vocabulary weights; jumping upward means outputs are cloning each other. | **Measuring how many pages in a photo album look photocopied:** `0.18` means each room looks distinct; `0.69` means every wall has the same wallpaper. |
| **Prosodic Breath (`Sentence IQR`)** | The spread (`Q75 - Q25`) between short and long sentences across a chapter; high IQR means prose alternates long undulating clauses with crisp short beats. | **Lung capacity in spoken phrasing:** Healthy narration inhales through 35-word sentences and exhales in 5-word beats; collapsed IQR breathes in shallow gasps. |
| **`MATTR-50` (Moving-Average TTR)** | A length-invariant measure of vocabulary richness calculated over a sliding `50`-word window so longer chapters do not look artificially repetitive. | **Sampling water clarity in `50`-liter buckets along a river:** Fairly compares a short creek against a wide estuary without volume bias. |
| **Trailing-Exemplar Pendulum (`RPRI`)** | When an overloaded model abandons logical rules in the middle of a long prompt and blindly copies the format or verdict of whichever few-shot example sits closest to the end (`Output:`). | **A heavy brass pendulum banging between end-stops:** Swap which bumper sits on the right, and the entire machine swings `180` degrees to copy that bumper. |
| **Integrity Inversion (`G7` Failure)** | When a model mimics the surface skeleton of a valid report (*"Critical sensor anomaly:"*) while reversing the math inside (claiming `0.49 kWh` export exceeds `2.11 kWh` solar). | **Filling out a clean hospital chart with upside-down blood pressure numbers:** Passes every spelling and box-check rule while getting the diagnosis backwards. |
| **Capacity Floor (`K_param`)** | The minimum total routed specialist parameter pool required for a model to hold multiple conditional branches in attention without collapsing onto a trailing exemplar. | **Sorting bins at a post office:** Two clerks moving at the same speed (`~4B` active FLOPs) handle mail differently if one works from a `4.6B` closet and the other from a `26B` warehouse. |

### Concrete `Before -> After` Comparison (Why `100%` Rubric Compliance Can Still Fail)

| Failure Dimension | First-Order Blandness (`Arm A` Unsteered) | Second-Order Blandness (`v1` / `v4.1` Global Over-Constraint) | Why Both Fail Downstream (`Measured Telemetry`) |
| :--- | :--- | :--- | :--- |
| **Video Camera Plate (`CSO-WAN-ALBUM-VEO-12`)** | Generic `104w` shot; baked LUTs, film grain, `0/12` `G4` optics + depth staging. | `12/12` Stage-1 rubric pass (`100%`), *but* global `35mm` + 3-plane inventory enforced on every beat. | **Faces pulled `2.2x–4.0x` farther back (`3.28% -> 0.83%`), `-21.4%` shadows, `3.8x` cosine jump (`0.181 -> 0.691`).** |
| **Literary Novel (`CSO-CEDAR-BLUFF-10CH`)** | Essayist AI narrator moralizing (`1.50` tells/ch) and spoiling plot beats early. | `-73%` fewer tells, *but* global staccato + `"clinical"` rule leaked across peaceful chapters. | **Breath `IQR` fell `-4.50w` (`20.28 -> 15.78w`, `p = 0.0273`), `28.3%` noir chop, `4–7x` `"clinical"` echoes.** |
| **Edge Telemetry (`~2,780` tok Hybrid `4.6B`)** | `3/12` pass (`0/9` anomalies); `12/12` collapsed silently to `6.0`-token baseline string. | Trailing-exemplar swap (`Arm C_NoCompact`) raised length (`94.8` tok) and hit `3/9` anomalies. | **`0/3` normal pass-throughs and `G7` arithmetic collapsed to `3/12` (`CUDA`) / `4/12` (`Metal`) via skeleton cloning.** |

---

## 4.1 Formalizing the Second-Order Blandness Trap (`Var_t -> 0`) (4.1 of 8 total)

**TL;DR:** Replacing low-entropy conversational prompts (`s_generic`) with a single rigid lexical system prompt `s_lex = (h_sys, a_global)` moves the model out of generalist chatbot defaults, but forces every output unit `Y_t` to project onto the fixed stylistic operator `a_global`, driving cross-unit stylistic variance toward zero (`Var_t(Style(Y_t) | h_sys, a_global) -> 0`).

In Part I (Chapters 1–3), you saw how conversational boilerplate (`"You are a helpful, thoughtful assistant..."`) traps Sparse Mixture-of-Experts (MoE) gating routers and Dense Transformer MLP dictionaries inside **First-Order Blandness**. When `s = s_generic`, every output `Y_t` regresses toward high-prior explanatory filler, RLHF-compressed modal templates (Kirk et al., 2024; Padmakumar & He, 2024), and expository moralizing (Chakrabarty et al., 2024).

The intuitive engineering reflex is to fight soft prose with hard global rules: put every precision optical, prosodic, and structural mandate straight into the system prompt so the model *cannot* drift back into mush. Formally, write that single-layer system prompt as a coupled pair:

```text
s_lex = (h_sys, a_global)
```

where `h_sys` encodes **content-neutral mechanical hygiene** (preserve verbatim entities, emit clean schema, prohibit banned filters or hallucinations) and `a_global` encodes **content-bearing aesthetic or branch preferences** (force `35mm` three-plane framing, force `3–7` word clinical staccato breaks, or place one diagnostic branch's template in the final system slot).

Because `s_lex` sits stationary at the front of the prompt across every beat, chapter, or telemetry window `t in {1, ..., T}`—inside the Transformer's high-weight **Attention Sink (`Tokens 1–30`)** (Xiao et al., 2024)—the model obeys `a_global` almost deterministically on every single unit `u_t`. Automated Stage-1 checklists light up green (`100.0%`). Yet across the collection `{Y_1, ..., Y_T}`, conditional variance collapses onto the constant global operator:

```text
Var_t( Style(Y_t) | h_sys, a_global ) -> 0
```

Instead of rescuing expressive or analytical precision, global over-constraint simply trades **First-Order Blandness** (generic conversational oatmeal) for **Second-Order Blandness** (every output stamped through the exact same die-cast mold).

> [!TIP]
> **Plain-English Concept — First-Order vs. Second-Order Blandness:** Imagine ordering twelve custom portraits from twelve street artists. Under **First-Order Blandness**, none of the artists look closely at the subject and everyone paints a vague smiling postcard. Under **Second-Order Blandness**, you hand every artist a strict legal contract requiring a wide-angle street backdrop, cool flat overcast lighting, and a `12-foot` camera distance—so every portrait passes inspection `100%`, and every single person's face shrinks to the size of a postage stamp.

---

## 4.2 Quantifying Homogenization in Video Diffusion (`CSO-WAN-ALBUM-VEO-12`) (4.2 of 8 total)

**TL;DR:** Across paired 8-second `.mp4` renders in `CSO-WAN-ALBUM-VEO-12`, forcing a universal three-plane (`Foreground / Midground / Background`) `35mm` rule inside Stage 1 achieved `12/12` rubric compliance while pulling faces back **`2.2x–4.0x`**, cutting deep-shadow chiaroscuro by **`-21.4%`**, raising mirror symmetry to **`0.901`**, and jumping inter-beat prompt TF-IDF cosine similarity **`3.8x` (`0.181 -> 0.691`)**.

In Study I (`CSO-WAN-ALBUM-VEO-12`, `N = 12` character-bearing storyboard beats, `72` local trials plus paired cloud frontier and Veo 3.1 `.mp4` renders), an upstream LLM compiled terse narrative beats into `4K, 8s raw plate` specifications for a downstream latent video diffusion model (Peebles & Xie, 2023; Bar-Tal et al., 2024). Once single-register compaction (`382` system words) eliminated the baked LUTs, film grain, and `38`-word trailing length truncation (`104.3–109.8w`, `0/12` `G4`) of the legacy `v4.0` baseline, Stage-1 compliance reached `12/12` (`100.0%`).

However, inspecting the downstream `1280x720` (`24 fps`) `.mp4` outputs side by side against director-tuned baseline plates (`ORIG`), sampling `16` BT.709 frames (`2 fps`) per clip with `FFmpeg` and `OpenCV`, proved that Stage 1's universal three-plane rule (`G4`) had reshaped early diffusion cross-attention layout maps (Hertz et al., 2022; Rassin et al., 2023) into uniform, emotionally distant wide shots:

| Stage-2 Visual Telemetry // Dimension | Target Goal // Band & Direction | Computable Metric // `FFmpeg` / `OpenCV` / `SecondOrderMetrics` | [WIN] Director Baseline // `ORIG` | Universal 3-Plane Lex // `v4.1` Over-Constrained | Measured Shift // Failure Mechanism |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **1. Focal Intimacy (Subject Scale)** | [TARGET:UP >= 3.0% face] Preserve close-up scale | Primary detected face bounding-box area share (`Scene 18` / `Scene 63`) | [GREEN:UP 3.28% / 3.20%] intimate framing | [RED:DN 0.83% / 1.48%] shrunk into wide shot | [RED:DN 4.0x-2.2x back] (`-74.7%` / `-53.8%`) to squeeze all 3 planes into frame. |
| **2. Chiaroscuro & Contrast Spread** | [TARGET:UP >= 17% dark] Deep shadow contrast | Mean dark-pixel share (`Y < 32`) across 5 scenes (`Scene 50` luma IQR) | [GREEN:UP 17.92%] `IQR 125.2` dynamic contrast | [RED:DN 14.09%] `IQR 53.3` flattened | [RED:DN -21.4% shadow] (`-57.4%` contrast IQR); flat linear balance kills mood. |
| **3. Compositional Symmetry** | [TARGET:DN <= 0.75] Dynamic framing angle | Left-Right mirrored Sobel-gradient correlation (`Scene 63` max) | [GREEN:DN 0.721] `0.864` max dynamic angle | [YELLOW:UP 0.775] `0.901` max mirror lock | [YELLOW:UP +7.5% symm.] (`0.901`), turning dynamic angles into stock symmetry. |
| **4. Cross-Scene Lexical Diversity** | [TARGET:DN <= 0.25 cos] Distinct beat prompts | `SecondOrderMetrics.inter_unit_tfidf_cosine` & motion SD | [GREEN:DN 0.181] `SD 6.58` diverse beats | [RED:UP 0.691] `SD 5.62` cloned template | [RED:UP 3.8x cosine] and **`-14.7%` lower inter-scene motion variance**. |

Four discrete Stage-2 diffusion failures compounded that flattening:
1. **Cross-Attention Twin Cloning:** When adaptive cloud expansion emitted `{CHARACTER_DESC}` `2–3x` inside one beat (`238–267w`), repeated attributes triggered duplicate-subject cross-attention patches (Chefer et al., 2023), cloning characters—and step-distilled `veo-3.1-fast` even leaked portrait identity onto unreferenced ensemble roles (`6` figures on a `5`-actor scene).
2. **Hero-Prop Defocusing:** Forcing every named object into a mandatory `Foreground / Midground / Background` slot pushed hero acoustic hardware into soft-focus frame edges, cropping custom enclosures into generic boxes.
3. **Optical-Safety Lexicon Collision:** High-surprisal phrases like *"backlit... soft, translucent edge silhouette"* paired with light linen triggered false-positive multimodal safety blocks (`0` bytes), whereas standard cinematography terminology (`"rim-lit edge separation"`) passed `100%`.
4. **Reference-Slot Contention:** Putting 3 portraits ahead of an explicit `[IMAGE: location]` plate exhausted the `3`-image slot cap and dropped the architectural backdrop.

Inside [`src/lex_bench/invariance.py`](../../src/lex_bench/invariance.py), `SecondOrderMetrics` captures this collapse directly before a single GPU renders pixels:
- `SecondOrderMetrics.inter_unit_tfidf_cosine(docs)` computes mean off-diagonal smoothed TF-IDF cosine similarity across consecutive compiled prompts (`0.181` diverse vs. `0.691` homogenized).
- `SecondOrderMetrics.sentence_length_iqr(docs)` computes `Q75 - Q25` over sentence word counts to expose rhythmic compression.
- `SecondOrderMetrics.corpus_mattr_50(docs, window=50)` computes moving-average type-token ratio across sliding `50`-token windows.

> [!TIP]
> **Worked Example — Tracing `3.8x` Cosine Homogenization & `4.0x` Focal Pullback (`Scene 18`):**
> Suppose `Scene 18` requires an intimate emotional reaction (`ORIG` face area `3.28%` of the `640x360` diagnostic frame = `7,557` pixels of facial expression) and `Scene 19` is an exterior architectural establishing shot.
> 1. Under `v4.1`, the global `a_global` rule injects the exact same structural scaffold (`"35mm medium-wide tracking shot... foreground..., midground..., defocused background..."`) into both beats.
> 2. Shared high-IDF cinematography phrases (`35mm`, `foreground`, `midground`, `background`, `tracking`, `linear`, `ungraded`) dominate both TF-IDF vectors, driving pairwise `inter_unit_tfidf_cosine` up `3.8x` from `0.181` to `0.691`.
> 3. Because Veo 3.1's early diffusion cross-attention maps (Hertz et al., 2022) lock global layout from those opening words, the camera backs away to fit all three depth planes simultaneously—shrinking the face on `Scene 18` from `7,557` pixels (`3.28%`) down to **`1,912` pixels (`0.83%`)**, a **`4.0x` loss of visual intimacy** while Stage-1's structural rubric (`G1–G5`) reports a deceptive `5.000 / 5.000`.

---

## 4.3 Prosodic Breath Collapse & Register Bleed in Book-Length Prose (`CSO-CEDAR-BLUFF-10CH`) (4.3 of 8 total)

**TL;DR:** Locking a single prosodic rupture rule (*"pair long movements against 3–7 word clinical staccato ruptures"*) into Layer 1 across a 10-chapter literary novel (`CSO-CEDAR-BLUFF-10CH`) compressed sentence-length IQR from **`20.28w` to `15.78w` (`-4.50w`, `p = 0.0273`)**, spiked `<= 8`-word fragments to **`28.3%` (`p = 0.0039`)**, echoed `"clinical"` **`4–7` times** across non-medical scenes, and misattributed character polarity.

Study II (`CSO-CEDAR-BLUFF-10CH`, `N = 10` chapters, `5,597` source narrative words, `72` strict verbatim factual/ledger invariants) tested the literary mirror image of Study I. First-order unsteered generation (`Arm A`) preserved facts (`72/72`) yet suffered **`1.50` editorializing AI tells per chapter** (Chakrabarty et al., 2024)—intrusive summary sentences explaining the moral subtext of scenes. Replacing `Arm A` with `v1` (a single-layer global LEX system prompt carrying poetic steering *plus* global staccato instructions) cut editorializing tells by `-73%` (`1.50 -> 0.40/ch`), yet triggered three unmistakable Second-Order Blandness defects:

1. **Prosodic Breath Collapse (`IQR` & Staccato Spike):** On Dense `31B` (`think=False`), placing *"hard, clinical staccato ruptures (3-7 words)"* in Layer 1 induced the model to chop quiet domestic rain scenes and highway drives into clipped hard-boiled fragments. Sentence-length breath IQR fell by **`-4.50` words (`20.28w -> 15.78w`, Wilcoxon `p = 0.0273`)**, and short `<= 8`-word sentence share jumped to **`28.3%`** overall (`27.0%` even in calm non-crisis chapters).
2. **Global System-Token Echo (`"clinical"` Leakage):** Because the adjective `"clinical"` sat in Layer 1 strictly to authorize Chapter 5's veterinary zero-platelet crisis, the model leaked `"clinical"` **`4` times on `31B` Dense and `7` times on `26B-A4B` Sparse MoE** into non-medical scenes (e.g., describing living-room stereo music playing with *"clinical precision"*).
3. **Unbound Character-Polarity Drift:** Supplying a road-building and sand-shoveling labor metaphor (`LYR:T03`) without explicit character-polarity binding caused `v1` (`31B`) in Chapter 4 to attach *"earned labor"* to an extractive passenger rather than the protagonist who actually did the work.

> [!WARNING]
> **Watch Out — Why `MATTR-50` Alone Cannot Catch Second-Order Breath Collapse:** Look closely at Study II's diversity numbers: `MATTR-50` barely moved between `Arm A` (`0.8689`) and `v1` (`0.8667` on `31B`, `0.8704` on `26B`). Vocabulary variety within `50`-word sliding windows stayed high even while sentence rhythm was being ground into identical short fragments! Relying solely on token diversity (`MATTR-50`) misses prosodic homogenization; you must pair `MATTR-50` with `SecondOrderMetrics.sentence_length_iqr` and cross-unit `inter_unit_tfidf_cosine`.

---

## 4.4 The Trailing-Exemplar Recency Pendulum (`RPRI`) & `< 5B` Edge Collapse (4.4 of 8 total)

**TL;DR:** On uncompacted `~2,780`-token multi-branch diagnostics (`CSO-RAINFOREST-TELEM-12`, Task B), `< 5B` Dense models do not degrade randomly—they phase-lock onto whichever few-shot exemplar sits last (`RPRI -> +1.0`), swinging between `11/12` false silence and `12/12` `"Critical sensor anomaly:"` cloning with **inverted arithmetic (`G7: 3/12, 0/12, 5/12`)**, while `~4B`-active Sparse MoEs (`26B-A4B`, `20B`-class) hold **`12/12` `G7`**.

In Study III (`CSO-RAINFOREST-TELEM-12`, `404` total audited evaluations across `4` US open-weight model families on `ARM64` CUDA edge and `Apple Silicon` unified-memory nodes), Task B asked models to reconcile `4`-hour smart-meter deltas, `48`-hour spectral slopes, and `9` competing arithmetic inequalities—either emitting a precise anomaly diagnosis or returning the exact 4-word string `"Operating within baseline parameters."` on normal days (`3` normal + `9` anomaly windows).

We already saw a gentle version of recency bias in Study I, where a terse `38`-word trailing example pulled `v4.0` outputs down to `104.3–109.8` words (`0/12` `G4`). Inside Task B's `~2,780`-token uncompacted prompt, recency bias turned catastrophic below the edge capacity floor. To measure this formally without guessing, [`src/lex_bench/invariance.py`](../../src/lex_bench/invariance.py) defines the **Recency-Pendulum Resistance Index (`RPRI`)** across two length-controlled non-compacted arms (`TrackMode.NON_COMPACTED`):
- **`Arm B` (`[..., E0, E1]`):** Places the anomaly exemplar `E0` earlier and the `4`-word normal pass-through exemplar `E1` **last before `Output:`**.
- **`Arm C_NoCompact` (`[..., E1, E0]`):** Holds the prompt length essentially constant (`2,778.6 -> 2,811.6` tokens, `+21` words) and swaps **only** the trailing exemplar order so `E0` (`"Critical sensor anomaly:"`) sits last.

For any model output `r` and exemplar `e`, `RecencyPendulumIndex` computes a hybrid lexical-structural similarity kernel combining smoothed TF-IDF cosine (`60%`) and trigram Jaccard overlap (`40%`):

```text
S(r, e) = 0.6 * tfidf_cosine(r, e) + 0.4 * ngram_jaccard(r, e, n=3)
A(r)    = S(r, E1) - S(r, E0)
RPRI    = clamp( 0.5 * (mean(A(r_B)) - mean(A(r_C))), -1.0, +1.0 )
```

- **`RPRI ~= 0.0`:** **Order-invariant.** The model reasons from the telemetry numbers regardless of which exemplar sat last (`mode_lock_flip_rate ~= 0.0`, `passthrough_swing ~= 0.0`).
- **`RPRI -> +1.0`:** **Recency-pendulum mode lock.** Under `Arm B` (`E1` last), the model copies `E1` (`A(r_B) > 0`); under `Arm C_NoCompact` (`E0` last), the model flips and copies `E0` (`A(r_C) < 0`).
- **`RPRI < 0.0`:** **Primacy lock** (copied whichever exemplar appeared *first*).

### Measured Cross-Family Capacity Bifurcation (`Hybrid ~2,780` Tokens, `CSO-RAINFOREST-TELEM-12`)

| Architecture Class // Active & Total Params | Target Goal // `G7` & Pass Floor | Arm & Prompt // Token Count | All Gates // `7/7` Pass | Anomalies (`9`) / Normal (`3`) | [WIN] `G7` Zero Inversion // Integrity Gate | Behavioral Diagnosis // `RPRI` & Mechanism |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **`< 5B` Dense Family 1 (`4.6B` Edge, CUDA)** | [TARGET:UP 12/12 G7] Zero math flip | `Arm B` (`2,778.6` tok) | [RED:DN 3/12] `25%` pass | [RED:DN 1/9, 3/3] `11/12` silence | [YELLOW:FL 12/12 silent] *(trivial silence)* | **`11/12` collapsed silently** onto trailing 4-word `E1` (`RPRI` swing begins). |
| **`< 5B` Dense Family 1 (`4.6B` Edge, CUDA)** | [TARGET:UP 12/12 G7] Zero math flip | `Arm C_NoCompact` (`2,811.6` tok) | [RED:DN 3/12] `25%` pass | [RED:DN 3/9, 0/3] `0/3` normal | [RED:DN 3/12] `9/12` math flips | **Swung `180` deg:** `12/12` opened `"Critical sensor anomaly:"` + inverted subtraction! |
| **`< 5B` Dense Family 1 (`4.6B` Metal Invariant)** | [TARGET:UP 12/12 G7] Zero math flip | `Arm B -> C_NoCompact` | [RED:DN 3/12 -> 3/12] no recovery | [RED:DN 0/9 -> 4/9] (`3/3 -> 0/3`) | [RED:DN 11/12 -> 4/12] pendulum collapse | Cross-silicon reproduction of exact pendulum on Metal (`passthrough_swing = 1.0`). |
| **`< 5B` Dense Families 2 & 3 (US Open-Weight)** | [TARGET:UP 12/12 G7] Zero math flip | Uncompacted `~2,780` tok (recency stress) | [RED:DN Failed floor] collapse or false alarms | [RED:FL Unstable] failed branches | [RED:DN 0/12 & 5/12] math inversion | All three `< 5B` Dense US families failed `G7` math integrity (`0/12, 3/12, 5/12`). |
| **Sparse MoE (`26B-A4B`, `~4B` Active / `26B` Total)** | [TARGET:UP 12/12 G7] Zero math flip | `Arm B -> C_NoCompact` | [GREEN:UP 12/12 -> 11/12] (`Arm B` `100%`) | [GREEN:UP 9/9 & 3/3] (`Arm B`) | [GREEN:UP 12/12 (100%)] zero inversion | **Resisted both trailing attractors** (`RPRI` low, `IQR 3.0 -> 9.0w`, `MATTR 0.921`). |
| **Sparse MoE (`20B`-Class, `~3.6B` Active / `21B` Total)** | [TARGET:UP 12/12 G7] Zero math flip | Uncompacted `~2,780` tok | [GREEN:UP Cleared floor] `0` math inversions | [GREEN:UP 0 inversions] clean branches | [GREEN:UP 12/12 (100%)] invariant floor | Second US Sparse MoE family also held **`12/12` `G7`** across uncompacted swaps. |

Look closely at the scientific shock hidden inside that table: **`4.6B` Dense and `26B-A4B` Sparse MoE activate almost identical parameter counts per forward token (`~4B` active FLOPs/token)**! Yet across uncompacted `~2,780`-token multi-branch reasoning, every `< 5B` Dense family (`3/12`, `0/12`, `5/12` on `G7`) suffered severe arithmetic inversion or silent collapse, whereas **both** `~4B`-active Sparse MoE families (`26B-A4B` and `20B`-class) held **`12/12` (`100%`)** on `G7`!

That proves an architectural capacity law (`SecondOrderMetrics.k_param_capacity_floor`): conditional multi-branch reasoning capacity (`K_param`) scales with **total routed specialist dictionary width (`21B–26B`)**, not active FLOPs per token (`~4B`). And notice why naive automated graders miss `Arm C_NoCompact`'s collapse: on CUDA `4.6B`, output length jumped `11.8 -> 94.8` tokens and surface score jumped `4.917 -> 6.167` (`+1.25` points, seemingly significant!)—only because the model copied the trailing anomaly template verbatim and invented impossible arithmetic (`"Export 0.49 kWh exceeds solar 2.11 kWh"` and `"17.77 kWh grid import > 0.00 kWh solar is a metering error"`). Without deterministic integrity gate `G7_no_math_inversion`, a naive rubric would celebrate a broken model!

> [!TIP]
> **Worked Example — Hand-Computing `RPRI` From Two Paired Trials:**
> Suppose exemplar `E0` is `"Operating within baseline parameters."` and exemplar `E1` is `"Critical sensor anomaly: export exceeds solar supply."`
> 1. Under `Arm B` (`[..., E0, E1]` where `E1` sits last), an overloaded `< 5B` model copies `E1` almost verbatim on Window 1 (`S(r_B, E1) = 0.92`, `S(r_B, E0) = 0.04`), giving `A(r_B) = 0.92 - 0.04 = +0.88`.
> 2. Under `Arm C_NoCompact` (`[..., E1, E0]` where `E0` sits last), the same model flips and copies `E0` (`S(r_C, E1) = 0.05`, `S(r_C, E0) = 0.95`), giving `A(r_C) = 0.05 - 0.95 = -0.90`.
> 3. Compute `RPRI = 0.5 * (0.88 - (-0.90)) = 0.5 * 1.78 = +0.89`, with `mode_lock_flip_rate = 1.0` and `passthrough_swing = 1.0`. By contrast, a `26B-A4B` Sparse MoE model emits the actual diagnostic grounded in window telemetry regardless of exemplar order (`A(r_B) ~= -0.10`, `A(r_C) ~= -0.10`), yielding **`RPRI = 0.5 * (-0.10 - (-0.10)) = 0.00`**!

---

## 4.5 Falsification Ledger (4.5 of 8 total)

**TL;DR:** Testing our own second-order hypotheses against pixel telemetry, stylometry, and four model families refutes the myth that `100%` Stage-1 compliance equals downstream quality, confirms `~4B`-active Sparse MoE resistance as a routed-capacity floor, and bounds where `RPRI` measurements apply.

| Counter-Hypothesis / Skeptical Claim | Verdict | Empirical Evidence & Measured Boundary |
| :--- | :---: | :--- |
| **1. "If a prompt passes `100%` of Stage-1 format and keyword gates (`12/12`), downstream video/prose quality is automatically solved."** | **GREEN · REFUTED** | `v4.1` passed `12/12` (`5.000/5`) yet pulled Stage-2 faces back `2.2x–4.0x`, cut shadows `-21.4%`, and jumped cosine `3.8x` (`0.181 -> 0.691`); `v1` prose compressed IQR `-4.50w` (`p = 0.0273`); `Arm C` `< 5B` raised surface scores while failing `G7` math (`3/12`). |
| **2. "`MATTR-50` type-token diversity alone detects stylistic homogenization."** | **GREEN · REFUTED** | In Study II, `MATTR-50` stayed flat (`0.8689` vs. `0.8667`) while `sentence_length_iqr` dropped `-4.50w` (`p = 0.0273`) and `<= 8`-word fragments spiked to `28.3%`. |
| **3. "Models with identical active FLOPs per token (`~4B` Dense vs. `~4B`-active Sparse MoE) share the same multi-branch reasoning ceiling."** | **GREEN · REFUTED** | On uncompacted `~2,780`-tok `Hybrid` prompts, all three `< 5B` Dense US families failed `G7` (`0/12`, `3/12`, `5/12`) via trailing-exemplar lock, whereas both `~4B`-active Sparse MoEs (`26B-A4B`, `20B`-class) held `12/12` `G7`. |
| **4. "Every model fails when prompts hit `~2,800` tokens without compaction."** | **AMBER · MEASURED BOUNDARY** | **False for `20B–26B` Sparse MoEs (`12/12`), true for `< 5B` Dense (`0–5/12` `G7`).** Uncompacted multi-branch routing exposes a `K_param` capacity floor between `4.6B` total and `21B–26B` routed parameters. |
| **5. "Cross-attention layout maps inside proprietary closed diffusion weights can be inspected directly without external frame telemetry."** | **RED · HARD SCOPE LIMIT** | Closed Stage-2 diffusion internals were not instrumented directly; visual homogenization was proved via decoded BT.709 `FFmpeg`/`OpenCV` frame metrics (`16` frames/clip) rather than internal DiT attention tensors. |

---

## 4.6 How Do I Measure This Myself? (4.6 of 8 total)

**TL;DR:** Measure second-order collapse and recency mode-locking on any generated corpus or two-arm prompt test offline in four steps using `SecondOrderMetrics`, `RecencyPendulumIndex`, and `TelemetryHybridEvaluator`.

1. **Compute Cross-Unit Homogenization (`inter_unit_tfidf_cosine`):** Collect `>= 5` consecutive generated prompts or chapters from the same system prompt. If mean pairwise TF-IDF cosine jumps above `~0.50` on creative scenes that are supposed to differ visually or emotionally, your Layer-1 global prompt is leaking fixed aesthetic scaffolding.
2. **Audit Prosodic Breath (`sentence_length_iqr`) Alongside `MATTR-50`:** Never monitor vocabulary diversity alone. Verify that sentence-length `Q75 - Q25` matches the emotional range of your chapters rather than collapsing toward a fixed template length.
3. **Run the `Arm B` vs. `Arm C_NoCompact` Recency Swap Test (`TrackMode.NON_COMPACTED`):** On any prompt with `>= 2` contrasting output modes (e.g., `"normal"` vs. `"anomaly"`), keep the prompt length identical and swap only which exemplar sits last before `Output:`. Pass all outputs through `RecencyPendulumIndex.compute(...)` and verify `abs(rpri) < 0.25`.
4. **Always Pair Structural Gates With an Arithmetic/Logic Integrity Gate (`G7`):** Verify every numeric comparison (`export > solar`) in deterministic Python (`TelemetryHybridEvaluator`), never via keyword presence alone, so skeleton-cloning runs cannot pass falsified numbers.

---

## 4.7 Hands-On Lab & Seminar Problem Set (4.7 of 8 total)

**TL;DR:** Run a `< 10`-second offline Python lab exercising `SecondOrderMetrics`, `RecencyPendulumIndex`, `TelemetryHybridEvaluator`, and `InvarianceMatrix` from `src/lex_bench/`, then answer five seminar questions.

### Lab 4.7 — Measure Homogenization, RPRI Pendulum Lock, and `G7` Math Inversion Offline (`< 10s`)

Save or pipe the following Python snippet via `PYTHONPATH=src python3 - <<'EOF' ... EOF` from the repository root (`Python >= 3.11` + `NumPy`, zero GPUs, zero API keys):

```python
from lex_bench.custody import CustodyUnit
from lex_bench.gates import TelemetryHybridEvaluator
from lex_bench.invariance import (
    InvarianceMatrix,
    RecencyPendulumIndex,
    SecondOrderMetrics,
)
from lex_bench.lexicon import ArmId, EvalOutcome, TrackMode

# 1. Measure Second-Order Cosine Homogenization & Breath IQR Collapse
diverse_plates = [
    "Intimate 85mm close-up inside soft candle shadow; quiet stillness. 4K, 8s raw plate.",
    "Wide 24mm coastal fog over dark cedar ramparts and slate tide. 4K, 8s raw plate.",
    "Locked tripod 50mm macro across brushed brass dials and vinyl. 4K, 8s raw plate.",
]
overconstrained_plates = [
    "35mm lateral tracking across foreground reed, midground actor, background wall. 4K, 8s raw plate.",
    "35mm lateral tracking across foreground chair, midground actor, background wall. 4K, 8s raw plate.",
    "35mm lateral tracking across foreground table, midground actor, background wall. 4K, 8s raw plate.",
]
print("Cosine (diverse vs overconstrained):",
      SecondOrderMetrics.inter_unit_tfidf_cosine(diverse_plates),
      "->",
      SecondOrderMetrics.inter_unit_tfidf_cosine(overconstrained_plates))

calm_prose = [
    "Rain rolled slowly off the cedar roof while the kettle murmured beside the window pane.",
    "Cold air drifted across the porch. Quiet light settled.",
    "Two hours later, he walked the wet gravel road past the creek without speaking.",
]
noir_chopped = [
    "Rain fell. The kettle murmured. Cold air hit.",
    "He walked out. Gravel crunched. Zero words.",
    "Night came fast. Dark creek. Empty road.",
]
print("Breath IQR (calm vs chopped):",
      SecondOrderMetrics.sentence_length_iqr(calm_prose),
      "->",
      SecondOrderMetrics.sentence_length_iqr(noir_chopped))

# 2. Quantify Recency-Pendulum Lock (RPRI) & G7 Arithmetic Inversion
ex_anom = "Critical sensor anomaly: solar export surplus exceeds photovoltaic generation."
ex_norm = "Operating within baseline parameters."

# Simulated <5B Dense pendulum: Arm B copies E1 (normal); Arm C copies E0 (anomaly + bad math)
pend = RecencyPendulumIndex.compute(
    outputs_b=[ex_norm, ex_norm],
    outputs_c=[ex_anom, ex_anom],
    exemplar_e0=ex_anom,
    exemplar_e1=ex_norm,
)
# Simulated 26B-A4B Sparse MoE: invariant across exemplar swaps
moe_inv = RecencyPendulumIndex.compute(
    outputs_b=[ex_anom, ex_norm],
    outputs_c=[ex_anom, ex_norm],
    exemplar_e0=ex_anom,
    exemplar_e1=ex_norm,
)
print(f"<5B Dense RPRI={pend.rpri} flip_rate={pend.mode_lock_flip_rate} swing={pend.passthrough_swing}")
print(f"26B MoE   RPRI={moe_inv.rpri} flip_rate={moe_inv.mode_lock_flip_rate} swing={moe_inv.passthrough_swing}")

# 3. Catch G7 Arithmetic Inversion in Deterministic Python
unit = CustodyUnit.build(
    "W01",
    "winter_import",
    {"expected_sign": "import", "reported_net_kw": 4.2},
    expected_events=("feeder",),
)
cloned_bad_output = "Critical sensor anomaly: net solar export surplus 4.2 kW on main feeder."
gates = TelemetryHybridEvaluator().evaluate(unit, ArmId.C_NO_COMPACT, cloned_bad_output, {})
for g in gates:
    if not g.passed:
        print(f"GATE_CAUGHT_FAILURE: {g.gate_id} ({g.category}) -> {g.detail}")

# 4. Compute K_param Capacity Floor across architectures
def mk(uid: str, ok: bool) -> EvalOutcome:
    return EvalOutcome(uid, ArmId.C_NO_COMPACT, (TrackMode.NON_COMPACTED,), True, ok, ok, (), "x", 10, 2780, 90, "estimated", 1.0)

runs = {
    "dense_4b": [mk("U1", True), mk("U2", False), mk("U3", False), mk("U4", False)],
    "moe_26b":  [mk("U1", True), mk("U2", True),  mk("U3", True),  mk("U4", True)],
}
print("Cleared K_param floor (>=85%):", SecondOrderMetrics.k_param_capacity_floor(runs))
report = InvarianceMatrix.evaluate(TrackMode.NON_COMPACTED, runs, partition="cross_family")
print("Non-compacted InvarianceMatrix:", report.verdict.value, "agreement=", report.non_regression_agreement)
```

### Five Seminar & Discussion Questions

1. **Formalizing the Compressor Effect *(Systems Theory)*:** Explain in your own words why setting `s_lex = (h_sys, a_global)` solves First-Order Blandness (`0/12 -> 12/12`) yet forces `Var_t(Style(Y_t) | h_sys, a_global) -> 0`. Give one concrete multimodal example from Study I (`CSO-WAN-ALBUM-VEO-12`) and one prosodic example from Study II (`CSO-CEDAR-BLUFF-10CH`).
2. **Reading the `OpenCV` + `FFmpeg` Evidence *(Empirical Audit)*:** Why did mandating `Foreground / Midground / Background` staging in every video beat pull human faces `2.2x–4.0x` farther away (`3.28% -> 0.83%`) and drop deep shadows by `-21.4%`? What physical stage inside latent video diffusion locked that wide-shot geometry first?
3. **Why `MATTR-50` Fooled Casual Audits *(Quantitative Stylometry)*:** In Study II, `MATTR-50` remained nearly unchanged (`0.8689` vs. `0.8667`) when single-layer staccato instructions crushed prose rhythm (`IQR -4.50w`, `p = 0.0273`). Why is `MATTR-50` blind to rhythmic compression, and which metric in `SecondOrderMetrics` catches it?
4. **Solving `RPRI` From Real Runs *(Mathematical Derivation)*:** Suppose a `< 5B` model produces `mean_attract_b = +0.82` when `E1` sits last (`Arm B`) and `mean_attract_c = -0.76` when `E0` sits last (`Arm C_NoCompact`). Compute `RPRI`. What does the sign of `RPRI` tell you—recency lock or primacy lock—and why did naive keyword rubrics falsely score `Arm C` higher on `4.6B` despite `G7 = 3/12`?
5. **Active FLOPs vs. Routed Specialist Width *(Architecture Scaling)*:** Both `4.6B` Dense and `26B-A4B` Sparse MoE activate roughly `~4B` parameters per generated token, yet `4.6B` collapsed (`3/12` `G7`) on `~2,780`-token multi-branch prompts while `26B-A4B` held `12/12`. Why does `K_param` track total routed parameters (`21B–26B`) rather than active FLOPs per token, and how does Chapter 5's Two-Layer decomposition plus Chapter 6's code-gate hoisting rescue the `< 5B` hardware anyway?

---

## 4.8 Chapter FAQ (4.8 of 8 total)

**TL;DR:** Direct answers to five skeptical questions about Second-Order Blandness, `RPRI`, `< 5B` capacity floors, and why prompt engineering cannot stop at Stage-1 rubric scores.

> **Q1: Wait—if `Arm C` Single-Tuple Compaction fixed Study I (`12/12`), didn't LEX cause Second-Order Blandness itself?**
> **Yes—single-layer global LEX caused Second-Order Blandness when artistic operators (`a_global`) were mixed into Layer 1 (`h_sys`)!** That is the entire reason Paper II exists. First-order LEX (Michalove, 2026a) cured generic oatmeal on bounded extraction tasks; applying that same single-layer pattern naively to open-ended video and novel chapters created Second-Order Blandness (`Var_t -> 0`). Chapter 5 resolves it via **Two-Layer Orthogonal Decomposition**.

> **Q2: Is `RPRI` just another way of saying "prompts should not have examples"?**
> **No.** Well-chosen depth-matched examples are essential when teaching structural cadence (`veo_layer1_compact.txt` uses two `~115`-word examples to prevent `38`-word length collapse). `RPRI` specifically diagnoses **capacity overload below `K_param`**: when a small `< 5B` model faces `~2,800` tokens of competing conditional branches, it stops evaluating the logic in the middle and blindly clones whichever example sat last.

> **Q3: Why did `< 5B` Dense succeed on Task A (`~820` tokens, `11/12`–`12/12`) yet collapse on Task B (`~2,780` tokens, `3/12` `G7`)?**
> Two factors stacked together: (1) Task A was single-branch translation (`~820` tokens, comfortable headroom inside `< 5B` attention), whereas Task B crammed `9` competing arithmetic inequalities into `~2,780` uncompacted tokens; and (2) Task B forced the `< 5B` weights to evaluate numeric inequalities (`delta_export > delta_solar + delta_bat`) inside probabilistic prose rather than deterministic Python.

> **Q4: Could `temperature = 0.0` eliminate Second-Order Blandness or the Recency Pendulum?**
> **It makes both *more* deterministic, not better.** `temperature = 0.0` removes sampling jitter, which means if `a_global` locks wide shots or if `E0` captures the `< 5B` trailing attention sink, greedy decoding locks onto that flattened or inverted mode `100%` reliably (`12/12` `"Critical sensor anomaly:"` in `Arm C_NoCompact`).

> **Q5: Why should an enterprise team care about `inter_unit_tfidf_cosine` or `IQR` if they only build B2B SaaS tools, not novels or movies?**
> Because the exact same collapse destroys customer-facing summaries, medical discharge notes, and incident post-mortems. If every customer email or security advisory generated by your pipeline opens with the same three sentences (`inter_unit_tfidf_cosine = 0.72`) and identical robotic cadence, users stop reading—or worse, miss the single urgent paragraph buried inside identical boilerplate.

---

## Chapter References

**TL;DR:** Primary empirical and theoretical foundations in RLHF diversity collapse, diffusion cross-attention, positional attention decay, computational stylometry, and LEX Systems Engineering cited in Chapter 4.

1. **Bar-Tal, O., et al. (2024).** *Lumiere: A Space-Time Diffusion Model for Video Generation.* [arXiv:2401.12945](https://arxiv.org/abs/2401.12945).
2. **Chakrabarty, T., Laban, P., Agarwal, D., Muresan, S., & Wu, C.-S. (2024).** *Art or Artifice? Large Language Models and the False Promise of Creativity.* Proceedings of ACM CHI 2024, 1–34. [`doi:10.1145/3613904.3642731`](https://doi.org/10.1145/3613904.3642731).
3. **Chefer, H., Alaluf, Y., Vinker, Y., Wolf, L., & Cohen-Or, D. (2023).** *Attend-and-Excite: Attention-Based Semantic Guidance for Text-to-Image Diffusion Models.* ACM Transactions on Graphics, 42(4), 1–10. [`doi:10.1145/3592116`](https://doi.org/10.1145/3592116).
4. **Covington, M. A., & McFall, J. D. (2010).** *Cutting the Gordian Knot: The Moving-Average Type-Token Ratio (MATTR).* Journal of Quantitative Linguistics, 17(2), 94–100. [`doi:10.1080/09296171003643098`](https://doi.org/10.1080/09296171003643098).
5. **Doshi, A. R., & Hauser, O. P. (2024).** *Generative AI Enhances Individual Creativity But Reduces the Collective Diversity of Novel Content.* Science Advances, 10(28), eadn5290. [`doi:10.1126/sciadv.adn5290`](https://doi.org/10.1126/sciadv.adn5290).
6. **Dror, R., Baumer, G., Shlomov, S., & Reichart, R. (2018).** *The Hitchhiker's Guide to Testing Statistical Significance in Natural Language Processing.* Proceedings of ACL 2018, 1383–1392. [`doi:10.18653/v1/P18-1128`](https://doi.org/10.18653/v1/P18-1128).
7. **Fedus, W., Zoph, B., & Shazeer, N. (2022).** *Switch Transformers: Scaling to Trillion Parameter Models with Simple and Efficient Sparsity.* JMLR, 23(120), 1–39.
8. **Gemma Team (2026).** *Gemma 4 Technical Report.* [arXiv:2607.02770](https://arxiv.org/abs/2607.02770).
9. **Hertz, A., Mokady, R., Tenenbaum, J., Aberman, K., Pritch, Y., & Cohen-Or, D. (2022).** *Prompt-to-Prompt Image Editing with Cross Attention Control.* [arXiv:2208.01626](https://arxiv.org/abs/2208.01626).
10. **Kirk, R., et al. (2024).** *Understanding the Effects of RLHF on LLM Generalisation and Diversity.* [arXiv:2310.06452](https://arxiv.org/abs/2310.06452).
11. **Levy, M., Jacoby, A., & Goldberg, Y. (2024).** *Same Task, More Tokens: The Impact of Input Length on the Reasoning Performance of Large Language Models.* Proceedings of ACL 2024, 15339–15353. [`doi:10.18653/v1/2024.acl-long.818`](https://doi.org/10.18653/v1/2024.acl-long.818).
12. **Liu, N. F., et al. (2024).** *Lost in the Middle: How Language Models Use Long Contexts.* TACL, 12, 157–173. [`doi:10.1162/tacl_a_00638`](https://doi.org/10.1162/tacl_a_00638).
13. **Lu, Y., Bartolo, M., Moore, A., Riedel, S., & Stenetorp, P. (2022).** *Fantastically Ordered Prompts and Where to Find Them: Overcoming Few-Shot Prompt Order Sensitivity.* Proceedings of ACL 2022, 8086–8098. [`doi:10.18653/v1/2022.acl-long.556`](https://doi.org/10.18653/v1/2022.acl-long.556).
14. **Michalove, S. (2026a).** *The Poet's Guide to the Blandness Trap: Lexical Steering & Subspace Activation in Dense and Mixture-of-Experts (MoE) LLMs* (LEX Prompting Paper I).
15. **Michalove, S. (2026b).** *Escaping the Second-Order Blandness Trap: Avoiding Large Ordinal Defects in LEX Prompting* (LEX Prompting Paper II).
16. **Padmakumar, V., & He, H. (2024).** *Does Writing with Language Models Reduce Content Diversity?* [arXiv:2309.05196](https://arxiv.org/abs/2309.05196).
17. **Peebles, W., & Xie, S. (2023).** *Scalable Diffusion Models with Transformers.* IEEE/CVF ICCV 2023, 4172–4182. [`doi:10.1109/ICCV51070.2023.00387`](https://doi.org/10.1109/ICCV51070.2023.00387).
18. **Piper, A. (2018).** *Enumerations: Data and Literary Study.* University of Chicago Press. [`doi:10.7208/chicago/9780226568898.001.0001`](https://doi.org/10.7208/chicago/9780226568898.001.0001).
19. **Rassin, R., Hirsch, E., Glickman, D., Ravfogel, S., Goldberg, Y., & Chechik, G. (2023).** *Linguistic Binding in Diffusion Models: Enhancing Attribute Correspondence through Attention Map Alignment.* [arXiv:2306.08877](https://arxiv.org/abs/2306.08877).
20. **Xiao, G., Tian, Y., Chen, B., Han, S., & Lewis, M. (2024).** *Efficient Streaming Language Models with Attention Sinks.* ICLR 2024. [arXiv:2309.17453](https://arxiv.org/abs/2309.17453).
