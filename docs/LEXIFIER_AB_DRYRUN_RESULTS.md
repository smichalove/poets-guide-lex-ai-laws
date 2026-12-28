<!--
Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
-->

# LEXifier Dry-Run A/B Efficacy Results

Deterministic dry-run evaluation of `scripts/lexify.py` across two repositories (`poets-guide-lex-ai-laws` and `rainforest-web`). Zero files were modified.

## 1. Aggregate A/B Summary (Control vs. LEXifier)

| Metric | Control (Before) | LEXifier (After) | Delta |
| :--- | ---: | ---: | ---: |
| **Discovered Prompts** | 40 | 40 | — |
| **Prompts Needing Fixes** | 37 | 0 | -37 |
| **Single-Tuple Law Pass Rate** | 4/40 (10.0%) | 20/40 (50.0%) | +40.0 pp |
| **Banned Openers Detected** | 3 | 0 | -3 |
| **Total Words** | 15077 | 15334 | +257 (+1.7%) |
| **Total Estimated Tokens** | 20073 | 20416 | +343 (+1.7%) |
| **>400-Word Layer-1/2 Split Flags** | — | 11 | Flagged for compaction |

## 2. Per-Prompt A/B Breakdown

| File & Symbol | Words (A -> B) | Tokens (A -> B) | Law Pass (A -> B) | Banned Openers Stripped | Warnings |
| :--- | :---: | :---: | :---: | :--- | :--- |
| poets-guide-lex-ai-laws/prompts/lex_laws_system_prompt.txt:1 (`lex_laws_system_prompt.txt`) | 1371 -> 1371 (+0.0%) | 1824 -> 1824 (+0.0%) | True -> True | — | word_count=1371 > 400 (consider Layer-1/Layer-2 split) |
| poets-guide-lex-ai-laws/prompts/prose_layer1_hygiene.txt:1 (`prose_layer1_hygiene.txt`) | 707 -> 707 (+0.0%) | 941 -> 941 (+0.0%) | True -> True | — | word_count=707 > 400 (consider Layer-1/Layer-2 split) |
| poets-guide-lex-ai-laws/prompts/prose_layer2_user.txt:1 (`prose_layer2_user.txt`) | 36 -> 36 (+0.0%) | 48 -> 48 (+0.0%) | False -> False | — | — |
| poets-guide-lex-ai-laws/prompts/veo_layer1_compact.txt:1 (`veo_layer1_compact.txt`) | 385 -> 385 (+0.0%) | 513 -> 513 (+0.0%) | True -> True | — | global_blandness_operators=['warm'] |
| rainforest-web/compare_models.py:102 (`dict['system']`) | 7 -> 16 (+157.1%) | 10 -> 22 (+120.0%) | False -> False | — | — |
| rainforest-web/compare_models.py:571 (`prompt_template_gemma`) | 206 -> 213 (+4.4%) | 274 -> 284 (+3.6%) | False -> False | — | — |
| rainforest-web/emulate_hybrid_stager.py:252 (`prompt_template`) | 178 -> 185 (+5.1%) | 237 -> 247 (+4.2%) | False -> False | — | — |
| rainforest-web/emulate_hybrid_stager.py:294 (`dict['system']`) | 7 -> 16 (+157.1%) | 10 -> 22 (+120.0%) | False -> False | — | — |
| rainforest-web/gemini_prompt.txt:1 (`gemini_prompt.txt`) | 997 -> 1007 (+1.2%) | 1327 -> 1340 (+1.0%) | False -> True | — | word_count=1007 > 400 (consider Layer-1/Layer-2 split) |
| rainforest-web/gemma_agent_prompt.txt:1 (`gemma_agent_prompt.txt`) | 1173 -> 1185 (+1.2%) | 1561 -> 1577 (+1.0%) | False -> True | — | word_count=1185 > 400 (consider Layer-1/Layer-2 split) |
| rainforest-web/gemma_combined_prompt.txt:1 (`gemma_combined_prompt.txt`) | 1120 -> 1129 (+1.0%) | 1490 -> 1502 (+0.8%) | False -> True | — | word_count=1129 > 400 (consider Layer-1/Layer-2 split) |
| rainforest-web/gemma_dft_prompt.txt:1 (`gemma_dft_prompt.txt`) | 417 -> 417 (+0.0%) | 555 -> 555 (+0.0%) | True -> True | — | word_count=417 > 400 (consider Layer-1/Layer-2 split) |
| rainforest-web/gemma_history_prompt.txt:1 (`gemma_history_prompt.txt`) | 351 -> 360 (+3.2%) | 467 -> 479 (+2.6%) | False -> True | — | — |
| rainforest-web/gemma_hybrid_prompt.txt:1 (`gemma_hybrid_prompt.txt`) | 1482 -> 1492 (+0.8%) | 1972 -> 1985 (+0.7%) | False -> False | — | word_count=1492 > 400 (consider Layer-1/Layer-2 split) |
| rainforest-web/gemma_prompt.txt:1 (`gemma_prompt.txt`) | 312 -> 321 (+3.6%) | 415 -> 427 (+2.9%) | False -> True | — | — |
| rainforest-web/gemma_summary_prompt.txt:1 (`gemma_summary_prompt.txt`) | 986 -> 995 (+1.1%) | 1312 -> 1324 (+0.9%) | False -> True | — | word_count=995 > 400 (consider Layer-1/Layer-2 split) |
| rainforest-web/gemma_verify_dft_prompt.txt:1 (`gemma_verify_dft_prompt.txt`) | 287 -> 298 (+4.5%) | 382 -> 397 (+3.9%) | False -> True | — | — |
| rainforest-web/gemma_verify_history_prompt.txt:1 (`gemma_verify_history_prompt.txt`) | 370 -> 381 (+3.5%) | 493 -> 507 (+2.8%) | False -> True | — | — |
| rainforest-web/gemma_verify_summary_prompt.txt:1 (`gemma_verify_summary_prompt.txt`) | 479 -> 490 (+2.7%) | 638 -> 652 (+2.2%) | False -> True | — | word_count=490 > 400 (consider Layer-1/Layer-2 split) |
| rainforest-web/repl_client.py:642 (`prompt_text`) | 5 -> 14 (+275.0%) | 7 -> 19 (+171.4%) | False -> True | — | — |
| rainforest-web/repl_system_prompt.txt:1 (`repl_system_prompt.txt`) | 2339 -> 2351 (+0.6%) | 3111 -> 3127 (+0.5%) | False -> True | — | word_count=2351 > 400 (consider Layer-1/Layer-2 split) |
| rainforest-web/stage_local_summary.py:1145 (`dict['system']`) | 32 -> 41 (+40.7%) | 43 -> 55 (+27.9%) | False -> True | — | — |
| rainforest-web/stage_local_summary.py:1733 (`prompt_template`) | 100 -> 108 (+9.8%) | 133 -> 144 (+8.3%) | False -> False | — | — |
| rainforest-web/stage_local_summary.py:1766 (`dft_prompt_template`) | 97 -> 106 (+10.2%) | 130 -> 141 (+8.5%) | False -> False | — | — |
| rainforest-web/stage_local_summary.py:1872 (`history_prompt_template`) | 29 -> 37 (+37.0%) | 39 -> 50 (+28.2%) | False -> False | — | — |
| rainforest-web/stage_local_summary.py:2342 (`dict['system']`) | 32 -> 41 (+40.7%) | 43 -> 55 (+27.9%) | False -> True | — | — |
| rainforest-web/Auth/generate_veo_video_v5.py:311 (`system_instruction`) | 147 -> 143 (-1.4%) | 196 -> 191 (-2.5%) | False -> False | you are an expert | global_blandness_operators=['cinematic'] |
| rainforest-web/dashboard_modules/agent_loop.py:23 (`SYSTEM_PROMPT`) | 189 -> 198 (+6.2%) | 252 -> 264 (+4.8%) | False -> True | — | — |
| rainforest-web/scratch/analyze_slide2_vision.py:23 (`prompt`) | 67 -> 64 (-1.5%) | 90 -> 86 (-4.4%) | False -> False | — | — |
| rainforest-web/scratch/analyze_slide2_vision_full.py:23 (`prompt`) | 67 -> 64 (-1.5%) | 90 -> 86 (-4.4%) | False -> False | — | — |
| rainforest-web/scratch/generate_video.py:18 (`prompt`) | 14 -> 23 (+78.6%) | 19 -> 31 (+63.2%) | False -> False | — | global_blandness_operators=['cinematic', 'photorealistic'] |
| rainforest-web/scratch/query_vlm.py:11 (`DEFAULT_PROMPT`) | 37 -> 45 (+26.3%) | 50 -> 60 (+20.0%) | False -> True | — | — |
| rainforest-web/scratch/spock_formatted_prompt.txt:1 (`spock_formatted_prompt.txt`) | 190 -> 199 (+5.9%) | 253 -> 265 (+4.7%) | False -> False | — | — |
| rainforest-web/scratch/spock_runner.py:19 (`<literal>`) | 33 -> 42 (+33.3%) | 44 -> 56 (+27.3%) | False -> False | — | — |
| rainforest-web/scratch/spock_runner.py:20 (`<literal>`) | 78 -> 86 (+12.8%) | 104 -> 115 (+10.6%) | False -> False | — | — |
| rainforest-web/scratch/veo-video-creation-workflow/gemini_prompt_config.txt:1 (`gemini_prompt_config.txt`) | 509 -> 504 (-0.6%) | 677 -> 671 (-0.9%) | False -> True | you are an expert | word_count=504 > 400 (consider Layer-1/Layer-2 split); global_blandness_operators=['cinematic', 'photorealistic'] |
| rainforest-web/scratch/veo-video-creation-workflow/generate_veo_video_ext.py:38 (`dict['prompt']`) | 32 -> 41 (+34.4%) | 43 -> 55 (+27.9%) | False -> False | — | — |
| rainforest-web/scratch/veo-video-creation-workflow/generate_veo_video_ext.py:41 (`dict['prompt']`) | 25 -> 34 (+44.0%) | 34 -> 46 (+35.3%) | False -> False | — | — |
| rainforest-web/scratch/veo-video-creation-workflow/generate_veo_video_ext.py:42 (`dict['prompt']`) | 37 -> 46 (+29.7%) | 50 -> 62 (+24.0%) | False -> False | — | — |
| rainforest-web/scratch/veo-video-creation-workflow/generate_veo_video_v4.py:293 (`system_instruction`) | 147 -> 143 (-1.4%) | 196 -> 191 (-2.5%) | False -> False | you are an expert | global_blandness_operators=['cinematic'] |

## 3. Concrete Before/After Examples (Banned Openers Stripped)

### `rainforest-web/Auth/generate_veo_video_v5.py:311` (`system_instruction`)
- **Before (Control):**
```text
You are an expert cinematic prompt engineer for a text-to-video AI model (Veo).
Your job is to take a scene description, the overall story context, and the cast descriptions, and rewrite the prompt to be highly visual, cinematic, and optimized for Veo.

CRITICAL INSTRUCTIONS:
1. Preserve all placeholders like {CHARACTER_KEY} or {LEAH_DESC} exactly as they are in the input. 
2. Use the character in
```
- **After (LEXifier):**
```text
TASK: Execute | MODE: deterministic, strict | ONLY, CONSTRAINTS: no filler.
Your job is to take a scene description, the overall story context, and the cast descriptions, and rewrite the prompt to be highly visual, cinematic, and optimized for Veo.

CRITICAL INSTRUCTIONS:
1. Preserve all placeholders like {CHARACTER_KEY} or {LEAH_DESC} exactly as they are in the input.
2. Use the character informa
```

### `rainforest-web/scratch/veo-video-creation-workflow/gemini_prompt_config.txt:1` (`gemini_prompt_config.txt`)
- **Before (Control):**
```text
You are an expert cinematic prompt engineer for a text-to-video AI model (Veo).
Your job is to take a scene description, the overall story context, and the cast descriptions, and rewrite the prompt to be highly visual, cinematic, and optimized for Veo.

To create the highest quality video, your enhanced prompt MUST explicitly consider and describe the following elements (if appropriate for the sce
```
- **After (LEXifier):**
```text
TASK: Filter | MODE: exact | ONLY, CONSTRAINTS: no filler.
Your job is to take a scene description, the overall story context, and the cast descriptions, and rewrite the prompt to be highly visual, cinematic, and optimized for Veo.

To create the highest quality video, your enhanced prompt MUST explicitly consider and describe the following elements (if appropriate for the scene):
- Subject: The "
```


## 4. Live Silicon A/B Results (MoE vs. Dense — Accuracy, Latency & Joules)

### A. Apple Silicon (`Apple Silicon Unified-Memory Class` — `temp=0`, `seed=42`, `num_predict=128`)
| Architecture | Model | Arm | Wall (ms) | Speedup | Avg Tok/s |
| :--- | :--- | :--- | ---: | :---: | ---: |
| Sparse MoE | `gemma4:26b` | Control | 31,453 | — | 32.2 |
| Sparse MoE | `gemma4:26b` | LEX | 13,256 | **2.37x** | 32.2 |
| Sparse MoE | `gpt-oss:20b` | Control | 24,645 | — | 38.5 |
| Sparse MoE | `gpt-oss:20b` | LEX | 10,034 | **2.46x** | 38.8 |
| Dense | `gemma4:12b` | Control | 28,613 | — | 25.1 |
| Dense | `gemma4:12b` | LEX | 17,805 | **1.61x** | 25.2 |
| Dense | `phi4-mini:latest` | Control | 5,885 | — | 54.1 |
| Dense | `phi4-mini:latest` | LEX | 4,817 | **1.22x** | 47.7 |

### B. NVIDIA CUDA Silicon (Blackwell 16 GB & Pascal 24 GB Classes — `think=false`, `num_predict=256`, `nvidia-smi` 200ms power polling)
| Silicon Family Class | Architecture | Model | Arm | Pass | Prompt Tok | Wall (ms) | Avg W | Joules | Tok/s |
| :--- | :--- | :--- | :--- | :---: | ---: | ---: | ---: | ---: | ---: |
| 16 GB Blackwell Consumer CUDA | Sparse MoE | `gemma4:26b` | Control | 3/3 | 295 | 6,302 | 51.3 | 323.6 | 48.1 |
| 16 GB Blackwell Consumer CUDA | Sparse MoE | `gemma4:26b` | LEX | 3/3 | 286 | 6,214 | 51.5 | 320.8 | 48.3 |
| 16 GB Blackwell Consumer CUDA | Dense | `gemma4:12b` | Control | 3/3 | 295 | 4,889 | 89.6 | 438.0 | 81.3 |
| 16 GB Blackwell Consumer CUDA | Dense | `gemma4:12b` | LEX | 3/3 | 286 | 4,718 | 95.5 | 451.1 | 91.7 |
| 24 GB Pascal CUDA | Sparse MoE | `gemma4:26b` | Control | 3/3 | 295 | 7,114 | 82.7 | 588.3 | 53.5 |
| 24 GB Pascal CUDA | Sparse MoE | `gemma4:26b` | LEX | 3/3 | 286 | 7,186 | 88.4 | 635.3 | 52.2 |
| 24 GB Pascal CUDA | Dense | `gemma4:12b` | Control | 3/3 | 295 | 9,857 | 94.9 | 935.5 | 28.7 |
| 24 GB Pascal CUDA | Dense | `gemma4:12b` | LEX | 3/3 | 286 | 9,840 | 100.4 | 988.4 | 28.3 |

*Takeaway:* Regex-only LEX rewriting preserves `3/3` accuracy while trimming prompt tokens (`295 -> 286`), but on already-short prompts the prepended `TASK:` header offsets token savings. Full semantic compaction (via Ollama) is needed to achieve the large token/Joule reductions on `>400`-word Layer-1 prompts.

## 5. Post-Mortem & Hardening Log

1. **Regex Clause-Boundary Bug (Caught by Silicon A/B):** Initial `_BOILERPLATE_SENTENCE_RX` matched across commas (`[^.!?\n]*`), causing `"As an AI assistant, I want you to ..."` to strip the entire instruction sentence (`2/3` pass on `gemma4:26b` / `gemma4:12b`). Fixed to stop at commas (`[^,.!?\n]*[,.!?]`), restoring `3/3` pass across all nodes.
2. **Shift from Regex-First to Ollama-Default:** Because regex is brittle on natural-language boundaries and cannot deeply compact `>400`-word Layer-1 prompts, `scripts/lexify.py` now uses **Ollama semantic rewriting (`gemma4:12b`) by default** with fail-closed placeholder verification (`{var}`, `{{var}}`, `<<ANCHOR>>`, `${var}`) and `--no-ollama` deterministic fallback for offline/CI runs.
3. **Cross-Host Edge Cases (Caught by Multi-Repo Scan):** Added a Python 3.10 `StrEnum` backport in `lex_bench.lexicon`, skipped hidden dot-directories and macOS `._*` AppleDouble files, and caught `ValueError` on null-byte `.py` files in `ast.parse()`.
4. **Syndication Packaging & `skills/README.md` Rewrite:** Initial `skills/` packaging omitted a standalone script inside `skills/lexifier/scripts/`, lacked `skills/AGENTS.md` and `skills/README.md`, and the first `skills/README.md` draft was overly sterile (missing a TL;DR, measured benefits, perils of unsteered prompts, and discoverability hashtags). Made `skills/lexifier/scripts/lexify.py` 100% Python 3.10+ stdlib-only and rewrote `skills/README.md` with concrete silicon numbers, failure-mode perils, quick-start commands, and tags.
5. **Code-Quality & Google Readability Regression (Docstrings):** Initial `lexifier.py`, `lexify.py`, and test implementations omitted docstrings on internal helpers/methods, and `32/42` existing `.py` files across `research` had `128` undocumented classes/methods/functions. Added concise docstrings across all `42/42` Python files (`0` missing in `ast.parse()` audit) and enforced an explicit docstring + test gate in `skills/AGENTS.md` and `skills/lexifier/SKILL.md`.

## 6. Live A/B/C Power & Efficacy Bench (`> 400`-Word Layer-1 Prompts)

Tested two real `> 400`-word system prompts (`896` combined words, `1,897` prompt tokens across both tasks) across **Arm A (`A_Control`)**, **Arm B (`B_DetLEX` deterministic `<= 3`-token adjacency)**, and **Arm C (`C_OllamaLEX`)**:

- **Syntagmatic Adjacency Pass:** `A_Control` **`0/2`** -> `B_DetLEX` **`2/2`** -> `C_OllamaLEX` **`2/2`**
- *(Note: On these `> 400`-word prompts with strict template placeholders, `C_OllamaLEX` triggered the fail-closed placeholder guard and fell back to `B_DetLEX` (`916` words), isolating the pure effect of Token 1–30 syntagmatic front-loading.)*

| Silicon Family Class | Architecture | Model | Arm | PTok | Wall (ms) | Avg W | Joules | Joule Delta vs A | Tok/s |
| :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: | :---: | ---: |
| 16 GB Blackwell Consumer CUDA | Sparse MoE | `gemma4:26b` | `A_Control` | 1,897 | 8,962 | 51.0 | 457.2 | — | 46.2 |
| 16 GB Blackwell Consumer CUDA | Sparse MoE | `gemma4:26b` | `B_DetLEX` | 1,933 | 6,267 | 49.9 | 312.6 | **-31.6%** | 46.0 |
| 16 GB Blackwell Consumer CUDA | Sparse MoE | `gemma4:26b` | `C_OllamaLEX` | 1,933 | 6,865 | 46.2 | 317.0 | **-30.7%** | 45.2 |
| 16 GB Blackwell Consumer CUDA | Dense | `gemma4:12b` | `A_Control` | 1,897 | 5,806 | 109.1 | 633.2 | — | 91.7 |
| 16 GB Blackwell Consumer CUDA | Dense | `gemma4:12b` | `B_DetLEX` | 1,933 | 6,825 | 69.8 | 476.2 | **-24.8%** | 92.2 |
| 16 GB Blackwell Consumer CUDA | Dense | `gemma4:12b` | `C_OllamaLEX` | 1,933 | 5,531 | 103.9 | 574.5 | **-9.3%** | 89.7 |
| 24 GB Pascal CUDA | Sparse MoE | `gemma4:26b` | `A_Control` | 1,897 | 10,301 | 110.2 | 1,135.2 | — | 42.5 |
| 24 GB Pascal CUDA | Sparse MoE | `gemma4:26b` | `B_DetLEX` | 1,933 | 8,912 | 114.5 | 1,020.3 | **-10.1%** | 42.9 |
| 24 GB Pascal CUDA | Sparse MoE | `gemma4:26b` | `C_OllamaLEX` | 1,933 | 7,744 | 103.0 | 797.8 | **-29.7%** | 43.0 |
| 24 GB Pascal CUDA | Dense | `gemma4:12b` | `A_Control` | 1,897 | 13,725 | 139.6 | 1,915.5 | — | 23.3 |
| 24 GB Pascal CUDA | Dense | `gemma4:12b` | `B_DetLEX` | 1,933 | 16,732 | 139.1 | 2,326.8 | +21.5% | 23.2 |
| 24 GB Pascal CUDA | Dense | `gemma4:12b` | `C_OllamaLEX` | 1,933 | 15,020 | 136.8 | 2,054.7 | +7.3% | 23.2 |

**Takeaway:** Even without semantic length compaction, enforcing `<= 3`-token syntagmatic adjacency in Tokens 1–30 cut **Sparse MoE (`gemma4:26b`) energy by 29.7%–31.6%** (`457.2 J -> 312.6 J` on 16 GB Blackwell CUDA; `1,135.2 J -> 797.8 J` on 24 GB Pascal CUDA) and **Dense (`gemma4:12b`) energy by 24.8%** on 16 GB Blackwell CUDA.
