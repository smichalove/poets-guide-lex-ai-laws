"""AST-aware LEX prompt auditor and deterministic rewriter ("lexifier")."""

from __future__ import annotations

import ast
import difflib
import json
import os
import re
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence

from lex_bench.compactor import SingleTupleCompactor
from lex_bench.lexicon import AnchorAuditReport, LexicalPillarProfile
from lex_bench.lexical_auditor import LexicalAuditor

DEFAULT_LEX_PROFILE = LexicalPillarProfile(
    domain_register="general_ai_code",
    action_verbs=(
        "extract",
        "classify",
        "audit",
        "validate",
        "parse",
        "return",
        "emit",
        "generate",
        "analyze",
        "summarize",
        "synthesize",
        "transform",
        "verify",
        "map",
        "filter",
        "refactor",
        "diagnose",
        "score",
        "rank",
        "convert",
        "arbitrate",
        "bound",
        "quarantine",
        "disclose",
        "choreograph",
        "block",
        "expand",
        "recast",
        "ground",
    ),
    technical_adjectives=(
        "json",
        "yaml",
        "sql",
        "csv",
        "markdown",
        "deterministic",
        "strict",
        "canonical",
        "atomic",
        "factual",
        "concise",
        "verbatim",
        "structured",
        "schema",
        "exact",
        "immutable",
        "ranked",
        "continuous",
        "ungraded",
        "linear",
        "optical",
        "contiguous",
        "physical",
    ),
    structural_modifiers=(
        "only",
        "fields",
        "format",
        "constraints",
        "rules",
        "steps",
        "output",
        "schema",
        "keys",
    ),
    banned_openers=(
        "you are an expert",
        "you are a helpful",
        "you are a world-class",
        "you are an ai",
        "as an ai",
        "please carefully",
        "best practices",
        "i want you to",
        "could you please",
        "thank you",
    ),
    front_load_window_tokens=30,
)

_PROMPT_NAME_HINTS = (
    "prompt",
    "system",
    "instruction",
    "persona",
    "directive",
)

_NON_PROMPT_NAME_SUFFIXES = (
    "_path",
    "_file",
    "_dir",
    "_url",
    "_uri",
    "negative_prompt",
)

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
    r"i want you to\s+|"
    r"could you please\s+|"
    r"please carefully\s+|"
    r"thank you(?:\s+in\s+advance)?[.!]?\s*"
    r")",
    re.I,
)

_FILLER_PHRASES_RX: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bplease\s+(?:make sure|be sure|ensure|remember)\s+(?:to|that)\s+", re.I), ""),
    (re.compile(r"\b(?:make sure|be sure)\s+(?:to|that)\s+", re.I), ""),
    (re.compile(r"\bit is (?:very )?important (?:to|that you)\s+", re.I), ""),
    (re.compile(r"\byou should (?:always )?", re.I), ""),
    (re.compile(r"\bkindly\s+", re.I), ""),
    (re.compile(r"\bplease\s+", re.I), ""),
    (re.compile(r"\bfollow(?:ing)? best practices\b[,;:]?\s*", re.I), ""),
    (re.compile(r"\bin order to\b", re.I), "to"),
)

_GLOBAL_BLANDNESS_OPERATORS = (
    "cinematic",
    "photorealistic",
    "warm",
    "moody",
    "dramatic",
    "masterpiece",
    "stunning",
    "hyperrealistic",
)

_CODE_BLOCK_RX = re.compile(r"```[\s\S]*?```", re.M)
_PLACEHOLDER_RX = re.compile(r"(\{\{[^}]+\}\}|<<[^>]+>>|\$\{[^}]+\}|\{[A-Za-z_][A-Za-z0-9_]*\})")
_STRUCTURAL_HEADER_RX = re.compile(
    r"(?:^|\n)[ \t]*(FINAL ANSWER|SOURCES|QUESTION|THOUGHT|ACTION|OBSERVATION|ANSWER|SUMMARY)\s*:",
    re.M,
)
_XML_TAG_RX = re.compile(r"</?([a-z][a-z0-9_-]{1,31})>")


def extract_structural_anchors(text: str) -> tuple[str, ...]:
    """Extract literal parser headers (e.g. FINAL ANSWER:, SOURCES:) and XML block tags."""
    anchors: set[str] = set()
    for m in _STRUCTURAL_HEADER_RX.finditer(text):
        anchors.add(f"{m.group(1)}:")
    for m in _XML_TAG_RX.finditer(text):
        anchors.add(f"<{m.group(1)}>")
    return tuple(sorted(anchors))


def evaluate_readiness(
    original: str,
    compacted: str,
    after_audit: AnchorAuditReport,
    *,
    min_retention_ratio: float = 0.15,
) -> tuple[str, tuple[str, ...]]:
    """Classify candidate readiness ('READY_TO_FILE' vs 'NEEDS_POLISH') with custody checks."""
    issues: list[str] = []
    words_before = len(original.split())
    words_after = len(compacted.split())

    if "TASK: " in compacted and " | MODE: " in compacted:
        issues.append("synthetic_fallback_header")
    if words_before > 30 and words_after >= words_before:
        issues.append(f"word_count_not_reduced ({words_before}->{words_after})")
    if not after_audit.passes_single_tuple_law:
        issues.append("single_tuple_law_failed")

    orig_anchors = set(extract_structural_anchors(original))
    comp_anchors = set(extract_structural_anchors(compacted))
    dropped_anchors = sorted(orig_anchors - comp_anchors)
    if dropped_anchors:
        issues.append(f"dropped_structural_anchors={dropped_anchors}")

    if words_before >= 120 and min_retention_ratio > 0.0:
        ratio = words_after / float(words_before)
        if ratio < min_retention_ratio:
            issues.append(f"retention_below_floor ({ratio:.3f} < {min_retention_ratio:.2f})")

    status = "NEEDS_POLISH" if issues else "READY_TO_FILE"
    return status, tuple(issues)

_SKIP_DIRS = {
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    "dist",
    "build",
}


@dataclass(frozen=True, slots=True)
class PromptCandidate:
    """A prompt literal discovered in source code or a prompt file."""

    path: Path
    kind: str  # "python_ast" | "text_file"
    symbol: str
    line_start: int
    line_end: int
    col_offset: int
    end_col_offset: int
    text: str


@dataclass(frozen=True, slots=True)
class LexifyResult:
    """Before/after audit and rewritten prompt text for a single candidate."""

    candidate: PromptCandidate
    lexified_text: str
    before_audit: AnchorAuditReport
    after_audit: AnchorAuditReport
    word_delta_pct: float
    token_delta_pct: float
    warnings: tuple[str, ...]
    changed: bool
    readiness_status: str = "READY_TO_FILE"

    def unified_diff(self) -> str:
        """Return a unified diff comparing original and LEXified prompt text."""
        rel = str(self.candidate.path)
        header = f"{rel}:{self.candidate.line_start} ({self.candidate.symbol})"
        return "".join(
            difflib.unified_diff(
                self.candidate.text.splitlines(keepends=True),
                self.lexified_text.splitlines(keepends=True),
                fromfile=f"a/{header}",
                tofile=f"b/{header}",
            )
        )


@dataclass(frozen=True, slots=True)
class UserStory:
    """Empirical user story defining operational goal, register, and non-negotiable invariants."""

    goal: str
    target_register: str
    invariants: tuple[str, ...] = ()
    preserve_placeholders: bool = True


@dataclass(frozen=True, slots=True)
class DataStruct:
    """Typed data structure isolating allowlisted schema keys and payload from prose."""

    schema_keys: tuple[str, ...]
    allowlist_columns: frozenset[str] = frozenset()
    constraints: tuple[str, ...] = ()
    source_payload: str = ""


@dataclass(frozen=True, slots=True)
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


def _name_matches_hint(name: str) -> bool:
    """Return True if an identifier name looks like a prompt variable rather than a path."""
    low = name.lower()
    if any(low.endswith(suf) for suf in _NON_PROMPT_NAME_SUFFIXES):
        return False
    return any(h in low for h in _PROMPT_NAME_HINTS)


def _is_prompt_string(value: str, *, hinted: bool) -> bool:
    """Filter out URLs, file paths, regexes, and short non-prompt literals."""
    stripped = value.strip()
    if len(stripped) < (25 if hinted else 50):
        return False
    if "://" in stripped and "\n" not in stripped and " " not in stripped:
        return False
    # Skip file-path / single-filename literals (e.g. "prompts/gemma.txt")
    if "\n" not in stripped and " " not in stripped and ("/" in stripped or stripped.endswith((".txt", ".md", ".json", ".yaml"))):
        return False
    # Skip regex pattern literals (e.g. inside auditors/lexifiers)
    if stripped.startswith(("(?: ", "(?:", "^(?:")):
        return False
    if hinted:
        return True
    return bool(_PROMPT_CONTENT_RX.search(stripped))


def _extract_python_candidates(path: Path) -> list[PromptCandidate]:
    """Parse a Python file's AST and extract embedded prompt string literals."""
    src = path.read_text(encoding="utf-8", errors="ignore")
    try:
        tree = ast.parse(src, filename=str(path))
    except (SyntaxError, ValueError):
        return []

    parent_map: dict[ast.AST, ast.AST] = {}
    for parent in ast.walk(tree):
        for child in ast.iter_child_nodes(parent):
            parent_map[child] = parent

    seen_spans: set[tuple[int, int, int, int]] = set()
    candidates: list[PromptCandidate] = []

    for node in ast.walk(tree):
        if not isinstance(node, ast.Constant) or not isinstance(node.value, str):
            continue
        if node.lineno is None or node.end_lineno is None:
            continue

        parent = parent_map.get(node)
        # Skip module/class/function docstrings unless explicitly prompt-like
        if isinstance(parent, ast.Expr):
            grand = parent_map.get(parent)
            if isinstance(grand, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                if grand.body and grand.body[0] is parent:
                    continue

        symbol = "<literal>"
        hinted = False
        if isinstance(parent, ast.Assign) and parent.targets:
            t = parent.targets[0]
            if isinstance(t, ast.Name):
                symbol = t.id
                hinted = _name_matches_hint(t.id)
        elif isinstance(parent, ast.AnnAssign) and isinstance(parent.target, ast.Name):
            symbol = parent.target.id
            hinted = _name_matches_hint(parent.target.id)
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
        if span in seen_spans:
            continue
        seen_spans.add(span)
        candidates.append(
            PromptCandidate(
                path=path,
                kind="python_ast",
                symbol=symbol,
                line_start=node.lineno,
                line_end=node.end_lineno,
                col_offset=node.col_offset,
                end_col_offset=node.end_col_offset or 0,
                text=node.value,
            )
        )

    candidates.sort(key=lambda c: (c.line_start, c.col_offset))
    return candidates


_TS_IDENT_ASSIGN_RE = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)\s*(?::[^=\n]{1,60})?=\s*$")


def _extract_typescript_candidates(path: Path) -> list[PromptCandidate]:
    """Extract prompt template literals in O(n) time from TypeScript/JS REPL source files."""
    if path.name.lower().endswith((".min.js", ".bundle.js")):
        return []
    try:
        if path.stat().st_size > 262_144:
            return []
    except OSError:
        return []
    src = path.read_text(encoding="utf-8", errors="ignore")
    n = len(src)
    candidates: list[PromptCandidate] = []
    i = 0

    while i < n:
        pos = src.find("`", i)
        if pos == -1:
            break
        # Linear scan to matching unescaped closing backtick (zero regex backtracking)
        j = pos + 1
        while j < n:
            ch = src[j]
            if ch == "\\":
                j += 2
                continue
            if ch == "`":
                break
            j += 1
        if j >= n:
            break
        body = src[pos + 1 : j]
        i = j + 1
        if len(body) < 60 or len(body) > 32_000:
            continue
        prefix = src[max(0, pos - 96) : pos]
        m_id = _TS_IDENT_ASSIGN_RE.search(prefix)
        sym = m_id.group(1) if m_id else "<ts_template>"
        hinted = _name_matches_hint(sym) if m_id else False
        if not hinted and len(body) < 120:
            continue
        if not _is_prompt_string(body, hinted=hinted):
            continue
        if not hinted and not _PROMPT_CONTENT_RX.search(body):
            continue
        line_start = src.count("\n", 0, pos) + 1
        line_end = line_start + body.count("\n")
        candidates.append(
            PromptCandidate(
                path=path,
                kind="ts_template",
                symbol=sym,
                line_start=line_start,
                line_end=line_end,
                col_offset=0,
                end_col_offset=0,
                text=body,
            )
        )

    candidates.sort(key=lambda c: c.line_start)
    return candidates


def _is_agent_markdown_prompt(path: Path) -> bool:
    """Return True for prompt/skill/command/agent Markdown instruction files."""
    fn_lower = path.name.lower()
    if fn_lower == "readme.md":
        return False
    if "prompt" in str(path).lower():
        return True
    if fn_lower == "skill.md":
        return True
    parent_lower = path.parent.name.lower()
    if parent_lower in ("commands", "agents", "prompts"):
        return True
    return False


def discover_prompts(
    target: Path,
    *,
    include_tests: bool = False,
) -> list[PromptCandidate]:
    """Discover prompt literals in Python, TypeScript/JS REPLs, and skill/command/agent Markdown."""
    if target.is_file():
        files: Iterable[Path] = [target]
    else:
        found: list[Path] = []
        for dirpath, dirnames, filenames in os.walk(target):
            dirnames[:] = [
                d
                for d in sorted(dirnames)
                if (d == ".claude" or not d.startswith("."))
                and d not in _SKIP_DIRS
                and (include_tests or d not in ("tests", "test", "__tests__"))
            ]
            for fn in sorted(filenames):
                if fn.startswith("._"):
                    continue
                p = Path(dirpath) / fn
                suf = p.suffix.lower()
                if suf == ".py":
                    if not include_tests and (fn.startswith("test_") or fn.endswith("_test.py")):
                        continue
                    found.append(p)
                elif suf in (".ts", ".tsx", ".js", ".mjs"):
                    if not include_tests and (
                        ".test." in fn.lower() or ".spec." in fn.lower() or fn.lower().endswith(".d.ts")
                    ):
                        continue
                    found.append(p)
                elif suf in (".txt", ".md") and _is_agent_markdown_prompt(p):
                    found.append(p)
        files = found

    results: list[PromptCandidate] = []
    for f in files:
        suf = f.suffix.lower()
        if suf == ".py":
            results.extend(_extract_python_candidates(f))
        elif suf in (".ts", ".tsx", ".js", ".mjs"):
            results.extend(_extract_typescript_candidates(f))
        elif suf in (".txt", ".md"):
            txt = f.read_text(encoding="utf-8", errors="ignore")
            if txt.strip():
                results.append(
                    PromptCandidate(
                        path=f,
                        kind="text_file",
                        symbol=f.name,
                        line_start=1,
                        line_end=max(1, len(txt.splitlines())),
                        col_offset=0,
                        end_col_offset=0,
                        text=txt,
                    )
                )
    return results


def _mask_protected(text: str) -> tuple[str, dict[str, str]]:
    """Temporarily replace fenced code blocks and template placeholders with sentinel tokens."""
    tokens: dict[str, str] = {}

    def _sub_code(m: re.Match[str]) -> str:
        """Mask a fenced code block."""
        key = f"__LEX_CODE_{len(tokens)}__"
        tokens[key] = m.group(0)
        return key

    def _sub_ph(m: re.Match[str]) -> str:
        """Mask a template placeholder."""
        key = f"__LEX_PH_{len(tokens)}__"
        tokens[key] = m.group(0)
        return key

    masked = _CODE_BLOCK_RX.sub(_sub_code, text)
    masked = _PLACEHOLDER_RX.sub(_sub_ph, masked)
    return masked, tokens


def _unmask_protected(text: str, tokens: dict[str, str]) -> str:
    """Restore previously masked code blocks and template placeholders."""
    for key, val in tokens.items():
        text = text.replace(key, val)
    return text


def _build_front_load_header(text: str, profile: LexicalPillarProfile) -> str:
    """Build a natural, compact Token 1-30 Three-Pillar anchor sentence from terms in text."""
    low = text.lower()
    verbs = [v.capitalize() for v in profile.action_verbs if re.search(rf"\b{re.escape(v)}\b", low)]
    techs = [t.upper() if t in ("json", "yaml", "sql", "csv") else t for t in profile.technical_adjectives if re.search(rf"\b{re.escape(t)}\b", low)]
    mods = [m for m in profile.structural_modifiers if re.search(rf"\b{re.escape(m)}\b", low)]

    v_anchor = verbs[0] if verbs else (profile.action_verbs[0].capitalize() if profile.action_verbs else "Extract")
    t_anchor = techs[0] if techs else ("deterministic" if "deterministic" in profile.technical_adjectives else (profile.technical_adjectives[0] if profile.technical_adjectives else "deterministic"))
    m_anchor = mods[0] if mods else ("output" if "output" in profile.structural_modifiers else (profile.structural_modifiers[0] if profile.structural_modifiers else "output"))
    if t_anchor.lower() == "json":
        return f"{v_anchor} strict JSON output."
    if m_anchor.lower() == "only":
        return f"{v_anchor} {t_anchor} output only."
    return f"{v_anchor} {t_anchor} {m_anchor}."


def lexify_with_ollama(
    text: str,
    *,
    ollama_url: str = "http://127.0.0.1:11434",
    model: str = "gemma4:12b",
    timeout_s: float = 120.0,
) -> str | None:
    """Semantically rewrite & compact a prompt via Ollama with sentinel-masked custody."""
    masked, protected = _mask_protected(text)
    placeholders = _PLACEHOLDER_RX.findall(text)
    system_msg = (
        "Rewrite, compact, and front-load the following LLM prompt using LEX Layer-1 rules. "
        "Strip polite boilerplate ('You are an expert', 'Act as...', 'Please carefully', 'Thank you', 'best practices'). "
        "Enforce syntagmatic adjacency in Tokens 1-30: open directly with an imperative Action Verb within <= 3 tokens of its "
        "Technical Adjective or Structural target (e.g. 'Extract strict JSON', 'Audit deterministic rules'). "
        "Target <= 350 words while keeping at least one concise formatting example when parser labels exist. "
        "Preserve EVERY sentinel (__LEX_PH_0__, __LEX_CODE_0__), placeholder, code block, XML tag, and literal parser label "
        "(e.g. FINAL ANSWER:, SOURCES:, Thought:, Action:, Observation:) VERBATIM. "
        "Output ONLY the rewritten prompt text with zero commentary or markdown wrappers."
    )
    payload = json.dumps({
        "model": model,
        "messages": [
            {"role": "system", "content": system_msg},
            {"role": "user", "content": masked},
        ],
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
    for sentinel in protected:
        if sentinel not in rewritten:
            return None
    rewritten = _unmask_protected(rewritten, protected)
    # Fail closed if any template placeholder was dropped or altered
    for ph in placeholders:
        if ph not in rewritten:
            return None
    return rewritten


def _ensure_p30_post_llm(
    text: str,
    profile: LexicalPillarProfile,
    *,
    num_ctx: int,
) -> str:
    """Ensure Token 1-30 P_30 syntagmatic adjacency after Ollama semantic compaction."""
    if not text or LexicalAuditor.audit_prompt(text, profile, num_ctx=num_ctx).passes_single_tuple_law:
        return text
    cleaned = re.sub(r"^act as [^.!\n]+[.!]\s*", "", text.strip(), flags=re.I)
    if LexicalAuditor.audit_prompt(cleaned, profile, num_ctx=num_ctx).passes_single_tuple_law:
        return cleaned
    lead = _build_front_load_header(cleaned, profile)
    return f"{lead}\n{cleaned}"


def lexify_text(
    text: str,
    *,
    profile: LexicalPillarProfile = DEFAULT_LEX_PROFILE,
    num_ctx: int = 8192,
    use_ollama: bool = True,
    ollama_url: str = "http://127.0.0.1:11434",
    ollama_model: str = "gemma4:12b",
) -> tuple[str, AnchorAuditReport, AnchorAuditReport, tuple[str, ...]]:
    """Apply LEX Layer-1/2 hygiene, compaction, and Token 1-30 front-loading (Ollama-first)."""
    before = LexicalAuditor.audit_prompt(text, profile, num_ctx=num_ctx)
    is_layer2_template = text.lstrip().startswith(("[", "<<"))

    if use_ollama and not is_layer2_template:
        llm_out = lexify_with_ollama(text, ollama_url=ollama_url, model=ollama_model)
        if llm_out is not None:
            if not LexicalAuditor.audit_prompt(llm_out, profile, num_ctx=num_ctx).banned_openers_found:
                repaired = _ensure_p30_post_llm(llm_out, profile, num_ctx=num_ctx)
                after_llm = LexicalAuditor.audit_prompt(repaired, profile, num_ctx=num_ctx)
                warnings_llm: list[str] = []
                if after_llm.word_count > 400:
                    warnings_llm.append(f"word_count={after_llm.word_count} > 400 (consider Layer-1/Layer-2 split)")
                if not after_llm.kv_headroom_pass:
                    warnings_llm.append(f"kv_headroom={after_llm.kv_headroom_ratio:.2%} < 35%")
                return repaired, before, after_llm, tuple(warnings_llm)

    masked, protected = _mask_protected(text)

    cleaned = masked.strip()
    # Iteratively strip leading boilerplate sentences/clauses
    for _ in range(4):
        updated = _BOILERPLATE_SENTENCE_RX.sub("", cleaned, count=1).lstrip()
        if updated == cleaned:
            break
        cleaned = updated

    for rx, repl in _FILLER_PHRASES_RX:
        cleaned = rx.sub(repl, cleaned)

    # Normalize spacing & capitalize first letter if lowered by stripping
    lines = [re.sub(r"[ \t]{2,}", " ", ln).rstrip() for ln in cleaned.splitlines()]
    cleaned = "\n".join(lines)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()
    if cleaned and cleaned[0].islower():
        cleaned = cleaned[0].upper() + cleaned[1:]

    cleaned = _unmask_protected(cleaned, protected)
    mid_audit = LexicalAuditor.audit_prompt(cleaned, profile, num_ctx=num_ctx)

    # Front-load Token 1-30 Three-Pillar anchor header if opening lacks action or tech/struct hits
    # (Skip Layer-2 user templates that begin with structural slot markers like [CHAPTER ANCHOR] or <<...>>)
    is_layer2_template = cleaned.startswith("[") or cleaned.startswith("<<")
    if not is_layer2_template and not mid_audit.passes_single_tuple_law and cleaned:
        header = _build_front_load_header(cleaned, profile)
        cleaned = f"{header}\n{cleaned}"

    after = LexicalAuditor.audit_prompt(cleaned, profile, num_ctx=num_ctx)

    warnings: list[str] = []
    if after.word_count > 400:
        warnings.append(f"word_count={after.word_count} > 400 (consider Layer-1/Layer-2 split)")
    if not after.kv_headroom_pass:
        warnings.append(f"kv_headroom={after.kv_headroom_ratio:.2%} < 35%")
    low_after = cleaned.lower()
    bland_hits = [op for op in _GLOBAL_BLANDNESS_OPERATORS if re.search(rf"\b{op}\b", low_after)]
    if bland_hits:
        warnings.append(f"global_blandness_operators={bland_hits}")

    return cleaned, before, after, tuple(warnings)


def lexify_candidate(
    candidate: PromptCandidate,
    *,
    profile: LexicalPillarProfile = DEFAULT_LEX_PROFILE,
    num_ctx: int = 8192,
    use_ollama: bool = True,
    ollama_url: str = "http://127.0.0.1:11434",
    ollama_model: str = "gemma4:12b",
    min_retention_ratio: float = 0.15,
) -> LexifyResult:
    """Run LEX auditing and rewriting on a discovered PromptCandidate."""
    lexified, before, after, warnings = lexify_text(
        candidate.text,
        profile=profile,
        num_ctx=num_ctx,
        use_ollama=use_ollama,
        ollama_url=ollama_url,
        ollama_model=ollama_model,
    )
    if candidate.kind == "text_file" and candidate.text.endswith("\n") and not lexified.endswith("\n"):
        lexified = lexified + "\n"
    delta = SingleTupleCompactor.compute_compaction_delta(candidate.text, lexified)
    readiness_status, readiness_warnings = evaluate_readiness(
        candidate.text,
        lexified,
        after,
        min_retention_ratio=min_retention_ratio,
    )
    all_warnings = tuple(dict.fromkeys((*warnings, *readiness_warnings)))
    return LexifyResult(
        candidate=candidate,
        lexified_text=lexified,
        before_audit=before,
        after_audit=after,
        word_delta_pct=delta["word_delta_pct"],
        token_delta_pct=delta["token_delta_pct"],
        warnings=all_warnings,
        changed=(lexified != candidate.text),
        readiness_status=readiness_status,
    )


def _format_python_string_literal(text: str) -> str:
    """Format a Python string literal safely, using triple quotes for multiline prompts."""
    if "\n" in text and '"""' not in text:
        escaped = text.replace("\\", "\\\\")
        return f'"""{escaped}"""'
    return repr(text)


def apply_results_to_file(
    path: Path,
    results: Sequence[LexifyResult],
    *,
    backup: bool = False,
) -> bool:
    """Safely rewrite modified prompts in a Python or text file. Returns True if written."""
    changed_results = [r for r in results if r.changed and r.candidate.path == path]
    if not changed_results:
        return False

    original_src = path.read_text(encoding="utf-8")
    if backup:
        path.with_suffix(path.suffix + ".bak").write_text(original_src, encoding="utf-8")

    if path.suffix.lower() in (".txt", ".md"):
        new_text = changed_results[0].lexified_text
        if not new_text.endswith("\n"):
            new_text += "\n"
        path.write_text(new_text, encoding="utf-8")
        return True

    # Python AST byte/char offset replacement (bottom-to-top to preserve offsets)
    lines = original_src.splitlines(keepends=True)
    line_starts: list[int] = []
    offset = 0
    for ln in lines:
        line_starts.append(offset)
        offset += len(ln)

    def _to_char_idx(lineno: int, col_bytes: int) -> int:
        """Convert 1-based line number and UTF-8 byte column offset to string index."""
        ln_bytes = lines[lineno - 1].encode("utf-8")
        prefix_chars = len(ln_bytes[:col_bytes].decode("utf-8"))
        return line_starts[lineno - 1] + prefix_chars

    edits: list[tuple[int, int, str]] = []
    for r in changed_results:
        c = r.candidate
        start = _to_char_idx(c.line_start, c.col_offset)
        end = _to_char_idx(c.line_end, c.end_col_offset)
        edits.append((start, end, _format_python_string_literal(r.lexified_text)))

    new_src = original_src
    for start, end, repl in sorted(edits, key=lambda x: x[0], reverse=True):
        new_src = new_src[:start] + repl + new_src[end:]

    # Fail-closed syntax verification before touching disk
    ast.parse(new_src, filename=str(path))
    path.write_text(new_src, encoding="utf-8")
    return True
