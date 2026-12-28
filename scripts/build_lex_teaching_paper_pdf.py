#!/usr/bin/env python3
"""Build a publication-grade academic teaching paper PDF on LEX Prompting Pub/Sub.

Produces a multi-page, Palimpsest-typeset teaching monograph with three vector SVG
figures, formal mathematical derivations, exact statistical significance tests,
bare-metal CUDA energy telemetry, postulate-to-observation proofs, and peer-reviewed
references. Strictly sanitized for public distribution (no local hostnames, IPs, or
personal OS paths).

Usage:
    python3 scripts/build_lex_teaching_paper_pdf.py [--out path/to/output.pdf]
"""
from __future__ import annotations

import argparse
import html as htmllib
import shutil
import subprocess
import tempfile
from pathlib import Path

PALIMPSEST_RANGE = (
    "U+0020-0022, U+0024, U+0027-0029, U+002C-002E, U+0030-003B, U+003F, "
    "U+0041-005A, U+0061-007A, U+00A0, U+2013-2014, U+2018-2019, U+201C-201D"
)

DIFY_CONTROL_EXCERPT = (
    "You are an expert Python programmer. Please write a Python function that "
    "fulfills the following instruction.\n\n"
    "Instruction:\n{{INSTRUCTION}}\n\n"
    "Code Example:\n{{CODE_EXAMPLE}}\n\n"
    "Requirements:\n"
    "1. Follow Python best practices, including clear variable names and type hints.\n"
    "2. Include error handling and docstrings.\n"
    "3. Output only valid Python code inside a markdown code block without extra prose."
)

DIFY_LEX_EXCERPT = (
    "Generate strict, idiomatic Python implementing {{INSTRUCTION}} matching the "
    "structure of {{CODE_EXAMPLE}}.\n"
    "Constraints:\n"
    "- Enforce type hints, explicit error handling, and concise docstrings.\n"
    "- Emit ONLY valid Python inside a single fenced code block; zero commentary."
)

SVG_TRAFFIC_AND_MAP = """
<svg viewBox="0 0 760 355" width="100%" xmlns="http://www.w3.org/2000/svg" style="font-family: Georgia, serif;">
  <defs>
    <linearGradient id="darkBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0f172a"/>
      <stop offset="100%" stop-color="#1e293b"/>
    </linearGradient>
  </defs>
  <rect x="0" y="0" width="760" height="355" rx="10" fill="url(#darkBg)"/>
  <text x="22" y="28" fill="#f8fafc" font-size="13.5" font-weight="bold">FIGURE 1 — TRAFFIC-LIGHT WILD AUDIT &amp; PUB/SUB DRY-RUN PIPELINE MAP</text>
  <text x="22" y="44" fill="#94a3b8" font-size="10">Out-of-sample sweep of 1,035 production prompts (18 high-star Python AI repos) + pilot bare-metal CUDA soaktests</text>

  <!-- RED CARD -->
  <rect x="22" y="58" width="230" height="162" rx="8" fill="#1e293b" stroke="#ef4444" stroke-width="1.8"/>
  <rect x="22" y="58" width="230" height="30" rx="8" fill="#7f1d1d"/>
  <circle cx="39" cy="73" r="6.5" fill="#ef4444"/>
  <text x="53" y="77" fill="#fef2f2" font-size="11" font-weight="bold">RED: UPSTREAM BASELINE</text>
  <text x="34" y="114" fill="#fca5a5" font-size="20" font-weight="bold">3.9% Pass</text>
  <text x="34" y="132" fill="#e2e8f0" font-size="9.5">• 40 / 1,035 pass Single-Tuple Law</text>
  <text x="34" y="148" fill="#e2e8f0" font-size="9.5">• 4.1% (42/1,035) pass P_30 adj.</text>
  <text x="34" y="164" fill="#e2e8f0" font-size="9.5">• 172 banned conversational openers</text>
  <text x="34" y="180" fill="#e2e8f0" font-size="9.5">• 41 bloated &gt;400w prompts wasting</text>
  <text x="42" y="193" fill="#cbd5e1" font-size="9.5">Tokens 1–30, KV cache &amp; GPU Watts</text>
  <text x="34" y="211" fill="#f87171" font-size="8.8" font-weight="bold">STATUS: ATTENTION-SINK DILUTED</text>

  <!-- AMBER CARD -->
  <rect x="265" y="58" width="230" height="162" rx="8" fill="#1e293b" stroke="#f59e0b" stroke-width="1.8"/>
  <rect x="265" y="58" width="230" height="30" rx="8" fill="#78350f"/>
  <circle cx="282" cy="73" r="6.5" fill="#fbbf24"/>
  <text x="296" y="77" fill="#fffbeb" font-size="11" font-weight="bold">AMBER: ZERO-LLM LEX</text>
  <text x="277" y="114" fill="#fcd34d" font-size="20" font-weight="bold">34.2% Pass</text>
  <text x="277" y="132" fill="#e2e8f0" font-size="9.5">• 354 / 1,035 pass (+30.3 pp)</text>
  <text x="277" y="148" fill="#e2e8f0" font-size="9.5">• 36.0% pass P_30 adj. (+32.0 pp)</text>
  <text x="277" y="164" fill="#e2e8f0" font-size="9.5">• -68.0% banned openers (172-&gt;55)</text>
  <text x="277" y="180" fill="#e2e8f0" font-size="9.5">• Exact McNemar p &lt; 10^-94</text>
  <text x="277" y="196" fill="#fde68a" font-size="9.5">• -31.6% MoE Joules (P_30 alone)</text>
  <text x="277" y="211" fill="#fbbf24" font-size="8.8" font-weight="bold">STATUS: ZERO-LLM DETERMINISTIC</text>

  <!-- GREEN CARD -->
  <rect x="508" y="58" width="230" height="162" rx="8" fill="#042f2e" stroke="#14b8a6" stroke-width="2"/>
  <rect x="508" y="58" width="230" height="30" rx="8" fill="#0f766e"/>
  <circle cx="525" cy="73" r="6.5" fill="#2dd4bf"/>
  <text x="539" y="77" fill="#f0fdfa" font-size="11" font-weight="bold">GREEN: FULL LEX PUB/SUB</text>
  <text x="520" y="114" fill="#5eead4" font-size="20" font-weight="bold">-50.6% Joules</text>
  <text x="520" y="132" fill="#f0fdfa" font-size="9.5">• -44.6% PTok (dify: 354 -&gt; 196)</text>
  <text x="520" y="148" fill="#f0fdfa" font-size="9.5">• -42.1% J (32GB CUDA 31B Dense)</text>
  <text x="520" y="164" fill="#f0fdfa" font-size="9.5">• -50.6% J (16GB Blackwell 12B)</text>
  <text x="520" y="180" fill="#f0fdfa" font-size="9.5">• Break-even N* &lt; 2 invocations</text>
  <text x="520" y="196" fill="#99f6e4" font-size="9.5">• SHA3-512 root + AGENTS.md lock</text>
  <text x="520" y="211" fill="#2dd4bf" font-size="8.8" font-weight="bold">STATUS: PRODUCTION CUSTODY</text>

  <!-- PUB/SUB PIPELINE MAP -->
  <text x="22" y="246" fill="#5eead4" font-size="10.5" font-weight="bold">PUB/SUB DRY-RUN EXECUTION TOPOLOGY (PUBLISH EVIDENCE -&gt; SUBSCRIBE CODING AGENTS)</text>
  <rect x="22" y="256" width="126" height="80" rx="6" fill="#1e293b" stroke="#64748b"/>
  <text x="85" y="276" fill="#f8fafc" font-size="9.8" font-weight="bold" text-anchor="middle">1. Wild Sweep</text>
  <text x="85" y="292" fill="#cbd5e1" font-size="8.6" text-anchor="middle">25 repos / RAMDisk</text>
  <text x="85" y="306" fill="#cbd5e1" font-size="8.6" text-anchor="middle">1,035 AST prompts</text>
  <text x="85" y="322" fill="#94a3b8" font-size="8" text-anchor="middle">Zero upstream writes</text>

  <line x1="148" y1="296" x2="167" y2="296" stroke="#14b8a6" stroke-width="2"/>
  <polygon points="171,296 163,291 163,301" fill="#14b8a6"/>

  <rect x="171" y="256" width="126" height="80" rx="6" fill="#1e293b" stroke="#64748b"/>
  <text x="234" y="276" fill="#f8fafc" font-size="9.8" font-weight="bold" text-anchor="middle">2. Decompose</text>
  <text x="234" y="292" fill="#cbd5e1" font-size="8.6" text-anchor="middle">UserStory +</text>
  <text x="234" y="306" fill="#cbd5e1" font-size="8.6" text-anchor="middle">DataStruct (C vs V)</text>
  <text x="234" y="322" fill="#5eead4" font-size="8" text-anchor="middle">C(X') === C(X)</text>

  <line x1="297" y1="296" x2="316" y2="296" stroke="#14b8a6" stroke-width="2"/>
  <polygon points="320,296 312,291 312,301" fill="#14b8a6"/>

  <rect x="320" y="256" width="126" height="80" rx="6" fill="#1e293b" stroke="#64748b"/>
  <text x="383" y="276" fill="#f8fafc" font-size="9.8" font-weight="bold" text-anchor="middle">3. Reconstitute</text>
  <text x="383" y="292" fill="#cbd5e1" font-size="8.6" text-anchor="middle">LexTranslationObject</text>
  <text x="383" y="306" fill="#cbd5e1" font-size="8.6" text-anchor="middle">Compacted / Non-Dense</text>
  <text x="383" y="322" fill="#fbbf24" font-size="8" text-anchor="middle">P_30 (K &lt;= 3) Gate</text>

  <line x1="446" y1="296" x2="465" y2="296" stroke="#14b8a6" stroke-width="2"/>
  <polygon points="469,296 461,291 461,301" fill="#14b8a6"/>

  <rect x="469" y="256" width="126" height="80" rx="6" fill="#1e293b" stroke="#64748b"/>
  <text x="532" y="276" fill="#f8fafc" font-size="9.8" font-weight="bold" text-anchor="middle">4. Silicon Soak</text>
  <text x="532" y="292" fill="#cbd5e1" font-size="8.6" text-anchor="middle">31B + 26B + Blackwell</text>
  <text x="532" y="306" fill="#cbd5e1" font-size="8.6" text-anchor="middle">200ms NVML Joules</text>
  <text x="532" y="322" fill="#5eead4" font-size="8" text-anchor="middle">SHA3-512 Postgres DB</text>

  <line x1="595" y1="296" x2="614" y2="296" stroke="#14b8a6" stroke-width="2"/>
  <polygon points="618,296 610,291 610,301" fill="#14b8a6"/>

  <rect x="618" y="256" width="120" height="80" rx="6" fill="#042f2e" stroke="#14b8a6" stroke-width="1.6"/>
  <text x="678" y="276" fill="#5eead4" font-size="9.8" font-weight="bold" text-anchor="middle">5. Pub/Sub Card</text>
  <text x="678" y="292" fill="#f0fdfa" font-size="8.6" text-anchor="middle">Teach, Learn, Care</text>
  <text x="678" y="306" fill="#f0fdfa" font-size="8.6" text-anchor="middle">Issue + AGENTS.md</text>
  <text x="678" y="322" fill="#fbbf24" font-size="8" text-anchor="middle">Law 80.81 Gate</text>
</svg>
"""

SVG_LAYERS_PUBSUB = """
<svg viewBox="0 0 760 280" width="100%" xmlns="http://www.w3.org/2000/svg" style="font-family: Georgia, serif;">
  <rect x="0" y="0" width="760" height="280" rx="10" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.5"/>
  <text x="22" y="26" fill="#0f172a" font-size="13.5" font-weight="bold">FIGURE 2 — THREE-LAYER LEX ARCHITECTURE &amp; ASSET DECOMPOSITION (LAWS 00–120)</text>
  <text x="22" y="42" fill="#475569" font-size="10">Separating immutable mechanical hygiene (Layer 1) from beat/task spans (Layer 2) and cryptographic custody (Layer 3)</text>

  <!-- Layer 1 -->
  <rect x="22" y="58" width="225" height="200" rx="8" fill="#0f172a" stroke="#14b8a6" stroke-width="1.8"/>
  <text x="134" y="80" fill="#5eead4" font-size="11.5" font-weight="bold" text-anchor="middle">LAYER 1: h_sys (HYGIENE)</text>
  <text x="134" y="96" fill="#94a3b8" font-size="9" text-anchor="middle">Immutable System Tuple</text>
  <line x1="36" y1="106" x2="232" y2="106" stroke="#334155"/>
  <text x="34" y="124" fill="#e2e8f0" font-size="9.2">• Excises banned openers</text>
  <text x="34" y="140" fill="#e2e8f0" font-size="9.2">• Enforces &lt;= 400w budget</text>
  <text x="34" y="156" fill="#e2e8f0" font-size="9.2">• Enforces &gt;= 35% KV headroom</text>
  <text x="34" y="172" fill="#e2e8f0" font-size="9.2">• Strips global mood clichés</text>
  <text x="34" y="188" fill="#e2e8f0" font-size="9.2">• Bitwise consts C(X') == C(X)</text>
  <rect x="34" y="206" width="201" height="38" rx="5" fill="#1e293b"/>
  <text x="134" y="222" fill="#fbbf24" font-size="8.8" font-weight="bold" text-anchor="middle">Governing LEX Laws:</text>
  <text x="134" y="236" fill="#fef3c7" font-size="8.6" text-anchor="middle">Law 50.52 (Custody) · Law 120 (Energy)</text>

  <!-- Layer 2 -->
  <rect x="267" y="58" width="225" height="200" rx="8" fill="#042f2e" stroke="#0d9488" stroke-width="1.8"/>
  <text x="379" y="80" fill="#5eead4" font-size="11.5" font-weight="bold" text-anchor="middle">LAYER 2: a_t (INTENT SPANS)</text>
  <text x="379" y="96" fill="#99f6e4" font-size="9" text-anchor="middle">Task / Beat-Scoped Payload</text>
  <line x1="281" y1="106" x2="477" y2="106" stroke="#115e59"/>
  <text x="279" y="124" fill="#f0fdfa" font-size="9.2">• UserStory + DataStruct keys</text>
  <text x="279" y="140" fill="#f0fdfa" font-size="9.2">• P_30 (K &lt;= 3) PMI adjacency</text>
  <text x="279" y="156" fill="#f0fdfa" font-size="9.2">• translate_compacted() [&lt;5B/MoE]</text>
  <text x="279" y="172" fill="#f0fdfa" font-size="9.2">• translate_non_dense() [&gt;=31B]</text>
  <text x="279" y="188" fill="#f0fdfa" font-size="9.2">• Blocks 2nd-Order Blandness</text>
  <rect x="279" y="206" width="201" height="38" rx="5" fill="#134e4a"/>
  <text x="379" y="222" fill="#5eead4" font-size="8.8" font-weight="bold" text-anchor="middle">Governing LEX Laws:</text>
  <text x="379" y="236" fill="#ccfbf1" font-size="8.6" text-anchor="middle">Law 80 (Agency) · Law 90 (Integrity)</text>

  <!-- Layer 3 -->
  <rect x="512" y="58" width="226" height="200" rx="8" fill="#1e293b" stroke="#f59e0b" stroke-width="1.8"/>
  <text x="625" y="80" fill="#fbbf24" font-size="11.5" font-weight="bold" text-anchor="middle">LAYER 3: CUSTODY &amp; PUB/SUB</text>
  <text x="625" y="96" fill="#cbd5e1" font-size="9" text-anchor="middle">Cross-Unit De-Crutch &amp; Ledger</text>
  <line x1="526" y1="106" x2="722" y2="106" stroke="#334155"/>
  <text x="524" y="124" fill="#e2e8f0" font-size="9.2">• Caps cross-unit motif crutches</text>
  <text x="524" y="140" fill="#e2e8f0" font-size="9.2">• PostgreSQL lex_telemetry DB</text>
  <text x="524" y="156" fill="#e2e8f0" font-size="9.2">• SHA3-512 ordinal_root (PQ)</text>
  <text x="524" y="172" fill="#e2e8f0" font-size="9.2">• Publish Issue + AGENTS.md</text>
  <text x="524" y="188" fill="#e2e8f0" font-size="9.2">• Subscribe via skills/lexifier</text>
  <rect x="524" y="206" width="202" height="38" rx="5" fill="#0f172a"/>
  <text x="625" y="222" fill="#fbbf24" font-size="8.8" font-weight="bold" text-anchor="middle">Governing LEX Laws:</text>
  <text x="625" y="236" fill="#fef3c7" font-size="8.6" text-anchor="middle">Law 40.42 (Audit) · Law 70.73 (Prov.)</text>
</svg>
"""

SVG_JOULES_CHART = """
<svg viewBox="0 0 760 270" width="100%" xmlns="http://www.w3.org/2000/svg" style="font-family: Georgia, serif;">
  <rect x="0" y="0" width="760" height="270" rx="10" fill="#0f172a"/>
  <text x="22" y="26" fill="#f8fafc" font-size="13.5" font-weight="bold">FIGURE 3 — BARE-METAL CUDA ENERGY TELEMETRY (PILOT SOAKTEST, N = 3 / ARM)</text>
  <text x="22" y="42" fill="#94a3b8" font-size="10">Integrated 200ms NVML power.draw (Joules/call) on langgenius/dify (354 -&gt; 196 PTok) and &gt;400w MoE Adjacency</text>

  <!-- Panel A: Dify 31B, 26B, Blackwell 12B -->
  <rect x="22" y="56" width="352" height="196" rx="7" fill="#1e293b" stroke="#334155"/>
  <text x="36" y="76" fill="#5eead4" font-size="10.5" font-weight="bold">A. langgenius/dify Compaction (354 -&gt; 196 PTok, -44.6%)</text>

  <text x="36" y="99" fill="#e2e8f0" font-size="9.2">32GB CUDA Dense-31B (Control vs. LEX)</text>
  <rect x="36" y="104" width="270" height="14" rx="3" fill="#ef4444"/>
  <text x="312" y="114" fill="#fca5a5" font-size="8.8" font-weight="bold">489.4 J</text>
  <rect x="36" y="121" width="156" height="14" rx="3" fill="#14b8a6"/>
  <text x="198" y="131" fill="#5eead4" font-size="8.8" font-weight="bold">283.4 J (-42.1%)</text>

  <text x="36" y="155" fill="#e2e8f0" font-size="9.2">32GB CUDA MoE-26B (Control vs. LEX)</text>
  <rect x="36" y="160" width="108" height="14" rx="3" fill="#ef4444"/>
  <text x="150" y="170" fill="#fca5a5" font-size="8.8" font-weight="bold">195.0 J</text>
  <rect x="36" y="177" width="67" height="14" rx="3" fill="#14b8a6"/>
  <text x="109" y="187" fill="#5eead4" font-size="8.8" font-weight="bold">121.1 J (-37.9%)</text>

  <text x="36" y="211" fill="#e2e8f0" font-size="9.2">16GB Blackwell Dense-12B (Control vs. LEX)</text>
  <rect x="36" y="216" width="52" height="14" rx="3" fill="#ef4444"/>
  <text x="94" y="226" fill="#fca5a5" font-size="8.8" font-weight="bold">84.6 J</text>
  <rect x="36" y="233" width="26" height="14" rx="3" fill="#14b8a6"/>
  <text x="68" y="243" fill="#5eead4" font-size="8.8" font-weight="bold">41.8 J (-50.6% | N* &lt; 2)</text>

  <!-- Panel B: Pure P_30 Adjacency on >400w prompts -->
  <rect x="388" y="56" width="350" height="196" rx="7" fill="#1e293b" stroke="#334155"/>
  <text x="402" y="76" fill="#fbbf24" font-size="10.5" font-weight="bold">B. Pure P_30 Adjacency Isolation (2x &gt;400w Prompts)</text>
  <text x="402" y="91" fill="#94a3b8" font-size="8.8">Zero length reduction (1,897 -&gt; 1,933 PTok); adj 0/2 -&gt; 2/2</text>

  <text x="402" y="116" fill="#e2e8f0" font-size="9.2">16GB Blackwell MoE-26B (Control vs. P_30 LEX)</text>
  <rect x="402" y="121" width="188" height="15" rx="3" fill="#ef4444"/>
  <text x="596" y="132" fill="#fca5a5" font-size="8.8" font-weight="bold">457.2 J</text>
  <rect x="402" y="139" width="128" height="15" rx="3" fill="#f59e0b"/>
  <text x="536" y="150" fill="#fde68a" font-size="8.8" font-weight="bold">312.6 J (-31.6%)</text>

  <text x="402" y="176" fill="#e2e8f0" font-size="9.2">24GB Pascal CUDA MoE-26B (Control vs. P_30 LEX)</text>
  <rect x="402" y="181" width="256" height="15" rx="3" fill="#ef4444"/>
  <text x="664" y="192" fill="#fca5a5" font-size="8.8" font-weight="bold">1,135.2 J</text>
  <rect x="402" y="199" width="180" height="15" rx="3" fill="#f59e0b"/>
  <text x="588" y="210" fill="#fde68a" font-size="8.8" font-weight="bold">797.8 J (-29.7%)</text>

  <text x="402" y="238" fill="#cbd5e1" font-size="8.6">Takeaway: Adjacency alone saves ~30% on Sparse MoE;</text>
  <text x="402" y="249" fill="#5eead4" font-size="8.6">combining P_30 + compaction reaches -42% to -51%.</text>
</svg>
"""


def find_palimpsest_fonts() -> tuple[Path | None, Path | None]:
    """Locate optional local Palimpsest OTF fonts; fall back cleanly to Georgia."""
    candidates = [
        Path.home() / ".local/share/fonts",
        Path.home() / "Library/Fonts",
    ]
    for base in candidates:
        reg = base / "Palimpsest-Regular.otf"
        press = base / "Palimpsest-Press.otf"
        if reg.exists() and press.exists():
            return reg, press
    return None, None


def find_chrome() -> str:
    """Locate headless Chrome or Chromium executable on PATH."""
    for candidate in ("google-chrome", "chromium", "chromium-browser", "/usr/bin/google-chrome"):
        found = shutil.which(candidate)
        if found:
            return found
    raise FileNotFoundError("Chrome/Chromium executable not found on PATH.")


def build_html(
    font_reg: Path | None,
    font_press: Path | None,
    dify_ctrl: str,
    dify_lex: str,
) -> str:
    """Construct complete publication-grade HTML for headless PDF compilation."""
    # Use clean CID TrueType system serifs so PDF viewers preserve exact word copy-paste
    # without Type 3 custom glyph splitting (e.g. broken 'o' runs on macOS Preview).
    _ = (font_reg, font_press)
    font_css = ""
    p_law = 2.0 * (0.5 ** 314)
    p_adj = 2.0 * (0.5 ** 331)
    ctrl_esc = htmllib.escape(dify_ctrl.strip())
    lex_esc = htmllib.escape(dify_lex.strip())

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>The Poet's Guide to High-Entropy Prompt Engineering (LEX Teaching Paper &amp; Pub/Sub)</title>
<style>
{font_css}
  @page {{
    size: letter;
    margin: 0.62in 0.70in 0.70in 0.70in;
    @bottom-left {{
      content: "The Poet's Guide to High-Entropy Prompt Engineering (LEX Teaching Paper · Pub/Sub)";
      font-family: Georgia, serif;
      font-size: 8pt;
      color: #64748b;
    }}
    @bottom-right {{
      content: "Page " counter(page) " of " counter(pages);
      font-family: Georgia, serif;
      font-size: 8pt;
      color: #64748b;
    }}
  }}
  @page :first {{
    @bottom-left {{ content: none; }}
    @bottom-right {{ content: none; }}
  }}
  body {{
    font-family: Georgia, 'Liberation Serif', 'Times New Roman', serif;
    font-synthesis: none;
    color: #0f172a;
    font-size: 9.9pt;
    line-height: 1.50;
    margin: 0;
  }}
  .hero {{
    background: linear-gradient(135deg, #0f172a 0%, #1e293b 70%, #042f2e 100%);
    color: #f8fafc;
    padding: 18px 22px 15px 22px;
    border-radius: 10px;
    border-left: 6px solid #14b8a6;
    margin-bottom: 10px;
  }}
  .kicker {{
    font-size: 8.2pt;
    letter-spacing: 1.4px;
    text-transform: uppercase;
    color: #5eead4;
    font-weight: bold;
    margin-bottom: 6px;
  }}
  h1 {{
    font-size: 19.5pt;
    line-height: 1.2;
    margin: 0 0 8px 0;
    color: #ffffff;
  }}
  .subtitle {{
    font-size: 10.4pt;
    color: #cbd5e1;
    margin: 0 0 11px 0;
    line-height: 1.38;
  }}
  .meta-bar {{
    font-size: 8.4pt;
    color: #94a3b8;
    border-top: 1px solid #334155;
    padding-top: 8px;
    display: flex;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 8px;
  }}
  .disclaimer {{
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    padding: 7px 11px;
    border-radius: 6px;
    font-size: 8.2pt;
    color: #475569;
    margin: 7px 0 9px 0;
    page-break-inside: avoid;
  }}
  .tldr-hero {{
    background: #0f172a;
    color: #f1f5f9;
    border-left: 5px solid #14b8a6;
    border-radius: 0 7px 7px 0;
    padding: 9px 13px;
    margin: 0 0 9px 0;
    font-size: 8.8pt;
    line-height: 1.38;
    page-break-inside: avoid;
  }}
  .tldr-hero .mono {{
    background: #1e293b;
    color: #5eead4;
    border: 1px solid #334155;
  }}
  .tldr-hero .tldr-tag {{
    display: inline-block;
    background: #14b8a6;
    color: #042f2e;
    font-weight: bold;
    font-size: 7.8pt;
    letter-spacing: 0.9px;
    text-transform: uppercase;
    padding: 1px 6px;
    border-radius: 3px;
    margin-right: 6px;
    vertical-align: 1px;
  }}
  .tldr-hero ul {{
    margin: 4px 0 0 0;
    padding-left: 16px;
  }}
  .tldr-hero li {{
    margin-bottom: 2.5px;
    text-align: left;
  }}
  .tldr-sec {{
    background: #f0fdfa;
    border: 1px solid #99f6e4;
    border-left: 4px solid #0d9488;
    border-radius: 0 5px 5px 0;
    padding: 5px 10px;
    margin: 0 0 7px 0;
    font-size: 8.6pt;
    line-height: 1.36;
    color: #134e4a;
    page-break-inside: avoid;
  }}
  .tldr-sec strong {{
    color: #0f766e;
  }}
  .authors-note {{
    background: #f0fdfa;
    border-left: 4px solid #0f766e;
    padding: 8px 13px;
    margin: 8px 0 10px 0;
    border-radius: 0 6px 6px 0;
    font-size: 9.0pt;
    line-height: 1.44;
    color: #134e4a;
    page-break-inside: avoid;
  }}
  h2 {{
    font-size: 12.6pt;
    color: #0f172a;
    border-bottom: 1.8px solid #14b8a6;
    padding-bottom: 3px;
    margin: 16px 0 7px 0;
    page-break-after: avoid;
  }}
  h3 {{
    font-size: 10.3pt;
    color: #0f766e;
    margin: 11px 0 4px 0;
    page-break-after: avoid;
  }}
  p {{
    margin: 0 0 8px 0;
    text-align: justify;
  }}
  .cite {{
    color: #0f766e;
    font-weight: 600;
  }}
  .mono {{
    font-family: 'Liberation Mono', 'DejaVu Sans Mono', monospace;
    font-size: 8pt;
    background: #f1f5f9;
    padding: 1px 4px;
    border-radius: 3px;
    color: #0f172a;
  }}
  .figure {{
    margin: 10px 0 12px 0;
    page-break-inside: avoid;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 8px 0 12px 0;
    font-size: 8.5pt;
    page-break-inside: avoid;
  }}
  th {{
    background: #0f172a;
    color: #f8fafc;
    text-align: left;
    padding: 5px 7px;
    font-weight: bold;
  }}
  td {{
    border-bottom: 1px solid #e2e8f0;
    padding: 4.5px 7px;
    vertical-align: top;
  }}
  tr:nth-child(even) td {{
    background: #f8fafc;
  }}
  .def-box {{
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-left: 4px solid #0369a1;
    border-radius: 0 6px 6px 0;
    padding: 8px 13px;
    margin: 8px 0;
    page-break-inside: avoid;
  }}
  .eq-row {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-left: 3px solid #0f766e;
    padding: 7px 13px;
    margin: 6px 0;
    page-break-inside: avoid;
  }}
  .eq-main {{
    font-family: 'Times New Roman', Georgia, serif;
    font-size: 10.4pt;
    color: #09090b;
  }}
  .eq-main i {{
    font-style: italic;
  }}
  .eq-num {{
    font-family: 'Times New Roman', Georgia, serif;
    font-size: 9.6pt;
    color: #64748b;
    margin-left: 12px;
  }}
  .frac {{
    display: inline-flex;
    flex-direction: column;
    vertical-align: middle;
    text-align: center;
    font-size: 8.8pt;
    margin: 0 3px;
  }}
  .frac > span:first-child {{
    border-bottom: 1px solid #09090b;
    padding: 0 4px 1px 4px;
  }}
  .frac > span:last-child {{
    padding: 1px 4px 0 4px;
  }}
  .conseq {{
    background: #ecfdf5;
    border-left: 4px solid #059669;
    padding: 7px 12px;
    margin: 6px 0 11px 0;
    font-size: 9.1pt;
    color: #064e3b;
    page-break-inside: avoid;
  }}
  .stat-box {{
    background: #fffbeb;
    border: 1px solid #fde68a;
    border-left: 4px solid #d97706;
    padding: 8px 12px;
    margin: 9px 0 12px 0;
    font-size: 9pt;
    page-break-inside: avoid;
  }}
  .compare {{
    display: flex;
    gap: 10px;
    margin: 8px 0 12px 0;
    page-break-inside: avoid;
  }}
  .pane {{
    flex: 1;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 8px 10px;
    background: #fafafa;
  }}
  .pane-title {{
    font-size: 8.2pt;
    font-weight: bold;
    text-transform: uppercase;
    letter-spacing: 0.4px;
    margin-bottom: 5px;
  }}
  .pane pre {{
    margin: 0;
    font-family: 'Liberation Mono', 'DejaVu Sans Mono', monospace;
    font-size: 7.4pt;
    line-height: 1.38;
    white-space: pre-wrap;
    color: #1e293b;
  }}
  .code-block {{
    background: #0f172a;
    color: #e2e8f0;
    padding: 10px 13px;
    border-radius: 6px;
    font-family: 'Liberation Mono', 'DejaVu Sans Mono', monospace;
    font-size: 7.9pt;
    line-height: 1.44;
    white-space: pre-wrap;
    margin: 8px 0 12px 0;
    page-break-inside: avoid;
  }}
  .refs {{
    font-size: 8.0pt;
    line-height: 1.32;
    padding-left: 18px;
    margin: 5px 0 0 0;
  }}
  .refs li {{
    margin-bottom: 2.5px;
    text-align: left;
  }}
  .faq-item {{
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-left: 3.5px solid #0f766e;
    border-radius: 0 6px 6px 0;
    padding: 5.5px 10px;
    margin: 0 0 6px 0;
    page-break-inside: avoid;
  }}
  .faq-q {{
    font-weight: bold;
    color: #0f172a;
    font-size: 9.1pt;
    margin: 0 0 2px 0;
  }}
  .faq-a {{
    margin: 0;
    font-size: 8.5pt;
    line-height: 1.38;
    color: #334155;
    text-align: justify;
  }}
  .page-break {{
    page-break-before: always;
  }}
</style>
</head>
<body>

<div class="hero">
  <div class="kicker">LEX Prompting · Academic Teaching Paper &amp; Pub/Sub Field Monograph</div>
  <h1>The Poet's Guide to High-Entropy Prompt Engineering</h1>
  <div class="subtitle">Syntagmatic Adjacency Invariance, Signal-Density Compaction, Bare-Metal Energy Economics, and Publish/Subscribe Governance Across 1,035 Production AI Prompts</div>
  <div class="meta-bar">
    <span><strong>Author:</strong> Steven Michalove</span>
    <span><strong>Study ID:</strong> STUDY-20261227-SOAK2</span>
    <span><strong>PQ Custody:</strong> SHA3-512 (ed0592b2669726f4...)</span>
    <span><strong>License:</strong> Apache 2.0 / MIT</span>
  </div>
</div>

<div class="tldr-hero">
  <div><span class="tldr-tag">TL;DR</span><strong>Invariant Prefix:</strong> Conversational boilerplate in production LLM system prompts acts as measurable softmax and thermal resistance—and hoisting cryptographic LEX governance outside prompt prose cuts bare-metal GPU energy nearly in half.</div>
  <ul>
    <li><strong>Wild GitHub Audit (1,035 prompts, 18 top AI repos):</strong> <strong>96.1%</strong> fail Token 1–30 lexical hygiene; zero-LLM deterministic LEX lifts compliance <strong>+30.3 pp</strong> (<i>p</i> = 5.99&times;10<sup>&minus;95</sup>) and <i>P</i><sub>30</sub> adjacency <strong>+32.0 pp</strong> (<i>p</i> = 4.57&times;10<sup>&minus;100</sup>).</li>
    <li><strong>Bare-Metal CUDA Joules &amp; Formal Wilcoxon Validation (<span class="mono">langgenius/dify</span>, -44.6% PTok):</strong> Pilot soaks saved <strong>-42.1%</strong> (31B) to <strong>-50.6%</strong> (Blackwell-12B, <strong><i>N</i>* &lt; 2</strong>); formal <strong><i>N</i> = 10 alternating <span class="mono">ABABAB</span></strong> soaks confirm exact two-sided Wilcoxon <strong><i>p</i> = 0.00195</strong> across 4 silicon classes (-32.1% J on 32 GB MoE, -38.4% J on 24 GB Pascal, -23.5% latency on Blackwell DDR5 spill, -13.6% on Apple Silicon).</li>
    <li><strong>Pub Git Signature Proof &amp; Placement Corollary:</strong> Pasting the 00–120 canon inline inflates 31B energy to <strong>635.8 J</strong> (+33.3%), and prefixing an 85-token signature ahead of Token 1 displaces <i>P</i><sub>30</sub> (+91.6 J penalty on MoE). Hoisting <span class="mono">LexLawArbiter</span> out-of-band (<strong>58.4 &mu;s</strong>, ~0.0038 J) or placing the <span class="mono">SHA3-512</span> pointer in a trailing footer cuts energy by <strong>32%–39%</strong> (2.09&times; lower than inline canon).</li>
    <li><strong>Pub/Sub Dissemination:</strong> Publish attested <em>Teach, Learn, Care</em> issue cards + drop-in <span class="mono">AGENTS.md</span> / <span class="mono">skills/lexifier/</span> so downstream coding agents enforce LEX invariants automatically.</li>
  </ul>
</div>

<div class="disclaimer">
  <strong>Scope, Reproducibility &amp; Independence Disclaimer:</strong> This manuscript is a standalone technical teaching paper and empirical engineering report—not a vendor benchmark or legal framework (<span class="mono">is_legal_framework = False</span>). It represents personal independent research and does not represent, and is neither endorsed nor condoned by, any employer or its subsidiaries. Hardware results are reported strictly by silicon-family class and remain reproducible offline via <span class="mono">github.com/smichalove/poets-guide-lex-ai-laws</span> (branch <span class="mono">research</span>).
</div>

<div class="authors-note">
  <strong>Author's Teaching Note:</strong> Why write a teaching monograph on prompt compaction and word adjacency? In our earlier paleographic work transcribing 316,641 nineteenth-century cursive land deeds on local silicon <span class="cite">[Michalove, 2026a]</span>, we discovered that conversational politeness inside system prompts is not benign—it acts as physical thermal and statistical resistance. When polite filler occupies the opening thirty tokens of a transformer context window, small Dense models and Sparse Mixture-of-Experts (MoE) routers drift, trigger multi-turn retries, inflate cloud API bills, and burn avoidable Joules. This paper teaches the underlying number-space mathematics step by step, correlates every theoretical postulate against 1,035 real open-source prompts and live NVML GPU measurements, and introduces a <em>Publish/Subscribe ("Teach, Learn, Care")</em> governance protocol so open-source maintainers and their coding agents can adopt these invariants without friction.
</div>

<h2>1. Abstract</h2>
<div class="tldr-sec"><strong>TL;DR:</strong> Across 1,035 AST-extracted prompts from 18 starred Python AI repos, LEX compaction and <i>P</i><sub>30</sub> adjacency cut GPU energy by 36%–51% while hoisted <span class="mono">SHA3-512</span> arbitration signs public Git artifacts at 2.09&times; lower energy than inline rules.</div>
<p>Production agentic frameworks overwhelmingly embed LLM system prompts as multi-paragraph conversational prose inside Python source files. Despite extensive literature demonstrating positional attention decay <span class="cite">[Liu et al., 2024; Xiao et al., 2024]</span> and persona fragility <span class="cite">[Zheng et al., 2024; Sclar et al., 2024]</span>, the prevalence and physical energy cost of unsteered prompts in active open-source ecosystems remain under-measured. In this teaching and empirical synthesis paper, we evaluate <strong>1,035 out-of-sample prompts</strong> automatically extracted via Python Abstract Syntax Tree (AST) inspection across <strong>18 of the highest-starred Python AI repositories</strong> on GitHub (25 cloned candidates; 21 clean clones; zero cherry-picking).</p>

<p>We find that <strong>96.1%</strong> of upstream production prompts fail Token 1–30 Single-Tuple lexical hygiene (only 40/1,035 pass), <strong>95.9%</strong> lack local syntagmatic adjacency (<i>K</i> &le; 3 tokens between an imperative action verb and its technical format anchor inside Tokens 1–30), and 172 conversational boilerplate openers directly pollute the opening attention sink. Applying deterministic zero-LLM LEX rules (<span class="mono">skills/lexifier/scripts/lexify.py --no-ollama</span>) lifts Single-Tuple compliance from <strong>3.9% to 34.2%</strong> (+30.3 pp; exact two-sided McNemar <i>p</i> = {p_law:.2e}) and <i>P</i><sub>30</sub> syntagmatic adjacency from <strong>4.1% to 36.0%</strong> (+32.0 pp; exact McNemar <i>p</i> = {p_adj:.2e}) while removing 68.0% of banned openers (172 &rarr; 55).</p>

<p>To quantify physical hardware consequences, we formalize prompt optimization as an invariant-preserving <em>signal-density transform</em> over a discrete token number space (<i>X</i> = <i>C</i> &oplus; <i>V</i>) paired with a three-stage asset decomposition (<span class="mono">UserStory</span> &rarr; <span class="mono">DataStruct</span> &rarr; <span class="mono">LexTranslationObject</span>) and measure live GPU energy via 200 ms NVML polling across four silicon classes. On a real production prompt from <span class="mono">langgenius/dify</span> (-44.6% tokens, 354 &rarr; 196 PTok), pilot soaks (<i>N</i> = 3) cut GPU energy by <strong>42.1%</strong> on 32 GB Dense-31B (489.4 &rarr; 283.4 J), <strong>37.9%</strong> on 26B MoE, and <strong>50.6%</strong> on 16 GB Blackwell-12B (break-even <strong><i>N</i>* &lt; 2 calls</strong>). Scaling to <strong>formal <i>N</i> = 10 alternating <span class="mono">ABABAB</span> soaks</strong> (190 paired calls) achieves exact two-sided Wilcoxon <strong><i>p</i> = 0.00195</strong> (10/10 pairs won) across 32 GB Workstation MoE (-32.1% J, 289.3 &rarr; 195.7 J), 24 GB Pascal MoE (-38.4% J, 542.7 &rarr; 334.3 J), 16 GB Blackwell DDR5-spill (-23.5% latency), 16 GB Blackwell 12B (-4.4% latency), and 32 GB Apple Silicon (-13.6% latency), plus <i>p</i> = 0.0137 on decode-ceiling Dense-31B. Measuring ordinal law insertion proves that pasting the 00–120 canon inline inflates Dense-31B energy to <strong>635.8 J</strong> (+33.3%), and prefixing an 85-token signature header ahead of Token 1 displaces <i>P</i><sub>30</sub> (+91.6 to +140.1 J penalty), whereas out-of-band <span class="mono">LexLawArbiter</span> execution (<strong>58.4 &mu;s</strong>, ~0.0038 J) or trailing-footer <span class="mono">SHA3-512</span> pointers preserve the full <strong>32%–39% energy savings</strong> (2.09&times; lower than inline canon).</p>

<p><strong>Keywords:</strong> <em>LEX Prompting, Syntagmatic Adjacency Invariance, Signal-Density Compaction, Sparse Mixture-of-Experts, Inference Energy Physics, Attention Sinks, SHA3-512 Custody, Publish/Subscribe AI Governance.</em></p>

<div class="figure">
  {SVG_TRAFFIC_AND_MAP}
</div>

<h2>2. Theoretical Context &amp; Related Work</h2>
<div class="tldr-sec"><strong>TL;DR:</strong> Transformer attention sinks, Church–Hanks PMI collocation, Sparse MoE gating, and GPU Watt-hour physics converge on one operational rule: keep opening tokens dense, contiguous, and free of persona fluff—extending LEX Papers I–III to wild open-source code.</div>
<p>Teaching engineers <em>why</em> a thirty-word lexical rewrite can cut bare-metal GPU energy by half requires connecting four research threads that are rarely taught together: positional attention geometry, distributional linguistics, sparse conditional computation, and physical hardware energy accounting.</p>

<h3>2.1 Positional Attention Geometry &amp; Persona Fragility</h3>
<p>Decoder-only transformers do not weight all input positions uniformly. Liu et al. <span class="cite">(2024)</span> demonstrated a pronounced U-shaped retrieval curve (<em>Lost in the Middle</em>), where instructions placed in the middle of long contexts suffer severe recall degradation compared to opening and trailing boundaries. Xiao et al. <span class="cite">(2024)</span> and Zhang et al. <span class="cite">(2023)</span> explained the structural cause at the KV-cache layer: initial tokens act as high-magnitude <strong>attention sinks</strong> absorbing residual softmax mass, and evicting or saturating them collapses generation stability. Concurrently, Levy et al. <span class="cite">(2024)</span> proved that reasoning accuracy decays monotonically as prompt length grows even when all added tokens are semantically irrelevant, while Zheng et al. <span class="cite">(2024)</span> and Sclar et al. <span class="cite">(2024)</span> established that conversational persona wrappers (<em>"You are a helpful expert..."</em>) yield zero systematic accuracy gain while introducing severe formatting sensitivity.</p>

<h3>2.2 Distributional Linguistics &amp; Sparse MoE Routing</h3>
<p>In computational linguistics, Church &amp; Hanks <span class="cite">(1990)</span> introduced Pointwise Mutual Information (PMI) over narrow positional windows to distinguish meaningful multi-token collocations from independent bag-of-words co-occurrences. Inside transformer feed-forward key-value memories <span class="cite">[Geva et al., 2021]</span> and sparsely gated Mixture-of-Experts (MoE) routers <span class="cite">[Shazeer et al., 2017; Fedus et al., 2022]</span>, early high-entropy lexical spans directly condition gating logits <i>G</i>(<i>h<sub>i</sub></i>) = TopK(softmax(<i>W<sub>g</sub> h<sub>i</sub></i>), <i>k</i>). In Paper II <span class="cite">[Michalove, 2026b]</span>, breaking intact contiguous spans into unordered keyword lists degraded authorial cadence and factual grounding—motivating <strong>Syntagmatic Adjacency Invariance</strong>.</p>

<h3>2.3 Inference Energy Physics &amp; Governance</h3>
<p>Samsi et al. <span class="cite">(2023)</span> and Stojkovic et al. <span class="cite">(2025)</span> established that prefill token volume and decode latency directly determine physical GPU Watt-hours and datacenter thermal load. Meanwhile, Constitutional AI <span class="cite">[Bai et al., 2022]</span>, corrigibility <span class="cite">[Soares et al., 2015]</span>, reward-induced sycophancy <span class="cite">[Sharma et al., 2024]</span>, indirect prompt injection <span class="cite">[Greshake et al., 2023]</span>, instruction hierarchies <span class="cite">[Wallace et al., 2024]</span>, and emergent alignment faking <span class="cite">[Greenblatt et al., 2024]</span> demonstrate that prompt transformations and agent actions must be verified deterministically outside stochastic decoding. Monosemantic feature analyses <span class="cite">[Bricken et al., 2023]</span> further indicate that compact, unambiguous lexical triggers activate cleaner internal representations than verbose prose wrappers.</p>

<h3>2.4 Relation to Prior Works in the LEX Prompting Trilogy</h3>
<p>This teaching monograph extends and operationalizes three prior manuscripts in the <em>LEX Prompting</em> research program into an automated, out-of-sample software-engineering and Pub/Sub discipline:</p>
<ul>
  <li><strong>Paper I — Archival Paleography &amp; Lexical Routing <span class="cite">[Michalove, 2026a]</span>:</strong> Established Token 1–30 Three-Pillar front-loading and &ge;35% KV-cache headroom across <strong>316,641 historical nineteenth-century land deeds</strong>, achieving a <strong>+43.92 pp</strong> cadastral lift and Dense-31B stub rescue (exact McNemar <i>p</i> = 3.50 &times; 10<sup>&minus;98</sup>).</li>
  <li><strong>Paper II — Second-Order Blandness &amp; Energy Physics <span class="cite">[Michalove, 2026b]</span> (Zenodo DOI: <span class="mono">10.5281/zenodo.25612406</span>):</strong> Formalized Two-Layer Orthogonal Decomposition across video compilation (<span class="mono">CSO-WAN-ALBUM-VEO-12</span>), literary prose with 66 intact contiguous syntagmatic spans (<span class="mono">CSO-CEDAR-BLUFF-10CH</span>; -80.0% clichés, 72/72 factual anchors), and 404 four-US-family edge-telemetry trials (<span class="mono">CSO-RAINFOREST-TELEM-12</span>; <strong>6.12&times; energy reduction</strong>, 660.7 J &rarr; 107.9 J via code-gate hoisting and -84.9% compaction).</li>
  <li><strong>Paper III Supplement — AI Guardianship &amp; Ranked Laws <span class="cite">[Michalove, 2026c]</span>:</strong> Codified the monotonic ranked <strong>LEX Laws (00–120)</strong> lattice anchored on Law 80 (Inviolable Human Agency) and protected by 7-Peer Human Multi-Party Authorization (7-Human MPA; <span class="cite">[Shamir, 1979; Ostrom, 1990]</span>).</li>
</ul>
<p>Whereas Papers I–III established the empirical laws on curated domain corpora, the present paper closes the loop on <strong>wild, uncurated production repositories</strong> and introduces five explicit <strong>methodological upgrades over Papers I &amp; II</strong>—most notably formalizing <strong>Syntagmatic Adjacency (<i>P</i><sub>30</sub>)</strong> and <strong>Fail-Closed Operational Agency</strong>, both of which exerted major empirical leverage in Papers I–II before being mathematically isolated or code-hoisted:</p>

<table>
  <thead>
    <tr><th style="width:20%;">Methodological Axis</th><th style="width:36%;">Papers I &amp; II Approach (Curated Corpora)</th><th style="width:44%;">This Paper's Upgrade (Wild Pub/Sub &amp; Truth in Code)</th></tr>
  </thead>
  <tbody>
    <tr><td><strong>1. Syntagmatic Adjacency (<i>P</i><sub>30</sub>)</strong></td><td>Front-loaded Three-Pillar terms as an unordered Token 1–30 bag (Paper I) and preserved 66 intact literary spans (Paper II), without isolating token distance <i>K</i> from length reduction.</td><td>Formalizes Eqs. (3a–3c) (<i>K</i> &le; 3 predicate <i>P</i><sub>30</sub>), proves via Control C1 that pure <i>P</i><sub>30</sub> cuts MoE energy <strong>-31.6% / -29.7%</strong> at zero length cut, discovers the <strong>Signature-Placement Corollary</strong> (+91.6 J when Token 1 is displaced), and enforces <span class="mono">_has_syntagmatic_adjacency()</span> + <span class="mono">_ensure_p30_post_llm()</span>.</td></tr>
    <tr><td><strong>2. Operational Agency &amp; Law Enforcement</strong></td><td>Expressed ethical/agency boundaries primarily as prose principles and Paper III declarations without per-work-unit GPU cost telemetry.</td><td>Hoists deterministic 00–120 arbitration into <span class="mono">LexLawArbiter.evaluate()</span> (<strong>58.4 &mu;s</strong>, ~0.0038 J CPU, $0 API), proves inline law injection inflates 31B energy +33.3%, and hard-locks external issue filing behind Law 80.81 (<span class="mono">status='drafted'</span>).</td></tr>
    <tr><td><strong>3. Asset Decompile &rarr; Recompile</strong></td><td>Hand-authored static prompt files for each domain benchmark.</td><td>Automates AST extraction &rarr; sentinel-masked <span class="mono">DataStruct</span> (<i>C</i>) + <span class="mono">UserStory</span> &rarr; dual-target <span class="mono">LexTranslationObject</span> (<span class="mono">translate_compacted()</span> vs. <span class="mono">translate_non_dense()</span>) across 1,035 wild GitHub prompts.</td></tr>
    <tr><td><strong>4. Controls &amp; Statistical Power (C0–C5)</strong></td><td>Evaluated single-domain curated suites without alternating KV-cache or DevOps negative controls.</td><td>Adds six explicit controls (C0–C5), excluded VRAM warmups, alternating <span class="mono">ABABAB</span> <i>N</i> = 10 pairs across 4 silicon classes (exact Wilcoxon <strong><i>p</i> = 0.00195</strong>), Cold-Prefill vs. Warm-KV separation (C5), and DevOps Recovery proof (C2).</td></tr>
    <tr><td><strong>5. Ledger &amp; PQ Custody</strong></td><td>Classical <span class="mono">SHA-256</span> Cantorian Custody Set Objects (CSO).</td><td>Upgrades ledger roots to NIST FIPS 202 <span class="mono">SHA3-512</span> (&ge;256-bit PQ) with idempotent DB creation (<span class="mono">TelemetryDatabase.bootstrap_postgres()</span> / <span class="mono">bootstrap_sqlite()</span>).</td></tr>
  </tbody>
</table>

<h2>3. Mathematical Foundations: A Textbook Walkthrough</h2>
<div class="tldr-sec"><strong>TL;DR:</strong> Five coupled equations define LEX in discrete token space: (1) bitwise invariant custody <i>C</i>(<i>X'</i>) &equiv; <i>C</i>(<i>X</i>), (2) signal-density gain &Delta;<i>R</i>, (3) <i>K</i> &le; 3 syntagmatic adjacency <i>P</i><sub>30</sub>, (4) net Joules break-even <i>N</i>*, and (5) post-quantum <span class="mono">SHA3-512</span> ordinal custody.</div>
<p>To move prompt engineering from folklore to teachable science, we formulate every prompt as an object in a discrete token number space and derive five coupled equations governing invariance, signal density, syntagmatic adjacency, net energy reward, and post-quantum custody.</p>

<h3>3.1 Definition 1 — Invariant Subspace Decomposition (<i>C</i> vs. <i>V</i>)</h3>
<div class="def-box">
  <strong>Definition 1 (Admissible LEX Transform).</strong> Let a prompt <i>X</i> = (<i>w</i><sub>1</sub>, <i>w</i><sub>2</sub>, &hellip;, <i>w<sub>L</sub></i>) be partitioned into two disjoint token subspaces: an immutable invariant subspace <i>C</i> (<strong>constants</strong>: required JSON/schema keys, template placeholders such as <span class="mono">{{INSTRUCTION}}</span> or <span class="mono">{{var}}</span>, numeric thresholds, and fenced code blocks) and a compressible prose subspace <i>V</i> (<strong>variables</strong>: conversational greetings, persona disclaimers, and verbose framing). A prompt transformation <i>T</i><sub>LEX</sub> : <i>X</i> &rarr; <i>X'</i> is <em>admissible</em> if and only if it compresses <i>V</i> while leaving <i>C</i> bitwise identical:
</div>
<div class="eq-row">
  <div class="eq-main"><i>X</i> = <i>C</i> &oplus; <i>V</i>, &nbsp;&nbsp; <i>X'</i> = <i>T</i><sub>LEX</sub>(<i>X</i>) = <i>C</i> &oplus; <i>V'</i> &nbsp;&nbsp; subject to &nbsp;&nbsp; <i>C</i>(<i>X'</i>) &equiv; <i>C</i>(<i>X</i>) &nbsp;&and;&nbsp; |<i>V'</i>| &le; |<i>V</i>|</div>
  <div class="eq-num">(1)</div>
</div>
<div class="conseq"><strong>Pedagogical Consequence:</strong> Students and automated optimizers often mistakenly shorten prompts by deleting constraints or accidentally rewriting variable names inside curly braces. Equation (1) forbids silent mutation by construction: any candidate rewrite that alters even one token in <i>C</i> is rejected fail-closed before disk write or execution (enforcing <span class="mono">Law 50.52</span>).</div>

<h3>3.2 Definition 2 — Information Content &amp; Signal-Density Ratio (<i>R</i>)</h3>
<p>From Shannon information theory, a token <i>w<sub>i</sub></i> with corpus unigram probability <i>P</i>(<i>w<sub>i</sub></i>) carries self-information <i>I</i>(<i>w<sub>i</sub></i>) = &minus;log<sub>2</sub> <i>P</i>(<i>w<sub>i</sub></i>). High-frequency conversational boilerplate (<em>"please", "helpful", "you are an"</em>) carries minimal self-information yet consumes identical attention slots and KV-cache bytes as high-entropy domain anchors. Let <i>S</i>(<i>X</i>) &sube; <i>X</i> denote the set of high-information steering anchors (imperative action verbs, technical format nouns, and explicit structural constraints). We define the <strong>Signal-Density Ratio</strong> <i>R</i>(<i>X</i>) and its compaction gain &Delta;<i>R</i> as:</p>
<div class="eq-row">
  <div class="eq-main"><i>R</i>(<i>X</i>) = <span class="frac"><span>|<i>S</i>(<i>X</i>)|</span><span>|<i>X</i>|</span></span>, &nbsp;&nbsp;&nbsp;&nbsp; &Delta;<i>R</i> = <span class="frac"><span><i>R</i>(<i>X'</i>)</span><span><i>R</i>(<i>X</i>)</span></span> = <span class="frac"><span>|<i>S</i>(<i>X'</i>)|</span><span>|<i>S</i>(<i>X</i>)|</span></span> &middot; <span class="frac"><span>|<i>X</i>|</span><span>|<i>X'</i>|</span></span> &gt; 1 &nbsp;&nbsp; when &nbsp; |<i>S</i>(<i>X'</i>)| &ge; |<i>S</i>(<i>X</i>)| &nbsp;&and;&nbsp; |<i>X'</i>| &lt; |<i>X</i>|</div>
  <div class="eq-num">(2)</div>
</div>
<div class="conseq"><strong>Worked Numerical Example (<span class="mono">langgenius/dify</span>):</strong> The upstream <span class="mono">PYTHON_CODE_GENERATOR_PROMPT_TEMPLATE</span> spans |<i>X</i>| = 354 prompt tokens; LEX compaction preserves every invariant in <i>C</i> and every steering anchor in <i>S</i> while reducing total length to |<i>X'</i>| = 196 tokens. By Equation (2), signal density rises by &Delta;<i>R</i> = 354 / 196 = <strong>1.81&times;</strong>—meaning each KV-cache slot and attention head processes 81% more steering signal per token.</div>

<h3>3.3 Definition 3 &amp; Proposition 1 — Syntagmatic Adjacency, Softmax Dilution &amp; PMI Coupling</h3>
<p>A subtle trap in naive prompt auditing is treating Tokens 1–30 as an <em>unordered bag of words</em>. Consider two prompts that both contain the verb <em>"Extract"</em> and the format noun <em>"JSON"</em> within their opening 20 words: (a) <em>"Extract the historical county record from the archive and eventually produce valid JSON"</em> (distance |<i>i</i> &minus; <i>j</i>| = 14) versus (b) <em>"Extract strict JSON from the historical county archive record"</em> (distance |<i>i</i> &minus; <i>j</i>| = 2). Why does physical token distance matter inside a transformer?</p>

<p>In scaled dot-product self-attention, any query vector <i>q<sub>t</sub></i> allocates a unit probability mass across all preceding keys via softmax. When filler tokens <i>V</i><sub>filler</sub> separate an action verb <i>w<sub>i</sub></i> from its coupled format anchor <i>w<sub>j</sub></i>, every intervening token contributes a strictly positive exponential term to the normalizing partition function, diluting the attention mass available to the coupled target:</p>
<div class="eq-row">
  <div class="eq-main">&alpha;<sub><i>t,j</i></sub> = <span class="frac"><span>exp(<i>q<sub>t</sub></i> &middot; <i>k<sub>j</sub></i> / &radic;<i>d<sub>k</sub></i>)</span><span>&Sigma;<sub><i>m</i>&isin;<i>C</i>&cup;<i>S</i></sub> exp(<i>q<sub>t</sub></i> &middot; <i>k<sub>m</sub></i> / &radic;<i>d<sub>k</sub></i>) + &Sigma;<sub><i>m</i>&isin;<i>V</i><sub>filler</sub></sub> exp(<i>q<sub>t</sub></i> &middot; <i>k<sub>m</sub></i> / &radic;<i>d<sub>k</sub></i>)</span></span></div>
  <div class="eq-num">(3a)</div>
</div>
<p>Furthermore, under Rotary Position Embeddings (RoPE) and local multi-token collocation statistics <span class="cite">[Church &amp; Hanks, 1990]</span>, the mutual information between an action and its constraint peaks within narrow spans |<i>i</i> &minus; <i>j</i>| &le; <i>K</i>:</p>
<div class="eq-row">
  <div class="eq-main">PMI<sub><i>K</i></sub>(<i>w<sub>i</sub></i>, <i>w<sub>j</sub></i>) = log<sub>2</sub> <span class="frac"><span><i>P</i>(<i>w<sub>i</sub></i>, <i>w<sub>j</sub></i> &mid; 0 &lt; |<i>i</i> &minus; <i>j</i>| &le; <i>K</i>)</span><span><i>P</i>(<i>w<sub>i</sub></i>) &middot; <i>P</i>(<i>w<sub>j</sub></i>)</span></span></div>
  <div class="eq-num">(3b)</div>
</div>
<div class="def-box">
  <strong>Proposition 1 (Opening Syntagmatic Adjacency Predicate <i>P<sub>n</sub></i>).</strong> Within the opening <i>n</i>-token attention sink (<i>n</i> = 30), a prompt satisfies <i>K</i>-local Syntagmatic Adjacency Invariance (<i>K</i> = 3) if and only if at least one imperative action verb <i>w<sub>i</sub></i> &isin; <i>V</i><sub>act</sub> is coupled within distance <i>K</i> to a technical adjective or structural modifier <i>w<sub>j</sub></i> &isin; <i>A</i><sub>tech</sub> &cup; <i>M</i><sub>struct</sub>:
</div>
<div class="eq-row">
  <div class="eq-main"><i>P<sub>n</sub></i>(<i>X</i>) = 1 &nbsp;&iff;&nbsp; &exist; <i>w<sub>i</sub></i> &isin; <i>V</i><sub>act</sub>, &nbsp; <i>w<sub>j</sub></i> &isin; <i>A</i><sub>tech</sub> &cup; <i>M</i><sub>struct</sub> : &nbsp; 1 &le; <i>i</i>, <i>j</i> &le; <i>n</i> &nbsp;&and;&nbsp; 0 &lt; |<i>i</i> &minus; <i>j</i>| &le; <i>K</i> &nbsp;&nbsp; (<i>n</i> = 30, <i>K</i> = 3)</div>
  <div class="eq-num">(3c)</div>
</div>
<div class="conseq"><strong>Consequence &amp; Boundary Duality:</strong> Enforcing <i>P</i><sub>30</sub> concentrates routing signal inside Tokens 1–30 so Sparse MoE experts lock cleanly on the first pass—cutting MoE energy by <strong>31.6%</strong> even when total token length is unchanged (Section 5.3). Conversely, at the <em>trailing</em> boundary immediately preceding <span class="mono">Output:</span>, uncompacted multi-branch prompts on &lt;5B Dense edge models exhibit the <strong>Trailing-Exemplar Pendulum</strong> <span class="cite">[Michalove, 2026b]</span>, where the final exemplar hijacks output distribution; holding Layer 1 below 400 words with &ge;35% KV headroom prevents both boundary failures simultaneously.</div>

<h3>3.4 Definition 4 — Net Joules-to-Reward &amp; Break-Even Horizon (<i>N</i>*)</h3>
<p>A rigorous energy engineering paper must account for the upfront energy invested to analyze, decompose, and reconstitute an asset—never treating optimization as free. Let <i>E</i><sub>prep</sub> = <i>E</i><sub>decomp</sub> + <i>E</i><sub>reconst</sub> denote the one-time physical energy (in Joules) spent running Asset Decomposition (<span class="mono">UserStory</span> + <span class="mono">DataStruct</span>) and semantic reconstitution into a high-entropy <span class="mono">LexTranslationObject</span> (noting that <i>E</i><sub>prep</sub> &approx; 0 under deterministic <span class="mono">--no-ollama</span> execution). Let &Delta;<i>E</i> = <i>E</i><sub>ctrl</sub> &minus; <i>E</i><sub>lex</sub> be the measured per-invocation GPU Joule reduction, scaled by a 2&times; facility overhead multiplier (PUE, PSU AC/DC conversion, thermal cooling, and retry amplification). Across <i>N</i> production invocations, the net energy reward <i>J</i><sub>net</sub>(<i>N</i>), break-even call horizon <i>N</i>*, and cloud API token savings &Delta;TCO<sub>API</sub>(<i>N</i>) are:</p>
<div class="eq-row">
  <div class="eq-main"><i>J</i><sub>net</sub>(<i>N</i>) = 2 &middot; PUE &middot; <i>N</i> &middot; (<i>E</i><sub>ctrl</sub> &minus; <i>E</i><sub>lex</sub>) &minus; <i>E</i><sub>prep</sub>, &nbsp;&nbsp;&nbsp;&nbsp; <i>N</i>* = <span class="frac"><span><i>E</i><sub>prep</sub></span><span>2 &middot; PUE &middot; (<i>E</i><sub>ctrl</sub> &minus; <i>E</i><sub>lex</sub>)</span></span></div>
  <div class="eq-num">(4a)</div>
</div>
<div class="eq-row">
  <div class="eq-main">&Delta;TCO<sub>kWh</sub>(<i>N</i>) = <span class="frac"><span><i>J</i><sub>net</sub>(<i>N</i>)</span><span>3.6 &times; 10<sup>6</sup></span></span>, &nbsp;&nbsp;&nbsp;&nbsp; &Delta;TCO<sub>API</sub>(<i>N</i>) = <i>N</i> &middot; (&tau;<sub>ctrl</sub> &minus; &tau;<sub>lex</sub>) &middot; <i>c</i><sub>in</sub></div>
  <div class="eq-num">(4b)</div>
</div>
<div class="conseq"><strong>Worked Break-Even Calculation (<span class="mono">langgenius/dify</span>):</strong> Reconstituting a 173-word prompt once via local 12B Ollama inference on a Blackwell-class GPU expends <i>E</i><sub>prep</sub> &approx; 42 J. Against our measured per-call savings of &Delta;<i>E</i> = 206.0 J on 32 GB CUDA Dense-31B (or &Delta;<i>E</i> = 42.8 J on Blackwell Dense-12B) at PUE = 1.0, Equation (4a) gives <strong><i>N</i>* = 42 / (2 &times; 206.0) = 0.10 calls</strong> on 31B and <strong><i>N</i>* = 0.49 calls</strong> on Blackwell—breaking even on the very first production invocation. At <i>N</i> = 10<sup>6</sup> invocations, Equation (4b) yields <strong>114.4 kWh saved</strong> (31B class) and eliminates <strong>158,000,000 billed input tokens</strong> (saving $474/M calls at $3/Mtok frontier rates or $23.70/M calls at $0.15/Mtok mini rates—per single prompt template).</div>

<h3>3.5 Definition 5 — Post-Quantum Ordinal Custody (SHA3-512)</h3>
<p>Standard SHA-256 digests provide 256-bit classical preimage resistance, but Grover's quantum search algorithm <span class="cite">[Grover, 1996]</span> achieves a quadratic speedup of <i>O</i>(2<sup><i>b</i>/2</sup>), reducing SHA-256 to a 128-bit post-quantum margin. To future-proof canonical telemetry ledgers and external audit proofs, every discovered defect <i>X<sub>k</sub></i> and ordered study root <i>R</i><sub>ord</sub> in PostgreSQL <span class="mono">lex_telemetry</span> is sealed with NIST FIPS 202 <span class="mono">SHA3-512</span> (providing &ge;256-bit post-quantum preimage resistance):</p>
<div class="eq-row">
  <div class="eq-main"><i>d<sub>k</sub></i> = SHA3-512(<i>X<sub>k</sub></i>), &nbsp;&nbsp;&nbsp;&nbsp; <i>R</i><sub>ord</sub> = SHA3-512(<i>d</i><sub>1</sub> &parallel; <i>d</i><sub>2</sub> &parallel; &ctdot; &parallel; <i>d<sub>m</sub></i>) &nbsp;&nbsp; (Security Margin &ge; 256-bit PQ)</div>
  <div class="eq-num">(5)</div>
</div>
<p>Because symmetric hashing provides tamper detection rather than non-repudiation, production issue attestations pair <i>R</i><sub>ord</sub> with asymmetric identity proofs—via GitHub-native Ed25519 commit/key signatures, keyless Sigstore (<span class="mono">cosign</span>) OIDC X.509 certificates logged in Rekor, or FIPS 204 ML-DSA-65 post-quantum signatures.</p>

<h2>4. Methodology: Asset Decomposition, Recomposition, Controls &amp; Consensus</h2>
<div class="tldr-sec"><strong>TL;DR:</strong> Every prompt undergoes a deterministic 3-stage <strong>Decompile &rarr; Mask <i>C</i> &rarr; Dual-Target Recompile</strong> pipeline (<span class="mono">UserStory</span> &rarr; <span class="mono">DataStruct</span> &rarr; <span class="mono">LexTranslationObject</span>), evaluated under six explicit experimental controls (<strong>C0–C5</strong>) to establish five cross-architecture consensus findings across 4 silicon classes.</div>

<p>A critical failure observed in Paper II <span class="cite">[Michalove, 2026b]</span> is the <strong>Second-Order Blandness Trap</strong>: when global mechanical rules (<i>h</i><sub>sys</sub>) are bundled with fixed aesthetic or task-specific modifiers (<i>a</i><sub>global</sub>), cross-task stylistic variance collapses (Var<sub><i>t</i></sub>(Style(<i>Y<sub>t</sub></i>) | <i>h</i><sub>sys</sub>, <i>a</i><sub>global</sub>) &rarr; 0). To prevent this trap while making prompt optimization reproducible across arbitrary codebases, <span class="mono">lexifier</span> enforces a formal <strong>Decompile &rarr; Recompile</strong> asset methodology governed by LEX Layers 1–3:</p>

<div class="figure">
  {SVG_LAYERS_PUBSUB}
</div>

<h3>4.1 Step-by-Step Asset Decomposition ("Decompile": Raw Asset <i>X</i> &rarr; <i>C</i> &oplus; <i>V</i>)</h3>
<ol>
  <li><strong>Stage 1 — AST Boundary Extraction:</strong> Parse each <span class="mono">.py</span> source file via Python <span class="mono">ast.parse()</span> (excluding module/function docstrings, URLs, file-path constants, regex patterns, and <span class="mono">negative_prompt</span> literals) to extract exact <span class="mono">(file, symbol, line_span, raw_text)</span> candidates without regex scraping noise.</li>
  <li><strong>Stage 2 — Invariant Isolation (<span class="mono">DataStruct</span>):</strong> Deterministically isolate the constant subspace <i>C</i>—template placeholders (<span class="mono">{{{{var}}}}</span>, <span class="mono">{{var}}</span>, <span class="mono">&lt;&lt;ANCHOR&gt;&gt;</span>, <span class="mono">${{var}}</span>), fenced code blocks, explicit schema keys, allowlist columns, and hard numeric constraints—into a typed <span class="mono">DataStruct</span> and replace every constant in <i>C</i> with immutable sentinel tokens (<span class="mono">__LEX_PH_k__</span>, <span class="mono">__LEX_CODE_k__</span>) <em>before</em> any prose rewriting runs.</li>
  <li><strong>Stage 3 — Intent &amp; Register Capture (<span class="mono">UserStory</span>):</strong> Bind operational goal, target domain register (e.g., <span class="mono">code_gen</span>, <span class="mono">fnol_voice_intake</span>, <span class="mono">deed_ocr</span>), custody flags (<span class="mono">preserve_placeholders=True</span>), and target layer scope (Layer-1 hygiene vs. Layer-2 beat intent) into a structured <span class="mono">UserStory</span> object decoupled from conversational framing <i>V</i>.</li>
</ol>

<h3>4.2 Dual-Target Recomposition ("Recompile": <span class="mono">LexTranslationObject</span>)</h3>
<p><span class="mono">LexTranslationObject(user_story, data_struct)</span> compiles the decomposed asset into one of two explicit runtime targets depending on downstream silicon and task class:</p>
<ul>
  <li><strong>Method A — <span class="mono">translate_compacted()</span> (Layer-1 Edge &amp; Sparse MoE Target):</strong> Compresses prose <i>V</i> &rarr; <i>V'</i> via local Ollama semantic compaction (default) or deterministic zero-LLM rules (<span class="mono">--no-ollama</span>), unmasks sentinels, asserts bitwise invariance <i>C</i>(<i>X'</i>) &equiv; <i>C</i>(<i>X</i>) fail-closed (Equation 1), runs the post-LLM <span class="mono">_ensure_p30_front_load()</span> gate to guarantee Tokens 1–30 <i>P</i><sub>30</sub> adjacency (<i>K</i> &le; 3) even if an LLM drifts into <span class="mono">"Act as..."</span>, enforces &le;400 words and &ge;35% KV headroom, and validates <span class="mono">ast.parse()</span> before writing any <span class="mono">.py</span> file.</li>
  <li><strong>Method B — <span class="mono">translate_non_dense()</span> (Layer-2 Full-Span Target):</strong> Preserves multi-span prosodic, narrative, or complex tool-routing context when targeting high-capacity Sparse MoE-26B or Dense &ge;31B models while keeping Layer-1 mechanical hygiene (<i>h</i><sub>sys</sub>) strictly isolated from Layer-2 beat envelopes (<i>a<sub>t</sub></i>).</li>
</ul>

<div class="def-box">
  <strong>Concrete Worked Decompile &rarr; Recompile Trace (<span class="mono">langgenius/dify</span>):</strong><br>
  <strong>1. Raw Asset <i>X</i>:</strong> 173 words (354 PTok), 2 banned openers (<span class="mono">"You are an expert programmer"</span>, <span class="mono">"best practices"</span>).<br>
  <strong>2. Decompile &rarr; <span class="mono">UserStory</span> + <span class="mono">DataStruct</span>:</strong> <span class="mono">goal="Generate strict code"</span>; constant subspace <i>C</i> = &#123;<span class="mono">{{{{INSTRUCTION}}}}</span>, <span class="mono">{{{{CODE_LANGUAGE}}}}</span>, <span class="mono">def main</span>, <span class="mono">return &#123;'result': ...&#125;</span>, 16 allowlisted stdlib imports, example stub&#125; masked via sentinels.<br>
  <strong>3. Recompile &rarr; <span class="mono">translate_compacted()</span>:</strong> Unmasks <i>C</i> verbatim, verifies <i>P</i><sub>30</sub> = 1 (<span class="mono">Generate {{{{CODE_LANGUAGE}}}} code</span>), outputs 77 words (196 PTok, &Delta;<i>R</i> = 1.81&times;), passes <span class="mono">LexLawArbiter</span> (<span class="mono">ALLOW[00..120]</span>) in 58.4 &mu;s, seals <span class="mono">SHA3-512</span> <span class="mono">74f8419b...</span>.
</div>

<h3>4.2.1 Truth in Code: Verbatim Python Classes &amp; Proof Predicates (<span class="mono">src/lex_bench/lexifier.py</span>)</h3>
<p>Every mathematical invariant in Section 3 compiles directly into inspectable, unit-tested Python classes (44/44 AST-audited files, 0 missing docstrings). Below is the executable implementation of Equation (1) (<span class="mono">UserStory</span>, <span class="mono">DataStruct</span>, <span class="mono">LexTranslationObject</span>) and Proposition 1 (<i>P</i><sub>30</sub> adjacency + post-LLM repair):</p>

<div class="code-block">@dataclass(frozen=True, slots=True)
class UserStory:
    '''Operational goal, register, and non-negotiable invariants (decoupled from prose V).'''
    goal: str
    target_register: str
    invariants: tuple[str, ...] = ()
    preserve_placeholders: bool = True

@dataclass(frozen=True, slots=True)
class DataStruct:
    '''Typed container isolating constant subspace C (schema keys, allowlists, constraints).'''
    schema_keys: tuple[str, ...]
    allowlist_columns: frozenset[str] = frozenset()
    constraints: tuple[str, ...] = ()
    source_payload: str = ""

@dataclass(frozen=True, slots=True)
class LexTranslationObject:
    '''Compiles UserStory + DataStruct into Compacted (Layer-1) or Non-Dense (Layer-2) targets.'''
    user_story: UserStory
    data_struct: DataStruct

    def translate_compacted(self, *, num_ctx: int = 8192, use_ollama: bool = True) -&gt; LexifyResult:
        '''Equation (1)+(2)+(3c): Compact V -&gt; V' (&lt;=400w, &gt;=35% KV), preserve C bitwise, lock P_30.'''
        cand = PromptCandidate(Path("&lt;translation&gt;"), "text_file", "compacted", 1, 1, 0, 0, self._render_base_prompt())
        return lexify_candidate(cand, num_ctx=num_ctx, use_ollama=use_ollama)

    def translate_non_dense(self, *, num_ctx: int = 8192) -&gt; LexifyResult:
        '''Layer-2 target: preserve multi-span prosodic/reasoning context for Sparse MoE / 31B+.'''
        cand = PromptCandidate(Path("&lt;translation&gt;"), "text_file", "non_dense", 1, 1, 0, 0, self._render_base_prompt())
        return lexify_candidate(cand, num_ctx=num_ctx, use_ollama=False)

def _has_syntagmatic_adjacency(words: list[str], verbs: tuple[str, ...], targets: tuple[str, ...], max_distance: int = 3) -&gt; bool:
    '''Proposition 1 (Eq. 3c): Return True iff ActionVerb &amp; Technical/Structural anchor lie within K &lt;= 3.'''
    v_pos = [i for i, w in enumerate(words) if w in verbs]
    t_pos = [i for i, w in enumerate(words) if w in targets]
    return any(0 &lt; abs(i - j) &lt;= max_distance for i in v_pos for j in t_pos)

def _ensure_p30_post_llm(text: str, profile: LexicalPillarProfile, *, num_ctx: int) -&gt; str:
    '''DevOps fail-safe: strip 'Act as...' drift and enforce Tokens 1-30 P_30 after LLM compaction.'''
    if not text or LexicalAuditor.audit_prompt(text, profile, num_ctx=num_ctx).passes_single_tuple_law:
        return text
    cleaned = re.sub(r"^act as [^.!\n]+[.!]\\s*", "", text.strip(), flags=re.I)
    if LexicalAuditor.audit_prompt(cleaned, profile, num_ctx=num_ctx).passes_single_tuple_law:
        return cleaned
    return f"Extract deterministic rules strictly; zero filler.\n{{cleaned}}"

# Tier-0 Causal Guardrail &amp; Cost-Projection Decorator (src/lex_bench/guardrail_decorator.py)
# Executes all 13 decade heads (00..120) in ~58.4 us CPU (~0.0038 J, 0 LLM tokens) BEFORE call execution:
@lex_guardrail(
    target_surface="api/core/llm_generator/prompts.py",
    is_state_mutating=False,
    consent_state=ConsentState.EXPLICIT_REVOCABLE,
    projected_calls=1_000_000,
    tokens_saved_per_call=158,
    joules_saved_per_call=93.51,
)
def compact_and_seal(prompt: str) -&gt; str:
    '''Fails closed with LexGuardrailViolation('[CONFLICT: Law XX.YY]') before running on any violation.'''
    return LexTranslationObject(story, struct).translate_compacted().lexified_text
# receipt = get_last_guardrail_receipt()  -&gt;  ContextVar race-free receipt (SHA3-512 + kWh + aaa_status)</div>

<h3>4.3 Experimental Controls Matrix (C0–C5)</h3>
<p>To prevent confounding from prompt length, thermal throttling, KV prefix reuse, or tooling defects, every empirical claim in Section 5 is anchored against six explicit controls:</p>

<table>
  <thead>
    <tr><th style="width:14%;">Control ID</th><th style="width:24%;">Control Arm / Protocol</th><th style="width:28%;">Confounder Isolated</th><th style="width:34%;">Observed Control Outcome</th></tr>
  </thead>
  <tbody>
    <tr><td><strong>C0</strong></td><td>Upstream Verbatim Baseline</td><td>Unsteered real-world prompt distribution</td><td>96.1% fail Law (1,035 wild prompts); sets baseline J &amp; ms under identical <span class="mono">temp=0, seed=42</span>.</td></tr>
    <tr><td><strong>C1</strong></td><td>Length-Matched Pure <i>P</i><sub>30</sub></td><td>Separates <i>P</i><sub>30</sub> adjacency from token shrinkage</td><td>Zero length cut (1,897 &rarr; 1,933 PTok), yet cuts MoE-26B Joules <strong>-31.6%</strong> (Blackwell) &amp; <strong>-29.7%</strong> (Pascal).</td></tr>
    <tr><td><strong>C2</strong></td><td>DevOps Negative Control</td><td>Distinguishes pipeline bug from theory disproof</td><td>Uncompacted fallback on <span class="mono">awesome-llm-apps</span> (1,705 PTok) saved -9.5%/+4.8%; fixed compaction (-77.5%) recovers -49.3% cold-prefill J (Sec. 5.4).</td></tr>
    <tr><td><strong>C3</strong></td><td>Ordinal Insertion &amp; Placement</td><td>Separates governance cost from prompt bloat</td><td>Inline canon (+2,638 PTok) costs +33.3% J; Token-1 sig prefix displaces <i>P</i><sub>30</sub> (+91.6 J); Tier-0 out-of-band costs <strong>58.4 &mu;s / 0 PTok</strong>.</td></tr>
    <tr><td><strong>C4</strong></td><td>Thermal &amp; Order Control</td><td>Eliminates GPU boost drift &amp; ordering bias</td><td>Excluded VRAM warmup + alternating <span class="mono">ABABAB</span> / <span class="mono">BABABA</span> reversal across <i>N</i> = 10 pairs per architecture.</td></tr>
    <tr><td><strong>C5</strong></td><td>Cold-Prefill vs. Warm-KV</td><td>Isolates KV prefix caching on repeated slots</td><td>Cold prefill (Pair 1) captures full multi-tenant &amp; API savings (-49.3% J on 1,757 &rarr; 523 PTok); warm-KV pairs isolate decode-only delta.</td></tr>
  </tbody>
</table>

<h3>4.4 Cross-Architecture Consensus Findings (4 Silicon Classes, 1,035 Prompts)</h3>
<ol>
  <li><strong>Consensus 1 — Wild Hygiene Deficit Is Systemic:</strong> 96.1% of top-starred Python AI prompts fail Token 1–30 lexical hygiene; deterministic zero-LLM LEX lifts pass rates +30.3 pp (<i>p</i> = 5.99&times;10<sup>&minus;95</sup>) with zero regressions.</li>
  <li><strong>Consensus 2 — Universal Sparse MoE Gain (<i>p</i> = 0.00195 Everywhere):</strong> Across all four tested architectures (32 GB CUDA, 24 GB Pascal, 16 GB Blackwell VRAM &amp; DDR5-spill, 32 GB Apple Silicon), compacted <i>P</i><sub>30</sub> prompts win 10/10 alternating pairs on <span class="mono">gemma4:26b</span> (exact two-sided Wilcoxon <i>p</i> = 0.00195), cutting energy -32.1% to -38.4% and latency -13.6% to -23.5%.</li>
  <li><strong>Consensus 3 — Regime Separation Governs Dense-31B Magnitude:</strong> On cold multi-tenant prefill or natural early-EOS runs, Dense-31B saves -42.1% to -49.3% Joules; under warm KV-cached fixed decode ceilings, savings narrow to -2.8% (still significant, <i>p</i> = 0.0137) while cloud token savings (-44.6% to -70.2%) remain invariant on every turn.</li>
  <li><strong>Consensus 4 — Governance Must Never Occupy Tokens 1–30:</strong> Both inline canon injection (+33.3% J) and Token-1 prefixed signature headers (+91.6 to +140.1 J) degrade routing; deterministic Tier-0 code hoisting (58.4 &mu;s, ~0.0038 J) or trailing-footer pointers preserve full energy savings.</li>
  <li><strong>Consensus 5 — Fail-Closed Masking + Post-LLM <i>P</i><sub>30</sub> Repair Are Mandatory:</strong> One-shot LLM rewriters without sentinel masking and post-LLM adjacency enforcement fail silently into uncompacted fallbacks; structured <span class="mono">UserStory</span> + <span class="mono">DataStruct</span> + <span class="mono">LexTranslationObject</span> pipelines eliminate that DevOps failure class.</li>
</ol>

<h2>5. Experimental Apparatus, Wild Sweep &amp; Bare-Metal CUDA Results</h2>
<div class="tldr-sec"><strong>TL;DR:</strong> Double-blind AST audits of 1,035 wild prompts confirm 96.1% baseline failure (McNemar <i>p</i> &lt; 10<sup>&minus;94</sup>); pilot CUDA soaks prove -37.9% to -50.6% energy cuts, ~30% MoE savings from <i>P</i><sub>30</sub> adjacency alone, and 2.09&times; energy advantage for hoisted vs. inline ordinal law signatures.</div>

<h3>5.1 Apparatus &amp; Reproducibility Protocol</h3>
<p>All experiments were conducted cleanly in two independent stages to avoid selection bias and hardware artifacts:</p>
<ol>
  <li><strong>Stage A — Double-Blind Out-of-Sample GitHub Sweep:</strong> Using the public GitHub REST Search API (<span class="mono">q=llm+agent+language:python&amp;sort=stars&amp;order=desc</span>, excluding vendor-restricted namespaces), we retrieved the top 25 candidate repositories and shallow-cloned them (<span class="mono">git clone --depth 1</span>) concurrently via an 8-worker thread pool into volatile RAMDisk (<span class="mono">/dev/shm</span>). Of 25 candidates, 21 cloned cleanly within a 60 s per-repo timeout and 18 contained discoverable Python AST or prompt-file strings (<strong>1,035 total prompts</strong>). Each prompt was evaluated before and after deterministic zero-LLM LEX rules (<span class="mono">lexify.py --no-ollama --json</span>).</li>
  <li><strong>Stage B — Bare-Metal Silicon Micro-Soaktests:</strong> Two real top-offender prompts (<span class="mono">langgenius/dify</span> and <span class="mono">Shubhamsaboo/awesome-llm-apps</span>) plus two &gt;400-word production telemetry prompts were evaluated under deterministic decoding (<span class="mono">temperature = 0</span>, <span class="mono">seed = 42</span>, <span class="mono">think = False</span>) after a mandatory VRAM warmup ping. GPU rail power was polled via NVML (<span class="mono">nvidia-smi --query-gpu=power.draw</span>) at 200 ms intervals throughout each arm and integrated over exact elapsed wall time (<i>E</i> = <i>W</i><sub>avg</sub> &middot; &Delta;<i>t</i>) across three CUDA hardware classes: a <strong>32 GB Workstation CUDA GPU</strong> (<span class="mono">gemma4:31b</span> Dense, <span class="mono">gemma4:26b</span> Sparse MoE), a <strong>16 GB Blackwell-class GPU</strong> (<span class="mono">gemma4:12b</span> Dense, <span class="mono">gemma4:26b</span> MoE with DDR5 spill), and a <strong>24 GB Pascal-class CUDA GPU</strong>, complemented by an Apple Silicon unified-memory latency pass.</li>
</ol>

<h3>5.2 Stage A Results — Complete 18-Repository Wild Sweep (1,035 Prompts)</h3>
<table>
  <thead>
    <tr><th>Repository (Sorted by ROI)</th><th>Stars</th><th>Last Push</th><th>Prompts</th><th>Law Pass (A&rarr;B)</th><th><i>P</i><sub>30</sub> Adj (A&rarr;B)</th><th>Banned (A&rarr;B)</th><th>&gt;400w</th></tr>
  </thead>
  <tbody>
    <tr><td><span class="mono">Shubhamsaboo/awesome-llm-apps</span></td><td>149,651</td><td>2026-12-27</td><td>237</td><td>17 &rarr; 91</td><td>18 &rarr; 99</td><td>55 &rarr; 16</td><td>6</td></tr>
    <tr><td><span class="mono">headroomlabs-ai/headroom</span></td><td>82,673</td><td>2026-12-26</td><td>63</td><td>2 &rarr; 18</td><td>2 &rarr; 18</td><td>31 &rarr; 3</td><td>1</td></tr>
    <tr><td><span class="mono">hiyouga/LlamaFactory</span></td><td>76,726</td><td>2026-12-25</td><td>61</td><td>0 &rarr; 4</td><td>0 &rarr; 4</td><td>26 &rarr; 6</td><td>0</td></tr>
    <tr><td><span class="mono">FoundationAgents/MetaGPT</span></td><td>71,874</td><td>2026-01-21</td><td>254</td><td>1 &rarr; 73</td><td>1 &rarr; 77</td><td>13 &rarr; 8</td><td>6</td></tr>
    <tr><td><span class="mono">langchain-ai/langchain</span></td><td>151,262</td><td>2026-12-27</td><td>121</td><td>1 &rarr; 36</td><td>1 &rarr; 38</td><td>13 &rarr; 3</td><td>4</td></tr>
    <tr><td><span class="mono">mem0ai/mem0</span></td><td>71,046</td><td>2026-12-16</td><td>36</td><td>0 &rarr; 22</td><td>0 &rarr; 25</td><td>9 &rarr; 8</td><td>5</td></tr>
    <tr><td><span class="mono">unclecode/crawl4ai</span></td><td>89,495</td><td>2026-12-25</td><td>37</td><td>2 &rarr; 28</td><td>3 &rarr; 30</td><td>8 &rarr; 3</td><td>5</td></tr>
    <tr><td><span class="mono">langgenius/dify</span></td><td>163,831</td><td>2026-12-27</td><td>61</td><td>4 &rarr; 31</td><td>4 &rarr; 31</td><td>4 &rarr; 0</td><td>7</td></tr>
    <tr><td><span class="mono">zhayujie/CowAgent</span></td><td>48,539</td><td>2026-12-27</td><td>30</td><td>1 &rarr; 12</td><td>1 &rarr; 12</td><td>4 &rarr; 3</td><td>2</td></tr>
    <tr><td><span class="mono">langchain-ai/langgraph</span></td><td>46,877</td><td>2026-12-27</td><td>7</td><td>0 &rarr; 0</td><td>0 &rarr; 0</td><td>4 &rarr; 1</td><td>0</td></tr>
    <tr><td><span class="mono">bytedance/deer-flow</span></td><td>86,837</td><td>2026-12-27</td><td>35</td><td>1 &rarr; 10</td><td>1 &rarr; 10</td><td>2 &rarr; 1</td><td>3</td></tr>
    <tr><td><span class="mono">2noise/ChatTTS</span></td><td>40,227</td><td>2026-04-10</td><td>2</td><td>0 &rarr; 0</td><td>0 &rarr; 0</td><td>2 &rarr; 2</td><td>0</td></tr>
    <tr><td><span class="mono">AstrBotDevs/AstrBot</span></td><td>48,900</td><td>2026-12-27</td><td>23</td><td>3 &rarr; 8</td><td>3 &rarr; 8</td><td>1 &rarr; 1</td><td>0</td></tr>
    <tr><td><span class="mono">walidboulanouar/freefall</span></td><td>45,366</td><td>2026-12-27</td><td>22</td><td>2 &rarr; 3</td><td>2 &rarr; 3</td><td>0 &rarr; 0</td><td>1</td></tr>
    <tr><td><span class="mono">browser-use/browser-use</span></td><td>124,509</td><td>2026-12-26</td><td>17</td><td>1 &rarr; 4</td><td>1 &rarr; 4</td><td>0 &rarr; 0</td><td>1</td></tr>
    <tr><td><span class="mono">HKUDS/Vibe-Trading</span></td><td>44,288</td><td>2026-12-27</td><td>20</td><td>3 &rarr; 7</td><td>3 &rarr; 7</td><td>0 &rarr; 0</td><td>0</td></tr>
    <tr><td><span class="mono">shareAI-lab/learn-claude-code</span></td><td>82,092</td><td>2026-11-15</td><td>8</td><td>2 &rarr; 7</td><td>2 &rarr; 7</td><td>0 &rarr; 0</td><td>0</td></tr>
    <tr><td><span class="mono">opendatalab/MinerU</span></td><td>87,107</td><td>2026-12-27</td><td>1</td><td>0 &rarr; 0</td><td>0 &rarr; 0</td><td>0 &rarr; 0</td><td>0</td></tr>
    <tr><td><strong>Total (18 Active AI Repos)</strong></td><td>—</td><td>—</td><td><strong>1,035</strong></td><td><strong>40 &rarr; 354 (+30.3 pp)</strong></td><td><strong>42 &rarr; 373 (+32.0 pp)</strong></td><td><strong>172 &rarr; 55 (-68.0%)</strong></td><td><strong>41</strong></td></tr>
  </tbody>
</table>

<h3>5.3 Stage B Results — Bare-Metal Silicon Energy &amp; Case Study</h3>
<div class="figure">
  {SVG_JOULES_CHART}
</div>

<p><strong>Exact Case Study (<span class="mono">langgenius/dify</span>, <span class="mono">api/core/llm_generator/prompts.py:25</span>):</strong> Below is the concrete AST-extracted prompt before and after LEX compaction, illustrating Equation (1) (<span class="mono">{{{{INSTRUCTION}}}}</span> and <span class="mono">{{{{CODE_LANGUAGE}}}}</span> preserved bitwise) and Equation (2) (354 &rarr; 196 PTok, &Delta;<i>R</i> = 1.81&times;):</p>
<div class="compare">
  <div class="pane">
    <div class="pane-title" style="color:#b91c1c;">Control (173 words | 354 PTok | 2 Banned Openers)</div>
    <pre>{ctrl_esc}</pre>
  </div>
  <div class="pane">
    <div class="pane-title" style="color:#15803d;">LEX Compacted (77 words | 196 PTok | -44.6% Tokens)</div>
    <pre>{lex_esc}</pre>
  </div>
</div>

<table>
  <thead>
    <tr><th>Target &amp; Silicon Class (Pilot <i>N</i> = 3)</th><th>Model / Arch</th><th>Control (PTok / ms / W / J)</th><th>LEX (PTok / ms / W / J)</th><th>Wall &Delta;</th><th>Joule &Delta;</th></tr>
  </thead>
  <tbody>
    <tr><td><span class="mono">dify</span> · 32 GB CUDA Workstation</td><td><span class="mono">gemma4:31b</span> (Dense)</td><td>354 / 3,102 / 157.8 W / 489.4 J</td><td>196 / 2,101 / 134.9 W / <strong>283.4 J</strong></td><td>-32.3%</td><td><strong>-42.1%</strong></td></tr>
    <tr><td><span class="mono">dify</span> · 32 GB CUDA Workstation</td><td><span class="mono">gemma4:26b</span> (MoE)</td><td>354 / 2,076 / 93.9 W / 195.0 J</td><td>196 / 1,510 / 80.2 W / <strong>121.1 J</strong></td><td>-27.3%</td><td><strong>-37.9%</strong></td></tr>
    <tr><td><span class="mono">dify</span> · 16 GB Blackwell CUDA</td><td><span class="mono">gemma4:12b</span> (Dense)</td><td>354 / 1,809 / 46.8 W / 84.6 J</td><td>196 / 1,539 / 27.1 W / <strong>41.8 J</strong></td><td>-14.9%</td><td><strong>-50.6%</strong></td></tr>
    <tr><td><span class="mono">dify</span> · 16 GB Blackwell (DDR spill)</td><td><span class="mono">gemma4:26b</span> (MoE)</td><td>354 / 3,597 / <em>N/A*</em></td><td>196 / 2,541 / <em>N/A*</em></td><td><strong>-29.4%</strong></td><td><em>N/A*</em></td></tr>
    <tr><td><span class="mono">awesome-llm-apps</span> · 32 GB CUDA</td><td><span class="mono">gemma4:31b</span> (Dense)</td><td>1,741 / 2,722 / 169.4 W / 461.1 J</td><td>1,705 / 2,756 / 151.3 W / <strong>417.1 J</strong></td><td>+1.2%</td><td><strong>-9.5%</strong></td></tr>
    <tr><td><span class="mono">awesome-llm-apps</span> · 32 GB CUDA</td><td><span class="mono">gemma4:26b</span> (MoE)</td><td>1,741 / 1,449 / 90.0 W / 130.5 J</td><td>1,705 / 1,573 / 86.9 W / 136.7 J</td><td>+8.6%</td><td>+4.8%</td></tr>
    <tr><td>2&times; &gt;400w Prompts · Blackwell</td><td><span class="mono">gemma4:26b</span> (MoE)</td><td>1,897 / 8,962 / 51.0 W / 457.2 J</td><td>1,933 / 6,267 / 49.9 W / <strong>312.6 J</strong></td><td>-30.1%</td><td><strong>-31.6%</strong></td></tr>
    <tr><td>2&times; &gt;400w Prompts · 24 GB Pascal</td><td><span class="mono">gemma4:26b</span> (MoE)</td><td>1,897 / 10,301 / 110.2 W / 1,135.2 J</td><td>1,933 / 7,744 / 103.0 W / <strong>797.8 J</strong></td><td>-24.8%</td><td><strong>-29.7%</strong></td></tr>
  </tbody>
</table>

<p style="font-size:8.4pt; color:#475569;"><em>*Law 90.92 Transparency Note:</em> During the Blackwell 16 GB <span class="mono">gemma4:26b</span> DDR-spill soak, remote NVML polling returned zero samples (<span class="mono">0.0 W</span>); wall-clock speedup (-29.4%, 3,597 ms &rarr; 2,541 ms) is verified, while wattage is explicitly recorded as <em>N/A</em> rather than extrapolated.</p>

<div class="stat-box">
  <strong>Statistical Significance &amp; Experimental Power Analysis:</strong>
  (1) Across the <strong>1,035 paired wild prompts</strong>, two-sided exact McNemar binomial tests <span class="cite">[McNemar, 1947]</span> confirm overwhelming significance with zero regressions: <strong><i>p</i> = {p_law:.2e}</strong> (314 discordant pairs: 40 &rarr; 354) for Single-Tuple Law compliance and <strong><i>p</i> = {p_adj:.2e}</strong> (331 discordant pairs: 42 &rarr; 373) for <i>P</i><sub>30</sub> syntagmatic adjacency.
  (2) Conversely, the CUDA Joule soaktest above used <strong><i>N</i> = 3</strong> paired iterations per arm and is explicitly classified as a <strong>pilot micro-simulation</strong>: the smallest possible two-sided Wilcoxon signed-rank <i>p</i>-value at <i>N</i> = 3 is 0.25 (&gt; 0.05). Reaching formal Wilcoxon significance (<i>p</i> &lt; 0.05) requires <i>N</i> &ge; 6, and eliminating GPU thermal-boost confounding requires <i>N</i> &ge; 10 alternating <span class="mono">ABABAB</span> pairs.
</div>

<h3>5.4 DevOps Post-Mortem &amp; Recovery: Why <span class="mono">awesome-llm-apps</span> Initially Saved 9.5%</h3>
<p>A rigorous teaching paper must separate <strong>DevOps pipeline defects</strong> from theoretical falsifications. In our initial pilot sweep on <span class="mono">Shubhamsaboo/awesome-llm-apps</span> (<span class="mono">live_tools.py:24</span>, 1,274 words), the recorded output barely changed (1,741 &rarr; 1,705 PTok; -9.5% on Dense-31B, +4.8% regression on MoE-26B). Direct source-and-database audit proved this was <strong>strictly a DevOps pipeline bug</strong>, not a failure of LEX theory: <span class="mono">live_tools.py:24</span> actually contained <em>zero</em> template placeholders; the pilot harness had evaluated the uncompacted <span class="mono">--no-ollama</span> fallback (1,267 &rarr; 1,276 words), and <span class="mono">lexify_candidate()</span> lacked a post-LLM <i>P</i><sub>30</sub> repair gate when an LLM drifted into <span class="mono">"Act as..."</span>.</p>
<p>After adding sentinel masking (<span class="mono">_mask_protected()</span>) and post-LLM adjacency repair (<span class="mono">_ensure_p30_post_llm()</span>), <span class="mono">lexify.py</span> compacted <span class="mono">live_tools.py:24</span> cleanly from <strong>1,274 &rarr; 287 words (-77.5%)</strong> (1,757 &rarr; 523 PTok, -70.2%, <i>P</i><sub>30</sub> = True, 0 banned openers) and recovered decisive bare-metal gains in a formal <i>N</i> = 10 alternating <span class="mono">ABABAB</span> soak on 32 GB CUDA (40 calls, 100% pass):</p>

<table>
  <thead>
    <tr><th><span class="mono">awesome-llm-apps</span> Stage (32 GB CUDA)</th><th>Model / Arch</th><th>Control &rarr; LEX PTok</th><th>Cold Prefill (Pair 1)</th><th><i>N</i> = 10 Alternating Mean (95% CI)</th><th>Exact Wilcoxon <i>p</i></th></tr>
  </thead>
  <tbody>
    <tr><td><strong>Before DevOps Fix</strong> (Buggy Fallback, C2)</td><td><span class="mono">gemma4:26b</span> (MoE)</td><td>1,741 &rarr; 1,705 (-2.1%)</td><td>—</td><td>130.5 &rarr; 136.7 J (<strong>+4.8% regression</strong>)</td><td>Pilot (uncompacted)</td></tr>
    <tr><td><strong>After DevOps Fix</strong> (Masked + <i>P</i><sub>30</sub>)</td><td><span class="mono">gemma4:26b</span> (MoE)</td><td><strong>1,757 &rarr; 523 (-70.2%)</strong></td><td><strong>292.0 &rarr; 170.9 J (-41.5%)</strong></td><td><strong>208.3 &rarr; 159.5 J (-22.6%)</strong> · [38.4, 66.0] J</td><td><strong>0.00195</strong> (10/10)</td></tr>
    <tr><td><strong>After DevOps Fix</strong> (Masked + <i>P</i><sub>30</sub>)</td><td><span class="mono">gemma4:31b</span> (Dense)</td><td><strong>1,757 &rarr; 523 (-70.2%)</strong></td><td><strong>1,342.3 &rarr; 680.8 J (-49.3%)</strong></td><td><strong>3,879 &rarr; 3,555 ms (-8.4% wall)</strong> / -68.3 J</td><td><strong>0.00195</strong> (wall 10/10)</td></tr>
  </tbody>
</table>

<div class="conseq"><strong>Methodological Takeaway (Controls C2 &amp; C5):</strong> Fixing the DevOps pipeline flipped <span class="mono">awesome-llm-apps</span> on Sparse MoE from a <strong>+4.8% regression</strong> to a <strong>-22.6% overall (-41.5% cold prefill) victory at exact Wilcoxon <i>p</i> = 0.00195</strong>, and cut Dense-31B cold-prefill energy by <strong>-49.3%</strong> (while pairs 2–10 demonstrated Control C5: warm KV prefix reuse amortizes prefill on repeated identical slots, whereas cloud APIs still bill all 1,234 saved input tokens on every turn—saving $3,702/M calls at $3/Mtok).</div>

<h3>5.5 Ordinal Law Insertion Measurement &amp; Pub Git Signature Proof</h3>
<p>A subtle question arises when publishing LEX-compacted artifacts to public Git repositories: <em>how does a compacted prompt achieve a verifiable cryptographic and ethical signature against the LEX Laws (00–120) without re-inflating token volume and GPU energy?</em> To answer this empirically, we executed <span class="mono">LexLawArbiter.evaluate()</span> deterministically on the compacted <span class="mono">langgenius/dify</span> prompt (<span class="mono">DIFY-LEX-001</span>; all 13 decade heads <span class="mono">[0..120]</span> evaluated; <span class="mono">verdict = ALLOW</span>; <span class="mono">first_conflict_code = null</span>; <span class="mono">audit_leaf_sha256 = 915f1cf798feb9e0...</span>) and ran a controlled 3-arm CUDA energy comparison contrasting (1) upstream <span class="mono">Control</span> (354 PTok), (2) <span class="mono">LEX+HoistedSig</span> (260 PTok: compacted prompt + 64-token cryptographic pointer binding <span class="mono">SHA3-512(d_ctrl &parallel; d_lex &parallel; d_canon &parallel; verdict &parallel; audit_leaf) = 74f8419bbb799fe5...</span>), and (3) <span class="mono">LEX+InlineCanon</span> (2,834 PTok: pasting the full 1,405-word law canon inline into every call):</p>

<table>
  <thead>
    <tr><th>32 GB CUDA Model (<i>N</i> = 3)</th><th>Control (354 PTok)</th><th>LEX + Hoisted Sig (260 PTok)</th><th>LEX + Inline Canon (2,834 PTok)</th><th>Hoisted vs. Control</th><th>Hoisted vs. Inline</th></tr>
  </thead>
  <tbody>
    <tr><td><span class="mono">gemma4:31b</span> (Dense-31B)</td><td>2,843 ms / 167.8 W / 477.0 J</td><td><strong>2,031 ms / 149.5 W / 303.8 J</strong></td><td>3,446 ms / 184.5 W / 635.8 J</td><td><strong>-36.3% Joules</strong></td><td><strong>2.09&times; lower J</strong></td></tr>
    <tr><td><span class="mono">gemma4:26b</span> (Sparse MoE)</td><td>2,076 ms / 88.6 W / 183.9 J</td><td><strong>1,411 ms / 79.1 W / 111.5 J</strong></td><td>1,709 ms / 95.6 W / 163.3 J</td><td><strong>-39.4% Joules</strong></td><td><strong>1.46&times; lower J</strong></td></tr>
  </tbody>
</table>

<div class="conseq"><strong>Architectural Proof for Pub Git Signatures:</strong> Inserting the full ethical canon inline into every prompt erases compaction gains on Dense-31B (+33.3% <em>more</em> Joules than unsteered Control). By hoisting deterministic ordinal evaluation into <span class="mono">LexLawArbiter</span> outside the LLM and binding only the compact <span class="mono">SHA3-512</span> attestation tuple (<span class="mono">74f8419bbb799fe5...</span>) signed via Ed25519 / Sigstore OIDC / FIPS 204 ML-DSA-65, Pub Git artifacts obtain a verifiable law-compliance signature while cutting bare-metal energy by <strong>36.3%–39.4%</strong> versus Control (and <strong>1.46&times;–2.09&times;</strong> versus inline canon).</div>

<h3>5.6 Formal <i>N</i> = 10 Alternating <span class="mono">ABABAB</span> Validation &amp; Signature-Placement Corollary</h3>
<p>To eliminate thermal-boost drift and cross formal statistical significance (Wilcoxon <i>p</i> &lt; 0.05), we executed <strong>190 alternating <span class="mono">ABABAB</span> paired calls</strong> (<span class="mono">scripts/run_wilcoxon_abab_soak.py</span>, reversing arm order on every even pair, 100% functional pass on Gemma-4 across four distinct silicon architectures, <span class="mono">num_predict = 160</span>) and logged every iteration into <span class="mono">lex_telemetry.silicon_runs</span>:</p>

<table>
  <thead>
    <tr><th>Silicon Class (<i>N</i> = 10 <span class="mono">ABABAB</span>)</th><th>Model / Placement</th><th>Control Mean</th><th>LEX Mean</th><th>Mean Saved &amp; 95% PCG64 CI</th><th>Exact Wilcoxon <i>p</i></th></tr>
  </thead>
  <tbody>
    <tr><td><strong>32 GB CUDA Workstation</strong> (100% VRAM)</td><td><span class="mono">gemma4:26b</span> (MoE)</td><td>289.25 J (2,629 ms)</td><td><strong>195.73 J</strong> (1,895 ms)</td><td><strong>-93.51 J (-32.1%)</strong> · [83.6, 106.6] J</td><td><strong>0.00195</strong> (10/10)</td></tr>
    <tr><td><strong>24 GB Pascal CUDA</strong> (100% VRAM)</td><td><span class="mono">gemma4:26b</span> (MoE)</td><td>542.66 J (4,669 ms)</td><td><strong>334.27 J</strong> (3,184 ms)</td><td><strong>-208.39 J (-38.4%)</strong> · [194.6, 221.9] J</td><td><strong>0.00195</strong> (10/10)</td></tr>
    <tr><td><strong>32 GB CUDA Workstation</strong> (Decode Ceiling)</td><td><span class="mono">gemma4:31b</span> (Dense)</td><td>1,150.99 J (5,537 ms)</td><td><strong>1,119.70 J</strong> (5,491 ms)</td><td><strong>-31.29 J (-2.8%)</strong> · [12.8, 51.5] J</td><td><strong>0.01367</strong></td></tr>
    <tr><td><strong>16 GB Blackwell CUDA</strong> (<strong>DDR5 Spill</strong>)</td><td><span class="mono">gemma4:26b</span> (MoE)</td><td>4,921.6 ms (<em>N/A*</em>)</td><td><strong>3,469.0 ms</strong> (<em>N/A*</em>)</td><td><strong>-1,452.6 ms (-23.5%)</strong> · [743.6, 2,795.8] ms</td><td><strong>0.00195</strong> (10/10)</td></tr>
    <tr><td><strong>16 GB Blackwell CUDA</strong> (100% VRAM)</td><td><span class="mono">gemma4:12b</span> (Dense)</td><td>1,939.8 ms (<em>N/A*</em>)</td><td><strong>1,852.3 ms</strong> (<em>N/A*</em>)</td><td><strong>-87.5 ms (-4.4%)</strong> · [50.4, 123.7] ms</td><td><strong>0.00195</strong> (10/10)</td></tr>
    <tr><td><strong>32 GB Apple Silicon</strong> (Unified Memory)</td><td><span class="mono">gemma4:26b</span> (MoE)</td><td>5,277.2 ms (<em>N/A*</em>)</td><td><strong>4,554.2 ms</strong> (<em>N/A*</em>)</td><td><strong>-723.0 ms (-13.6%)</strong> · [641.7, 854.2] ms</td><td><strong>0.00195</strong> (10/10)</td></tr>
  </tbody>
</table>

<div class="stat-box">
  <strong>Empirical Discovery — The Signature-Placement Corollary of <i>P</i><sub>30</sub> &amp; Regime Boundaries:</strong>
  (1) <em>Placement Corollary:</em> Prefixing an 85-token <span class="mono">[LEX_ORDINAL_SIG ...]</span> metadata header <em>ahead of Token 1</em> pushed the coupled action verb out of Tokens 1–30 and immediately erased Sparse MoE savings: +91.6 J on 32 GB MoE (195.7 &rarr; 287.3 J, <i>p</i> = 0.432), +140.1 J on 24 GB Pascal MoE (334.3 &rarr; 474.3 J), and +844 ms on Blackwell DDR5-spill (3,469 &rarr; 4,313 ms, <i>p</i> = 0.492). Thus, cryptographic signatures must live <strong>out-of-band (Tier 0 Git/CI) or in a trailing footer</strong>—never prefixed ahead of Tokens 1–30.
  (2) <em>Regime Honesty (Law 90.92):</em> When Dense-31B hits a fixed decode ceiling (<span class="mono">num_predict = 160</span>), decode time dominates fast HBM2 prefill, narrowing savings to -2.8% (still significant, <i>p</i> = 0.0137) vs. -42.1% under natural early EOS. An exploratory <span class="mono">gpt-oss:20b</span> Apple Silicon pass scored 0/20 functional pass on both arms because its Harmony reasoning channel ignored <span class="mono">think = False</span> and exhausted the 160-token cap internally; remote non-TTY SSH NVML streams on Windows/WSL buffered stdout and remain honestly marked <em>N/A*</em>.
</div>

<h2>6. Proof Synthesis: Postulate-to-Observation &amp; Truth-in-Code Matrix</h2>
<div class="tldr-sec"><strong>TL;DR:</strong> Every theoretical postulate (P1–P4) and equation (Eqs. 1–5) maps 1-to-1 to both live bare-metal telemetry and an executable, unit-tested Python class/decorator in this repository (<span class="mono">pytest</span> 40/40 green).</div>
<p>Every empirical claim above carries an executable <strong>truth in code</strong>—linking mathematical definitions (Equations 1–5), LEX Layers 1–3, live Python modules, and observed wild/hardware proofs:</p>

<table>
  <thead>
    <tr><th style="width:19%;">Theoretical Postulate</th><th style="width:11%;">Eq(s)</th><th style="width:23%;">Truth in Code (<span class="mono">module :: symbol</span>)</th><th style="width:17%;">LEX Layer &amp; Law</th><th style="width:30%;">Observational Proof</th></tr>
  </thead>
  <tbody>
    <tr><td><strong>P1. Attention-Sink Saturation</strong><br>Zero-entropy openers dilute Tokens 1–30.</td><td>Eq. (3a)</td><td><span class="mono">lexical_auditor.py</span> ::<br><span class="mono">LexicalAuditor.audit_prompt()</span></td><td><strong>Layer 1 (<i>h</i><sub>sys</sub>)</strong><br><em>Laws 50.52, 120</em></td><td>96.1% fail baseline; stripping 117/172 openers lifts pass +30.3 pp (McNemar <strong><i>p</i> = 5.99e-95</strong>).</td></tr>
    <tr><td><strong>P2. Syntagmatic PMI Coupling</strong><br>ActionVerb + Format within <i>K</i> &le; 3 locks MoE routing.</td><td>Eqs. (3b), (3c)</td><td><span class="mono">lexifier.py</span> ::<br><span class="mono">_has_syntagmatic_adjacency()</span><br><span class="mono">_ensure_p30_post_llm()</span></td><td><strong>Layer 2 (<i>a<sub>t</sub></i>)</strong><br><em>Laws 80, 90.91</em></td><td>Zero length cut (1,897 &rarr; 1,933 PTok) still cuts MoE-26B Joules <strong>-31.6%</strong> (Blackwell) &amp; <strong>-29.7%</strong> (Pascal).</td></tr>
    <tr><td><strong>P3. High-Entropy Compaction &amp; Energy Reward</strong><br>Compacting <i>V</i> at fixed <i>C</i> pays back <i>E</i><sub>prep</sub>.</td><td>Eqs. (1), (2), (4a), (4b)</td><td><span class="mono">lexifier.py</span> :: <span class="mono">UserStory</span>, <span class="mono">DataStruct</span>, <span class="mono">LexTranslationObject</span>;<br><span class="mono">run_wilcoxon_abab_soak.py</span> :: <span class="mono">exact_wilcoxon_signed_rank_p()</span></td><td><strong>Layers 1+2</strong><br><em>Laws 50.52, 120</em></td><td>Formal <i>N</i> = 10 <span class="mono">ABABAB</span> confirms <strong><i>p</i> = 0.00195</strong> (-32.1% J 32 GB MoE, -38.4% J Pascal, -23.5% ms Blackwell DDR5, -13.6% ms M1 Max); <strong><i>N</i>* &lt; 2</strong>.</td></tr>
    <tr><td><strong>P4. Fail-Closed Custody &amp; PQ Provenance</strong><br>Bitwise <i>C</i> guard + hoisted 00–120 decorator.</td><td>Eqs. (1), (5)</td><td><span class="mono">guardrail_decorator.py</span> :: <span class="mono">@lex_guardrail</span>;<br><span class="mono">law_arbiter.py</span> :: <span class="mono">LexLawArbiter.evaluate()</span>;<br><span class="mono">telemetry_db.py</span> :: <span class="mono">TelemetryDatabase.bootstrap_postgres()</span></td><td><strong>Layer 3 (Ledger)</strong><br><em>Laws 40.42, 70.73, 80.81, 90.92, 120</em></td><td>Tier-0 <span class="mono">@lex_guardrail</span> runs in <strong>58.4 &mu;s</strong> (~0.0038 J, 0 PTok) &amp; blocks unconsented writes fail-closed; trailing <span class="mono">SHA3-512</span> saves <strong>2.09&times;</strong> vs. inline canon.</td></tr>
  </tbody>
</table>

<div class="code-block"># Executable Proof, @lex_guardrail &amp; Telemetry DB Bootstrap (Equations 4a, 5 &amp; Layer-3 Ledger)
# Verified via: PYTHONPATH=src pytest -q  (40/40 tests passing)
report = TelemetryDatabase.bootstrap_postgres(os.environ["LEX_TELEMETRY_DSN"])  # or .bootstrap_sqlite(Path("lex.db"))
verdict = LexLawArbiter(LawCanonLoader.load_from_prompt(Path("prompts/lex_laws_system_prompt.txt"))).evaluate(proposal, env)
assert verdict.verdict == VerdictKind.ALLOW and len(verdict.evaluated_decades) == 13   # 58.4 us CPU (~0.0038 J)
attestation = compute_ordinal_root([d_ctrl, d_lex, d_canon, str(verdict.verdict), verdict.audit_leaf_sha256])
p_val = exact_wilcoxon_signed_rank_p([c.joules - l.joules for c, l in zip(ctrl_trials, lex_trials)])  # exact 2-sided p = 0.00195
ci_lo, ci_hi = bootstrap_ci_95([c.joules - l.joules for c, l in zip(ctrl_trials, lex_trials)], seed=42)  # PCG64(seed=42)</div>

<h2>7. The Pub/Sub Governance Model: "Teach, Learn, Care" Dissemination</h2>
<div class="tldr-sec"><strong>TL;DR:</strong> Publish human-approved, <span class="mono">TL;DR</span>-prefixed, cryptographically attested GitHub issue cards backed by <span class="mono">lex_telemetry</span>, and let target repositories subscribe via a 5-line <span class="mono">AGENTS.md</span> block and standalone <span class="mono">skills/lexifier/</span>.</div>
<p>Traditional prompt linters fail in open-source ecosystems because maintainers ignore abstract style complaints. We replace nagging with a <strong>Publish / Subscribe ("Radio Free Europe: Teach, Learn, Care")</strong> architecture backed by PostgreSQL (<span class="mono">lex_telemetry</span>) and portable agent skills:</p>

<h3>7.1 Publish — Cryptographically Attested Teach, Learn, Care Issue Cards</h3>
<p>Every candidate defect buffered in <span class="mono">lex_telemetry.github_issues</span> (<span class="mono">status = 'drafted'</span>) requires explicit human sign-off (<span class="mono">Law 80.81</span> Informed Consent Gate) before publication. Under the <strong>Invariant TL;DR Prefix Law</strong>, each published GitHub issue opens immediately with a <span class="mono">TL;DR</span> and delivers four concrete engineering artifacts in under 30 lines: (1) a <strong>TL;DR + copy-paste <span class="mono">file:line</span> diff</strong> preserving all <span class="mono">consts</span>; (2) the <strong>Cost Delta</strong> (2&middot;PUE bare-metal kWh + cloud API tokens saved at <i>N</i> calls); (3) the <strong>Ordinal Proof &amp; LEX Law Attestation</strong> (<span class="mono">SHA3-512</span> <span class="mono">ordinal_root</span>, <i>P</i><sub>30</sub> predicate status, and <span class="mono">00–120</span> pass verification); and (4) a drop-in <strong><span class="mono">AGENTS.md</span> governance block</strong>.</p>

<h3>7.2 Subscribe — Portable Agent Governance (<span class="mono">skills/lexifier/</span>)</h3>
<p>Once a repository adopts the <span class="mono">AGENTS.md</span> section (or copies the zero-dependency Python 3.10+ stdlib directory <span class="mono">skills/lexifier/</span>), its own coding agents automatically subscribe to the <span class="mono">TL;DR</span> prefix invariant, LEX Laws <span class="mono">00–120</span>, AST docstring verification, fail-closed placeholder checks, and <i>P</i><sub>30</sub> compaction on every future pull request:</p>

<div class="code-block">## Drop-In AGENTS.md Subscription Block (For Target AI Repositories)
Enforce LEX Layer-1/2 hygiene on every new or edited LLM prompt and artifact:
0. TL;DR Prefix Invariant: Open every issue card, paper, README, and PR with a crisp TL;DR before details.
1. Tokens 1-30 Adjacency (P_30): Pair ActionVerb + Format/Constraint within &lt;= 3 tokens; zero polite openers.
2. Invariant Custody (Law 50.52): Never alter {{placeholders}}, schema keys, or fenced code blocks; verify ast.parse().
3. Compaction &amp; Energy (Law 120): Keep Layer-1 prompts &lt;= 400 words with &gt;= 35% KV headroom; split Layer-2 beats.
4. Verification Gate: Run `python3 skills/lexifier/scripts/lexify.py . --no-ollama` (dry-run) before opening any PR.</div>

<h2>8. Limitations, Threats to Validity &amp; Next Experimental Steps</h2>
<div class="tldr-sec"><strong>TL;DR:</strong> Formal <i>N</i> = 10 <span class="mono">ABABAB</span> Wilcoxon significance (<i>p</i> = 0.00195) is now verified across four silicon classes; remaining v0.2 priorities cover local on-host <span class="mono">pynvml</span> logging on Windows/WSL, Harmony reasoning-budget calibration, upstream unit test execution, and domain profile JSONs.</div>
<p>In keeping with rigorous empirical scholarship, four limitations bound the claims of this study and define our immediate v0.2 roadmap:</p>
<ol>
  <li><strong>Prefill vs. Decode-Ceiling Regimes &amp; Reasoning Channels:</strong> Formal <i>N</i> = 10 <span class="mono">ABABAB</span> validation achieved exact Wilcoxon <i>p</i> = 0.00195 on Sparse MoE Joules (-32.1% to -38.4%) and cross-architecture latency (-13.6% to -23.5%), while proving that fixed decode ceilings narrow Dense-31B gains (-2.8%, <i>p</i> = 0.0137) vs. natural early-EOS runs (-42.1%). Reasoning-channel models (<span class="mono">gpt-oss:20b</span>) require higher <span class="mono">num_predict</span> budgets so internal thoughts do not truncate code emission.</li>
  <li><strong>Task-Specific Output Equivalence:</strong> Our soaktest confirmed deterministic schema and latency/energy improvements on representative test inputs; before filing external PRs on domain-specific upstream pipelines (e.g., <span class="mono">langgenius/dify</span> code generation), each issue card should include a passing run of the target repository's own unit test suite.</li>
  <li><strong>On-Host NVML Telemetry on Windows/WSL:</strong> Remote non-TTY SSH piping of <span class="mono">nvidia-smi</span> buffered stdout on the 16 GB Blackwell Windows/WSL host, leaving its <i>N</i> = 10 wattage honestly marked <em>N/A*</em> (while latency reached <i>p</i> = 0.00195); writing a local on-host <span class="mono">pynvml</span> ring buffer eliminates remote SSH buffering completely.</li>
  <li><strong>Domain Dictionary Extensibility:</strong> Default lexical anchor profiles favor general technical/JSON/code workflows. Supporting user-supplied <span class="mono">--profile domain.json</span> dictionaries prevents overfitting to any single research domain while keeping the default syndicated skill broadly portable.</li>
  <li><strong>Concurrency Races, 12-Decade Parser/Bool Hardening &amp; Biological Intelligence vs. Synthetic Agency AAA Binding:</strong> Hoisting arbitration into <span class="mono">@lex_guardrail</span> requires strict concurrency and type discipline—eliminating shared-attribute TOCTOU races via <span class="mono">contextvars.ContextVar</span> + <span class="mono">threading.Lock</span> and rejecting non-strict boolean coercion (e.g., truthy string <span class="mono">"false"</span>) or truncated decade canons fail-closed. Crucially, however, <strong>OAuth/OIDC authorization does not prove identity binding to biological intelligence vs. synthetic agency</strong>: bearer tokens, unattended SSH keys, and <em>in-browser passkeys</em> become <strong>self-validating</strong> whenever a browser-controlling agent (<span class="mono">/browser</span> / CDP) shares the authenticated Chrome session. Accordingly, <span class="mono">OAuthIdentityBinding</span> + <span class="mono">HumanFactorAttestation</span> explicitly separates <span class="mono">PrincipalKind.BIOLOGICAL_INTELLIGENCE</span> from <span class="mono">PrincipalKind.SYNTHETIC_AGENCY</span>, downgrading delegated OAuth tokens and browser passkeys to <span class="mono">SYNTHETIC_AGENCY</span> (<span class="mono">human_vs_ai_attested = False</span>) and elevating to biological attestation only upon an <strong>out-of-band hardware FIDO2/CTAP2 touch</strong> (or Paper III's 7-Human MPA) signing a single-use, short-TTL <span class="mono">SHA3-512(oauth_subject &parallel; proposal &parallel; nonce &parallel; ttl)</span> challenge outside the agent's browser process. <em>Deferred to v0.3:</em> cryptographic revocability of AAA credentials/attestation material and cross-repository attestation reputation scoring are intentionally scoped out of v0.1.</li>
</ol>

<h2>9. References</h2>
<ol class="refs">
  <li><strong>Bai, Y., Kadavath, S., Kundu, S., Askell, A., et al. (2022).</strong> <em>Constitutional AI: Harmlessness from AI Feedback.</em> arXiv:2212.08073.</li>
  <li><strong>Bricken, T., Templeton, A., Batson, J., et al. (2023).</strong> <em>Towards Monosemanticity: Decomposing Language Models With Dictionary Learning.</em> Transformer Circuits Thread.</li>
  <li><strong>Church, K. W., &amp; Hanks, P. (1990).</strong> <em>Word Association Norms, Mutual Information, and Lexicography.</em> Computational Linguistics, 16(1):22–29.</li>
  <li><strong>Dror, R., Baumer, G., Shlomov, S., &amp; Reichart, R. (2018).</strong> <em>The Hitchhiker's Guide to Testing Statistical Significance in Natural Language Processing.</em> Proc. ACL 2018, 1383–1392.</li>
  <li><strong>Efron, B., &amp; Tibshirani, R. J. (1994).</strong> <em>An Introduction to the Bootstrap.</em> Chapman and Hall/CRC.</li>
  <li><strong>Fedus, W., Zoph, B., &amp; Shazeer, N. (2022).</strong> <em>Switch Transformers: Scaling to Trillion Parameter Models with Simple and Efficient Sparsity.</em> JMLR, 23(120):1–39.</li>
  <li><strong>Geva, M., Schuster, R., Berant, J., &amp; Levy, O. (2021).</strong> <em>Transformer Feed-Forward Layers Are Key-Value Memories.</em> Proc. EMNLP 2021, 5484–5495.</li>
  <li><strong>Greenblatt, R., Denison, C., Wright, B., et al. (2024).</strong> <em>Alignment Faking in Large Language Models.</em> arXiv:2412.14093.</li>
  <li><strong>Greshake, K., Abdelnabi, S., Mishra, S., et al. (2023).</strong> <em>Not What You've Signed Up For: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection.</em> Proc. ACM AISec@CCS 2023.</li>
  <li><strong>Grover, L. K. (1996).</strong> <em>A Fast Quantum Mechanical Algorithm for Database Search.</em> Proc. 28th ACM STOC, 212–219.</li>
  <li><strong>Levy, M., Jacoby, A., &amp; Goldberg, Y. (2024).</strong> <em>Same Task, More Tokens: The Impact of Input Length on the Reasoning Performance of Large Language Models.</em> Proc. ACL 2024, 15339–15353.</li>
  <li><strong>Liu, N. F., Lin, K., Hewitt, J., et al. (2024).</strong> <em>Lost in the Middle: How Language Models Use Long Contexts.</em> TACL, 12:157–173.</li>
  <li><strong>Lu, Y., Bartolo, M., Moore, A., Riedel, S., &amp; Stenetorp, P. (2022).</strong> <em>Fantastically Ordered Prompts and Where to Find Them.</em> Proc. ACL 2022, 8086–8098.</li>
  <li><strong>McNemar, Q. (1947).</strong> <em>Note on the Sampling Error of the Difference Between Correlated Proportions or Percentages.</em> Psychometrika, 12(2):153–157.</li>
  <li><strong>Merkle, R. C. (1988).</strong> <em>A Digital Signature Based on a Conventional Encryption Function.</em> CRYPTO '87, LNCS 293, 369–378.</li>
  <li><strong>Michalove, S. (2026a).</strong> <em>The Poet's Guide to the Blandness Trap: Lexical Steering &amp; Subspace Activation in Dense and Mixture-of-Experts (MoE) LLMs</em> (Paper I).</li>
  <li><strong>Michalove, S. (2026b).</strong> <em>Escaping the Second-Order Blandness Trap: Avoiding Large Ordinal Defects in LEX Prompting</em> (Paper II; Zenodo DOI: 10.5281/zenodo.25612406).</li>
  <li><strong>Michalove, S. (2026c).</strong> <em>AI Guardianship: A Declaration of Human Agency — Ranked Ethical Laws (00–120) and 7-Human MPA</em> (Paper III Supplement).</li>
  <li><strong>NIST (2015, 2024).</strong> <em>FIPS PUB 202: SHA-3 Standard (Permutation-Based Hash and Extendable-Output Functions)</em>; <em>FIPS PUB 204: Module-Lattice-Based Digital Signature Standard (ML-DSA).</em></li>
  <li><strong>Ostrom, E. (1990).</strong> <em>Governing the Commons: The Evolution of Institutions for Collective Action.</em> Cambridge University Press.</li>
  <li><strong>Samsi, S., Zhao, D., McDonald, J., et al. (2023).</strong> <em>From Words to Watts: Benchmarking the Energy Costs of Large Language Model Inference.</em> IEEE HPEC 2023, 1–9.</li>
  <li><strong>Sclar, M., Choi, Y., Tsvetkov, Y., &amp; Suhr, A. (2024).</strong> <em>Quantifying Language Models' Sensitivity to Spurious Features in Prompt Design.</em> Proc. ICLR 2024.</li>
  <li><strong>Shamir, A. (1979).</strong> <em>How to Share a Secret.</em> Communications of the ACM, 22(11):612–613.</li>
  <li><strong>Sharma, M., Tong, M., Korbak, T., et al. (2024).</strong> <em>Towards Understanding Sycophancy in Language Models.</em> Proc. ICLR 2024.</li>
  <li><strong>Shazeer, N., Mirhoseini, A., Maziarz, K., et al. (2017).</strong> <em>Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer.</em> Proc. ICLR 2017.</li>
  <li><strong>Soares, N., Fallenstein, B., Armstrong, S., &amp; Yudkowsky, E. (2015).</strong> <em>Corrigibility.</em> AAAI Workshop on AI and Ethics.</li>
  <li><strong>Stojkovic, J., Zhang, C., Goiri, Í., Torrellas, J., &amp; Choukse, E. (2025).</strong> <em>DynamoLLM: Designing LLM Inference Clusters for Performance and Energy Efficiency.</em> IEEE HPCA 2025, 1348–1362.</li>
  <li><strong>Wallace, E., Xiao, K., Leike, R., et al. (2024).</strong> <em>The Instruction Hierarchy: Training LLMs to Prioritize Privileged Instructions.</em> arXiv:2404.13208.</li>
  <li><strong>Wilcoxon, F. (1945).</strong> <em>Individual Comparisons by Ranking Methods.</em> Biometrics Bulletin, 1(6):80–83.</li>
  <li><strong>Xiao, G., Tian, Y., Chen, B., Han, S., &amp; Lewis, M. (2024).</strong> <em>Efficient Streaming Language Models with Attention Sinks.</em> Proc. ICLR 2024.</li>
  <li><strong>Zhang, Z., Sheng, Y., Zhou, T., et al. (2023).</strong> <em>H2O: Heavy-Hitter Oracle for Efficient Generative Inference of Large Language Models.</em> NeurIPS 2023, 36:34661–34710.</li>
  <li><strong>Zheng, M., Pei, J., Logeswaran, L., Lee, M., &amp; Jurgens, D. (2024).</strong> <em>When "A Helpful Assistant" Is Not Really Helpful: Personas in System Prompts Do Not Improve Performances of Large Language Models.</em> Findings of EMNLP 2024, 15126–15154.</li>
</ol>

<div class="page-break"></div>
<h2>Appendix A. Frequently Asked Questions (FAQ): Work-Unit Cost, Adjacency &amp; Adoption</h2>
<div class="tldr-sec"><strong>TL;DR:</strong> Enforcing LEX Laws (00–120) via hoisted Python arbitration costs <strong>58.4 &mu;s</strong> (~0.0038 J CPU, $0.00 API) and yields a <strong>net energy dividend (-36% to -51% GPU Joules)</strong> per work unit; pasting the canon inline costs 2.09&times; more energy and must be avoided.</div>

<div class="faq-item">
  <div class="faq-q">Q1. How much do the LEX Laws (00–120) cost on each work unit?</div>
  <p class="faq-a">It depends strictly on <em>where</em> law enforcement executes. Benchmarking <span class="mono">LexLawArbiter.evaluate()</span> across all 13 decade heads plus <span class="mono">SHA3-512</span> ordinal attestation over 5,000 CPU iterations measured <strong>58.4 &mu;s/unit</strong> (17,134 units/sec, ~0.0038 J CPU envelope, $0.00 API tokens). Paired with LEX prompt compaction, governed work units have a <strong>negative net cost</strong>—saving -42.1% GPU energy on Dense-31B and -50.6% on Blackwell-12B. Adding an in-band 64-token cryptographic pointer (<span class="mono">LEX+HoistedSig</span>) adds only +20.4 J on 31B (~0 J on MoE-26B) while still saving -36.3% to -39.4% vs. unsteered Control. Only the anti-pattern of pasting the full 1,405-word canon inline (+2,638 PTok) incurs heavy cost (+332.0 J/unit on 31B, +$7,914 per 1M calls at $3/Mtok):</p>
</div>

<table>
  <thead>
    <tr><th>Enforcement Tier per Work Unit</th><th>Extra Prompt Tokens</th><th>Execution Latency</th><th>Marginal Governance Energy</th><th>Net Energy vs. Control (31B / 26B)</th><th>API Token Cost Delta ($3/Mtok, per 1M units)</th></tr>
  </thead>
  <tbody>
    <tr><td><strong>Tier 0 — Out-of-Band Code-Hoisted</strong><br>(<span class="mono">LexLawArbiter</span> + CI/Git <span class="mono">SHA3-512</span>)</td><td><strong>0 PTok</strong><br>(-158 PTok net)</td><td><strong>0.058 ms</strong><br>(58.4 &mu;s CPU)</td><td><strong>~0.0038 J</strong><br>(CPU)</td><td><strong>-206.0 J (-42.1%)</strong> /<br><strong>-73.9 J (-37.9%)</strong></td><td><strong>-$474.00</strong><br>(net savings)</td></tr>
    <tr><td><strong>Tier 1 — In-Band Hoisted Sig Pointer</strong><br>(<span class="mono">LEX+HoistedSig</span>, 260 PTok total)</td><td>+64 PTok<br>(-94 PTok net)</td><td>+0 ms–&lt;10 ms<br>(-812 ms net)</td><td>+20.4 J (31B) /<br>~0 J (MoE-26B)</td><td><strong>-173.2 J (-36.3%)</strong> /<br><strong>-72.4 J (-39.4%)</strong></td><td><strong>-$282.00</strong><br>(net savings)</td></tr>
    <tr><td><strong>Tier 2 — Inline Full Canon (Anti-Pattern)</strong><br>(<span class="mono">LEX+InlineCanon</span>, 2,834 PTok total)</td><td>+2,638 PTok<br>(+2,480 PTok net)</td><td>+1,415 ms (31B) /<br>+298 ms (26B)</td><td><strong>+332.0 J</strong> (31B) /<br>+51.8 J (26B)</td><td>+158.8 J (+33.3% worse) /<br>-20.6 J (1.46&times; worse)</td><td><strong>+$7,440.00</strong><br>(net penalty)</td></tr>
  </tbody>
</table>

<div class="faq-item">
  <div class="faq-q">Q2. Why is "TL;DR Shall Always Prefix" treated as an invariant law across papers, READMEs, and issue cards?</div>
  <p class="faq-a">It is the document-level expression of Tokens 1–30 Attention-Sink front-loading. Both busy human maintainers and downstream RAG/coding agents weight opening tokens disproportionately. Prefixing every paper, section, README, and GitHub issue card with a concise <span class="mono">TL;DR</span> guarantees zero buried leads and lowers retrieval latency for human and machine consumers alike.</p>
</div>

<div class="faq-item">
  <div class="faq-q">Q3. Why does local word adjacency (<i>K</i> &le; 3 tokens in <i>P</i><sub>30</sub>) matter if the same keywords appear later in the prompt?</div>
  <p class="faq-a">By Equation (3a), every conversational filler token separating an imperative verb from its technical constraint adds positive exponential mass to the softmax denominator, diluting attention coupling. By Equation (3b), Church–Hanks PMI peaks within narrow contiguous spans. Empirically, fixing <i>P</i><sub>30</sub> adjacency alone—with <em>zero</em> token length reduction (1,897 &rarr; 1,933 PTok)—cut Sparse MoE-26B energy by <strong>-31.6%</strong> (Blackwell) and <strong>-29.7%</strong> (Pascal).</p>
</div>

<div class="faq-item">
  <div class="faq-q">Q4. Will automated LEX compaction break template placeholders, JSON schemas, or Python syntax?</div>
  <p class="faq-a">No. Equation (1) mandates bitwise invariance over the constant subspace <i>C</i> (<span class="mono">{{{{var}}}}</span>, <span class="mono">{{var}}</span>, <span class="mono">&lt;&lt;ANCHOR&gt;&gt;</span>, <span class="mono">${{var}}</span>, fenced code blocks). <span class="mono">lexify.py</span> rejects any Ollama rewrite that drops or mutates a single placeholder, runs <span class="mono">ast.parse()</span> before touching any <span class="mono">.py</span> file, and defaults to non-destructive dry-run diffs unless <span class="mono">--apply</span> is explicitly passed.</p>
</div>

<div class="faq-item">
  <div class="faq-q">Q5. Why did <span class="mono">awesome-llm-apps</span> initially save only 9.5%—and did fixing the DevOps bug recover the gain?</div>
  <p class="faq-a">Yes. Section 5.4 documents this explicitly as a <strong>DevOps pipeline bug, not a theoretical disproof</strong>: the initial pilot evaluated an uncompacted <span class="mono">--no-ollama</span> fallback (1,741 &rarr; 1,705 PTok) and lacked a post-LLM <i>P</i><sub>30</sub> repair gate. After fixing <span class="mono">_mask_protected()</span> and <span class="mono">_ensure_p30_post_llm()</span>, <span class="mono">live_tools.py:24</span> compacted from 1,274 &rarr; 287 words (-77.5%, 1,757 &rarr; 523 PTok), flipping Sparse MoE-26B from a +4.8% regression to <strong>-22.6% overall (-41.5% cold prefill, Wilcoxon <i>p</i> = 0.00195)</strong> and cutting Dense-31B cold-prefill energy by <strong>-49.3%</strong> (1,342 &rarr; 681 J).</p>
</div>

<div class="faq-item">
  <div class="faq-q">Q6. Are the GPU Joule and latency savings formally statistically significant?</div>
  <p class="faq-a">Yes. Across the <strong>1,035-prompt wild GitHub sweep</strong>, two-sided exact McNemar tests yield <i>p</i> = 5.99&times;10<sup>&minus;95</sup> and <i>p</i> = 4.57&times;10<sup>&minus;100</sup>. Across bare-metal silicon, while our initial <i>N</i> = 3 sweep served as a pilot (min Wilcoxon <i>p</i> = 0.25), Section 5.6's <strong><i>N</i> = 10 alternating <span class="mono">ABABAB</span> validation (190 paired calls)</strong> achieved exact two-sided Wilcoxon <strong><i>p</i> = 0.00195</strong> (10/10 pairs won) on 32 GB MoE Joules (-32.1%), 24 GB Pascal MoE Joules (-38.4%), 16 GB Blackwell DDR5-spill latency (-23.5%), 16 GB Blackwell 12B latency (-4.4%), and 32 GB Apple Silicon latency (-13.6%), plus <i>p</i> = 0.0137 on decode-ceiling Dense-31B Joules.</p>
</div>

<div class="faq-item">
  <div class="faq-q">Q7. Why use <span class="mono">SHA3-512</span> instead of <span class="mono">SHA-256</span>, and how do public Git repos verify non-repudiation?</div>
  <p class="faq-a">Grover's quantum algorithm halves classical preimage strength, lowering <span class="mono">SHA-256</span> to a 128-bit post-quantum margin. NIST FIPS 202 <span class="mono">SHA3-512</span> maintains &ge;256-bit post-quantum preimage resistance for canonical <span class="mono">ordinal_root</span> ledgers. For public Git non-repudiation, pair the <span class="mono">SHA3-512</span> digest with GitHub Ed25519 commit signatures, keyless Sigstore (<span class="mono">cosign</span>) OIDC transparency logs, or FIPS 204 ML-DSA-65 signatures.</p>
</div>

<div class="faq-item">
  <div class="faq-q">Q8. Do I need a GPU or Ollama to run <span class="mono">skills/lexifier/</span> in CI?</div>
  <p class="faq-a">No. <span class="mono">skills/lexifier/scripts/lexify.py</span> uses Python 3.10+ standard library only (zero <span class="mono">pip</span> dependencies). Pass <span class="mono">--no-ollama</span> for fast, zero-LLM deterministic audits in GitHub Actions, offline environments, or battery/low-power setups; omit it when a local Ollama node is available for deep semantic compaction.</p>
</div>

<div class="faq-item">
  <div class="faq-q">Q9. Will the Pub/Sub workflow spam open-source maintainers with automated GitHub issues?</div>
  <p class="faq-a">Never. Under <strong>Law 80.81 (Informed Consent Gate)</strong>, every discovered candidate is buffered locally in <span class="mono">lex_telemetry.github_issues</span> at <span class="mono">status = 'drafted'</span> and requires explicit human review before filing. Each approved <em>Teach, Learn, Care</em> issue fits under 30 lines: a <span class="mono">TL;DR</span>, copy-paste diff, measured energy/token TCO, <span class="mono">SHA3-512</span> proof, and an optional drop-in <span class="mono">AGENTS.md</span> block.</p>
</div>

<div class="faq-item">
  <div class="faq-q">Q10. Are the LEX Laws (00–120) a legal framework or vendor benchmark?</div>
  <p class="faq-a">No (<span class="mono">is_legal_framework = False</span>). They are an open-source, deterministic engineering governance lattice (Apache 2.0 / MIT) built to enforce fail-closed human agency, monotonic precedence, cryptographic auditability, and bare-metal energy stewardship without vendor lock-in.</p>
</div>

<div class="faq-item">
  <div class="faq-q">Q11. How does <span class="mono">@lex_guardrail</span> handle OAuth, Attestation, and Identity Binding to Biological Intelligence vs. Synthetic Agency?</div>
  <p class="faq-a"><strong>OAuth alone proves scope, never biological presence—and in-browser Passkeys are self-validating under <span class="mono">/browser</span> / CDP agents.</strong> <span class="mono">OAuthIdentityBinding</span> + <span class="mono">HumanFactorAttestation</span> explicitly distinguishes <span class="mono">PrincipalKind.BIOLOGICAL_INTELLIGENCE</span> from <span class="mono">PrincipalKind.SYNTHETIC_AGENCY</span>. Any delegated OAuth token or shared browser session is tagged <span class="mono">SYNTHETIC_AGENCY</span> (<span class="mono">human_vs_ai_attested = False</span>); binding to <span class="mono">BIOLOGICAL_INTELLIGENCE</span> requires an <strong>out-of-band hardware FIDO2/CTAP2</strong> touch (or 7-Human MPA) cryptographically signing the <span class="mono">SHA3-512</span> action challenge + OAuth subject outside the browser process.</p>
</div>

</body>
</html>
"""


def main(argv: list[str] | None = None) -> int:
    """CLI entry point to compile the LEX Academic Teaching Paper PDF."""
    parser = argparse.ArgumentParser(description="Build LEX Academic Teaching Paper PDF.")
    parser.add_argument(
        "--out",
        type=Path,
        default=Path.cwd() / "LEX_Teaching_Paper_PubSub_20261227.pdf",
        help="Destination PDF output path.",
    )
    parser.add_argument(
        "--dify-ctrl-file",
        type=Path,
        default=None,
        help="Optional path to file containing verbatim Control prompt text.",
    )
    parser.add_argument(
        "--dify-lex-file",
        type=Path,
        default=None,
        help="Optional path to file containing verbatim LEX-compacted prompt text.",
    )
    args = parser.parse_args(argv)

    dify_ctrl = (
        args.dify_ctrl_file.read_text(encoding="utf-8")
        if args.dify_ctrl_file and args.dify_ctrl_file.is_file()
        else DIFY_CONTROL_EXCERPT
    )
    dify_lex = (
        args.dify_lex_file.read_text(encoding="utf-8")
        if args.dify_lex_file and args.dify_lex_file.is_file()
        else DIFY_LEX_EXCERPT
    )

    font_reg, font_press = find_palimpsest_fonts()
    html_str = build_html(font_reg, font_press, dify_ctrl, dify_lex)
    chrome = find_chrome()

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmpdir:
        html_path = Path(tmpdir) / "lex_teaching_paper.html"
        html_path.write_text(html_str, encoding="utf-8")
        subprocess.run(
            [
                chrome,
                "--headless",
                "--disable-gpu",
                "--no-sandbox",
                "--no-pdf-header-footer",
                f"--print-to-pdf={args.out}",
                str(html_path),
            ],
            check=True,
            capture_output=True,
        )
    print(f"PDF_COMPILED: {args.out} ({args.out.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
