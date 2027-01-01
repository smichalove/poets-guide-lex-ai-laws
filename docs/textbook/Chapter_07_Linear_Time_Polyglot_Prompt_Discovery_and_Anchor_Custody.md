<!--
Copyright © 2026–2027 Hakloud.art
Author: Steven Michalove
SPDX-License-Identifier: MIT
Licensed under the MIT License (see docs/textbook/LICENSE and LICENSE-MIT).
-->

# Chapter 7: Linear-Time Polyglot Prompt Discovery and Anchor Custody

**TL;DR:** *"Even on a beach of pebbles, water surrounds each stone and seeps into the spaces between effortlessly to protect the sand below."* Across **`1,035` prompts extracted from `18` high-star open-source Python AI repositories**, **`96.1%` (`995 / 1,035`) fail Token `1–30` Single-Tuple hygiene** and **`95.9%` (`993 / 1,035`) lack `K <= 3` syntagmatic adjacency**. This chapter dissects the polyglot `O(n)` scanner in `src/lex_bench/lexifier.py` and `skills/lexifier/scripts/lexify.py`—covering Python `ast.parse()` discovery, linear-time TypeScript/JS template scanning (skipping `> 256 KiB`, `.min.js`, and `.bundle.js` against `ReDoS`), and `.claude/` skill/command/agent traversal—alongside fail-closed `extract_structural_anchors()` custody, sentinel masking (`_mask_protected`), `evaluate_readiness()` (`READY_TO_FILE` vs. `NEEDS_POLISH`), and bottom-to-top AST rewriting verified by `ast.parse()`.

**Folklore Epigraph:** *"Even on a beach of pebbles, water surrounds each stone and seeps into the spaces between effortlessly to protect the sand below."* — An `O(n)` polyglot scanner and rewriter moves across Python ASTs, TypeScript templates, and `.claude/` skills like tidewater over beach stone: flowing in one effortless linear pass around every `{placeholder}`, XML delimiter, and parser anchor without dislodging a single pebble or disturbing the syntax bed beneath.

**Book:** *Finding the Signal in the Weights: A Systems Textbook on LEX Prompting, Inference Thermodynamics, and Deterministic AI Governance* · **Part III:** Static Analysis, `10 -> 0` Scoring & Code Deeds  
**Author:** Steven Michalove *(Independent Engineering Research)* · **License:** `MIT` (`Copyright © 2026–2027 Hakloud.art`)  
**Companion Code:** [`src/lex_bench/lexifier.py`](../../src/lex_bench/lexifier.py) · [`skills/lexifier/scripts/lexify.py`](../../skills/lexifier/scripts/lexify.py) · [`tests/test_lexifier.py`](../../tests/test_lexifier.py)

> [!NOTE]
> **Author's Bench Note — The Narrow-Band RF Sniffer vs. the Broad-Spectrum Trap:** On an amateur radio workbench, feeding a wide-open preamp straight into a spectrum analyzer near a broadcast tower saturates the front end immediately—splatter swamps the noise floor and hides a weak CW beacon five kilohertz away. Scanning AI codebases poses the exact same problem: a naive regex stalls (`O(2^n)` backtracking) on a `1.4 MB` minified `bundle.js`, mistakes docstrings for prompts, or silently strips `{user_input}` and `FINAL ANSWER:` during edits. Part III builds the tuned linear sniffer (`discover_prompts`) and fail-closed custody lock (`extract_structural_anchors`, `evaluate_readiness`) so every scan runs in `O(n)` time and preserves boundaries byte for byte.

![Part III Overview. Polyglot O(n) prompt discovery across Python AST, TypeScript/JS templates, and .claude markdown surfaces feeding fail-closed anchor custody, CVSS-style LEXentr grading (100.00 -> 0.00), and SHA3-512 Code Deeds.](./figures/Part_03_Polyglot_AST_Discovery_LEXentr_and_Code_Deeds.png)

> **Scope & Independence Disclaimer:** Standalone personal independent engineering textbook (`is_legal_framework = False`); not a vendor benchmark and not endorsed by any employer. Repository counts (`1,035` prompts across `25` cloned candidates / `18` prompt-bearing repos) reflect a zero-cherry-picking dry-run sweep executed with `skills/lexifier/scripts/lexify.py --no-ollama`.

---

## Start Here — Plain-English Primer (The Rosetta Stone for Chapter 7)

**TL;DR:** Before reading a single AST traversal rule or readiness threshold, anchor six static-analysis concepts in plain English and inspect how one wild prompt changes without losing a single variable or parser delimiter.

### Core Vocabulary Table (Polyglot Discovery & Anchor Custody)

| Term | Plain-English Meaning | Everyday Physical Metaphor |
| :--- | :--- | :--- |
| **Python AST Discovery** | Reading Python code as a structured grammar tree (`ast.parse`) rather than guessing with text search, so docstrings and file paths are ignored cleanly. | **Reading an electrical schematic instead of eyeballing wires:** You know whether a box is a fuse, a label, or a live feedline before touching pliers. |
| **Linear-Time `O(n)` TS/JS Scan** | Walking a TypeScript/JavaScript file left to right in one single pass (`while j < n`) to find backtick templates, skipping `> 256 KiB` and `.min.js` bundles. | **Scanning a warehouse aisle once with a barcode wand:** You never double back repeatedly over the same shelf, and you skip sealed shipping pallets (`bundle.js`). |
| **Regular Expression Denial of Service (`ReDoS`)** | When a backtracking regex stalls CPU cores for minutes or hours on crafted or minified text because it tries exponentially many match paths. | **A mechanical combination lock jammed in a loop:** Every wrong digit forces the wheel back to zero to re-try every prior combination. |
| **Structural Anchor Custody** | Tracking every `{var}`, `{{var}}`, `<<ANCHOR>>`, `${var}`, `$ARGUMENTS`, XML `<tag>`, and `FINAL ANSWER:` label so zero delimiters vanish during edits. | **Tagging every load-bearing beam before remodeling:** Knock down plaster walls freely, but never saw through a stamped steel column. |
| **Sentinel Masking (`_mask_protected`)** | Temporarily swapping code fences and placeholders with opaque tokens (`__LEX_PH_0__`) before compaction, then restoring them verbatim afterward. | **Blue painter's tape over stained-glass trim:** Strip and repaint the wall around the tape, then peel the tape back to reveal untouched glass. |
| **Readiness Gate (`READY_TO_FILE` vs. `NEEDS_POLISH`)** | A fail-closed quality verdict rejecting rewrites that inflate word count, lose anchors, emit synthetic headers, or compress below `15%` retention. | **Go / No-Go inspection stamp on a machined part:** Any missing thread or out-of-spec cut routes straight back to the bench instead of shipping. |

### Concrete `Before -> After` Transformation (Real Custody Preservation)

| Prompt Layer | Wild Input (`Before`) | LEXified Output (`After` · `--no-ollama`) | Custody & Hygiene Proof |
| :--- | :--- | :--- | :--- |
| **Opening & Body** | *"You are an expert AI assistant. Please carefully analyze `{record_json}` and follow best practices. `<role>auditor</role>` ... (140 words of domain rules) ... `FINAL ANSWER:` single line `SOURCES:` list ids"* | *"Analyze strict JSON output. `<role>auditor</role>` ... (92 words of crisp rules) ... `FINAL ANSWER:` single line `SOURCES:` list ids"* | **Strips banned openers; front-loads `Analyze` + `JSON` inside Tokens `1–30`; cuts words `-34.3%`** |
| **Template Variables** | `{record_json}` | `{record_json}` | **`100%` preserved via `_mask_protected()`** |
| **Parser Anchors** | `<role>`, `FINAL ANSWER:`, `SOURCES:` | `<role>`, `FINAL ANSWER:`, `SOURCES:` | **`extract_structural_anchors()` diff == empty set -> `READY_TO_FILE`** |

---

## 7.1 Why Naive Prompt Grepping Fails: The `O(n)` Polyglot Discovery Architecture (7.1 of 8 total)

**TL;DR:** Production AI prompts hide inside Python string literals, TypeScript template backticks, and `.claude/` skill trees; `discover_prompts()` resolves all three surfaces in linear time while rejecting docstrings, URLs, regexes, and `> 256 KiB` JS bundles that trigger backtracking stalls.

Searching these three surfaces with regexes fails in two opposite directions: regexes misclassify docstrings, logging strings, URLs, and regexes themselves as prompts, while nested multiline quantifiers trigger catastrophic backtracking (**`ReDoS`**) on minified `bundle.js` files.

> [!TIP]
> **Plain-English Concept — How `discover_prompts()` Walks a Repository Safely:**
> `discover_prompts(target, include_tests=False)` prunes directory trees before reading bytes: hidden dot-directories are skipped *except* `.claude`; dependency/build trees (`.git`, `node_modules`, `.venv`, `__pycache__`, `dist`, `build`) and macOS `._*` sidecars are excluded; and test suites (`tests/`, `test/`, `__tests__/`, `test_*.py`, `*.spec.ts`, `*.test.ts`, `*.d.ts`) stay skipped unless `--include-tests` is passed.

### 7.1.1 Surface 1 — Python Abstract Syntax Tree (`_extract_python_candidates`)
`_extract_python_candidates(path)` compiles Python cleanly via `ast.parse()` (returning `[]` on `SyntaxError` or `ValueError`) and walks `parent_map` to classify each `ast.Constant(str)` node:
- **Docstring Exclusion:** Any expression literal sitting at `body[0]` of a `Module`, `ClassDef`, `FunctionDef`, or `AsyncFunctionDef` is skipped unconditionally.
- **Symbol Hinting (`_name_matches_hint`):** Enclosing identifiers from `ast.Assign`, `ast.AnnAssign`, `ast.keyword`, or `ast.Dict` (`{"role": "system", "content": ...}`) match `_PROMPT_NAME_HINTS` (`prompt`, `system`, `instruction`, `persona`, `directive`) while excluding `_NON_PROMPT_NAME_SUFFIXES` (`_path`, `_file`, `_dir`, `_url`, `_uri`, `negative_prompt`).
- **Content Filtering (`_is_prompt_string`):** Hinted strings require `>= 25` chars; unhinted strings require `>= 50` chars plus `_PROMPT_CONTENT_RX`. Single-line URIs (`://`), paths (`/`, `.txt`, `.md`, `.json`, `.yaml`), and regexes starting with `(?:` or `^(?:` are skipped.
- **Span Custody:** Each literal records `(line_start, line_end, col_offset, end_col_offset)` deduplicated by span.

### 7.1.2 Surface 2 — Linear-Time `O(n)` TypeScript & JavaScript Templates (`_extract_typescript_candidates`)
Without adding a Node parser to a Python `3.10+` stdlib skill, `_extract_typescript_candidates(path)` runs a **single-pass `O(n)` state machine**:
1. **Circuit Breakers:** `.min.js`, `.bundle.js`, and files `> 262_144` bytes (`256 KiB`) return `[]` before reading.
2. **Escape-Aware Backtick Walk:** Jumps to `` ` `` via `src.find("`", i)`, advances `j` with `j += 2` on `\` escapes, and sets `i = j + 1`. Each byte is visited at most twice (**strict `O(n)` runtime**).
3. **Bounds & Attribution:** Skips templates `< 60` or `> 32_000` chars; inspects a fixed `96`-char lookback slice via `_TS_IDENT_ASSIGN_RE`; requires `>= 120` chars plus `_PROMPT_CONTENT_RX` when unhinted.

### 7.1.3 Surface 3 — `.claude/` & Agent Markdown (`_is_agent_markdown_prompt`)
Accepts `.txt` / `.md` files when the filename is `SKILL.md`, `"prompt"` appears in the path, or the parent directory is `commands/`, `agents/`, or `prompts/`, while always excluding `README.md`.

> [!WARNING]
> **Watch Out — TypeScript Mutation Guard & Escaped-Backtick Boundaries:**
> Notice an important safety asymmetry between discovery and mutation in `skills/lexifier/scripts/lexify.py`: `discover_prompts()` extracts `ts_template` candidates for full `LEXentr` grading, unified diffs, and `CycloneDX-LEX-CodeDeed` SBOM reporting, **but `apply_results_to_file()` explicitly skips `kind == "ts_template"`** (`if r.candidate.kind != "ts_template"`). Because TypeScript interpolation expressions like `${fn(a, b)}` can span nested statements without a TypeScript compiler AST check, mutating `.ts` files automatically without type-checking violates fail-closed safety. Python files, by contrast, undergo full `ast.parse()` verification before a single byte hits disk.

---

## 7.2 Fail-Closed Structural Anchor Custody & Sentinel Masking (7.2 of 8 total)

**TL;DR:** Prompt rewriters lose trust the moment they drop `{user_input}`, mangle `<tool_call>` XML tags, or delete literal `FINAL ANSWER:` parser tokens; LEX enforces two independent custody barriers—pre-rewrite sentinel masking and post-rewrite anchor set-difference checks.

In production LLM pipelines, a prompt is rarely plain prose—it is a **mixed-privilege template** carrying:
- **Runtime variable slots:** `{variable}`, `{{mustache_var}}`, `<<ANCHOR>>`, `${ts_expr}`, `$ARGUMENTS` (`.claude/` command argument slot).
- **Downstream regex/parser labels:** `FINAL ANSWER:`, `SOURCES:`, `QUESTION:`, `THOUGHT:`, `ACTION:`, `OBSERVATION:`, `ANSWER:`, `SUMMARY:` (captured by `_STRUCTURAL_HEADER_RX`).
- **Structured XML boundaries & fenced examples:** `<role>`, `</role>`, `<untrusted_data>`, plus triple-backtick ` ```json ... ``` ` examples.

If an automated optimizer (whether regex-based or LLM-backed via Ollama) drops *even one* of these tokens, an entire ReAct agent loop or JSON extractor silently crashes at runtime.

### The Two-Stage Custody Lock
1. **Pre-Rewrite Sentinel Masking (`_mask_protected` & `_unmask_protected`):**
   Before deterministic boilerplate stripping or optional Ollama semantic compaction touches a prompt, `_mask_protected(text)` scans fenced code blocks (`_CODE_BLOCK_RX`) first and template placeholders (`_PLACEHOLDER_RX`) second, substituting unique sentinels (`__LEX_CODE_0__`, `__LEX_PH_0__`). In `lexify_with_ollama()`, if the local model drops, renames, or alters *any* sentinel—or if any placeholder from `_PLACEHOLDER_RX.findall(text)` or any anchor from `extract_structural_anchors(text)` is missing after unmasking—`lexify_with_ollama()` **returns `None` fail-closed**, discarding the corrupted LLM rewrite and falling back to deterministic preservation.
2. **Post-Rewrite Anchor Set-Difference Check (`extract_structural_anchors`):**
   `extract_structural_anchors(text)` extracts a sorted, deduplicated tuple of every parser header (`HEADER:`) and lowercase XML tag (`<tag>`) up to 32 characters. After rewriting, `evaluate_readiness()` computes:
   ```text
   dropped_anchors = sorted(set(extract_structural_anchors(original)) - set(extract_structural_anchors(compacted)))
   ```
   Whenever `dropped_anchors` is non-empty, the rewrite cannot ship as `READY_TO_FILE`.

> [!TIP]
> **Worked Example — Tracing Bottom-to-Top Byte-Offset AST Replacement:**
> Suppose a Python file `agent.py` contains two prompt literals: `PROMPT_A` at lines `10–14` and `PROMPT_B` at lines `32–38`. When `apply_results_to_file()` updates `agent.py`:
> 1. It converts each `(lineno, col_offset)` UTF-8 byte offset from Python's `ast` node into an exact Unicode character index (`_to_char_idx` / `_idx`)—critical whenever comments or strings earlier on the line contain multi-byte UTF-8 em-dashes (`—`) or Greek letters (`Δ`).
> 2. It sorts edits in **descending character offset order (`reverse=True`)**, applying `PROMPT_B` (lines `32–38`) *before* `PROMPT_A` (lines `10–14`). Replacing bottom-to-top guarantees that changing the length of `PROMPT_B` shifts zero character offsets above it!
> 3. Before writing `agent.py`, it executes `ast.parse(new_src, filename=str(path))` in memory. If any escaping glitch produces invalid Python syntax, `ast.parse()` raises `SyntaxError` and the file on disk remains untouched.

---

## 7.3 Readiness Gating (`READY_TO_FILE` vs. `NEEDS_POLISH`) and Asset Decomposition (7.3 of 8 total)

**TL;DR:** Rewriting a prompt is only half the pipeline; `evaluate_readiness()` blocks five failure modes—synthetic headers, word inflation, Single-Tuple failure, dropped anchors, and `< 15%` over-compression—while `LexTranslationObject` cleanly constructs dual-target prompts from typed `UserStory` and `DataStruct` assets.

When we first tested automated prompt compaction across messy GitHub repositories, two subtle defects surfaced immediately. First, naive fallback headers like `"TASK: ... | MODE: ..."` injected robotic boilerplate that looked worse than the original prompt. Second, aggressive LLM summarization occasionally compressed a `600`-word instruction file down to `35` words (`5.8%` retention), erasing crucial domain edge cases (`dropped_structural_anchors` and `retention_below_floor`).

`evaluate_readiness(original, compacted, after_audit, min_retention_ratio=0.15)` codifies five deterministic gates. A candidate receives **`READY_TO_FILE`** if and only if **all five** pass; otherwise it is flagged **`NEEDS_POLISH`** with explicit diagnostic strings:

| Gate ID // Readiness Check | Target Invariant // Pass Condition | Failure Verdict // `NEEDS_POLISH` Trigger | Engineering Rationale // Guard Purpose |
| :--- | :--- | :--- | :--- |
| **Gate R1 — Natural Lead** | [TARGET:LK Natural lead] No synthetic template | [RED:FL Synthetic hdr] `"synthetic_fallback_header"` (`"TASK: ... MODE:"` in compacted) | Rejects robotic synthetic templates; `_build_front_load_header()` must emit natural grammar (`"Extract strict JSON output."`). |
| **Gate R2 — Compression Check** | [TARGET:DN words < before] Reduce bloat (`> 30w`) | [RED:UP words >= B] `"word_count_not_reduced (B->A)"` (`words_before > 30 and words_after >= words_before`) | Rejects edits that fail to reduce bloat (or inflate word count) on non-trivial prompts. |
| **Gate R3 — Single-Tuple Law** | [TARGET:UP P30 + >=35% KV] Pass Single-Tuple Law | [RED:FL P30 failed] `"single_tuple_law_failed"` (`not after_audit.passes_single_tuple_law`) | Enforces `0` banned openers, `>= 1` action verb + technical/structural anchor within `K <= 3` tokens in Tokens `1–30`, and `>= 35%` KV headroom. |
| **Gate R4 — Anchor Custody** | [TARGET:LK 0 dropped] `orig - comp == empty` | [RED:DN Anchor dropped] `"dropped_structural_anchors=[...]"` (`set(orig_anchors) - set(comp_anchors)` non-empty) | Fail-closed guarantee that zero parser labels (`FINAL ANSWER:`, `SOURCES:`) or XML tags were deleted. |
| **Gate R5 — Retention Floor** | [TARGET:UP >= 15% ret.] When `words_before >= 120` | [RED:DN ratio < 0.15] `"retention_below_floor (ratio < 0.15)"` (`words_before >= 120` and ratio `< 0.15`) | Prevents destructive over-compression (which caused `-31.5%` to `-63.2%` collapse in Paper I's 999-deed ablation). |

### Typed Asset Decomposition (`UserStory` + `DataStruct` -> `LexTranslationObject`)
In greenfield engineering or structured refactoring, `lexifier.py` models a prompt as two typed records rather than an unstructured string blob:
- **`UserStory(goal, target_register, invariants, preserve_placeholders)`**: Holds the imperative task objective, target domain, and non-negotiable behavioral invariants.
- **`DataStruct(schema_keys, allowlist_columns, constraints, source_payload)`**: Isolates allowed output schema keys and constraints cleanly away from prose.
- **`LexTranslationObject(user_story, data_struct)`**: Exposes two deterministic compilation methods—`.translate_compacted()` (targeting `<= 400` words and `>= 35%` KV headroom for edge or Sparse MoE hot paths) and `.translate_non_dense()` (`use_ollama=False`, preserving full multi-branch context while stripping conversational openers).

---

## 7.4 Empirical Proof: The `1,035`-Prompt Wild GitHub Audit (7.4 of 8 total)

**TL;DR:** An out-of-sample dry-run sweep of `25` top-starred Python AI repositories (`18` prompt-bearing repos, **`1,035` discovered prompts**) proves that **`96.1%` fail Token `1–30` Single-Tuple hygiene** upstream, and that deterministic zero-LLM LEX rules alone lift compliance **`+30.3 pp`** (`p = 5.99e-95`) without changing a single model weight.

To test `discover_prompts()` and deterministic LEX compaction against real-world industry code without cherry-picking, we cloned the top `25` highest-starred Python AI and agent repositories (`21` cloned cleanly, `18` containing embedded or file prompts; `docs/WILD_GITHUB_25REPO_LEX_SWEEP.md`). Running `skills/lexifier/scripts/lexify.py --no-ollama` offline yielded the following verified telemetry:

| Audit Metric // `N = 1,035` Prompts (`18` Repos) | Target Goal // Band & Direction | Upstream Control (`A`) // Unsteered Wild | [WIN] Deterministic LEX // `--no-ollama` (`B`) | Measured Shift & Significance // Exact McNemar |
| :--- | :--- | :---: | :---: | :--- |
| **Single-Tuple Law Pass Rate** | [TARGET:UP 100% pass] Token `1–30` clean | [RED:DN 3.9%] `40 / 1,035` pass | [YELLOW:UP 34.2%] `354 / 1,035` (`65.8%` semantic) | [GREEN:UP +30.3 pp] exact McNemar `p = 5.99e-95` |
| **`P_30` Syntagmatic Adjacency (`K <= 3` Tokens)** | [TARGET:UP 100% K<=3] Contiguous anchors | [RED:DN 4.1%] `42 / 1,035` pass | [YELLOW:UP 36.0%] `373 / 1,035` pass | [GREEN:UP +32.0 pp] exact McNemar `p = 4.57e-100` |
| **Banned Conversational Openers** | [TARGET:DN 0 openers] Zero filler openers | [RED:UP 172] openers in wild | [YELLOW:DN 55] mid-prompt survivors | [GREEN:DN -68.0%] `-117` openers stripped |
| **Prompts Flagged `> 400` Words (Layer-1/2 Split)** | [TARGET:LK Flagged] Isolate monoliths | — *(unflagged)* | [YELLOW:FL 41 targets] high-ROI splits | [GREEN:LK 41 queued] immediate candidates for two-layer split |

Look closely at the honest gap: zero-LLM deterministic regexes lifted Single-Tuple compliance from `3.9%` to `34.2%` (`+30.3 pp`) and cut banned openers `-68.0%`, yet **`65.8%` of wild prompts still require semantic compaction (`gemma4` / human review)** because mid-paragraph repetition, domain vocabulary gaps, and `> 400`-word Layer-1 bloat exceed regex rules. The `55` surviving banned openers appeared mid-prompt inside multi-role templates rather than at index `0` where `_BOILERPLATE_SENTENCE_RX` strips safely.

> [!NOTE]
> **Plain-English Concept — Why `34.2%` Proves Honesty and Need:**
> Claiming `100%` pass rate via blind regex deletion would erase real conditionals and fail `evaluate_readiness()`. Deterministic mode strips safe surface clutter in milliseconds (`0` GPU Joules) and hands deep semantic bloat cleanly to Ollama/frontier compaction plus `Law 80.81` human review.

---

## 7.5 Falsification Ledger — Four Static-Analysis Objections Tested (7.5 of 8 total)

**TL;DR:** Stress-testing `lexifier.py` against four hostile static-analysis critiques separates solved engineering traps (`GREEN`) from explicit scope boundaries (`AMBER` and `RED`).

| Static-Analysis Critique | Verdict | Verification & Code-Level Evidence |
| :--- | :---: | :--- |
| **1. "Regex-based TypeScript scanning will hang CI pipelines via `ReDoS` on minified JS bundles."** | **GREEN · REFUTED** | `_extract_typescript_candidates()` rejects `.min.js`, `.bundle.js`, and files `> 262,144` bytes (`256 KiB`) before reading, and walks backtick escapes with an explicit `while j < n` index loop (`0` nested regex quantifiers). |
| **2. "Automated prompt rewriting silently breaks Python syntax or drops `{template}` variables."** | **GREEN · REFUTED** | `_mask_protected()` shields code fences and placeholders; `evaluate_readiness()` rejects dropped `FINAL ANSWER:` / `<tag>` anchors as `NEEDS_POLISH`; `apply_results_to_file()` applies edits bottom-to-top and runs `ast.parse()` before touching disk. |
| **3. "Automated in-place rewriting works equally safely on TypeScript template strings."** | **AMBER · MEASURED BOUNDARY** | `apply_results_to_file()` in `skills/lexifier/scripts/lexify.py` **explicitly excludes `ts_template`** from in-place mutation because `${...}` expressions lack a stdlib TypeScript AST validator; TS prompts receive dry-run diffs, `LEXentr` scores, and SBOM entries only. |
| **4. "Python AST discovery captures dynamically constructed prompts assembled at runtime via `f\"...\".join(...)` or external YAML/DB loaders."** | **RED · HARD SCOPE LIMIT** | Static `ast.Constant(str)` inspection catches literal strings, keyword arguments, and dictionary entries, not arbitrary runtime string concatenation across multiple functions or remote database pulls; runtime middleware (`@lex_guardrail`) covers dynamic assembly in Part VI. |

---

## 7.6 How Do I Measure This Myself? (Polyglot Audit in `15` Seconds) (7.6 of 8 total)

**TL;DR:** Audit any local Python, TypeScript, or `.claude/` directory offline using zero-LLM deterministic scanning, inspect `ts_template` vs. `python_ast` vs. `text_file` counts, and confirm `NEEDS_POLISH` triggers on anchor drops.

1. **Audit an Entire Repository Without Touching Files (`--dry-run --no-ollama`):**
   ```bash
   python3 skills/lexifier/scripts/lexify.py /path/to/your/repo \
     --dry-run --no-ollama --json > /path/to/lex_audit.json
   ```
2. **Audit `lex_bench` Itself or a Single File:**
   ```bash
   python3 skills/lexifier/scripts/lexify.py prompts/pedagogical_paper_layer1_baseline.txt \
     --dry-run --no-ollama --json
   ```
3. **Run the Unit Test Gate Covering AST, TS/JS, `.claude/`, and Readiness:**
   ```bash
   PYTHONPATH=src python3 -m pytest tests/test_lexifier.py -q
   ```

---

## 7.7 Inline Offline Python Lab & Seminar Questions (7.7 of 8 total)

**TL;DR:** Run this `< 30`-second self-contained offline Python lab using `lex_bench.lexifier` and `skills/lexifier/scripts/lexify.py` to test polyglot discovery across Python, TypeScript, and `.claude/`, force a `NEEDS_POLISH` anchor-drop failure, and exercise `LexTranslationObject`, then answer five seminar questions.

### Lab 7.7 — Polyglot Discovery & Fail-Closed Custody Verification (`< 30s`, `100%` Offline)

```python
from pathlib import Path
import tempfile
from lex_bench.lexifier import (
    DEFAULT_LEX_PROFILE,
    DataStruct,
    LexTranslationObject,
    UserStory,
    discover_prompts,
    evaluate_readiness,
    extract_structural_anchors,
    lexify_candidate,
)
from lex_bench.lexical_auditor import LexicalAuditor

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / "agent.py").write_text(
        '"""Module docstring must be ignored."""\n'
        'SYSTEM_PROMPT = "You are a helpful assistant. Parse {doc} into JSON.\\nFINAL ANSWER: json"\n'
        'prompt_path = "prompts/ignored.txt"\n',
        encoding="utf-8",
    )
    (root / "repl.ts").write_text(
        "export const AGENT_PROMPT = `You are an expert coder. Analyze ${query} and return strict JSON.`;\n",
        encoding="utf-8",
    )
    (root / "vendor.min.js").write_text(
        "const SYSTEM_PROMPT = `You are an expert minified bundle that must be skipped.`;\n",
        encoding="utf-8",
    )
    cmd_dir = root / ".claude" / "commands"
    cmd_dir.mkdir(parents=True)
    (cmd_dir / "review.md").write_text(
        "Classify {pr_diff} deterministically and list findings.\n",
        encoding="utf-8",
    )

    candidates = discover_prompts(root)
    print("Discovered:", [(c.kind, c.path.name, c.symbol) for c in candidates])
    assert len(candidates) == 3, "Expected python_ast, ts_template, and .claude text_file only"

    py_res = lexify_candidate(candidates[0], use_ollama=False)
    print("Python readiness:", py_res.readiness_status, "anchors:", extract_structural_anchors(py_res.lexified_text))
    assert "{doc}" in py_res.lexified_text
    assert "FINAL ANSWER:" in py_res.lexified_text

    # Force NEEDS_POLISH by dropping an XML tag and structural header
    orig = "<role>auditor</role>\n" + ("Detail context sentence. " * 25) + "\nFINAL ANSWER: ok"
    bad_compact = "Extract deterministic rules cleanly."
    audit_bad = LexicalAuditor.audit_prompt(bad_compact, DEFAULT_LEX_PROFILE, num_ctx=8192)
    status, issues = evaluate_readiness(orig, bad_compact, audit_bad)
    print("Dropped-anchor verdict:", status, issues)
    assert status == "NEEDS_POLISH"

    # Typed UserStory + DataStruct compilation
    obj = LexTranslationObject(
        UserStory(goal="Extract strict JSON", target_register="deed_ocr", invariants=("Keep {deed_id} verbatim.",)),
        DataStruct(schema_keys=("grantor", "grantee"), constraints=("Return JSON only.",)),
    )
    compiled = obj.translate_compacted(use_ollama=False)
    print("Compiled Token 1-30 pass:", compiled.after_audit.passes_single_tuple_law)
```

Run it directly from the repository root:

```bash
PYTHONPATH=src python3 -c "import lex_bench.lexifier as l; print('Loaded lexifier ok:', hasattr(l, 'discover_prompts'))"
```

### Five Review & Discussion Questions (Static Analysis & Custody Seminar)

1. **Docstrings vs. Prompts in Python AST *(Compiler Design)*:** Why does `_extract_python_candidates()` check `parent` (`ast.Expr`) and `grandparent.body[0]` rather than filtering out all triple-quoted strings? Give a concrete example of a real production prompt that would be missed if triple-quoted strings were rejected wholesale.
2. **Defeating `ReDoS` Without a Full JS Parser *(Algorithmic Complexity)*:** Trace the exact execution steps of `_extract_typescript_candidates()` on a `200 KB` TypeScript file containing escaped backticks (`\``) inside a template literal. Explain why `i = j + 1` guarantees `O(n)` worst-case scanning and why `.min.js` + `> 262,144`-byte thresholds act as complementary guards.
3. **Why Bottom-to-Top Replacement Matters *(AST Refactoring)*:** Suppose `apply_results_to_file()` sorted AST byte edits from top to bottom (`reverse=False`) instead of bottom to top (`reverse=True`). Show mathematically what happens to the character indices of the second prompt in the same file, and explain why UTF-8 byte offsets from Python's `ast` require `.encode("utf-8")[:col_bytes].decode("utf-8")` per line.
4. **Fail-Closed Retention Floor (`15%`) vs. Over-Compression *(Ablation Trade-Off)*:** Why does `evaluate_readiness()` enforce `min_retention_ratio = 0.15` only when `words_before >= 120`? What fails on short `35`-word prompts if `0.15` were applied unconditionally, and what failed in Paper I's 999-deed ablation when retention dropped too low on long prompts?
5. **Interpreting the `1,035`-Prompt Wild Sweep *(Empirical Limits)*:** Deterministic `--no-ollama` compaction raised Single-Tuple Law pass rates from `3.9%` to `34.2%`, leaving `65.8%` unpassed. Why is leaving those `65.8%` flagged rather than hacking regexes to force `100%` essential for `READY_TO_FILE` safety?

---

## 7.8 Chapter FAQ (7.8 of 8 total)

**TL;DR:** Direct answers to five common engineering questions about polyglot prompt discovery, `ReDoS` protection, TypeScript immutability, and anchor custody.

> **Q1: Why exclude `README.md` and `tests/` during default discovery?**
> `README.md` often quotes anti-pattern examples for prose illustration, and `tests/` holds deliberate adversarial fixtures; pass `--include-tests` explicitly when auditing test suites.

> **Q2: Why does `_STRUCTURAL_HEADER_RX` match `FINAL ANSWER:`, `SOURCES:`, `Thought:`, `Action:`, and `Observation:`?**
> ReAct, LangChain, and RAG citation parsers split LLM output literally on those uppercase headers; losing even one colon breaks downstream parsing.

> **Q3: How do `_mask_protected()` and ` ```json ` blocks interact?**
> Fenced code blocks are masked first (`__LEX_CODE_n__`), then remaining outer placeholders (`__LEX_PH_n__`); unmasking restores both verbatim before `audit_prompt()` and `evaluate_readiness()`.

> **Q4: Why does `skills/lexifier/scripts/lexify.py` stay standalone Python `3.10+` stdlib?**
> External CI runners can execute discovery, `LEXentr` grading, and SBOM export without installing `lex_bench`, while `tests/test_lexifier.py` tests parity with `src/lex_bench/lexifier.py`.

> **Q5: Does `lexify_with_ollama()` ever accept an unverified model rewrite?**
> Never. Any missing sentinel (`__LEX_C_n__`, `__LEX_P_n__`), placeholder, or `extract_structural_anchors()` token causes `lexify_with_ollama()` to return `None` fail-closed.

---

## Chapter References

**TL;DR:** Primary compiler, security, Transformer attention, and empirical LEX sources supporting Chapter 7's polyglot discovery and anchor custody invariants.

1. **Church, K. W., & Hanks, P. (1990).** *Word Association Norms, Mutual Information, and Lexicography.* Computational Linguistics, 16(1), 22–29.
2. **Davis, J. C., Coghlan, C. A., Servant, F., & Lee, D. (2018).** *The Impact of Regular Expression Denial of Service (ReDoS) in Practice: An Empirical Study at the Ecosystem Scale.* Proceedings of ESEC/FSE 2018, 246–256. [`doi:10.1145/3236024.3236027`](https://doi.org/10.1145/3236024.3236027).
3. **Levy, M., Jacoby, A., & Goldberg, Y. (2024).** *Same Task, More Tokens: The Impact of Input Length on the Reasoning Performance of Large Language Models.* Proceedings of ACL 2024, 15339–15353. [`doi:10.18653/v1/2024.acl-long.818`](https://doi.org/10.18653/v1/2024.acl-long.818).
4. **Liu, N. F., Lin, K., Hewitt, J., Paranjape, A., Bevilacqua, M., Petroni, F., & Liang, P. (2024).** *Lost in the Middle: How Language Models Use Long Contexts.* TACL, 12, 157–173. [`doi:10.1162/tacl_a_00638`](https://doi.org/10.1162/tacl_a_00638).
5. **Michalove, S. (2026a).** *The Poet's Guide to the Blandness Trap: Lexical Steering & Subspace Activation in Dense and Mixture-of-Experts (MoE) LLMs* (LEX Prompting Paper I).
6. **Michalove, S. (2026b).** *Escaping the Second-Order Blandness Trap: Avoiding Large Ordinal Defects in LEX Prompting* (LEX Prompting Paper II).
7. **Michalove, S. (2026d).** *The Poet's Guide to High-Entropy Prompt Engineering: Syntagmatic Adjacency Invariance, Signal-Density Compaction, Bare-Metal Energy Economics, and Publish/Subscribe Governance Across 1,035 Production AI Prompts.* CERN Zenodo [`doi:10.5281/zenodo.25726812`](https://doi.org/10.5281/zenodo.25726812).
8. **Python Software Foundation (2026).** *`ast` — Abstract Syntax Trees (Python 3.11+ Standard Library Documentation).* [`https://docs.python.org/3/library/ast.html`](https://docs.python.org/3/library/ast.html).
9. **Sclar, M., Choi, Y., Tsvetkov, Y., & Suhr, A. (2024).** *Quantifying Language Models' Sensitivity to Spurious Features in Prompt Design.* ICLR 2024. [arXiv:2310.11324](https://arxiv.org/abs/2310.11324).
10. **Xiao, G., Tian, Y., Chen, B., Han, S., & Lewis, M. (2024).** *Efficient Streaming Language Models with Attention Sinks.* ICLR 2024. [arXiv:2309.17453](https://arxiv.org/abs/2309.17453).
11. **Zheng, M., Pei, J., Logeswaran, L., Lee, M., & Jurgens, D. (2024).** *When "A Helpful Assistant" Is Not Really Helpful: Personas in System Prompts Do Not Improve Performances of Large Language Models.* Findings of EMNLP 2024, 15126–15154. [`doi:10.18653/v1/2024.findings-emnlp.888`](https://doi.org/10.18653/v1/2024.findings-emnlp.888).
