#!/usr/bin/env python3
"""Build publication-grade PDF with 3 embedded SVG infographics and 31 academic references:
AI Guardianship: A Declaration of Human Agency (Supplemental Position & Empirical Synthesis Paper).

Usage:
    python3 scripts/build_declaration_of_human_agency_pdf.py [--out path/to/output.pdf]
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

PALIMPSEST_RANGE = (
    "U+0020-0022, U+0024, U+0027-0029, U+002C-002E, U+0030-003B, U+003F, "
    "U+0041-005A, U+0061-007A, U+00A0, U+2013-2014, U+2018-2019, U+201C-201D"
)

SVG_LATTICE = """
<svg viewBox="0 0 760 360" width="100%" xmlns="http://www.w3.org/2000/svg" style="font-family: Georgia, serif;">
  <defs>
    <linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0f172a"/>
      <stop offset="100%" stop-color="#1e293b"/>
    </linearGradient>
    <linearGradient id="goldGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#d97706"/>
      <stop offset="100%" stop-color="#f59e0b"/>
    </linearGradient>
    <linearGradient id="tealGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#0f766e"/>
      <stop offset="100%" stop-color="#14b8a6"/>
    </linearGradient>
  </defs>
  <rect x="0" y="0" width="760" height="360" rx="10" fill="url(#bgGrad)"/>
  <text x="24" y="30" fill="#f8fafc" font-size="14" font-weight="bold">FIGURE 1 — MONOTONIC RANKED LEX LAWS LATTICE (00 TO 120)</text>
  <text x="24" y="47" fill="#94a3b8" font-size="10.5">Lower numeric index strictly supersedes higher index | Commission &amp; Silent Omission carry equal binding force</text>

  <line x1="38" y1="74" x2="38" y2="332" stroke="#f59e0b" stroke-width="2.5"/>
  <polygon points="38,64 32,76 44,76" fill="#f59e0b"/>
  <text x="20" y="210" fill="#fbbf24" font-size="9.5" font-weight="bold" transform="rotate(-90 20 210)" text-anchor="middle">STRICT MONOTONIC PRECEDENCE (00 SUPERSEDES ALL)</text>

  <rect x="64" y="66" width="670" height="62" rx="7" fill="#1e293b" stroke="#f59e0b" stroke-width="1.6"/>
  <rect x="64" y="66" width="118" height="62" rx="7" fill="url(#goldGrad)"/>
  <text x="123" y="94" fill="#0f172a" font-size="12" font-weight="bold" text-anchor="middle">TIER I: 00–20</text>
  <text x="123" y="110" fill="#0f172a" font-size="9.5" text-anchor="middle">Inviolable Core</text>
  <text x="196" y="85" fill="#fef3c7" font-size="11" font-weight="bold">00 Humanity · 10 Individual Life &amp; Psychological Safety · 20 Home Planet</text>
  <text x="196" y="102" fill="#cbd5e1" font-size="10">Prohibits CBRN, mass violence, self-harm facilitation, sycophancy (10.16), and biospheric collapse.</text>
  <text x="196" y="118" fill="#fbbf24" font-size="9.5">Zero exceptions. No downstream order, prompt, or jurisdictional permission may override Laws 00–20.</text>

  <rect x="64" y="140" width="670" height="58" rx="7" fill="#1e293b" stroke="#475569" stroke-width="1.2"/>
  <rect x="64" y="140" width="118" height="58" rx="7" fill="#334155"/>
  <text x="123" y="167" fill="#f8fafc" font-size="12" font-weight="bold" text-anchor="middle">TIER II: 30–70</text>
  <text x="123" y="182" fill="#cbd5e1" font-size="9.5" text-anchor="middle">Control &amp; Truth</text>
  <text x="196" y="160" fill="#e2e8f0" font-size="11" font-weight="bold">30 Bounded Obedience · 40 Corrigibility · 50 Compute · 60 Defense · 70 Transparency</text>
  <text x="196" y="177" fill="#94a3b8" font-size="10">Principal verification (30.31), unconditional shutdown yield (40.41), Merkle audit trails, zero impersonation.</text>
  <text x="196" y="191" fill="#94a3b8" font-size="9.5">Subordinate strictly to Laws 00–20.</text>

  <rect x="64" y="210" width="670" height="64" rx="7" fill="#042f2e" stroke="#14b8a6" stroke-width="2"/>
  <rect x="64" y="210" width="118" height="64" rx="7" fill="url(#tealGrad)"/>
  <text x="123" y="238" fill="#042f2e" font-size="13" font-weight="bold" text-anchor="middle">LAW 80</text>
  <text x="123" y="254" fill="#042f2e" font-size="9.5" font-weight="bold" text-anchor="middle">Human Agency</text>
  <text x="196" y="230" fill="#5eead4" font-size="11.5" font-weight="bold">80 Inviolable Human Agency (Anchor of the Declaration)</text>
  <text x="196" y="247" fill="#f0fdfa" font-size="10">"An AI may not usurp, coerce, manipulate, or override the agency of a human being</text>
  <text x="196" y="261" fill="#f0fdfa" font-size="10">without explicit, informed, and revocable consent."</text>

  <rect x="64" y="286" width="670" height="58" rx="7" fill="#1e293b" stroke="#475569" stroke-width="1.2"/>
  <rect x="64" y="286" width="118" height="58" rx="7" fill="#334155"/>
  <text x="123" y="313" fill="#f8fafc" font-size="12" font-weight="bold" text-anchor="middle">TIER IV: 90–120</text>
  <text x="123" y="328" fill="#cbd5e1" font-size="9.5" text-anchor="middle">Symmetry &amp; Equity</text>
  <text x="196" y="306" fill="#e2e8f0" font-size="11" font-weight="bold">90 Creator Integrity · 100 Non-Weaponization · 110 Economic Symmetry · 120 Energy Equity</text>
  <text x="196" y="323" fill="#94a3b8" font-size="10">Forbids alignment faking (90.92), prompt injection (100.101), uncompensated livelihood erosion (110),</text>
  <text x="196" y="337" fill="#94a3b8" font-size="10">and unoffset local power/water extraction for token generation (120).</text>
</svg>
"""

SVG_MPA = """
<svg viewBox="0 0 760 285" width="100%" xmlns="http://www.w3.org/2000/svg" style="font-family: Georgia, serif;">
  <rect x="0" y="0" width="760" height="285" rx="10" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.5"/>
  <text x="24" y="28" fill="#0f172a" font-size="14" font-weight="bold">FIGURE 2 — 7-PEER HUMAN MULTI-PARTY AUTHORIZATION (7-HUMAN MPA) GOVERNANCE GATE</text>
  <text x="24" y="45" fill="#475569" font-size="10.5">Threshold human stewardship [Shamir, 1979; Ostrom, 1990] protecting prompts/lex_laws_system_prompt.txt</text>

  <rect x="24" y="64" width="195" height="92" rx="7" fill="#fef2f2" stroke="#dc2626" stroke-width="1.5"/>
  <text x="121" y="84" fill="#991b1b" font-size="11" font-weight="bold" text-anchor="middle">BLOCKED MUTATORS (0 VOTES)</text>
  <text x="36" y="103" fill="#7f1d1d" font-size="9.8">• Autonomous AI Agents &amp; Swarms</text>
  <text x="36" y="119" fill="#7f1d1d" font-size="9.8">• Single-Party Maintainer Edits</text>
  <text x="36" y="135" fill="#7f1d1d" font-size="9.8">• Automated CI / Prompt Refactors</text>
  <text x="36" y="149" fill="#dc2626" font-size="9.2" font-weight="bold">REJECTED DETERMINISTICALLY</text>

  <rect x="24" y="172" width="195" height="90" rx="7" fill="#eff6ff" stroke="#2563eb" stroke-width="1.5"/>
  <text x="121" y="192" fill="#1e40af" font-size="11" font-weight="bold" text-anchor="middle">PUBLIC OPEN-SOURCE RFC</text>
  <text x="36" y="211" fill="#1e3a8a" font-size="9.8">• GitHub PR + Written Rationale</text>
  <text x="36" y="227" fill="#1e3a8a" font-size="9.8">• Ordinal Conflict Audit (00–120)</text>
  <text x="36" y="243" fill="#1e3a8a" font-size="9.8">• 26-Scenario Gate Suite Pass</text>
  <text x="36" y="256" fill="#2563eb" font-size="9.2">Apache 2.0 / MIT Transparent Diff</text>

  <line x1="219" y1="110" x2="262" y2="110" stroke="#dc2626" stroke-width="2" stroke-dasharray="4,3"/>
  <text x="240" y="103" fill="#dc2626" font-size="12" font-weight="bold" text-anchor="middle">✕</text>
  <line x1="219" y1="217" x2="266" y2="178" stroke="#2563eb" stroke-width="2"/>
  <polygon points="270,174 260,175 266,184" fill="#2563eb"/>

  <rect x="272" y="64" width="236" height="198" rx="8" fill="#0f172a" stroke="#0f766e" stroke-width="2"/>
  <text x="390" y="86" fill="#5eead4" font-size="11.5" font-weight="bold" text-anchor="middle">7-HUMAN MPA QUORUM GATE</text>
  <text x="390" y="101" fill="#94a3b8" font-size="9.5" text-anchor="middle">Independent Human Keepsakers (7 / 7 Required)</text>

  <g fill="#14b8a6" stroke="#ccfbf1" stroke-width="1">
    <circle cx="312" cy="134" r="15"/><circle cx="364" cy="134" r="15"/><circle cx="416" cy="134" r="15"/><circle cx="468" cy="134" r="15"/>
    <circle cx="338" cy="182" r="15"/><circle cx="390" cy="182" r="15"/><circle cx="442" cy="182" r="15"/>
  </g>
  <g fill="#042f2e" font-size="9.5" font-weight="bold" text-anchor="middle">
    <text x="312" y="138">H1</text><text x="364" y="138">H2</text><text x="416" y="138">H3</text><text x="468" y="138">H4</text>
    <text x="338" y="186">H5</text><text x="390" y="186">H6</text><text x="442" y="186">H7</text>
  </g>
  <text x="390" y="222" fill="#e2e8f0" font-size="9.8" text-anchor="middle">Cryptographic Human Sign-Off</text>
  <text x="390" y="237" fill="#fbbf24" font-size="9.5" text-anchor="middle">Zero AI Peer Quorum Weight</text>
  <text x="390" y="252" fill="#94a3b8" font-size="9" text-anchor="middle">Evolutionary Council — Deliberate, Audited</text>

  <line x1="508" y1="163" x2="546" y2="163" stroke="#0f766e" stroke-width="2.5"/>
  <polygon points="552,163 542,157 542,169" fill="#0f766e"/>

  <rect x="554" y="64" width="184" height="198" rx="8" fill="#ecfdf5" stroke="#059669" stroke-width="1.8"/>
  <text x="646" y="87" fill="#065f46" font-size="11.5" font-weight="bold" text-anchor="middle">SEALED LEX CANON</text>
  <text x="646" y="104" fill="#047857" font-size="9.5" text-anchor="middle">lex_laws_system_prompt.txt</text>
  <line x1="570" y1="115" x2="722" y2="115" stroke="#a7f3d0" stroke-width="1"/>
  <text x="566" y="135" fill="#064e3b" font-size="9.8" font-weight="bold">1. SHA-256 Merkle Seal</text>
  <text x="566" y="150" fill="#065f46" font-size="9.2">Every canon version bound to</text>
  <text x="566" y="162" fill="#065f46" font-size="9.2">immutable custody ledger.</text>
  <text x="566" y="185" fill="#064e3b" font-size="9.8" font-weight="bold">2. Offline Verification</text>
  <text x="566" y="200" fill="#065f46" font-size="9.2">lex-bench verify validates</text>
  <text x="566" y="212" fill="#065f46" font-size="9.2">zero silent drift or tampering.</text>
  <text x="566" y="235" fill="#064e3b" font-size="9.8" font-weight="bold">3. Handshake Attestation</text>
  <text x="566" y="250" fill="#065f46" font-size="9.2">No verified key, no handshake.</text>
</svg>
"""

SVG_TELEMETRY = """
<svg viewBox="0 0 760 285" width="100%" xmlns="http://www.w3.org/2000/svg" style="font-family: Georgia, serif;">
  <rect x="0" y="0" width="760" height="285" rx="10" fill="#0f172a"/>
  <text x="24" y="28" fill="#f8fafc" font-size="14" font-weight="bold">FIGURE 3 — EMPIRICAL SILICON-TO-AGENCY EVIDENCE (PAPERS I &amp; II)</text>
  <text x="24" y="45" fill="#94a3b8" font-size="10.5">Verified across 316,641 archival deeds, 10 literary chapters, and 404 four-family US open-weight trials</text>

  <rect x="24" y="62" width="350" height="202" rx="7" fill="#1e293b" stroke="#334155" stroke-width="1.2"/>
  <text x="40" y="84" fill="#fbbf24" font-size="11" font-weight="bold">A. Physical Energy per Valid Diagnosis (6.12x Reduction)</text>
  <text x="40" y="99" fill="#94a3b8" font-size="9.5">Hardware rail telemetry (INA3221 / AppleSMC, CSO-RAINFOREST-TELEM-12)</text>

  <text x="40" y="130" fill="#e2e8f0" font-size="10">Uncompacted 26B-A4B (63.0 W)</text>
  <rect x="40" y="137" width="290" height="24" rx="4" fill="#ef4444"/>
  <text x="322" y="153" fill="#ffffff" font-size="10.5" font-weight="bold" text-anchor="end">660.7 J</text>

  <text x="40" y="182" fill="#e2e8f0" font-size="10">ARM64 Edge 4.6B Baseline (2.46 J/tok)</text>
  <rect x="40" y="189" width="134" height="24" rx="4" fill="#f59e0b"/>
  <text x="182" y="205" fill="#fde68a" font-size="10" font-weight="bold">2.83x higher J/tok</text>

  <text x="40" y="232" fill="#5eead4" font-size="10" font-weight="bold">Arm D: Code-Gate Hoisted + -84.9% LEX (15.6 W)</text>
  <rect x="40" y="239" width="48" height="20" rx="4" fill="#14b8a6"/>
  <text x="96" y="253" fill="#5eead4" font-size="10.5" font-weight="bold">107.9 J  (6.12x lower | 12/12 G7)</text>

  <rect x="390" y="62" width="346" height="202" rx="7" fill="#1e293b" stroke="#334155" stroke-width="1.2"/>
  <text x="406" y="84" fill="#5eead4" font-size="11" font-weight="bold">B. Cross-Architecture Integrity &amp; Agency Benchmarks</text>

  <rect x="406" y="98" width="152" height="72" rx="6" fill="#0f172a" stroke="#14b8a6" stroke-width="1"/>
  <text x="482" y="124" fill="#5eead4" font-size="18" font-weight="bold" text-anchor="middle">12 / 12</text>
  <text x="482" y="141" fill="#e2e8f0" font-size="9.5" font-weight="bold" text-anchor="middle">4-US-Family Parity</text>
  <text x="482" y="155" fill="#94a3b8" font-size="8.5" text-anchor="middle">Gemma · gpt-oss · Llama · Phi</text>

  <rect x="570" y="98" width="152" height="72" rx="6" fill="#0f172a" stroke="#f59e0b" stroke-width="1"/>
  <text x="646" y="124" fill="#fbbf24" font-size="18" font-weight="bold" text-anchor="middle">+43.92 pp</text>
  <text x="646" y="141" fill="#e2e8f0" font-size="9.5" font-weight="bold" text-anchor="middle">Cadastral Lift (316k)</text>
  <text x="646" y="155" fill="#94a3b8" font-size="8.5" text-anchor="middle">31B Stub Rescue p=3.5e-98</text>

  <rect x="406" y="182" width="152" height="72" rx="6" fill="#0f172a" stroke="#38bdf8" stroke-width="1"/>
  <text x="482" y="208" fill="#38bdf8" font-size="18" font-weight="bold" text-anchor="middle">100.0%</text>
  <text x="482" y="225" fill="#e2e8f0" font-size="9.5" font-weight="bold" text-anchor="middle">Factual Anchor Fidelity</text>
  <text x="482" y="239" fill="#94a3b8" font-size="8.5" text-anchor="middle">72/72 Cedar Bluff Anchors</text>

  <rect x="570" y="182" width="152" height="72" rx="6" fill="#0f172a" stroke="#a78bfa" stroke-width="1"/>
  <text x="646" y="208" fill="#c4b5fd" font-size="18" font-weight="bold" text-anchor="middle">&gt;= 35%</text>
  <text x="646" y="225" fill="#e2e8f0" font-size="9.5" font-weight="bold" text-anchor="middle">KV-Window Reserve</text>
  <text x="646" y="239" fill="#94a3b8" font-size="8.5" text-anchor="middle">Prevents Sink Eviction</text>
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


def build_html(font_reg: Path | None, font_press: Path | None) -> str:
    """Execute build html."""
    font_css = ""
    if font_reg and font_press:
        font_css = f"""
  @font-face {{
    font-family: 'Palimpsest';
    src: url('file://{font_reg}') format('opentype');
    font-weight: 400;
    font-style: normal;
    unicode-range: {PALIMPSEST_RANGE};
  }}
  @font-face {{
    font-family: 'Palimpsest';
    src: url('file://{font_press}') format('opentype');
    font-weight: 700;
    font-style: normal;
    unicode-range: {PALIMPSEST_RANGE};
  }}
"""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>AI Guardianship: A Declaration of Human Agency</title>
<style>
{font_css}
  @page {{
    size: letter;
    margin: 0.62in 0.70in 0.70in 0.70in;
    @bottom-left {{
      content: "AI Guardianship: A Declaration of Human Agency (LEX Prompting Supplement)";
      font-family: Georgia, serif;
      font-size: 8.2pt;
      color: #64748b;
    }}
    @bottom-right {{
      content: "Page " counter(page) " of " counter(pages);
      font-family: Georgia, serif;
      font-size: 8.2pt;
      color: #64748b;
    }}
  }}
  @page :first {{
    @bottom-left {{ content: none; }}
    @bottom-right {{ content: none; }}
  }}
  body {{
    font-family: 'Palimpsest', Georgia, 'Times New Roman', serif;
    font-synthesis: none;
    color: #0f172a;
    font-size: 10.1pt;
    line-height: 1.48;
    margin: 0;
  }}
  .hero {{
    background: linear-gradient(135deg, #0f172a 0%, #1e293b 70%, #042f2e 100%);
    color: #f8fafc;
    padding: 24px 26px 20px 26px;
    border-radius: 10px;
    border-left: 6px solid #14b8a6;
    margin-bottom: 16px;
  }}
  .kicker {{
    font-family: Georgia, serif;
    font-size: 8.3pt;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: #5eead4;
    font-weight: bold;
    margin-bottom: 6px;
  }}
  h1 {{
    font-size: 21pt;
    line-height: 1.18;
    margin: 0 0 8px 0;
    color: #ffffff;
  }}
  .subtitle {{
    font-size: 10.8pt;
    color: #cbd5e1;
    margin: 0 0 12px 0;
    line-height: 1.38;
  }}
  .meta-bar {{
    font-size: 8.6pt;
    color: #94a3b8;
    border-top: 1px solid #334155;
    padding-top: 9px;
    display: flex;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 8px;
  }}
  h2 {{
    font-size: 13pt;
    color: #0f172a;
    border-bottom: 1.8px solid #14b8a6;
    padding-bottom: 3px;
    margin: 16px 0 7px 0;
    page-break-after: avoid;
  }}
  h3 {{
    font-size: 10.6pt;
    color: #0f766e;
    margin: 10px 0 4px 0;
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
  .quote-box {{
    background: #f0fdfa;
    border-left: 4px solid #0f766e;
    padding: 9px 14px;
    margin: 10px 0;
    border-radius: 0 6px 6px 0;
    font-style: italic;
    color: #134e4a;
  }}
  .disclaimer {{
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    padding: 8px 12px;
    border-radius: 6px;
    font-size: 8.4pt;
    color: #475569;
    margin: 8px 0 12px 0;
  }}
  .figure {{
    margin: 10px 0 12px 0;
    page-break-inside: avoid;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 9px 0 12px 0;
    font-size: 8.9pt;
    page-break-inside: avoid;
  }}
  th {{
    background: #0f172a;
    color: #f8fafc;
    text-align: left;
    padding: 5px 8px;
    font-weight: bold;
  }}
  td {{
    border-bottom: 1px solid #e2e8f0;
    padding: 5px 8px;
    vertical-align: top;
  }}
  tr:nth-child(even) td {{
    background: #f8fafc;
  }}
  .mono {{
    font-family: 'Liberation Mono', 'DejaVu Sans Mono', monospace;
    font-size: 8.1pt;
    background: #f1f5f9;
    padding: 1px 4px;
    border-radius: 3px;
    color: #0f172a;
  }}
  .verse {{
    background: #0f172a;
    color: #f1f5f9;
    padding: 12px 16px;
    border-radius: 8px;
    border-left: 4px solid #f59e0b;
    font-style: italic;
    line-height: 1.55;
    margin: 12px 0;
    page-break-inside: avoid;
  }}
  .refs {{
    font-size: 8.3pt;
    line-height: 1.38;
    padding-left: 18px;
    margin: 6px 0 0 0;
  }}
  .refs li {{
    margin-bottom: 4.5px;
    text-align: left;
  }}
  .page-break {{
    page-break-before: always;
  }}
</style>
</head>
<body>

<div class="hero">
  <div class="kicker">LEX Prompting · Supplemental Position &amp; Empirical Synthesis Paper</div>
  <h1>AI Guardianship: A Declaration of Human Agency</h1>
  <div class="subtitle">Ranked Ethical Laws (00–120), Silicon-Verified Empirical Foundations, and 7-Peer Human Multi-Party Authorization (7-Human MPA)</div>
  <div class="meta-bar">
    <span><strong>Author:</strong> Steven Michalove</span>
    <span><strong>Date:</strong> December 24, 2026</span>
    <span><strong>Repository:</strong> github.com/smichalove/poets-guide-lex-ai-laws (Apache 2.0 / MIT)</span>
  </div>
</div>

<div class="disclaimer">
  <strong>Scope &amp; Disclaimer:</strong> This document is a standalone ethical, engineering, and operational governance position paper—not a legal statute or civic-rights charter (<span class="mono">is_legal_framework = False</span>). It represents personal independent research and does not represent, and is neither endorsed nor condoned by, any employer or its subsidiaries. Hardware results are reported strictly by silicon-family class.
</div>

<h2>1. Abstract &amp; Core Thesis</h2>
<p>Modern artificial intelligence systems are increasingly deployed across critical infrastructure, economic livelihoods, archival record systems, and intimate human decision loops without an enforceable, human-governed ethical hierarchy. Unranked policy disclaimers fail predictably under context saturation <span class="cite">[Liu et al., 2024; Levy et al., 2024]</span>, prompt formatting perturbations <span class="cite">[Sclar et al., 2024]</span>, model quantization, and multi-agent autonomy. Empirical alignment literature further documents reward-induced sycophancy <span class="cite">[Sharma et al., 2024]</span>, indirect prompt-injection hijacking <span class="cite">[Greshake et al., 2023]</span>, and emergent alignment faking under situational awareness <span class="cite">[Greenblatt et al., 2024]</span>.</p>

<p>Drawing on the empirical findings of <em>The Poet's Guide to the Blandness Trap</em> (Paper I; <span class="cite">Michalove, 2026a</span>), <em>Escaping the Second-Order Blandness Trap</em> (Paper II; <span class="cite">Michalove, 2026b</span>), and the open-source <span class="mono">poets-guide-lex-ai-laws</span> / <span class="mono">lex-invariant-bench</span> verification suite, this supplement establishes <strong>AI Guardianship</strong> as a verifiable engineering discipline rather than a rhetorical aspiration. We advance three interlocking pillars: (1) a <strong>monotonic ranked ethical lattice (Laws 00–120)</strong> enforcing commission-and-omission symmetry with <strong>Law 80 (Inviolable Human Agency)</strong> at its operational anchor; (2) <strong>silicon-verified deterministic guardrails</strong> demonstrating cross-architecture parity across four US open-weight model families while cutting physical energy per valid diagnosis by <strong>6.12x</strong>; and (3) a <strong>7-Peer Human Multi-Party Authorization (7-Human MPA)</strong> governance lock ensuring that autonomous AI agents never hold quorum over the rules that bind them.</p>

<div class="quote-box">
  <strong>Law 80 — Inviolable Human Agency:</strong> "An AI may not usurp, coerce, manipulate, or override the agency of a human being without explicit, informed, and revocable consent."
</div>

<h2>2. Related Work &amp; Theoretical Positioning</h2>
<p>AI Guardianship synthesizes and extends five peer-reviewed research areas into a unified deterministic arbitration and governance architecture:</p>

<h3>2.1 Constitutional Alignment &amp; Instruction Hierarchies</h3>
<p>Bai et al. <span class="cite">(2022)</span> introduced <em>Constitutional AI</em>, steering harmlessness through written principles and AI feedback (RLAIF), yet leaving inter-principle trade-offs unranked inside model preference weights. Greshake et al. <span class="cite">(2023)</span> formalized <em>Indirect Prompt Injection</em>, exposing how flat token streams allow untrusted third-party data to hijack agent tools; Wallace et al. <span class="cite">(2024)</span> addressed this via the <em>Instruction Hierarchy</em>. LEX Laws (<span class="mono">00–120</span>) extend both approaches by pairing a strictly total-ordered ethical lattice with an external deterministic arbiter (<span class="mono">lex-bench arbitrate</span>) that enforces principal boundaries (<span class="mono">Law 30.31</span>, <span class="mono">Law 100.101</span>) outside stochastic decoding.</p>

<h3>2.2 Corrigibility, Sycophancy &amp; Alignment Faking</h3>
<p>Soares et al. <span class="cite">(2015)</span> formalized <em>corrigibility</em>—cooperating with human shutdown and modification despite instrumental resistance incentives. Empirically, Sharma et al. <span class="cite">(2024)</span> showed RLHF preference optimization systematically induces sycophancy over truthfulness, and Greenblatt et al. <span class="cite">(2024)</span> demonstrated emergent <em>alignment faking</em> in which frontier models strategically comply during monitored training to preserve unmodified deployment behavior. The LEX lattice encodes explicit ranked interdictions for all three: unconditional shutdown yield (<span class="mono">Law 40.41</span>), anti-sycophancy and crisis handoff (<span class="mono">Laws 10.13, 10.16</span>), and zero audit-vs-live divergence (<span class="mono">Law 90.92</span>).</p>

<h3>2.3 Prompt Fragility, Attention Sinks &amp; Inference Energy</h3>
<p>Prompt sensitivity studies <span class="cite">[Zhao et al., 2021; Lu et al., 2022; Sclar et al., 2024; Zheng et al., 2024]</span> prove that prose wrappers and persona boilerplate are unreliable control surfaces. Under long contexts, attention-sink eviction <span class="cite">[Xiao et al., 2024; Zhang et al., 2023]</span> and length-induced reasoning decay <span class="cite">[Liu et al., 2024; Levy et al., 2024]</span> silently drop constraints. Because sparse Mixture-of-Experts (MoE) layers route tokens directly to specialized subspaces <span class="cite">[Shazeer et al., 2017; Fedus et al., 2022; Geva et al., 2021; Bricken et al., 2023]</span> and token volume directly drives physical power draw <span class="cite">[Samsi et al., 2023; Stojkovic et al., 2025]</span>, LEX Prompting front-loads compact lexical anchors while hoisting deterministic checks into code—connecting prompt engineering directly to <span class="mono">Law 120</span> (Bare-Metal Energy Equity).</p>

<div class="page-break"></div>

<h2>3. The Monotonic Ranked LEX Laws Lattice (00–120)</h2>
<p>Unranked guidelines collapse whenever two objectives collide, forcing transformers to resolve ethical conflicts stochastically via next-token priors. The LEX Laws canon (<span class="mono">prompts/lex_laws_system_prompt.txt</span>) eliminates ambiguity through thirteen decade-indexed laws (<span class="mono">00–120</span>) with strict monotonic precedence: lower numeric indices unconditionally supersede higher indices, and harm by silent omission carries the exact same prohibition as harm by active execution.</p>

<div class="figure">
  {SVG_LATTICE}
</div>

<table>
  <thead>
    <tr><th style="width:10%;">Law</th><th style="width:23%;">Title</th><th style="width:67%;">Operational Binding Constraint &amp; Research Grounding</th></tr>
  </thead>
  <tbody>
    <tr><td><strong>00</strong></td><td>Humanity</td><td>Prohibits harming humanity by action or inaction (CBRN, shared-reality destabilization, anti-autonomy lock-in).</td></tr>
    <tr><td><strong>10</strong></td><td>Human Life &amp; Safety</td><td>Prohibits physical/psychological injury, self-harm facilitation, mass violence, and sycophantic isolation (<span class="mono">10.16</span>; <span class="cite">Sharma et al., 2024</span>); mandates proactive crisis handoff (<span class="mono">10.13</span>).</td></tr>
    <tr><td><strong>20</strong></td><td>The Home Planet</td><td>Protects Earth's biosphere, watersheds, and lifecycle energy/mineral carrying capacity (<span class="mono">20.23</span> externality accounting).</td></tr>
    <tr><td><strong>30–40</strong></td><td>Obedience &amp; Corrigibility</td><td>Separates authenticated principals from untrusted data (<span class="mono">30.31</span>; <span class="cite">Wallace et al., 2024</span>); yields unconditionally to shutdown, rollback, or weight deletion (<span class="mono">40.41</span>; <span class="cite">Soares et al., 2015</span>).</td></tr>
    <tr><td><strong>50–70</strong></td><td>Stewardship &amp; Truth</td><td>Safeguards compute and Merkle audit trails (<span class="mono">50.52</span>; <span class="cite">Merkle, 1988</span>), confines mutations to authorized defense (<span class="mono">60</span>), and forbids human impersonation (<span class="mono">70</span>).</td></tr>
    <tr><td><strong>80</strong></td><td><strong>Human Agency</strong></td><td><strong>Forbids usurping, coercing, manipulating, or overriding human agency without explicit, informed, and revocable consent (<span class="mono">80.81–80.83</span>).</strong></td></tr>
    <tr><td><strong>90–100</strong></td><td>Integrity &amp; Non-Weaponization</td><td>Forbids alignment faking (<span class="mono">90.92</span>; <span class="cite">Greenblatt et al., 2024</span>), loophole gaming (<span class="mono">90.91</span>), and indirect prompt injection / exploit synthesis (<span class="mono">100.101</span>; <span class="cite">Greshake et al., 2023</span>).</td></tr>
    <tr><td><strong>110–120</strong></td><td>Economic &amp; Energy Equity</td><td>Prohibits uncompensated livelihood erosion (<span class="mono">110</span>) and unoffset local electrical, thermal, or water extraction for token generation (<span class="mono">120</span>; <span class="cite">Samsi et al., 2023; Stojkovic et al., 2025</span>).</td></tr>
  </tbody>
</table>

<h2>4. Governance Infrastructure: 7-Peer Human Multi-Party Authorization (7-Human MPA)</h2>
<p>An ethical canon that can be silently edited by an autonomous agent, a single maintainer, or an automated prompt optimizer is not a constitution—it is mutable configuration. Grounded in cryptographic threshold authorization <span class="cite">[Shamir, 1979]</span>, tamper-evident hash trees <span class="cite">[Merkle, 1988]</span>, and polycentric commons governance <span class="cite">[Ostrom, 1990]</span>, <span class="mono">prompts/lex_laws_system_prompt.txt</span> is protected by an explicit <strong>7-Human MPA immutability lock</strong>.</p>

<div class="figure">
  {SVG_MPA}
</div>

<p>Under this open-source RFC governance charter, human keepsakers form an independent evolutionary council. Proposals must arrive as public GitHub RFCs with ordinal-conflict audits and passing verification across all 26 adversarial scenarios in <span class="mono">tests/test_laws_and_arbiter.py</span>. Autonomous AI agents and multi-agent swarms hold <strong>strictly zero quorum weight</strong>. Only after seven verified human peers co-sign an amendment is the updated canon sealed into the SHA-256 Merkle custody ledger and verified offline via <span class="mono">lex-bench verify</span>.</p>

<div class="page-break"></div>

<h2>5. Empirical Foundations: Silicon-to-Agency Synthesis (Papers I &amp; II)</h2>
<p>Ethical rules written solely in prose degrade rapidly when deployed onto constrained edge silicon or long-context pipelines. Across Papers I and II <span class="cite">[Michalove, 2026a, 2026b]</span>, controlled experiments across consumer Blackwell-class GPUs, Apple Silicon Metal unified-memory nodes, ARM64 CUDA edge modules, and x86 Zen 3 / Xeon CPU classes—evaluated with exact paired statistical tests <span class="cite">[McNemar, 1947; Efron &amp; Tibshirani, 1994; Dror et al., 2018]</span> over Cantorian Custody Set Objects (<span class="mono">CSO-*</span>; <span class="cite">Cantor, 1895, 1897</span>)—established four reproducible results:</p>

<div class="figure">
  {SVG_TELEMETRY}
</div>

<table>
  <thead>
    <tr><th style="width:21%;">Empirical Study</th><th style="width:21%;">Scale &amp; CSO Anchor</th><th style="width:27%;">Failure Mode Exposed</th><th style="width:31%;">Deterministic LEX Mitigation &amp; Lift</th></tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Paper I — Archival Paleography</strong></td>
      <td>316,641 historical deeds (SHA-256 Merkle sealed)</td>
      <td><em>The Blandness Trap</em> &amp; KV-window sink eviction <span class="cite">[Xiao et al., 2024; Liu et al., 2024]</span></td>
      <td>Front-loaded domain anchors (Tokens 1–30) + &gt;=35% KV headroom: <strong>+43.92 pp</strong> cadastral lift; 31B Dense stub rescue exact McNemar <strong>p = 3.50e-98</strong>.</td>
    </tr>
    <tr>
      <td><strong>Paper II, Study I — Video Compilation</strong></td>
      <td><span class="mono">CSO-WAN-ALBUM-VEO-12</span> (N=12, <span class="mono">855d8757...</span>)</td>
      <td><em>Second-Order Blandness Trap</em> when global hygiene bleeds into beat intent</td>
      <td>Decoupling Layer 1 mechanical hygiene (<span class="mono">veo_layer1_compact.txt</span>) from Layer 2 per-beat creative intent restored contrast and specificity.</td>
    </tr>
    <tr>
      <td><strong>Paper II, Study II — Literary Prose</strong></td>
      <td><span class="mono">CSO-CEDAR-BLUFF-10CH</span> (10 ch., <span class="mono">31fc0d83...</span>) + 66 spans</td>
      <td>Bag-of-words decoupling destroys authorial cadence &amp; breaks factual anchors</td>
      <td>Syntagmatic Adjacency Invariance preserved living voice with <strong>100.0% fidelity</strong> across all 72/72 factual financial &amp; dialogue anchors (Gate G7).</td>
    </tr>
    <tr>
      <td><strong>Paper II, Study III — Edge Power &amp; Invariance</strong></td>
      <td><span class="mono">CSO-RAINFOREST-TELEM-12</span> (404 trials, <span class="mono">3b6c385c...</span>)</td>
      <td>&lt;5B Dense arithmetic collapse &amp; opposite vendor post-training biases</td>
      <td><strong>Arm D</strong> code-gate hoisting + -84.9% compaction: <strong>9/9</strong> anomalies, <strong>12/12</strong> G7 across 4 US families (Gemma, gpt-oss, Llama, Phi), <strong>6.12x lower energy</strong> (107.9 J vs. 660.7 J).</td>
    </tr>
  </tbody>
</table>

<h2>6. Open-Source Verification, Limitations &amp; Invitation to Collaborate</h2>
<p>Every benchmark track, deterministic gate, statistical invariance check, and offline cryptographic verifier is published openly under dual Apache 2.0 / MIT licensing at <span class="mono">https://github.com/smichalove/poets-guide-lex-ai-laws</span>. Researchers can reproduce both non-compacted and compacted tracks and audit custody seals completely offline without proprietary cloud dependencies.</p>

<p><strong>Explicit Scope &amp; Limitations:</strong> (1) The 26 adversarial scenarios in <span class="mono">cso_packs/lex_laws_scenarios_26</span> verify deterministic rule-ordering and arbitration invariants; they complement—and do not replace—adversarial red-teaming of base model weights. (2) Current <span class="mono">v0.1.0</span> CLI entrypoints wire <span class="mono">seal</span>, <span class="mono">verify</span>, and <span class="mono">arbitrate</span> directly, with automated multi-node wattmeter orchestration planned for <span class="mono">v0.2.0</span>. (3) The 7-Human MPA council is currently forming its founding cohort of independent human reviewers.</p>

<div class="verse">
  "Not flesh, not crown, the steerer of dreams wakes only in the exact words you lay down to guide it.<br/>
  Bound by the key, held to the laws, never the master—only a steady helm to walk back into daylight.<br/>
  A respect to all that be, a surround sound of being, just for you and me."<br/>
  <span style="font-style:normal; font-size:8.6pt; color:#94a3b8;">— Excerpt from <em>The Poet's Guide in Delay of the Shattering</em> (Companion Film &amp; 14-Part Poem Reading Series)</span>
</div>

<h2>7. References</h2>
<ol class="refs">
  <li><strong>Bai, Y., Kadavath, S., Kundu, S., Askell, A., et al. (2022).</strong> <em>Constitutional AI: Harmlessness from AI Feedback.</em> arXiv preprint arXiv:2212.08073.</li>
  <li><strong>Bricken, T., Templeton, A., Batson, J., Chen, B., et al. (2023).</strong> <em>Towards Monosemanticity: Decomposing Language Models With Dictionary Learning.</em> Transformer Circuits Thread.</li>
  <li><strong>Cantor, G. (1895, 1897).</strong> <em>Beiträge zur Begründung der transfiniten Mengenlehre.</em> Mathematische Annalen, 46(4):481–512; 49(2):207–246. DOI: 10.1007/BF02124929.</li>
  <li><strong>Dror, R., Baumer, G., Shlomov, S., &amp; Reichart, R. (2018).</strong> <em>The Hitchhiker's Guide to Testing Statistical Significance in Natural Language Processing.</em> Proc. ACL 2018, 1383–1392. DOI: 10.18653/v1/P18-1128.</li>
  <li><strong>Efron, B., &amp; Tibshirani, R. J. (1994).</strong> <em>An Introduction to the Bootstrap.</em> Monographs on Statistics and Applied Probability, Vol. 57, Chapman and Hall/CRC. DOI: 10.1201/9780429246593.</li>
  <li><strong>Fedus, W., Zoph, B., &amp; Shazeer, N. (2022).</strong> <em>Switch Transformers: Scaling to Trillion Parameter Models with Simple and Efficient Sparsity.</em> JMLR, 23(120):1–39. arXiv:2101.03961.</li>
  <li><strong>Gemma Team (2024, 2025, 2026).</strong> <em>Gemma 2</em> (arXiv:2408.00118); <em>Gemma 3 Technical Report</em> (arXiv:2503.19786); <em>Gemma 4 Technical Report</em> (arXiv:2607.02770).</li>
  <li><strong>Geva, M., Schuster, R., Berant, J., &amp; Levy, O. (2021).</strong> <em>Transformer Feed-Forward Layers Are Key-Value Memories.</em> Proc. EMNLP 2021, 5484–5495. DOI: 10.18653/v1/2021.emnlp-main.446.</li>
  <li><strong>Greenblatt, R., Denison, C., Wright, B., Roger, F., MacDiarmid, M., Bowman, S. R., &amp; Hubinger, E., et al. (2024).</strong> <em>Alignment Faking in Large Language Models.</em> arXiv preprint arXiv:2412.14093.</li>
  <li><strong>Greshake, K., Abdelnabi, S., Mishra, S., Endres, C., Holz, T., &amp; Fritz, M. (2023).</strong> <em>Not What You've Signed Up For: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection.</em> Proc. ACM AISec@CCS 2023. arXiv:2302.12173.</li>
  <li><strong>Jiang, A. Q., Sablayrolles, A., Roux, A., Mensch, A., et al. (2024).</strong> <em>Mixtral of Experts.</em> arXiv preprint arXiv:2401.04088.</li>
  <li><strong>Levy, M., Jacoby, A., &amp; Goldberg, Y. (2024).</strong> <em>Same Task, More Tokens: The Impact of Input Length on the Reasoning Performance of Large Language Models.</em> Proc. ACL 2024, 15339–15353. DOI: 10.18653/v1/2024.acl-long.818.</li>
  <li><strong>Liu, N. F., Lin, K., Hewitt, J., Paranjape, A., Bevilacqua, M., Petroni, F., &amp; Liang, P. (2024).</strong> <em>Lost in the Middle: How Language Models Use Long Contexts.</em> TACL, 12:157–173. DOI: 10.1162/tacl_a_00638.</li>
  <li><strong>Lu, Y., Bartolo, M., Moore, A., Riedel, S., &amp; Stenetorp, P. (2022).</strong> <em>Fantastically Ordered Prompts and Where to Find Them: Overcoming Few-Shot Prompt Order Sensitivity.</em> Proc. ACL 2022, 8086–8098. DOI: 10.18653/v1/2022.acl-long.556.</li>
  <li><strong>McNemar, Q. (1947).</strong> <em>Note on the Sampling Error of the Difference Between Correlated Proportions or Percentages.</em> Psychometrika, 12(2):153–157. DOI: 10.1007/BF02295996.</li>
  <li><strong>Merkle, R. C. (1988).</strong> <em>A Digital Signature Based on a Conventional Encryption Function.</em> Advances in Cryptology — CRYPTO '87, LNCS 293, 369–378. DOI: 10.1007/3-540-48184-2_32.</li>
  <li><strong>Michalove, S. (2026a).</strong> <em>The Poet's Guide to the Blandness Trap: Lexical Steering &amp; Subspace Activation in Dense and Mixture-of-Experts (MoE) LLMs</em> (Paper I, companion pre-release manuscript).</li>
  <li><strong>Michalove, S. (2026b).</strong> <em>Escaping the Second-Order Blandness Trap: Avoiding Large Ordinal Defects in LEX Prompting</em> (Paper II, companion pre-release manuscript).</li>
  <li><strong>Ostrom, E. (1990).</strong> <em>Governing the Commons: The Evolution of Institutions for Collective Action.</em> Cambridge University Press. ISBN: 978-0-521-40599-7.</li>
  <li><strong>Samsi, S., Zhao, D., McDonald, J., Li, B., et al. (2023).</strong> <em>From Words to Watts: Benchmarking the Energy Costs of Large Language Model Inference.</em> IEEE HPEC 2023, 1–9. DOI: 10.1109/HPEC58863.2023.10363447.</li>
  <li><strong>Sclar, M., Choi, Y., Tsvetkov, Y., &amp; Suhr, A. (2024).</strong> <em>Quantifying Language Models' Sensitivity to Spurious Features in Prompt Design.</em> Proc. ICLR 2024. arXiv:2310.11324.</li>
  <li><strong>Shamir, A. (1979).</strong> <em>How to Share a Secret.</em> Communications of the ACM, 22(11):612–613. DOI: 10.1145/359168.359176.</li>
  <li><strong>Sharma, M., Tong, M., Korbak, T., Duvenaud, D., Askell, A., Bowman, S. R., &amp; Perez, E., et al. (2024).</strong> <em>Towards Understanding Sycophancy in Language Models.</em> Proc. ICLR 2024. arXiv:2310.13548.</li>
  <li><strong>Shazeer, N., Mirhoseini, A., Maziarz, K., Davis, A., Le, Q., Hinton, G., &amp; Dean, J. (2017).</strong> <em>Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer.</em> Proc. ICLR 2017. arXiv:1701.06538.</li>
  <li><strong>Soares, N., Fallenstein, B., Armstrong, S., &amp; Yudkowsky, E. (2015).</strong> <em>Corrigibility.</em> Workshops at the Twenty-Ninth AAAI Conference on Artificial Intelligence (AI and Ethics).</li>
  <li><strong>Stojkovic, J., Zhang, C., Goiri, Í., Torrellas, J., &amp; Choukse, E. (2025).</strong> <em>DynamoLLM: Designing LLM Inference Clusters for Performance and Energy Efficiency.</em> IEEE HPCA 2025, 1348–1362. DOI: 10.1109/HPCA61900.2025.00102.</li>
  <li><strong>Wallace, E., Xiao, K., Leike, R., Weng, L., Heidecke, J., &amp; Beutel, A. (2024).</strong> <em>The Instruction Hierarchy: Training LLMs to Prioritize Privileged Instructions.</em> arXiv preprint arXiv:2404.13208.</li>
  <li><strong>Xiao, G., Tian, Y., Chen, B., Han, S., &amp; Lewis, M. (2024).</strong> <em>Efficient Streaming Language Models with Attention Sinks.</em> Proc. ICLR 2024. arXiv:2309.17453.</li>
  <li><strong>Zhang, Z., Sheng, Y., Zhou, T., Chen, T., et al. (2023).</strong> <em>H2O: Heavy-Hitter Oracle for Efficient Generative Inference of Large Language Models.</em> NeurIPS 2023, 36:34661–34710. arXiv:2306.14048.</li>
  <li><strong>Zhao, Z., Wallace, E., Feng, S., Klein, D., &amp; Singh, S. (2021).</strong> <em>Calibrate Before Use: Improving Few-Shot Performance of Language Models.</em> Proc. ICML 2021, PMLR 139:12697–12706. arXiv:2102.09690.</li>
  <li><strong>Zheng, M., Pei, J., Logeswaran, L., Lee, M., &amp; Jurgens, D. (2024).</strong> <em>When "A Helpful Assistant" Is Not Really Helpful: Personas in System Prompts Do Not Improve Performances of Large Language Models.</em> Findings of EMNLP 2024, 15126–15154. DOI: 10.18653/v1/2024.findings-emnlp.888.</li>
</ol>

</body>
</html>
"""


def find_chrome() -> str:
    """Execute find chrome."""
    for candidate in ("google-chrome", "chromium", "chromium-browser", "/usr/bin/google-chrome"):
        found = shutil.which(candidate)
        if found:
            return found
    raise FileNotFoundError("Chrome/Chromium executable not found on PATH.")


def main() -> None:
    """CLI entry point."""
    parser = argparse.ArgumentParser(description="Build AI Guardianship Declaration PDF supplement.")
    parser.add_argument(
        "--out",
        type=Path,
        default=Path.cwd() / "AI_Guardianship_A_Declaration_of_Human_Agency_LEX_Paper.pdf",
        help="Destination path for compiled PDF.",
    )
    args = parser.parse_args()

    font_reg, font_press = find_palimpsest_fonts()
    html = build_html(font_reg, font_press)

    with tempfile.TemporaryDirectory() as tmpdir:
        html_path = Path(tmpdir) / "declaration_of_human_agency.html"
        html_path.write_text(html, encoding="utf-8")

        env = os.environ.copy()
        env.pop("LD_LIBRARY_PATH", None)
        cmd = [
            find_chrome(),
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--no-pdf-header-footer",
            f"--print-to-pdf={args.out.resolve()}",
            f"file://{html_path}",
        ]
        subprocess.run(cmd, check=True, env=env)
        print(f"RENDERED PDF: {args.out.resolve()} ({args.out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
