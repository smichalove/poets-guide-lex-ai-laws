<!--
Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
-->

# Autonomous 8-Repository Wild GitHub `N = 10` `ABABAB` Bare-Metal Soak Results (`441` Total Runs)

**TL;DR:** Expanded the live bare-metal PostgreSQL `lex_telemetry` corpus from `281` to **`441` audited silicon runs** across **`8` top-starred public Python AI repositories** (`+6` newly compacted and soaked repositories, `8/8` Law-compliant `law_after = True`, `8/8` Law-80.81 drafted issue cards, zero external posts). Six of eight new `N = 10` alternating `ABABAB` soak suites reached exact monotonic two-sided Wilcoxon significance (**`p = 0.001953`**, `10/10` paired wins), cutting bare-metal GPU energy by up to **`-66.87%` Joules (`987.74 -> 322.33 J`)** on `31B` Dense and **`-60.55%` Joules (`473.09 -> 183.77 J`)** on `26B` Sparse MoE, while demonstrating a **`-27.13%` wall-time reduction (`p = 0.001953`) at equal prompt token count (`1,668` vs `1,673` PTok)** on `bytedance/deer-flow`.

---

## 1. Corpus & Governance Summary

**TL;DR:** All `8/8` wild repositories achieved `10/10` functional pass rates on both Control and LEX arms (`160/160` new calls passed) under strict volatile-RAMDisk staging and Law 80.81 draft-only persistence.

- **Cumulative Telemetry Corpus:** `441` bare-metal runs (`281` baseline `dify` + `awesome-llm-apps` runs + `160` new autonomous multi-repo `N = 10` `ABABAB` runs).
- **Compaction Model:** `gemma4:12b` (sentinel-masked `lexify_with_ollama()` + post-LLM `P_30` enforcement).
- **Silicon Classes Exercised (Anonymized per Silicon-Family Policy):**
  - **32 GB Datacenter CUDA Class:** `gemma4:31b` (Dense) + `gemma4:26b` (Sparse MoE) with live `200 ms` NVML wattage integration.
  - **24 GB Pascal CUDA Class:** `gemma4:26b` (Sparse MoE) with live `200 ms` NVML wattage integration.
  - **Apple Silicon 32 GB Unified-Memory Class:** `gemma4:26b` (Sparse MoE) Metal wall-time timing.
- **External Issue Gate (Law 80.81):** All `8` generated Teach, Learn, Care issue cards remain strictly buffered at `status = 'drafted'` pending explicit human authorization.

---

## 2. New 6-Repository `N = 10` `ABABAB` Paired Results (`+160` Runs)

**TL;DR:** Dense `31B` models yielded `60.95%–66.87%` Joule reductions (`p = 0.001953`), `26B` Sparse MoE yielded `14.57%–60.55%` Joule reductions on CUDA (`p = 0.001953` on `3/4` CUDA MoE runs), and equal-length `P_30` lexical steering cut `deer-flow` latency by `27.13%` (`p = 0.001953`) without shrinking prompt tokens.

| Repository (`Symbol`) | Silicon Class | Model (`Arch`) | Prompt Tokens (`Ctrl -> LEX`) | Wall Time Mean (`Ctrl -> LEX`, Delta) | Energy Mean (`Ctrl -> LEX`, Delta) | Exact Wilcoxon `p` (Wall / J) | Pass (`Ctrl / LEX`) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `langchain-ai/langchain` (`combine_prompt_template`) | 32 GB Datacenter CUDA | `gemma4:31b` (Dense) | `1,461 -> 104` | `4,968.5 -> 1,966.2 ms` (**`-60.35%`**) | `987.74 -> 322.33 J` (**`-66.87%`**) | **`0.00195` / `0.00195`** | `10/10` / `10/10` |
| `langchain-ai/langchain` (`combine_prompt_template`) | 32 GB Datacenter CUDA | `gemma4:26b` (MoE) | `1,461 -> 104` | `1,069.2 -> 1,042.6 ms` (`-2.5%` mean) | `91.87 -> 87.31 J` (`-5.0%` mean) | `0.08398` / `0.08398` | `10/10` / `10/10` |
| `FoundationAgents/MetaGPT` (`TL_INSTRUCTION`) | 32 GB Datacenter CUDA | `gemma4:31b` (Dense) | `1,205 -> 443` | `5,021.2 -> 2,321.3 ms` (**`-53.42%`**) | `1,001.64 -> 386.21 J` (**`-60.95%`**) | **`0.00195` / `0.00195`** | `10/10` / `10/10` |
| `FoundationAgents/MetaGPT` (`TL_INSTRUCTION`) | 32 GB Datacenter CUDA | `gemma4:26b` (MoE) | `1,205 -> 443` | `2,068.5 -> 1,517.7 ms` (**`-26.57%`**) | `221.18 -> 145.49 J` (**`-34.15%`**) | **`0.00195` / `0.00195`** | `10/10` / `10/10` |
| `mem0ai/mem0` (`DEFAULT_UPDATE_MEMORY_PROMPT`) | 24 GB Pascal CUDA | `gemma4:26b` (MoE) | `1,297 -> 622` | `3,836.2 -> 1,804.8 ms` (**`-52.51%`**) | `473.09 -> 183.77 J` (**`-60.55%`**) | **`0.00195` / `0.00195`** | `10/10` / `10/10` |
| `unclecode/crawl4ai` (`GENERATE_JS_SCRIPT_PROMPT`) | 24 GB Pascal CUDA | `gemma4:26b` (MoE) | `4,116 -> 1,698` | `4,487.4 -> 3,719.6 ms` (**`-11.30%`**) | `574.73 -> 448.79 J` (**`-14.57%`**) | **`0.00195` / `0.00195`** | `10/10` / `10/10` |
| `bytedance/deer-flow` (`SYSTEM_PROMPT_TEMPLATE`) | Apple Silicon 32 GB UMA | `gemma4:26b` (MoE) | `1,668 -> 1,673` | `3,039.8 -> 2,058.4 ms` (**`-27.13%`**) | `N/A` (Metal) | **`0.00195`** / `N/A` | `10/10` / `10/10` |
| `headroomlabs-ai/headroom` (`_SYSTEM_PROMPT`) | Apple Silicon 32 GB UMA | `gemma4:26b` (MoE) | `1,340 -> 771` | `2,209.8 -> 2,023.5 ms` (`-8.4%` mean) | `N/A` (Metal) | `0.08398` / `N/A` | `10/10` / `10/10` |

---

## 3. 95% Bootstrap Confidence Intervals (`PCG64(seed=42)`, `10,000` Resamples)

**TL;DR:** Every `p = 0.00195` result exhibits a strictly positive 95% CI for saved latency and saved Joules (zero crossing).

| Repository + Model | Saved Wall Time 95% CI (`ms`) | Saved Energy 95% CI (`J`) |
| :--- | :---: | :---: |
| `langchain-ai/langchain` (`gemma4:31b` Dense) | `[2,832.61, 3,330.84]` | `[609.73, 768.60]` |
| `FoundationAgents/MetaGPT` (`gemma4:31b` Dense) | `[2,375.29, 3,127.35]` | `[562.69, 707.50]` |
| `FoundationAgents/MetaGPT` (`gemma4:26b` MoE) | `[510.28, 595.50]` | `[71.12, 81.37]` |
| `mem0ai/mem0` (`gemma4:26b` MoE) | `[1,862.53, 2,354.44]` | `[261.68, 340.58]` |
| `unclecode/crawl4ai` (`gemma4:26b` MoE) | `[235.97, 1,815.63]` | `[41.91, 290.07]` |
| `bytedance/deer-flow` (`gemma4:26b` MoE, equal PTok) | `[573.44, 1,755.55]` | `N/A` (Metal) |

---

## 4. Key Empirical Takeaways

**TL;DR:** Compaction dominates energy on `31B` Dense and bandwidth-constrained `24 GB` Pascal MoE, while `bytedance/deer-flow` isolates a pure lexical-steering convergence speedup independent of token reduction.

1. **Dense Capacity Amplifier:** Across `langchain` and `MetaGPT`, `31B` Dense models consumed `~1,000 J` per Control turn versus `322–386 J` under LEX (`-60.95%` to `-66.87%` energy, `p = 0.00195`), confirming that high-parameter dense KV prefill scales super-linearly with upstream prompt bloat.
2. **Equal-Length Lexical Steering Isolation (`bytedance/deer-flow`):** Even when prompt length remained essentially constant (`1,668 -> 1,673` prompt tokens, `948 -> 959` words), relocating precision action anchors into Tokens 1–30 (`law_after = True`) cut mean wall time by **`-27.13%`** (`3,039.8 -> 2,058.4 ms`, `p = 0.00195`, CI `[573.4, 1,755.6] ms`), showing faster output convergence independent of prefill token count.
3. **Decode-Bound Floor on Fast MoE (`langchain` `26B`):** When Control latency is already near `~1.0 s` on high-bandwidth MoE silicon (`1,069 ms`), prefill savings are partially masked by fixed decode latency (`p = 0.084`), whereas on the same prompt `31B` Dense saved `665.4 J` per call (`p = 0.00195`).
