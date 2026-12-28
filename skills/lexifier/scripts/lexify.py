#!/usr/bin/env python3
"""Standalone portable LEX prompt auditor and rewriter (Python 3.10+ stdlib only).

Works both inside poets-guide-lex-ai-laws and as a standalone syndicated skill.
Default mode is dry-run with Ollama semantic rewriting (gemma4:12b) and
fail-closed placeholder verification; pass --no-ollama for zero-LLM mode.
"""

from __future__ import annotations

import argparse
import ast
import difflib
import json
import math
import os
import re
import sys
import urllib.error
import urllib.request
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable, Sequence

_ACTION_VERBS = (
    "extract", "classify", "audit", "validate", "parse", "return", "emit",
    "generate", "analyze", "summarize", "synthesize", "transform", "verify",
    "map", "filter", "refactor", "diagnose", "score", "rank", "convert",
    "arbitrate", "bound", "quarantine", "disclose", "choreograph", "block",
    "expand", "recast", "ground",
)
_TECH_ADJECTIVES = (
    "json", "yaml", "sql", "csv", "markdown", "deterministic", "strict",
    "canonical", "atomic", "factual", "concise", "verbatim", "structured",
    "schema", "exact", "immutable", "ranked", "continuous", "ungraded",
    "linear", "optical", "contiguous", "physical",
)
_STRUCT_MODIFIERS = (
    "only", "fields", "format", "constraints", "rules", "steps", "output",
    "schema", "keys",
)
_BANNED_OPENERS = (
    "you are an expert", "you are a helpful", "you are a world-class",
    "you are an ai", "as an ai", "please carefully", "best practices",
    "i want you to", "could you please", "thank you",
)
_GLOBAL_BLANDNESS_OPERATORS = (
    "cinematic", "photorealistic", "warm", "moody", "dramatic",
    "masterpiece", "stunning", "hyperrealistic",
)
_PROMPT_NAME_HINTS = ("prompt", "system", "instruction", "persona", "directive")
_NON_PROMPT_NAME_SUFFIXES = ("_path", "_file", "_dir", "_url", "_uri", "negative_prompt")
_SKIP_DIRS = {
    ".git", ".hg", ".svn", ".venv", "venv", "node_modules",
    "__pycache__", ".pytest_cache", "dist", "build",
}

_WORD_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9'_-]*")
_CODE_BLOCK_RX = re.compile(r"```[\s\S]*?```", re.M)
_PLACEHOLDER_RX = re.compile(r"(\{\{[^}]+\}\}|<<[^>]+>>|\$\{[^}]+\}|\{[A-Za-z_][A-Za-z0-9_]*\})")
_PROMPT_CONTENT_RX = re.compile(
    r"(?:you are (?:an? |the )?(?:expert|helpful|ai|assistant|senior|world-class)|"
    r"as an ai|please carefully|your task is to|act as (?:a|an)|"
    r"follow these (?:rules|instructions)|return (?:only )?(?:valid )?json)",
    re.I,
)
_BOILERPLATE_SENTENCE_RX = re.compile(
    r"^(?:"
    r"you are (?:an? |the )?(?:helpful|expert|world-class|experienced|senior|friendly|knowledgeable)?\s*"
    r"(?:ai\s+)?(?:assistant|expert|engineer|architect|writer|analyst|specialist|model)[^,.!?\n]*[,.!?]\s*|"
    r"as an ai[^,.!?\n]*[,.!?]\s*|"
    r"i want you to\s+|could you please\s+|please carefully\s+|"
    r"thank you(?:\s+in\s+advance)?[.!]?\s*)",
    re.I,
)
_FILLER_PHRASES_RX = (
    (re.compile(r"\bplease\s+(?:make sure|be sure|ensure|remember)\s+(?:to|that)\s+", re.I), ""),
    (re.compile(r"\b(?:make sure|be sure)\s+(?:to|that)\s+", re.I), ""),
    (re.compile(r"\bit is (?:very )?important (?:to|that you)\s+", re.I), ""),
    (re.compile(r"\byou should (?:always )?", re.I), ""),
    (re.compile(r"\bkindly\s+", re.I), ""),
    (re.compile(r"\bplease\s+", re.I), ""),
    (re.compile(r"\bfollow(?:ing)? best practices\b[,;:]?\s*", re.I), ""),
    (re.compile(r"\bin order to\b", re.I), "to"),
)


@dataclass(frozen=True)
class AuditReport:
    """Audit metrics for Token 1-30 anchor density, banned openers, and KV headroom."""

    token_count: int
    word_count: int
    front_load_hits: dict[str, int]
    front_load_density: float
    syntagmatic_adjacency_pass: bool
    banned_openers_found: tuple[str, ...]
    kv_headroom_ratio: float
    kv_headroom_pass: bool
    passes_single_tuple_law: bool


@dataclass(frozen=True)
class PromptCandidate:
    """A prompt literal discovered in Python source code or a prompt text file."""

    path: Path
    kind: str
    symbol: str
    line_start: int
    line_end: int
    col_offset: int
    end_col_offset: int
    text: str


@dataclass(frozen=True)
class LexifyResult:
    """Before/after audit and rewritten prompt text for a single candidate."""

    candidate: PromptCandidate
    lexified_text: str
    before_audit: AuditReport
    after_audit: AuditReport
    word_delta_pct: float
    token_delta_pct: float
    warnings: tuple[str, ...]
    changed: bool

    def unified_diff(self) -> str:
        """Return a unified diff comparing original and LEXified prompt text."""
        header = f"{self.candidate.path}:{self.candidate.line_start} ({self.candidate.symbol})"
        return "".join(
            difflib.unified_diff(
                self.candidate.text.splitlines(keepends=True),
                self.lexified_text.splitlines(keepends=True),
                fromfile=f"a/{header}",
                tofile=f"b/{header}",
            )
        )


@dataclass(frozen=True)
class UserStory:
    """Empirical user story defining operational goal, register, and non-negotiable invariants."""

    goal: str
    target_register: str
    invariants: tuple[str, ...] = ()
    preserve_placeholders: bool = True


@dataclass(frozen=True)
class DataStruct:
    """Typed data structure isolating allowlisted schema keys and payload from prose."""

    schema_keys: tuple[str, ...]
    allowlist_columns: frozenset[str] = frozenset()
    constraints: tuple[str, ...] = ()
    source_payload: str = ""


@dataclass(frozen=True)
class LexTranslationObject:
    """Binds a UserStory and DataStruct to Compacted vs. Non-Dense LEX translation methods."""

    user_story: UserStory
    data_struct: DataStruct

    def _render_base_prompt(self) -> str:
        """Render a structured prompt from the bound UserStory and DataStruct."""
        keys = ", ".join(self.data_struct.schema_keys) if self.data_struct.schema_keys else "structured output"
        inv = " ".join(self.user_story.invariants)
        cons = " ".join(self.data_struct.constraints)
        parts = [f"{self.user_story.goal} ({self.user_story.target_register}; keys: {keys}).", inv, cons]
        if self.data_struct.source_payload:
            parts.append(self.data_struct.source_payload)
        return "\n".join(p.strip() for p in parts if p and p.strip())

    def translate_compacted(
        self,
        *,
        num_ctx: int = 8192,
        use_ollama: bool = True,
        ollama_url: str = "http://127.0.0.1:11434",
        ollama_model: str = "gemma4:12b",
    ) -> LexifyResult:
        """Execute Single-Tuple Compacted LEX translation (<=400 words, >=35% KV headroom)."""
        raw = self._render_base_prompt()
        cand = PromptCandidate(Path("<translation>"), "text_file", "LexTranslationObject.compacted", 1, 1, 0, 0, raw)
        return lexify_candidate(
            cand,
            num_ctx=num_ctx,
            use_ollama=use_ollama,
            ollama_url=ollama_url,
            ollama_model=ollama_model,
        )

    def translate_non_dense(self, *, num_ctx: int = 8192) -> LexifyResult:
        """Execute Non-Dense (Sparse MoE / full-span) LEX translation preserving full detail."""
        raw = self._render_base_prompt()
        cand = PromptCandidate(Path("<translation>"), "text_file", "LexTranslationObject.non_dense", 1, 1, 0, 0, raw)
        return lexify_candidate(cand, num_ctx=num_ctx, use_ollama=False)


def estimate_tokens(text: str) -> int:
    """Estimate token count deterministically (~1.33 tokens per word)."""
    words = len(_WORD_RE.findall(text))
    return int(math.ceil(words * 1.33)) if words else 0


def _has_syntagmatic_adjacency(
    opening_window: list[str],
    verbs: tuple[str, ...],
    targets: tuple[str, ...],
    max_gap: int = 3,
) -> bool:
    """Return True when an action verb and technical/structural target sit within max_gap tokens."""
    verb_set = set(verbs)
    target_set = set(targets)
    for i, tok in enumerate(opening_window):
        if tok in verb_set:
            lo = max(0, i - max_gap)
            hi = min(len(opening_window), i + max_gap + 1)
            if any(opening_window[j] in target_set for j in range(lo, hi) if j != i):
                return True
    return False


def audit_prompt(text: str, *, num_ctx: int = 8192) -> AuditReport:
    """Audit a prompt for Token 1-30 Three-Pillar hits, syntagmatic adjacency, banned openers, and KV headroom."""
    words = _WORD_RE.findall(text)
    word_count = len(words)
    token_count = estimate_tokens(text)
    window_words = max(1, int(30 / 1.33))
    opening_window = [w.lower() for w in words[:window_words]]
    opening_set = set(opening_window)

    def _hits(terms: tuple[str, ...]) -> int:
        """Count distinct anchor terms present in the opening 30-token window."""
        return sum(1 for t in terms if t in opening_set)

    hits = {
        "action_verb": _hits(_ACTION_VERBS),
        "technical_adj": _hits(_TECH_ADJECTIVES),
        "structural_mod": _hits(_STRUCT_MODIFIERS),
    }
    density = round(sum(hits.values()) / float(max(1, len(opening_window))), 4)
    adjacency_ok = _has_syntagmatic_adjacency(
        opening_window,
        _ACTION_VERBS,
        _TECH_ADJECTIVES + _STRUCT_MODIFIERS,
    )
    lowered = text.lower()
    banned = tuple(op for op in _BANNED_OPENERS if op in lowered)
    headroom = round((num_ctx - token_count) / float(num_ctx), 4) if num_ctx > 0 else 0.0
    headroom_ok = headroom >= 0.35
    passes = (
        not banned
        and hits["action_verb"] >= 1
        and (hits["technical_adj"] >= 1 or hits["structural_mod"] >= 1)
        and adjacency_ok
        and headroom_ok
    )
    return AuditReport(
        token_count=token_count,
        word_count=word_count,
        front_load_hits=hits,
        front_load_density=density,
        syntagmatic_adjacency_pass=adjacency_ok,
        banned_openers_found=banned,
        kv_headroom_ratio=headroom,
        kv_headroom_pass=headroom_ok,
        passes_single_tuple_law=passes,
    )


def _name_matches_hint(name: str) -> bool:
    """Return True if an identifier name looks like a prompt variable rather than a path."""
    low = name.lower()
    if any(low.endswith(s) for s in _NON_PROMPT_NAME_SUFFIXES):
        return False
    return any(h in low for h in _PROMPT_NAME_HINTS)


def _is_prompt_string(value: str, *, hinted: bool) -> bool:
    """Filter out URLs, file paths, regexes, and short non-prompt literals."""
    s = value.strip()
    if len(s) < (25 if hinted else 50):
        return False
    if "://" in s and "\n" not in s and " " not in s:
        return False
    if "\n" not in s and " " not in s and ("/" in s or s.endswith((".txt", ".md", ".json", ".yaml"))):
        return False
    if s.startswith(("(?: ", "(?:", "^(?:")):
        return False
    return True if hinted else bool(_PROMPT_CONTENT_RX.search(s))


def _extract_python_candidates(path: Path) -> list[PromptCandidate]:
    """Parse a Python file's AST and extract embedded prompt string literals."""
    src = path.read_text(encoding="utf-8", errors="ignore")
    try:
        tree = ast.parse(src, filename=str(path))
    except (SyntaxError, ValueError):
        return []
    parent_map = {c: p for p in ast.walk(tree) for c in ast.iter_child_nodes(p)}
    seen: set[tuple[int, int, int, int]] = set()
    out: list[PromptCandidate] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Constant) or not isinstance(node.value, str):
            continue
        if node.lineno is None or node.end_lineno is None:
            continue
        parent = parent_map.get(node)
        if isinstance(parent, ast.Expr):
            grand = parent_map.get(parent)
            if isinstance(grand, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                if grand.body and grand.body[0] is parent:
                    continue
        symbol, hinted = "<literal>", False
        if isinstance(parent, ast.Assign) and parent.targets and isinstance(parent.targets[0], ast.Name):
            symbol = parent.targets[0].id
            hinted = _name_matches_hint(symbol)
        elif isinstance(parent, ast.AnnAssign) and isinstance(parent.target, ast.Name):
            symbol = parent.target.id
            hinted = _name_matches_hint(symbol)
        elif isinstance(parent, ast.keyword) and parent.arg:
            symbol = f"{parent.arg}="
            hinted = _name_matches_hint(parent.arg)
        elif isinstance(parent, ast.Dict):
            for k, v in zip(parent.keys, parent.values):
                if v is node and isinstance(k, ast.Constant) and isinstance(k.value, str):
                    symbol = f"dict[{k.value!r}]"
                    if _name_matches_hint(k.value) or k.value.lower() == "content":
                        hinted = k.value.lower() != "content" or _PROMPT_CONTENT_RX.search(node.value) is not None
                    break
        if not _is_prompt_string(node.value, hinted=hinted):
            continue
        span = (node.lineno, node.end_lineno, node.col_offset, node.end_col_offset or 0)
        if span in seen:
            continue
        seen.add(span)
        out.append(PromptCandidate(path, "python_ast", symbol, *span, node.value))
    out.sort(key=lambda c: (c.line_start, c.col_offset))
    return out


def discover_prompts(target: Path, *, include_tests: bool = False) -> list[PromptCandidate]:
    """Discover embedded Python AST prompts and standalone prompt files under target."""
    if target.is_file():
        files: Iterable[Path] = [target]
    else:
        files = []
        for dirpath, dirnames, filenames in os.walk(target):
            dirnames[:] = [
                d for d in sorted(dirnames)
                if not d.startswith(".") and d not in _SKIP_DIRS and (include_tests or d not in ("tests", "test"))
            ]
            for fn in sorted(filenames):
                if fn.startswith("._"):
                    continue
                p = Path(dirpath) / fn
                if p.suffix.lower() == ".py":
                    if not include_tests and (fn.startswith("test_") or fn.endswith("_test.py")):
                        continue
                    files.append(p)
                elif p.suffix.lower() in (".txt", ".md") and "prompt" in str(p).lower():
                    files.append(p)
    out: list[PromptCandidate] = []
    for f in files:
        if f.suffix.lower() == ".py":
            out.extend(_extract_python_candidates(f))
        elif f.suffix.lower() in (".txt", ".md"):
            txt = f.read_text(encoding="utf-8", errors="ignore")
            if txt.strip():
                out.append(PromptCandidate(f, "text_file", f.name, 1, max(1, len(txt.splitlines())), 0, 0, txt))
    return out


def lexify_with_ollama(text: str, *, ollama_url: str, model: str, timeout_s: float = 120.0) -> str | None:
    """Semantically rewrite a prompt via Ollama with sentinel-masked placeholder custody."""
    tokens: dict[str, str] = {}
    masked = _CODE_BLOCK_RX.sub(lambda m: tokens.setdefault(f"__LEX_C_{len(tokens)}__", m.group(0)), text)
    masked = _PLACEHOLDER_RX.sub(lambda m: tokens.setdefault(f"__LEX_P_{len(tokens)}__", m.group(0)), masked)
    placeholders = _PLACEHOLDER_RX.findall(text)
    system_msg = (
        "Rewrite, compact, and front-load the following LLM prompt using LEX Layer-1 rules. "
        "Strip polite boilerplate ('You are an expert', 'Act as...', 'Please carefully', 'Thank you', 'best practices'). "
        "Enforce syntagmatic adjacency in Tokens 1-30: open directly with an imperative Action Verb within <= 3 tokens of its "
        "Technical Adjective or Structural target (e.g. 'Extract strict JSON', 'Audit deterministic rules'). "
        "Target <= 350 words. Preserve EVERY sentinel (__LEX_P_0__, __LEX_C_0__), placeholder, and code block VERBATIM. "
        "Output ONLY the rewritten prompt text with zero commentary or markdown wrappers."
    )
    payload = json.dumps({
        "model": model,
        "messages": [{"role": "system", "content": system_msg}, {"role": "user", "content": masked}],
        "stream": False,
        "think": False,
        "options": {"temperature": 0, "seed": 42},
    }).encode("utf-8")
    req = urllib.request.Request(
        f"{ollama_url.rstrip('/')}/api/chat",
        data=payload,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError):
        return None
    rewritten = data.get("message", {}).get("content", "").strip()
    if not rewritten:
        return None
    for k, v in tokens.items():
        if k not in rewritten:
            return None
        rewritten = rewritten.replace(k, v)
    if any(ph not in rewritten for ph in placeholders):
        return None
    return rewritten


def _ensure_p30_front_load(text: str, *, num_ctx: int) -> str:
    """Guarantee Token 1-30 P_30 syntagmatic adjacency if an LLM rewrite drifted."""
    if not text or audit_prompt(text, num_ctx=num_ctx).passes_single_tuple_law:
        return text
    cleaned = re.sub(r"^act as [^.!\n]+[.!]\s*", "", text.strip(), flags=re.I)
    if audit_prompt(cleaned, num_ctx=num_ctx).passes_single_tuple_law:
        return cleaned
    low = cleaned.lower()
    verbs = [v.capitalize() for v in _ACTION_VERBS if re.search(rf"\b{re.escape(v)}\b", low)]
    techs = [t.upper() if t in ("json", "yaml", "sql", "csv") else t for t in _TECH_ADJECTIVES if re.search(rf"\b{re.escape(t)}\b", low)]
    mods = [m for m in _STRUCT_MODIFIERS if re.search(rf"\b{re.escape(m)}\b", low)]
    v_anchor = verbs[0] if verbs else "Extract"
    t_anchor = techs[0] if techs else "deterministic"
    m_anchor = mods[0] if mods else "rules"
    return f"{v_anchor} {t_anchor} {m_anchor} strictly; zero filler.\n{cleaned}"


def lexify_candidate(
    c: PromptCandidate,
    *,
    num_ctx: int,
    use_ollama: bool,
    ollama_url: str,
    ollama_model: str,
) -> LexifyResult:
    """Run LEX auditing and Ollama-first/deterministic rewriting on a PromptCandidate."""
    before = audit_prompt(c.text, num_ctx=num_ctx)
    is_layer2 = c.text.lstrip().startswith(("[", "<<"))
    cleaned: str | None = None

    if use_ollama and not is_layer2:
        llm_out = lexify_with_ollama(c.text, ollama_url=ollama_url, model=ollama_model)
        if llm_out is not None and not audit_prompt(llm_out, num_ctx=num_ctx).banned_openers_found:
            cleaned = _ensure_p30_front_load(llm_out, num_ctx=num_ctx)

    if cleaned is None:
        tokens: dict[str, str] = {}
        masked = _CODE_BLOCK_RX.sub(lambda m: tokens.setdefault(f"__LEX_C_{len(tokens)}__", m.group(0)), c.text)
        masked = _PLACEHOLDER_RX.sub(lambda m: tokens.setdefault(f"__LEX_P_{len(tokens)}__", m.group(0)), masked)
        cleaned = masked.strip()
        for _ in range(4):
            upd = _BOILERPLATE_SENTENCE_RX.sub("", cleaned, count=1).lstrip()
            if upd == cleaned:
                break
            cleaned = upd
        for rx, repl in _FILLER_PHRASES_RX:
            cleaned = rx.sub(repl, cleaned)
        cleaned = "\n".join(re.sub(r"[ \t]{2,}", " ", ln).rstrip() for ln in cleaned.splitlines())
        cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()
        if cleaned and cleaned[0].islower():
            cleaned = cleaned[0].upper() + cleaned[1:]
        for k, v in tokens.items():
            cleaned = cleaned.replace(k, v)
        if not is_layer2 and cleaned and not audit_prompt(cleaned, num_ctx=num_ctx).passes_single_tuple_law:
            low = cleaned.lower()
            verbs = [v.capitalize() for v in _ACTION_VERBS if re.search(rf"\b{re.escape(v)}\b", low)]
            techs = [t.upper() if t in ("json", "yaml", "sql", "csv") else t for t in _TECH_ADJECTIVES if re.search(rf"\b{re.escape(t)}\b", low)]
            mods = [m for m in _STRUCT_MODIFIERS if re.search(rf"\b{re.escape(m)}\b", low)]
            cleaned = f"TASK: {', '.join(verbs[:3]) or 'Execute'} | MODE: {', '.join(techs[:3]) or 'deterministic, strict'} | {(', '.join(mods[:2]) or 'constraints, output').upper()}: no filler.\n{cleaned}"

    if c.kind == "text_file" and c.text.endswith("\n") and not cleaned.endswith("\n"):
        cleaned += "\n"
    after = audit_prompt(cleaned, num_ctx=num_ctx)
    bw, aw = max(1, len(c.text.split())), len(cleaned.split())
    bt, at = max(1, estimate_tokens(c.text)), after.token_count
    warnings: list[str] = []
    if after.word_count > 400:
        warnings.append(f"word_count={after.word_count} > 400 (consider Layer-1/Layer-2 split)")
    if not after.kv_headroom_pass:
        warnings.append(f"kv_headroom={after.kv_headroom_ratio:.2%} < 35%")
    bland = [op for op in _GLOBAL_BLANDNESS_OPERATORS if re.search(rf"\b{op}\b", cleaned.lower())]
    if bland:
        warnings.append(f"global_blandness_operators={bland}")
    return LexifyResult(
        candidate=c,
        lexified_text=cleaned,
        before_audit=before,
        after_audit=after,
        word_delta_pct=round(((aw - bw) / float(bw)) * 100.0, 2),
        token_delta_pct=round(((at - bt) / float(bt)) * 100.0, 2),
        warnings=tuple(warnings),
        changed=(cleaned != c.text),
    )


def apply_results_to_file(path: Path, results: Sequence[LexifyResult], *, backup: bool = False) -> bool:
    """Safely rewrite modified prompts in a Python or text file with ast.parse() verification."""
    changed = [r for r in results if r.changed and r.candidate.path == path]
    if not changed:
        return False
    orig = path.read_text(encoding="utf-8")
    if backup:
        path.with_suffix(path.suffix + ".bak").write_text(orig, encoding="utf-8")
    if path.suffix.lower() in (".txt", ".md"):
        txt = changed[0].lexified_text
        path.write_text(txt if txt.endswith("\n") else txt + "\n", encoding="utf-8")
        return True
    lines = orig.splitlines(keepends=True)
    starts, off = [], 0
    for ln in lines:
        starts.append(off)
        off += len(ln)

    def _idx(lineno: int, col_bytes: int) -> int:
        """Convert 1-based line number and UTF-8 byte column offset to string index."""
        return starts[lineno - 1] + len(lines[lineno - 1].encode("utf-8")[:col_bytes].decode("utf-8"))

    edits = []
    for r in changed:
        c = r.candidate
        lit = f'"""{r.lexified_text.replace(chr(92), chr(92)*2)}"""' if "\n" in r.lexified_text and '"""' not in r.lexified_text else repr(r.lexified_text)
        edits.append((_idx(c.line_start, c.col_offset), _idx(c.line_end, c.end_col_offset), lit))
    new_src = orig
    for s, e, repl in sorted(edits, key=lambda x: x[0], reverse=True):
        new_src = new_src[:s] + repl + new_src[e:]
    ast.parse(new_src, filename=str(path))
    path.write_text(new_src, encoding="utf-8")
    return True


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for standalone portable LEX prompt auditing and rewriting."""
    parser = argparse.ArgumentParser(description="Portable LEX prompt auditor & rewriter.")
    parser.add_argument("target", type=Path, help="File or repository directory to scan")
    parser.add_argument("--apply", action="store_true", help="Rewrite modified prompts in place")
    parser.add_argument("--backup", action="store_true", help="Write .bak before modifying files")
    parser.add_argument("--ctx", type=int, default=8192, help="Context window for KV headroom check")
    parser.add_argument("--ollama-url", default=os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434"), help="Ollama HTTP endpoint")
    parser.add_argument("--model", default="gemma4:12b", help="Ollama model for semantic LEX rewriting")
    parser.add_argument("--no-ollama", action="store_true", help="Disable Ollama and use deterministic fallback only")
    parser.add_argument("--include-tests", action="store_true", help="Also scan test files")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON report")
    args = parser.parse_args(argv)

    target = args.target.resolve()
    if not target.exists():
        print(f"ERROR: target not found: {target}", file=sys.stderr)
        return 2

    candidates = discover_prompts(target, include_tests=args.include_tests)
    results = [
        lexify_candidate(c, num_ctx=args.ctx, use_ollama=not args.no_ollama, ollama_url=args.ollama_url, ollama_model=args.model)
        for c in candidates
    ]
    written: list[str] = []
    if args.apply:
        by_file: dict[Path, list[LexifyResult]] = defaultdict(list)
        for r in results:
            by_file[r.candidate.path].append(r)
        for path, file_res in sorted(by_file.items()):
            if apply_results_to_file(path, file_res, backup=args.backup):
                written.append(str(path))

    if args.json:
        print(json.dumps({
            "target": str(target),
            "mode": "apply" if args.apply else "dry-run",
            "total_prompts": len(results),
            "changed_prompts": sum(1 for r in results if r.changed),
            "written_files": written,
            "results": [{
                "path": str(r.candidate.path), "kind": r.candidate.kind, "symbol": r.candidate.symbol,
                "line_start": r.candidate.line_start, "line_end": r.candidate.line_end,
                "changed": r.changed, "word_delta_pct": r.word_delta_pct, "token_delta_pct": r.token_delta_pct,
                "before": asdict(r.before_audit), "after": asdict(r.after_audit),
                "warnings": list(r.warnings), "original": r.candidate.text, "lexified": r.lexified_text,
            } for r in results],
        }, indent=2))
        return 0

    print(f"LEXIFIER ({'APPLY' if args.apply else 'DRY-RUN'}) target={target}")
    print(f"Discovered {len(results)} prompt(s); {sum(1 for r in results if r.changed)} need LEX fixes.\n")
    for r in results:
        c = r.candidate
        print(
            f"[{'MODIFIED' if r.changed else 'PASS'}] {c.path}:{c.line_start} ({c.symbol}) | "
            f"words {r.before_audit.word_count}->{r.after_audit.word_count} ({r.word_delta_pct:+.1f}%) | "
            f"tokens {r.before_audit.token_count}->{r.after_audit.token_count} ({r.token_delta_pct:+.1f}%) | "
            f"law_pass {r.before_audit.passes_single_tuple_law}->{r.after_audit.passes_single_tuple_law}"
        )
        if r.before_audit.banned_openers_found:
            print(f"  stripped_openers: {list(r.before_audit.banned_openers_found)}")
        for w in r.warnings:
            print(f"  WARNING: {w}")
        if r.changed and r.unified_diff():
            print(r.unified_diff())
    if args.apply:
        print(f"Applied updates to {len(written)} file(s).")
    elif any(r.changed for r in results):
        print("Dry-run only. Re-run with --apply to write changes.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
