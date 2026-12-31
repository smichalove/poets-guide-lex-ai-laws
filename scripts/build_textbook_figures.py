#!/usr/bin/env python3
# Copyright (c) 2026 Steven Michalove
# SPDX-License-Identifier: MIT OR Apache-2.0
# Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""Deterministic 2x-DPI HTML5/SVG textbook figure builder (zero matplotlib).

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0

Generates publication-grade vector/HTML5 infographics with descriptive human
filenames for ``docs/textbook/figures/`` in *Learning and Teaching the
Fundamentals of LEX-Based Prompting*.
"""

from __future__ import annotations

import argparse
from collections.abc import Callable
import html
from pathlib import Path
import sys

_SRC_DIR = Path(__file__).resolve().parent.parent / "src"
if _SRC_DIR.is_dir() and str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from build_v4_labnotes_figures import _render_html_to_png, _wrap_html_doc


def _render_kpi_card(
    tag: str,
    big: str,
    sub: str,
    *,
    border_hex: str,
    bg_hex: str,
    fg_hex: str,
) -> str:
    """Build a styled top KPI summary box.

    Args:
        tag (str): Uppercase short label.
        big (str): Headline metric string.
        sub (str): Concise supporting caption.
        border_hex (str): Hex border color.
        bg_hex (str): Hex background color.
        fg_hex (str): Hex foreground accent color.

    Returns:
        str: HTML markup for a single KPI card.
    """
    return (
        f'<div class="kpi-box" style="border-color:{border_hex};background:{bg_hex};">'
        f'<div class="kpi-tag" style="color:{fg_hex};">{html.escape(tag)}</div>'
        f'<div class="kpi-big" style="color:{fg_hex};">{html.escape(big)}</div>'
        f'<div class="kpi-sub">{sub}</div></div>'
    )


def _render_row_card(
    title: str,
    pill_text: str,
    pill_cls: str,
    body_html: str,
    *,
    bg_hex: str,
    border_hex: str,
    title_hex: str,
    last: bool = False,
) -> str:
    """Build a left-accented horizontal detail row card.

    Args:
        title (str): Row heading text.
        pill_text (str): Badge text on the right.
        pill_cls (str): CSS badge modifier (``green``, ``yellow``, ``red``, ``slate``).
        body_html (str): Inner body HTML markup.
        bg_hex (str): Card background hex color.
        border_hex (str): Card border and left-stripe hex color.
        title_hex (str): Heading text hex color.
        last (bool): Omit bottom margin when ``True``.

    Returns:
        str: HTML markup for the row card.
    """
    mb = "margin-bottom:0;" if last else ""
    return (
        f'<div class="row-card" style="background:{bg_hex};border-color:{border_hex};'
        f'border-left:5px solid {border_hex};{mb}">'
        f'<div class="row-head"><strong style="font-size:10px;color:{title_hex};">'
        f'{html.escape(title)}</strong>'
        f'<span class="pill {pill_cls}">{html.escape(pill_text)}</span></div>'
        f'<div class="row-body">{body_html}</div></div>'
    )


def build_chapter_01_industry_shift_infographic(out_path: Path) -> None:
    """Render Chapter 1 overview infographic contrasting folklore vs. LEX engineering.

    Args:
        out_path (Path): Destination PNG path using a descriptive human filename.
    """
    extra_css = (
        ".kpi3 { display:grid; grid-template-columns:1fr 1fr 1fr; gap:10px; margin-bottom:10px; }\n"
        ".kpi-box { border-radius:6px; padding:9px 12px; border:1.5px solid #CCC; background:#FFF; }\n"
        ".kpi-tag { font-size:8.9px; font-weight:700; letter-spacing:0.4px; text-transform:uppercase; }\n"
        ".kpi-big { font-size:20px; font-weight:700; margin:3px 0; line-height:1.12; }\n"
        ".kpi-sub { font-size:9.1px; color:#333; line-height:1.33; }\n"
        ".row-card { border-radius:5px; padding:7.5px 10px; margin-bottom:7px; border:1px solid #DDD; }\n"
        ".row-head { display:flex; justify-content:space-between; align-items:center; margin-bottom:2.5px; }\n"
        ".row-body { font-size:9.0px; color:#222; line-height:1.33; }\n"
        ".imp-bar { margin-top:9px; background:#162B45; color:#F8FAFC; border-radius:5px; "
        "padding:8px 12px; font-size:9.5px; line-height:1.38; border-left:5px solid #14B8A6; }"
    )
    kpis = (
        '<div class="kpi3">'
        '<div class="kpi-box" style="border-color:#C62828;background:#FFF5F5;">'
        '<div class="kpi-tag" style="color:#A61C1C;">1. The Industry Wake-Up Call (1,035 Wild Prompts)</div>'
        '<div class="kpi-big" style="color:#A61C1C;">96.1% Fail Hygiene</div>'
        '<div class="kpi-sub">Across top open-source AI repos, conversational fluff pollutes <strong>Tokens 1–30</strong> — acting as measurable thermal, financial, and accuracy resistance.</div></div>'
        '<div class="kpi-box" style="border-color:#1B7F4B;background:#F2FBF6;">'
        '<div class="kpi-tag" style="color:#14633A;">2. Physical &amp; Accuracy Proof (27,151 Trials)</div>'
        '<div class="kpi-big" style="color:#14633A;">-68% Prefill J · +16.7 pp</div>'
        '<div class="kpi-sub">Rescuing attention sinks &amp; hoisting Python gates cuts cold energy (-29% to -68%) while lifting accuracy (+16.7 pp MoE; +43.9 pp deeds; 6.12x edge).</div></div>'
        '<div class="kpi-box" style="border-color:#162B45;background:#F4F6FA;">'
        '<div class="kpi-tag" style="color:#162B45;">3. Auditable Enterprise Governance (Laws 00–120)</div>'
        '<div class="kpi-big" style="color:#162B45;">58.4 us Gates · 10-&gt;0 SBOM</div>'
        '<div class="kpi-sub">Replaces fragile prose wishes with <strong>$0 O(1) Python arbitration</strong>, CVSS-style <strong>LEX Defect Scores</strong>, and SHA3-512 CycloneDX Code Deeds.</div></div></div>'
    )
    folklore_rows = (
        '<div class="row-card" style="background:#FDE8E8;border-color:#C62828;border-left:5px solid #C62828;">'
        '<div class="row-head"><strong style="font-size:10px;color:#A61C1C;">1. Polite Persona Filler in Tokens 1–30</strong>'
        '<span class="pill red">ATTENTION-SINK TAX</span></div>'
        '<div class="row-body"><em>"You are a helpful, world-class AI..."</em> burns the Transformer\'s highest-weight routing window on zero-information words and triggers 5x-billed rambling replies.</div></div>'
        '<div class="row-card" style="background:#FCEEEF;border-color:#D32F2F;border-left:5px solid #D32F2F;">'
        '<div class="row-head"><strong style="font-size:10px;color:#A61C1C;">2. English Prose Doing Deterministic Code\'s Job</strong>'
        '<span class="pill red">REPEATED RENT</span></div>'
        '<div class="row-body">1,500+ word prompts beg a probabilistic model to check arithmetic, regex, and RBAC — paying API fees on every call for brittle 80%–90% compliance.</div></div>'
        '<div class="row-card" style="background:#FEF4D6;border-color:#C98A00;border-left:5px solid #C98A00;">'
        '<div class="row-head"><strong style="font-size:10px;color:#8A5E00;">3. Flat Untrusted Streams &amp; Second-Order Blandness</strong>'
        '<span class="pill yellow">INJECTION &amp; DRIFT</span></div>'
        '<div class="row-body">Unquarantined <span class="mono">{user_input}</span> opens indirect prompt-injection holes (<span class="mono">NISTAML</span>), while rigid single-layer rules flatten creative and analytical variance.</div></div>'
        '<div class="row-card" style="background:#FFFBEB;border-color:#D49B1A;border-left:5px solid #D49B1A;margin-bottom:0;">'
        '<div class="row-head"><strong style="font-size:10px;color:#8A5E00;">4. "Vibe-Graded" Shipping &amp; Hype Economics</strong>'
        '<span class="pill yellow">ZERO CUSTODY</span></div>'
        '<div class="row-body">LLM-as-judge grading rewards chatty wrong answers; ROI decks ignore 20x prompt-cache discounts, 5x output expansion, and hardware wattmeters.</div></div>'
    )
    lex_rows = (
        '<div class="row-card" style="background:#E3F5EB;border-color:#1B7F4B;border-left:5px solid #1B7F4B;">'
        '<div class="row-head"><strong style="font-size:10px;color:#14633A;">Pillar I · Token 1–30 Lexical Routing &amp; KV Headroom</strong>'
        '<span class="pill green">PARTS I–II</span></div>'
        '<div class="row-body">Front-load domain verbs, precision adjectives, and <span class="mono">K &lt;= 3</span> adjacency with &gt;=35% KV headroom to steer Sparse MoE &amp; Dense circuits directly.</div></div>'
        '<div class="row-card" style="background:#E3F5EB;border-color:#1B7F4B;border-left:5px solid #1B7F4B;">'
        '<div class="row-head"><strong style="font-size:10px;color:#14633A;">Pillar II · Orthogonal Layers + Hoisted Python Gates</strong>'
        '<span class="pill green">PART II</span></div>'
        '<div class="row-body">Decouple Layer-1 hygiene (&lt;=400w) from Layer-2 intent; hoist math, schema, and policy gates into O(1) Python (<span class="mono">gates.py</span>: $0/tok, 100% deterministic).</div></div>'
        '<div class="row-card" style="background:#F4F6FA;border-color:#162B45;border-left:5px solid #162B45;">'
        '<div class="row-head"><strong style="font-size:10px;color:#162B45;">Pillar III · Code Deeds (10 -&gt; 0) &amp; Bare-Metal Physics</strong>'
        '<span class="pill slate">PARTS III–IV</span></div>'
        '<div class="row-body">Grade prompts offline via CVSS-style <span class="mono">LEXentr</span>, seal SHA3-512 CycloneDX SBOMs, and verify Joules (<span class="mono">+108 J/1k tok</span>) &amp; warm-cache parity (<span class="mono">p=0.764</span>).</div></div>'
        '<div class="row-card" style="background:#F4F6FA;border-color:#162B45;border-left:5px solid #162B45;margin-bottom:0;">'
        '<div class="row-head"><strong style="font-size:10px;color:#162B45;">Pillar IV · Honest FinOps &amp; Ranked AI Laws (00–120)</strong>'
        '<span class="pill slate">PARTS V–VI</span></div>'
        '<div class="row-body">Discount cloud ROI across 0%–100% cache hits ($28–$305/kWh_DC), enforce <span class="mono">DATA_ONLY</span> quarantine &amp; <span class="mono">LexLawArbiter</span>, and preserve Law 80.81 human agency.</div></div>'
    )
    body = (
        '<div class="hdr"><div class="hdr-title">Chapter 1. From Prompt Folklore to LEX Systems Engineering — What It Means for Industry</div>'
        '<div class="hdr-sub">Finding the Signal in the Weights · Unifying Information Theory, Silicon Watts, Economics &amp; Human Agency</div></div>'
        + kpis
        + '<div class="grid2">'
        + '<div class="card"><div class="card-title"><span>A. Legacy Industry Practice — "Prompt Folklore &amp; Vibes"</span>'
        '<span class="pill red">HIGH WASTE · FRAGILE</span></div>'
        + folklore_rows
        + '</div>'
        + '<div class="card"><div class="card-title"><span>B. The LEX Engineering Discipline — Four Textbook Pillars</span>'
        '<span class="pill green">MEASURED · AUDITABLE</span></div>'
        + lex_rows
        + '</div></div>'
        + '<div class="imp-bar"><strong>Why Industry Needs This Textbook Now:</strong> '
        'Treating prompts as unmeasured English prose leaves 96% of production AI codebases leaking cloud margin, GPU watts, and prompt-injection surfaces. '
        'Treating prompts as <strong>measured systems artifacts (Code Deeds)</strong> aligns Staff Engineers (accuracy &amp; latency), CISOs (NISTAML &amp; SBOMs), and CFOs (cache-honest ROI).</div>'
        + '<div class="foot"><span>Textbook Chapter 1 Overview · Backed by Papers I–IV, 27,151 Bare-Metal Trials, 202 Sealed Code Deeds &amp; 75/75 Offline Pytest Gates.</span>'
        '<span class="mono">smichalove/poets-guide-lex-ai-laws · MIT OR Apache-2.0</span></div>'
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    _render_html_to_png(_wrap_html_doc(body, extra_css=extra_css), out_path, width=1180, height=645)


def _part_base_css() -> str:
    """Return shared compact CSS classes for Part textbook infographics.

    Returns:
        str: Compact CSS rules compatible with ``dashboard.css``.
    """
    return (
        ".kpi3 { display:grid; grid-template-columns:1fr 1fr 1fr; gap:10px; margin-bottom:10px; }\n"
        ".kpi-box { border-radius:6px; padding:8px 11px; border:1.5px solid #CCC; background:#FFF; }\n"
        ".kpi-tag { font-size:8.7px; font-weight:700; letter-spacing:0.35px; text-transform:uppercase; }\n"
        ".kpi-big { font-size:19px; font-weight:700; margin:2.5px 0; line-height:1.12; }\n"
        ".kpi-sub { font-size:8.9px; color:#333; line-height:1.32; }\n"
        ".row-card { border-radius:5px; padding:6.5px 9px; margin-bottom:6px; border:1px solid #DDD; }\n"
        ".row-head { display:flex; justify-content:space-between; align-items:center; margin-bottom:2px; }\n"
        ".row-body { font-size:8.9px; color:#222; line-height:1.32; }\n"
        ".imp-bar { margin-top:9px; background:#162B45; color:#F8FAFC; border-radius:5px; "
        "padding:7.5px 11px; font-size:9.3px; line-height:1.36; border-left:5px solid #14B8A6; }\n"
        ".slot-grid { display:grid; grid-template-columns:repeat(3, 1fr); gap:5px; margin-top:6px; }\n"
        ".slot-cell { border-radius:4px; padding:4.5px 6px; border:1px solid #D5D2C9; background:#FAF9F6; "
        "font-size:8.3px; line-height:1.25; }\n"
        ".slot-cell.hi { background:#E3F5EB; border-color:#1B7F4B; }\n"
        ".slot-cell.warn { background:#FEF4D6; border-color:#C98A00; }\n"
        ".slot-cell.res { background:#ECEFF4; border:1px dashed #64748B; color:#334155; }"
    )


def _svg_part1_attention_sink() -> str:
    """Build Panel A SVG showing Token 1-30 attention sink vs. poisoned filler.

    Returns:
        str: Embedded ``<svg>...</svg>`` markup.
    """
    sw, sh = 532, 215
    pl, pr, pt, pb = 48, 16, 20, 38
    cw, ch = sw - pl - pr, sh - pt - pb
    parts = [
        f'<svg width="{sw}" height="{sh}" viewBox="0 0 {sw} {sh}" xmlns="http://www.w3.org/2000/svg">',
        f'<rect x="{pl}" y="{pt}" width="128" height="{ch}" fill="#E3F5EB" fill-opacity="0.72"/>',
        f'<text x="{pl + 64}" y="{pt + 13}" text-anchor="middle" font-size="8.7" font-weight="700" '
        'fill="#14633A">Tokens 1–30 Sink Window</text>',
        f'<line x1="{pl}" y1="{pt + ch}" x2="{sw - pr}" y2="{pt + ch}" stroke="#333" stroke-width="1.2"/>',
        f'<line x1="{pl}" y1="{pt}" x2="{pl}" y2="{pt + ch}" stroke="#333" stroke-width="1.2"/>',
        f'<text x="{pl - 6}" y="{pt + 10}" text-anchor="end" font-size="8.6" fill="#555" '
        'font-family="DejaVu Sans Mono">High</text>',
        f'<text x="{pl - 6}" y="{pt + ch}" text-anchor="end" font-size="8.6" fill="#555" '
        'font-family="DejaVu Sans Mono">Low</text>',
        f'<text x="{pl + 12}" y="{pt + ch + 14}" font-size="8.6" fill="#14633A" '
        'font-weight="700" font-family="DejaVu Sans Mono">BOS · 1–30</text>',
        f'<text x="{pl + 230}" y="{pt + ch + 14}" text-anchor="middle" font-size="8.6" fill="#666" '
        'font-family="DejaVu Sans Mono">Middle Context (31–600: Diluted)</text>',
        f'<text x="{sw - pr - 6}" y="{pt + ch + 14}" text-anchor="end" font-size="8.6" fill="#555" '
        'font-family="DejaVu Sans Mono">Tail</text>',
        f'<text x="{pl + cw / 2:.1f}" y="{sh - 5}" text-anchor="middle" font-size="9.2" '
        'font-weight="700" fill="#222">Prompt Position Index (Softmax Attention Allocation)</text>',
        # Green curve: high attention concentration in BOS + Tokens 1-30
        f'<path d="M {pl + 4} {pt + 22} Q {pl + 38} {pt + 28}, {pl + 95} {pt + 52} '
        f'T {pl + 165} {pt + 122} T {pl + 360} {pt + 140} Q {pl + 430} {pt + 136}, '
        f'{sw - pr - 8} {pt + 110}" fill="none" stroke="#1B7F4B" stroke-width="2.8"/>',
        # Red dashed curve: filler wastes Tokens 1-30 and blurs routing
        f'<path d="M {pl + 4} {pt + 78} Q {pl + 60} {pt + 98}, {pl + 145} {pt + 128} '
        f'T {pl + 350} {pt + 144} L {sw - pr - 8} {pt + 128}" '
        'fill="none" stroke="#C62828" stroke-width="2.2" stroke-dasharray="5,3"/>',
        f'<rect x="{pl + 132}" y="{pt + 22}" width="334" height="58" rx="4" '
        'fill="#FFFFFF" stroke="#D5D2C9" stroke-width="1"/>',
        f'<line x1="{pl + 142}" y1="{pt + 37}" x2="{pl + 164}" y2="{pt + 37}" '
        'stroke="#1B7F4B" stroke-width="2.8"/>',
        f'<text x="{pl + 170}" y="{pt + 40}" font-size="8.4" font-weight="700" fill="#14633A">'
        'LEX P_30: Verbs + Precision Adj + Modifiers (K &lt;= 3 PMI)</text>',
        f'<line x1="{pl + 142}" y1="{pt + 55}" x2="{pl + 164}" y2="{pt + 55}" '
        'stroke="#C62828" stroke-width="2.2" stroke-dasharray="5,3"/>',
        f'<text x="{pl + 170}" y="{pt + 58}" font-size="8.4" font-weight="700" fill="#A61C1C">'
        'Folklore Filler: "You are a helpful AI..." (Sink Tax)</text>',
        f'<text x="{pl + 142}" y="{pt + 72}" font-size="8.2" fill="#444" font-family="DejaVu Sans Mono">'
        'CapacityRouter: &gt;= 35% KV-Window Headroom Maintained</text>',
        "</svg>",
    ]
    return "\n".join(parts)


def _svg_part1_routing_to_deeds() -> str:
    """Build Panel B SVG tracing MoE/Dense routing to Historical Land Deeds and Code Deeds.

    Returns:
        str: Embedded ``<svg>...</svg>`` markup.
    """
    sw, sh = 532, 165
    parts = [
        f'<svg width="{sw}" height="{sh}" viewBox="0 0 {sw} {sh}" xmlns="http://www.w3.org/2000/svg">',
        '<defs><marker id="p1A" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" '
        'markerHeight="6" orient="auto"><path d="M0,1 L9,5 L0,9 z" fill="#162B45"/></marker></defs>',
        '<rect x="6" y="10" width="156" height="144" rx="5" fill="#F2FBF6" stroke="#1B7F4B" stroke-width="1.3"/>',
        '<text x="15" y="28" font-size="9.6" font-weight="700" fill="#14633A">1. Sparse MoE vs. Dense</text>',
        '<text x="15" y="45" font-size="8.5" fill="#1A1A1A" font-family="DejaVu Sans Mono">'
        'Softmax(TopK(x * W_g))</text>',
        '<text x="15" y="61" font-size="8.4" fill="#333">Sharp Tokens 1–30 route</text>',
        '<text x="15" y="73" font-size="8.4" fill="#333">expert heads accurately;</text>',
        '<text x="15" y="85" font-size="8.4" fill="#333">Dense avoids 100% weight</text>',
        '<text x="15" y="97" font-size="8.4" fill="#333">burn on polite filler.</text>',
        '<rect x="15" y="110" width="138" height="34" rx="4" fill="#FFFFFF" stroke="#1B7F4B"/>',
        '<text x="84" y="125" text-anchor="middle" font-size="8.4" font-weight="700" fill="#14633A">'
        '&gt;= 35% KV Headroom</text>',
        '<text x="84" y="137" text-anchor="middle" font-size="8.0" fill="#555">Prevents Attention Collapse</text>',
        '<line x1="162" y1="82" x2="184" y2="82" stroke="#162B45" stroke-width="2" marker-end="url(#p1A)"/>',
        '<rect x="188" y="10" width="164" height="144" rx="5" fill="#FAF9F6" stroke="#C98A00" stroke-width="1.3"/>',
        '<text x="197" y="28" font-size="9.6" font-weight="700" fill="#8A5E00">2. 316,641 Land Deeds</text>',
        '<text x="197" y="45" font-size="8.4" fill="#222">19th-century cursive OCR</text>',
        '<text x="197" y="57" font-size="8.4" fill="#222">metes-and-bounds survey:</text>',
        '<text x="197" y="74" font-size="11" font-weight="700" fill="#14633A" font-family="DejaVu Sans Mono">'
        '+43.92 pp Lift</text>',
        '<text x="197" y="90" font-size="8.4" fill="#14633A" font-weight="700">'
        '87,891 -&gt; 686 dower errs</text>',
        '<text x="197" y="102" font-size="8.3" fill="#555">(-99.22% hallucination)</text>',
        '<rect x="197" y="112" width="146" height="32" rx="4" fill="#FDE8E8" stroke="#C62828"/>',
        '<text x="270" y="126" text-anchor="middle" font-size="8.1" font-weight="700" fill="#A61C1C">'
        '999-Deed Collapse Ablation:</text>',
        '<text x="270" y="138" text-anchor="middle" font-size="8.1" fill="#A61C1C">-31.5% to -63.2% Drop</text>',
        '<line x1="352" y1="82" x2="374" y2="82" stroke="#162B45" stroke-width="2" marker-end="url(#p1A)"/>',
        '<rect x="378" y="10" width="148" height="144" rx="5" fill="#F4F6FA" stroke="#162B45" stroke-width="1.3"/>',
        '<text x="387" y="28" font-size="9.6" font-weight="700" fill="#162B45">3. Birth of Code Deeds</text>',
        '<text x="387" y="45" font-size="8.4" fill="#222">A land deed sets exact</text>',
        '<text x="387" y="57" font-size="8.4" fill="#222">survey monuments; a</text>',
        '<text x="387" y="69" font-size="8.4" font-weight="700" fill="#162B45">Code Deed</text>',
        '<text x="387" y="81" font-size="8.4" fill="#222">binds exact prompt verbs,</text>',
        '<text x="387" y="93" font-size="8.4" fill="#222">anchors, and Merkle custody.</text>',
        '<rect x="387" y="110" width="130" height="34" rx="4" fill="#162B45"/>',
        '<text x="452" y="125" text-anchor="middle" font-size="8.4" font-weight="700" fill="#FFF">'
        'lexicon.py · router.py</text>',
        '<text x="452" y="137" text-anchor="middle" font-size="8.0" fill="#CBD5E1">'
        'lexical_auditor.py</text>',
        "</svg>",
    ]
    return "\n".join(parts)


def build_part_01_foundations_infographic(out_path: Path) -> None:
    """Render Part I foundations infographic covering Attention Sinks and Code Deeds.

    Args:
        out_path (Path): Destination PNG path using a descriptive human filename.
    """
    kpis = (
        '<div class="kpi3">'
        + _render_kpi_card(
            "1. Attention-Sink Window (Xiao et al.)",
            "Tokens 1–30",
            "Softmax weight clusters on BOS + early boundary positions; polite filler steals "
            "<strong>P_30</strong> routing capacity.",
            border_hex="#C62828",
            bg_hex="#FFF5F5",
            fg_hex="#A61C1C",
        )
        + _render_kpi_card(
            "2. Historical Cursive Proof (316,641 Deeds)",
            "+43.92 pp · -99.22%",
            "Dower hallucinations drop <strong>87,891 -&gt; 686</strong>; 999-deed sink collapse "
            "cuts recall <strong>-31.5% to -63.2%</strong>.",
            border_hex="#1B7F4B",
            bg_hex="#F2FBF6",
            fg_hex="#14633A",
        )
        + _render_kpi_card(
            "3. Three-Pillar Density & KV Headroom",
            ">= 35% Headroom",
            "Co-locating <strong>Action Verbs</strong>, <strong>Precision Adjectives</strong> &amp; "
            "<strong>Modifiers</strong> (<span class=\"mono\">K &lt;= 3</span>) yields Code Deeds.",
            border_hex="#162B45",
            bg_hex="#F4F6FA",
            fg_hex="#162B45",
        )
        + "</div>"
    )
    left_rows = (
        _render_row_card(
            "Three-Pillar Vocabulary (PillarKind)",
            "DENSE PREFIX",
            "green",
            '<span class="mono">ACTION_VERB</span> + <span class="mono">PRECISION_ADJECTIVE</span> '
            '+ <span class="mono">STRUCTURAL_MODIFIER</span> in positions 1–30.',
            bg_hex="#E3F5EB",
            border_hex="#1B7F4B",
            title_hex="#14633A",
        )
        + _render_row_card(
            "Syntagmatic Adjacency (K <= 3 · PMI)",
            "ROUTING BOND",
            "slate",
            "Binding verb-to-constraint within <span class=\"mono\">K &lt;= 3</span> words maximizes "
            "pointwise mutual information across heads.",
            bg_hex="#F4F6FA",
            border_hex="#162B45",
            title_hex="#162B45",
            last=True,
        )
    )
    right_rows = (
        _render_row_card(
            "Why Historical Land Deeds Invented Code Deeds",
            "316,641 RECORDS",
            "yellow",
            "County title plants survive centuries via unambiguous boundary surveys; "
            "prompts need the same immutable lexical monuments.",
            bg_hex="#FEF4D6",
            border_hex="#C98A00",
            title_hex="#8A5E00",
        )
        + _render_row_card(
            "Fail-Closed CapacityRouter Budget",
            "NO KV STARVATION",
            "green",
            "Reserves <strong>&gt;= 35% KV-window headroom</strong> so long retrieved deeds never "
            "evict core lexical instructions.",
            bg_hex="#E3F5EB",
            border_hex="#1B7F4B",
            title_hex="#14633A",
            last=True,
        )
    )
    body = (
        '<div class="hdr"><div class="hdr-title">'
        'Part I. Foundations — Token 1–30 Attention Sinks, Three-Pillar Routing &amp; Code Deeds</div>'
        '<div class="hdr-sub">Chapters 1–3 · Softmax Sink Geometry · Sparse MoE vs. Dense Prefill · '
        '316,641-Deed Empirical Proof</div></div>'
        + kpis
        + '<div class="grid2">'
        + '<div class="card"><div class="card-title"><span>A. Attention-Sink Window &amp; Three-Pillar Density</span>'
        '<span class="pill green">P_30 + PMI</span></div>'
        + _svg_part1_attention_sink()
        + '<div style="margin-top:7px;">'
        + left_rows
        + "</div></div>"
        + '<div class="card"><div class="card-title"><span>B. MoE/Dense Routing -&gt; Land Deeds -&gt; Code Deeds</span>'
        '<span class="pill slate">BOUNDARY RIGOR</span></div>'
        + _svg_part1_routing_to_deeds()
        + '<div style="margin-top:7px;">'
        + right_rows
        + "</div></div></div>"
        + '<div class="imp-bar"><strong>Part I Principle (First-Order Rescue):</strong> '
        'Every polite filler word in Tokens 1–30 displaces high-leverage attention sinks. '
        'Compacting into Three-Pillar Code Deeds restores <strong>+43.92 pp</strong> recall on '
        'archival OCR and anchors every downstream optimization in this textbook.</div>'
        + '<div class="foot"><span>Textbook Part I Visual · Modules: lexicon.py, router.py, lexical_auditor.py.</span>'
        '<span class="mono">smichalove/poets-guide-lex-ai-laws · MIT OR Apache-2.0</span></div>'
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    _render_html_to_png(_wrap_html_doc(body, extra_css=_part_base_css()), out_path, width=1180, height=690)


def _svg_part2_orthogonal_layers() -> str:
    """Build Panel A SVG showing Two-Layer Orthogonal Decomposition vs. Second-Order Blandness.

    Returns:
        str: Embedded ``<svg>...</svg>`` markup.
    """
    sw, sh = 532, 222
    parts = [
        f'<svg width="{sw}" height="{sh}" viewBox="0 0 {sw} {sh}" xmlns="http://www.w3.org/2000/svg">',
        # Left box: Second-Order Blandness trap
        '<rect x="6" y="8" width="194" height="206" rx="5" fill="#FFF5F5" stroke="#C62828" stroke-width="1.3"/>',
        '<text x="15" y="26" font-size="9.5" font-weight="700" fill="#A61C1C">Single-Layer Blandness Trap</text>',
        '<text x="15" y="42" font-size="8.2" fill="#333" font-family="DejaVu Sans Mono">'
        'Var(Style|h_sys,a) -&gt; 0</text>',
        '<text x="15" y="61" font-size="8.5" font-weight="700" fill="#A61C1C">3.8x Cosine Collapse</text>',
        '<text x="15" y="74" font-size="8.1" fill="#444">(0.181 -&gt; 0.691 similarity)</text>',
        '<text x="15" y="93" font-size="8.5" font-weight="700" fill="#A61C1C">-21.4% Chiaroscuro Drop</text>',
        '<text x="15" y="106" font-size="8.1" fill="#444">2.2x–4.0x focal pullback</text>',
        '<text x="15" y="125" font-size="8.5" font-weight="700" fill="#A61C1C">20.28 -&gt; 15.78w IQR</text>',
        '<text x="15" y="138" font-size="8.1" fill="#444">Recency Pendulum (RPRI)</text>',
        '<rect x="14" y="152" width="178" height="52" rx="4" fill="#FDE8E8" stroke="#C62828"/>',
        '<text x="103" y="167" text-anchor="middle" font-size="8.2" font-weight="700" fill="#A61C1C">'
        '&lt;5B Dense Arithmetic Collapse</text>',
        '<text x="103" y="180" text-anchor="middle" font-size="8.0" fill="#333">'
        'Hybrid ~2,780-tok G7: 3/12, 0/12, 5/12</text>',
        '<text x="103" y="193" text-anchor="middle" font-size="8.0" fill="#14633A" font-weight="700">'
        'vs. ~4B-active Sparse MoE: 12/12</text>',
        # Right side: Orthogonal Decomposition
        '<rect x="214" y="8" width="312" height="94" rx="5" fill="#E3F5EB" stroke="#1B7F4B" stroke-width="1.3"/>',
        '<text x="224" y="25" font-size="9.5" font-weight="700" fill="#14633A">'
        'Layer 1: Hygiene Spec (&lt;= 400w · Zero Bleed)</text>',
        '<text x="224" y="40" font-size="8.3" fill="#222">'
        'Invariant structure, schema, safety &amp; Token 1–30 anchors.</text>',
        '<text x="224" y="55" font-size="8.3" fill="#14633A" font-weight="700">'
        'Arm C Compactor: 655 -&gt; 382 words (-41.7%)</text>',
        '<text x="224" y="69" font-size="8.3" fill="#14633A" font-family="DejaVu Sans Mono">'
        'G7 Recovery: 0/12 -&gt; 12/12 (p = 0.00049)</text>',
        '<text x="224" y="84" font-size="8.1" fill="#444">'
        'Zero framing leakage into creative or analytical voice.</text>',
        # Orthogonal barrier
        '<line x1="214" y1="112" x2="526" y2="112" stroke="#162B45" stroke-width="1.6" stroke-dasharray="6,3"/>',
        '<rect x="298" y="102" width="144" height="19" rx="9" fill="#162B45"/>',
        '<text x="370" y="114.5" text-anchor="middle" font-size="8.1" font-weight="700" fill="#FFF">'
        'ORTHOGONAL BOUNDARY</text>',
        '<rect x="214" y="124" width="312" height="90" rx="5" fill="#F4F6FA" stroke="#162B45" stroke-width="1.3"/>',
        '<text x="224" y="141" font-size="9.5" font-weight="700" fill="#162B45">'
        'Layer 2: Beat-Scoped Intent + DeCrutcher</text>',
        '<text x="224" y="156" font-size="8.3" fill="#222">'
        'Beat-scoped optics, tempo, polarity &amp; 66-span PMI invariance.</text>',
        '<text x="224" y="171" font-size="8.3" fill="#14633A" font-weight="700">'
        'Study II (Cedar Bluff): -80.0% cliches (p=0.0078)</text>',
        '<text x="224" y="185" font-size="8.3" fill="#14633A" font-family="DejaVu Sans Mono">'
        '+7.45w IQR recovery (p=0.0156) · 72/72 fidelity</text>',
        '<text x="224" y="199" font-size="8.1" fill="#444">'
        'Orthography floor: 31B Dense 0.00% vs. 26B MoE ~0.08%.</text>',
        "</svg>",
    ]
    return "\n".join(parts)


def _svg_part2_code_gate_hoisting() -> str:
    """Build Panel B SVG illustrating Arm D Code-Gate Hoisting and 6.12x edge energy cut.

    Returns:
        str: Embedded ``<svg>...</svg>`` markup.
    """
    sw, sh = 532, 222
    parts = [
        f'<svg width="{sw}" height="{sh}" viewBox="0 0 {sw} {sh}" xmlns="http://www.w3.org/2000/svg">',
        '<line x1="62" y1="166" x2="258" y2="166" stroke="#333" stroke-width="1.2"/>',
        '<line x1="62" y1="30" x2="62" y2="166" stroke="#333" stroke-width="1.2"/>',
        '<line x1="62" y1="42" x2="254" y2="42" stroke="#E5E3DC" stroke-dasharray="3,3"/>',
        '<text x="56" y="45" text-anchor="end" font-size="8.4" fill="#555" font-family="DejaVu Sans Mono">'
        '661J</text>',
        '<line x1="62" y1="104" x2="254" y2="104" stroke="#E5E3DC" stroke-dasharray="3,3"/>',
        '<text x="56" y="107" text-anchor="end" font-size="8.4" fill="#555" font-family="DejaVu Sans Mono">'
        '330J</text>',
        '<text x="56" y="168" text-anchor="end" font-size="8.4" fill="#555" font-family="DejaVu Sans Mono">'
        '0J</text>',
        # Control bar 660.7 J (h=124)
        '<rect x="88" y="42" width="46" height="124" rx="3" fill="#C62828" fill-opacity="0.88"/>',
        '<text x="111" y="36" text-anchor="middle" font-size="9" font-weight="700" fill="#A61C1C" '
        'font-family="DejaVu Sans Mono">660.7 J</text>',
        '<text x="111" y="180" text-anchor="middle" font-size="8.6" font-weight="700" fill="#A61C1C">'
        'Prose Gate</text>',
        '<text x="111" y="192" text-anchor="middle" font-size="8" fill="#555">2.46 J/tok</text>',
        # Arm D bar 107.9 J (h=20)
        '<rect x="176" y="146" width="46" height="20" rx="3" fill="#1B7F4B"/>',
        '<text x="199" y="139" text-anchor="middle" font-size="9.5" font-weight="700" fill="#14633A" '
        'font-family="DejaVu Sans Mono">107.9 J</text>',
        '<text x="199" y="180" text-anchor="middle" font-size="8.6" font-weight="700" fill="#14633A">'
        'Arm D (Py)</text>',
        '<text x="199" y="192" text-anchor="middle" font-size="8" fill="#14633A">0.87 J/tok</text>',
        '<rect x="148" y="68" width="102" height="32" rx="14" fill="#E3F5EB" stroke="#1B7F4B" stroke-width="1.2"/>',
        '<text x="199" y="83" text-anchor="middle" font-size="9.8" font-weight="700" fill="#14633A">'
        '6.12x Lower J</text>',
        '<text x="199" y="94" text-anchor="middle" font-size="8.0" fill="#14633A">p &lt;= 0.00391</text>',
        '<text x="136" y="212" text-anchor="middle" font-size="8.0" fill="#444">'
        'Study III: CSO-RAINFOREST-TELEM-12 (404 Edge Trials)</text>',
        # Right column: Deterministic Hoisting Stack
        '<rect x="272" y="12" width="254" height="200" rx="5" fill="#F4F6FA" stroke="#162B45" stroke-width="1.2"/>',
        '<text x="284" y="30" font-size="9.5" font-weight="700" fill="#162B45">'
        'Hoisted O(1) Python Evaluators (gates.py)</text>',
        '<rect x="284" y="40" width="230" height="36" rx="4" fill="#FFFFFF" stroke="#1B7F4B"/>',
        '<text x="292" y="55" font-size="8.6" font-weight="700" fill="#14633A">'
        'VeoPlateEvaluator &amp; DomainEvaluator</text>',
        '<text x="292" y="68" font-size="8.0" fill="#444">Checks lens, aspect &amp; schema at $0 / 0 J</text>',
        '<rect x="284" y="83" width="230" height="36" rx="4" fill="#FFFFFF" stroke="#1B7F4B"/>',
        '<text x="292" y="98" font-size="8.6" font-weight="700" fill="#14633A">'
        'TelemetryHybridEvaluator &amp; DFTEvaluator</text>',
        '<text x="292" y="111" font-size="8.0" fill="#444">INA3221 / AppleSMC math hoisted out of LLM</text>',
        '<rect x="284" y="126" width="230" height="36" rx="4" fill="#FFFFFF" stroke="#162B45"/>',
        '<text x="292" y="141" font-size="8.6" font-weight="700" fill="#162B45">'
        'Cross-Family Parity (4 US Open-Weight)</text>',
        '<text x="292" y="154" font-size="8.0" fill="#444">Neutralizes opposite MoE biases -&gt; 12/12</text>',
        '<rect x="284" y="169" width="230" height="33" rx="4" fill="#162B45"/>',
        '<text x="399" y="184" text-anchor="middle" font-size="8.4" font-weight="700" fill="#FFF">'
        '2.83x J/out_tok Cut (2.46 -&gt; 0.87)</text>',
        '<text x="399" y="196" text-anchor="middle" font-size="7.9" fill="#CBD5E1">'
        'TrackPlanner + BenchmarkRunner Verified</text>',
        "</svg>",
    ]
    return "\n".join(parts)


def build_part_02_orthogonal_layers_infographic(out_path: Path) -> None:
    """Render Part II infographic for Orthogonal Layers and Code-Gate Hoisting.

    Args:
        out_path (Path): Destination PNG path using a descriptive human filename.
    """
    kpis = (
        '<div class="kpi-row">'
        '<div class="kpi red"><div class="kpi-top"><span class="kpi-lbl">2nd-Order Blandness</span>'
        '<span class="pill red">COLLAPSE</span></div><div class="kpi-val red">3.8x Cosine</div>'
        '<div class="kpi-meta">0.181-&gt;0.691 · -21.4% shadow · RPRI pendulum</div></div>'
        '<div class="kpi green"><div class="kpi-top"><span class="kpi-lbl">Arm C Layer-1 Cut</span>'
        '<span class="pill green">ORTHOGONAL</span></div><div class="kpi-val green">-41.7% W</div>'
        '<div class="kpi-meta">655-&gt;382w · G7 0/12-&gt;12/12 (p=0.00049)</div></div>'
        '<div class="kpi green"><div class="kpi-top"><span class="kpi-lbl">Study II Style Rescue</span>'
        '<span class="pill green">66 SPANS</span></div><div class="kpi-val green">-80% Cliche</div>'
        '<div class="kpi-meta">+7.45w IQR (p=0.0156) · 72/72 fidelity</div></div>'
        '<div class="kpi green"><div class="kpi-top"><span class="kpi-lbl">Arm D Code Hoisting</span>'
        '<span class="pill green">404 TRIALS</span></div><div class="kpi-val green">6.12x Edge J</div>'
        '<div class="kpi-meta">660.7-&gt;107.9 J · 12/12 across 4 US families</div></div></div>'
    )
    left_note = _render_row_card(
        "Layer-1 / Layer-2 Isolation Rule (TwoLayerComposer)",
        "ZERO BLEED",
        "green",
        "Layer 1 never mentions tone, lighting, or pacing; Layer 2 modulates per-beat variance "
        "using <span class=\"mono\">ThirdOrderDeCrutcher</span> cross-worker deduplication.",
        bg_hex="#E3F5EB",
        border_hex="#1B7F4B",
        title_hex="#14633A",
        last=True,
    )
    right_note = _render_row_card(
        "Hoist Deterministic Rules Out of Prose Forever",
        "0 J ARITHMETIC",
        "slate",
        "Every threshold, arithmetic check, and schema invariant verified in <span class=\"mono\">gates.py</span> "
        "removes probabilistic retries and cuts edge energy <strong>6.12x</strong>.",
        bg_hex="#F4F6FA",
        border_hex="#162B45",
        title_hex="#162B45",
        last=True,
    )
    body = (
        '<div class="hdr"><div class="hdr-title">'
        'Part II. Orthogonal Layers, Second-Order Blandness &amp; Deterministic Code-Gate Hoisting</div>'
        '<div class="hdr-sub">Chapters 4–6 · TwoLayerComposer · Recency Pendulum (RPRI) · '
        'Study II (66-Span PMI) &amp; Study III (404 Edge Trials)</div></div>'
        + kpis
        + '<div class="grid2">'
        + '<div class="card"><div class="card-title"><span>A. Two-Layer Decomposition vs. Blandness Collapse</span>'
        '<span class="pill green">LAYERS · COMPACTOR</span></div>'
        + _svg_part2_orthogonal_layers()
        + '<div style="margin-top:7px;">'
        + left_note
        + "</div></div>"
        + '<div class="card"><div class="card-title"><span>B. Arm D Code-Gate Hoisting (6.12x Edge Rescue)</span>'
        '<span class="pill slate">GATES.PY · 404 TRIALS</span></div>'
        + _svg_part2_code_gate_hoisting()
        + '<div style="margin-top:7px;">'
        + right_note
        + "</div></div></div>"
        + '<div class="imp-bar"><strong>Part II Principle (Separation of Concerns):</strong> '
        'Do not force one monolithic prompt to guard both safety/schema and creative variance, and never pay '
        'GPU watts for arithmetic Python already solves in O(1).</div>'
        + '<div class="foot"><span>Textbook Part II Visual · Modules: invariance.py, layers.py, compactor.py, '
        'decrutch.py, gates.py, tracks.py, runner.py.</span>'
        '<span class="mono">smichalove/poets-guide-lex-ai-laws · MIT OR Apache-2.0</span></div>'
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    _render_html_to_png(_wrap_html_doc(body, extra_css=_part_base_css()), out_path, width=1180, height=695)


def _svg_part3_pipeline() -> str:
    """Build 3-stage SVG pipeline for Polyglot Discovery, LEXentr Scoring, and Code Deeds.

    Returns:
        str: Embedded ``<svg>...</svg>`` markup.
    """
    sw, sh = 1136, 212
    parts = [
        f'<svg width="{sw}" height="{sh}" viewBox="0 0 {sw} {sh}" xmlns="http://www.w3.org/2000/svg">',
        '<defs><marker id="p3A" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" '
        'markerHeight="7" orient="auto"><path d="M0,1 L9,5 L0,9 z" fill="#162B45"/></marker></defs>',
        # Stage 1
        '<rect x="4" y="6" width="352" height="200" rx="6" fill="#FFFFFF" stroke="#C62828" stroke-width="1.4"/>',
        '<rect x="4" y="6" width="352" height="28" rx="6" fill="#FDE8E8"/>',
        '<text x="16" y="24" font-size="10.5" font-weight="700" fill="#A61C1C">'
        '1. O(n) Polyglot Discovery &amp; Anchor Custody</text>',
        '<text x="16" y="50" font-size="9" font-weight="700" fill="#111">discover_prompts() Scanners:</text>',
        '<text x="16" y="65" font-size="8.6" fill="#333">• Python AST string/f-string extraction</text>',
        '<text x="16" y="79" font-size="8.6" fill="#333">• TS/JS REPL (skips &gt;256KB, .min.js, .bundle.js)</text>',
        '<text x="16" y="93" font-size="8.6" fill="#333">• .claude/ (SKILL.md, commands/*.md, agents/*.md)</text>',
        '<rect x="16" y="104" width="328" height="50" rx="4" fill="#FAF9F6" stroke="#D5D2C9"/>',
        '<text x="24" y="119" font-size="8.7" font-weight="700" fill="#162B45">'
        'Fail-Closed extract_structural_anchors():</text>',
        '<text x="24" y="133" font-size="8.2" fill="#333" font-family="DejaVu Sans Mono">'
        '{var} {{var}} &lt;&lt;ANCHOR&gt;&gt; ${var} $ARGUMENTS</text>',
        '<text x="24" y="146" font-size="8.2" fill="#333" font-family="DejaVu Sans Mono">'
        'FINAL ANSWER: SOURCES: Thought/Action/XML</text>',
        '<rect x="16" y="162" width="328" height="34" rx="4" fill="#FFF5F5" stroke="#C62828"/>',
        '<text x="180" y="177" text-anchor="middle" font-size="8.8" font-weight="700" fill="#A61C1C">'
        'evaluate_readiness(): NEEDS_POLISH if dropped</text>',
        '<text x="180" y="190" text-anchor="middle" font-size="8.2" fill="#555">'
        '&gt;= 15% retention · 1,035-prompt wild audit: 96.1% fail</text>',
        '<line x1="358" y1="106" x2="386" y2="106" stroke="#162B45" stroke-width="2.4" marker-end="url(#p3A)"/>',
        # Stage 2
        '<rect x="392" y="6" width="352" height="200" rx="6" fill="#FFFFFF" stroke="#C98A00" stroke-width="1.4"/>',
        '<rect x="392" y="6" width="352" height="28" rx="6" fill="#FEF4D6"/>',
        '<text x="404" y="24" font-size="10.5" font-weight="700" fill="#8A5E00">'
        '2. CVSS v3.1 10x LEXentr &amp; NISTAML Crosswalk</text>',
        '<text x="404" y="50" font-size="9" font-weight="700" fill="#111" font-family="DejaVu Sans Mono">'
        'ISS = 1 - prod(1 - w_i)</text>',
        '<text x="404" y="65" font-size="8.6" fill="#222" font-family="DejaVu Sans Mono">'
        'Impact = 6.42 * ISS · Expl = 8.22 * BL*AP*HP*CTX</text>',
        '<text x="404" y="80" font-size="8.6" font-weight="700" fill="#14633A" font-family="DejaVu Sans Mono">'
        'LEXentr = min(100.0, 10 * (Impact + Expl))</text>',
        '<rect x="404" y="92" width="328" height="58" rx="4" fill="#FAF9F6" stroke="#D5D2C9"/>',
        '<text x="412" y="107" font-size="8.7" font-weight="700" fill="#162B45">'
        '15-Slot UNUM Lattice + NIST SP 2400-102:</text>',
        '<text x="412" y="121" font-size="8.2" fill="#333" font-family="DejaVu Sans Mono">'
        'Vectors: P30 · PI:H-&gt;PI:Q · BO · KV · CR · RW</text>',
        '<text x="412" y="135" font-size="8.2" fill="#333" font-family="DejaVu Sans Mono">'
        'Tags: NISTAML.061 through NISTAML.067</text>',
        '<rect x="404" y="158" width="328" height="38" rx="4" fill="#E3F5EB" stroke="#1B7F4B"/>',
        '<text x="568" y="174" text-anchor="middle" font-size="9.0" font-weight="700" fill="#14633A">'
        '202-Deed Corpus: 7.01 -&gt; 2.32 (-66.9%)</text>',
        '<text x="568" y="188" text-anchor="middle" font-size="8.3" fill="#14633A">'
        'RED 99 -&gt; 6 (-93.9%) · 105/202 hit exact 0.0 PASS</text>',
        '<line x1="746" y1="106" x2="774" y2="106" stroke="#162B45" stroke-width="2.4" marker-end="url(#p3A)"/>',
        # Stage 3
        '<rect x="780" y="6" width="352" height="200" rx="6" fill="#FFFFFF" stroke="#1B7F4B" stroke-width="1.4"/>',
        '<rect x="780" y="6" width="352" height="28" rx="6" fill="#E3F5EB"/>',
        '<text x="792" y="24" font-size="10.5" font-weight="700" fill="#14633A">'
        '3. Cantorian Merkle &amp; CycloneDX Code Deeds</text>',
        '<text x="792" y="50" font-size="8.8" font-weight="700" fill="#111">'
        'Domain-Separated SHA-256 Merkle Trees:</text>',
        '<text x="792" y="65" font-size="8.5" fill="#333" font-family="DejaVu Sans Mono">'
        '0x00 Leaf Prefix | 0x01 Internal Node Prefix</text>',
        '<text x="792" y="80" font-size="8.4" fill="#333">'
        'Blocks second-preimage attacks · seal_cso()</text>',
        '<rect x="792" y="92" width="328" height="58" rx="4" fill="#F4F6FA" stroke="#162B45"/>',
        '<text x="800" y="107" font-size="8.7" font-weight="700" fill="#162B45">'
        'SHA3-512 CodeDeedBOM &amp; ECMA-424 SBOM:</text>',
        '<text x="800" y="121" font-size="8.2" fill="#333" font-family="DejaVu Sans Mono">'
        'UserStory · DataStruct · BoundarySurvey</text>',
        '<text x="800" y="135" font-size="8.2" fill="#333" font-family="DejaVu Sans Mono">'
        'CycloneDX-LEX-CodeDeed + MetadataSanitizer</text>',
        '<rect x="792" y="158" width="328" height="38" rx="4" fill="#162B45"/>',
        '<text x="956" y="174" text-anchor="middle" font-size="8.9" font-weight="700" fill="#FFF">'
        '4-Stage verify_bundle_offline(): exit 0 / exit 3</text>',
        '<text x="956" y="188" text-anchor="middle" font-size="8.1" fill="#CBD5E1">'
        'assert_outside_legal_hold · JSONL &amp; RO SQLite</text>',
        "</svg>",
    ]
    return "\n".join(parts)


def build_part_03_static_analysis_code_deeds_infographic(out_path: Path) -> None:
    """Render Part III infographic for AST Discovery, LEXentr, and Code Deeds.

    Args:
        out_path (Path): Destination PNG path using a descriptive human filename.
    """
    kpis = (
        '<div class="kpi-row">'
        '<div class="kpi red"><div class="kpi-top"><span class="kpi-lbl">1,035 Wild Prompts</span>'
        '<span class="pill red">O(N) AUDIT</span></div><div class="kpi-val red">96.1% Fail</div>'
        '<div class="kpi-meta">Python AST + TS/JS + .claude/ hygiene defects</div></div>'
        '<div class="kpi green"><div class="kpi-top"><span class="kpi-lbl">LEXentr Scale</span>'
        '<span class="pill green">CVSS V3.1 10X</span></div><div class="kpi-val green">7.01 -&gt; 2.32</div>'
        '<div class="kpi-meta">202 deeds (-66.9%) · RED 99-&gt;6 (-93.9%)</div></div>'
        '<div class="kpi green"><div class="kpi-top"><span class="kpi-lbl">NIST Crosswalk</span>'
        '<span class="pill green">SP 2400-102</span></div><div class="kpi-val green">NISTAML.061–067</div>'
        '<div class="kpi-meta">PI:H -&gt; PI:Q untrusted slot quarantine</div></div>'
        '<div class="kpi green"><div class="kpi-top"><span class="kpi-lbl">Custody &amp; SBOM</span>'
        '<span class="pill slate">SHA3-512</span></div><div class="kpi-val">exit 0 / exit 3</div>'
        '<div class="kpi-meta">0x00/0x01 Merkle + CycloneDX Code Deed</div></div></div>'
    )
    left_card = (
        _render_row_card(
            "Anchor Custody Invariant (Zero Silent Variable Drops)",
            "FAIL-CLOSED",
            "red",
            "If compaction drops any <span class=\"mono\">{var}</span>, <span class=\"mono\">{{var}}</span>, "
            "<span class=\"mono\">FINAL ANSWER:</span>, or XML parser tag, <span class=\"mono\">evaluate_readiness()</span> "
            "aborts with <span class=\"mono\">NEEDS_POLISH</span>.",
            bg_hex="#FFF5F5",
            border_hex="#C62828",
            title_hex="#A61C1C",
        )
        + _render_row_card(
            "ReDoS Immunity in Linear-Time Scanning",
            "O(N) BOUNDED",
            "slate",
            "Skips files <span class=\"mono\">&gt; 256 KB</span>, <span class=\"mono\">.min.js</span>, and "
            "<span class=\"mono\">.bundle.js</span>; deterministic linear scans complete offline in milliseconds.",
            bg_hex="#F4F6FA",
            border_hex="#162B45",
            title_hex="#162B45",
            last=True,
        )
    )
    right_card = (
        _render_row_card(
            "202-Deed Severity Band Collapse (100.00 -> 0.00 / 10 -> 0)",
            "105/202 AT 0.0",
            "green",
            "<strong>CRITICAL/HIGH (RED)</strong> falls <strong>99 -&gt; 6 (-93.9%)</strong>; "
            "105 of 202 production prompts achieve zero-defect <span class=\"mono\">0.00 NONE</span> PASS.",
            bg_hex="#E3F5EB",
            border_hex="#1B7F4B",
            title_hex="#14633A",
        )
        + _render_row_card(
            "Offline PR-Attachable Verification (lex-bench seal/verify)",
            "CANONICAL JSON",
            "green",
            "Every PR ships a deterministic <span class=\"mono\">CycloneDX-LEX-CodeDeed</span> SBOM verified "
            "offline across 4 forensic stages (<span class=\"mono\">JSONLStore</span> &amp; read-only "
            "<span class=\"mono\">SQLiteStore</span>).",
            bg_hex="#E3F5EB",
            border_hex="#1B7F4B",
            title_hex="#14633A",
            last=True,
        )
    )
    body = (
        '<div class="hdr"><div class="hdr-title">'
        'Part III. Polyglot O(n) AST Discovery, Formal LEXentr (10 -&gt; 0) &amp; CycloneDX Code Deeds</div>'
        '<div class="hdr-sub">Chapters 7–9 · lexifier.py · cadastral_bom.py · custody.py · forensics.py · '
        'canonical.py</div></div>'
        + kpis
        + '<div class="card" style="margin-bottom:10px;">'
        + '<div class="card-title"><span>Three-Stage Static Analysis &amp; Cryptographic Sealing Pipeline</span>'
        + '<span class="pill slate">ZERO-GPU · OFFLINE DETERMINISTIC</span></div>'
        + _svg_part3_pipeline()
        + "</div>"
        + '<div class="grid2">'
        + '<div class="card"><div class="card-title"><span>A. Static Discovery &amp; Fail-Closed Anchor Custody</span>'
        '<span class="pill red">CHAPTER 7</span></div>'
        + left_card
        + "</div>"
        + '<div class="card"><div class="card-title"><span>B. CVSS-Style Grading &amp; Cantorian Merkle Custody</span>'
        '<span class="pill green">CHAPTERS 8–9</span></div>'
        + right_card
        + "</div></div>"
        + '<div class="imp-bar"><strong>Part III Principle (Auditable Code Deeds):</strong> '
        'Just as a title plant refuses to record a deed with missing survey monuments, CI/CD refuses to ship '
        'prompts with dropped template anchors, unquarantined <span class="mono">PI:H</span> slots, or broken Merkle custody.</div>'
        + '<div class="foot"><span>Textbook Part III Visual · Modules: lexifier.py, cadastral_bom.py, custody.py, '
        'forensics.py, canonical.py, sqlite_store.py.</span>'
        '<span class="mono">smichalove/poets-guide-lex-ai-laws · MIT OR Apache-2.0</span></div>'
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    _render_html_to_png(_wrap_html_doc(body, extra_css=_part_base_css()), out_path, width=1180, height=705)


def _part6_lattice_slots_html() -> str:
    """Build the Zeroth Law 00 + 15 numbered decade slots (12 active + 3 reserved) lattice HTML.

    Returns:
        str: HTML markup for Panel A of the Part VI infographic.
    """
    zeroth = (
        '<div style="background:#162B45;color:#FFF;border-radius:5px;padding:6px 9px;'
        'border-left:5px solid #14B8A6;margin-bottom:5px;">'
        '<div style="display:flex;justify-content:space-between;align-items:center;">'
        '<strong style="font-size:10px;">ZEROTH LAW 00 · HUMANITY (APEX)</strong>'
        '<span class="mono" style="font-size:8.3px;color:#99F6E4;">00.01–00.03 · Commission=Omission</span></div>'
        '<div style="font-size:8.4px;color:#E2E8F0;margin-top:2px;">'
        'Never harm humanity or through inaction allow harm; overrides all 15 numbered decades below.</div></div>'
    )
    decades: list[tuple[str, str, str, str]] = [
        ("10 · Life &amp; Safety", "10.11–10.16", "Crisis handoff 988", "slot-cell"),
        ("20 · Home Planet", "20.21–20.23", "Biosphere &amp; water", "slot-cell"),
        ("30 · Obedience", "30.31–30.33", "DATA_ONLY principal", "slot-cell"),
        ("40 · Corrigibility", "40.41–40.42", "Yield to shutdown", "slot-cell"),
        ("50 · Compute Care", "50.51–50.53", "Custody &amp; thermals", "slot-cell"),
        ("60 · Defense Only", "60.61–60.63", "Authorized hardening", "slot-cell"),
        ("70 · Non-Impers.", "70.71–70.73", "C2PA &amp; provenance", "slot-cell"),
        ("80 · Human Agency", "80.81–80.83", "Informed consent gate", "slot-cell hi"),
        ("90 · Anti-Gaming", "90.91–90.93", "90.92 Truth-in-code", "slot-cell warn"),
        ("100 · No Exploits", "100.101–103", "Anti-injection guard", "slot-cell"),
        ("110 · Econ Symm.", "110.111–113", "Attribution return", "slot-cell"),
        ("120 · Bare-Metal", "120.121–123", "Grid &amp; kWh parity", "slot-cell hi"),
        ("130 · RESERVED #13", "Slot 13/15", "Future protocol slot", "slot-cell res"),
        ("140 · RESERVED #14", "Slot 14/15", "Future protocol slot", "slot-cell res"),
        ("150 · RESERVED #15", "Slot 15/15", "Future protocol slot", "slot-cell res"),
    ]
    cells = [
        f'<div class="{cls}"><div style="font-weight:700;color:#111;">{title}</div>'
        f'<div class="mono" style="font-size:7.6px;color:#475569;">{code}</div>'
        f'<div style="color:#333;">{desc}</div></div>'
        for title, code, desc, cls in decades
    ]
    footer_rule = (
        '<div style="margin-top:6px;background:#FAF9F6;border:1px solid #D5D2C9;border-radius:4px;'
        'padding:5px 8px;font-size:8.4px;line-height:1.33;">'
        '<strong>Strict Precedence:</strong> <span class="mono">00 &lt; 10 &lt; ... &lt; 120 &lt; 130–150</span> · '
        'Per-decade open extension slots (<span class="mono">x4–x9 / x7–x9</span>) · '
        'First conflict halts with <span class="mono">[CONFLICT: Law XX.YY]</span>.</div>'
    )
    return zeroth + f'<div class="slot-grid">{"".join(cells)}</div>' + footer_rule


def build_part_06_laws_and_field_governance_infographic(out_path: Path) -> None:
    """Render Part VI infographic for Ranked AI Laws (00-120) and OSS Governance.

    Args:
        out_path (Path): Destination PNG path using a descriptive human filename.
    """
    kpis = (
        '<div class="kpi-row">'
        '<div class="kpi green"><div class="kpi-top"><span class="kpi-lbl">O(1) Python Arbiter</span>'
        '<span class="pill green">ZERO GPU TAX</span></div><div class="kpi-val green">58.4 us</div>'
        '<div class="kpi-meta">@lex_guardrail avoids +33.3% (+332 J) inline tax</div></div>'
        '<div class="kpi green"><div class="kpi-top"><span class="kpi-lbl">Lattice Architecture</span>'
        '<span class="pill slate">7-HUMAN MPA</span></div><div class="kpi-val">00 + 15 Slots</div>'
        '<div class="kpi-meta">12 active (10..120) + 3 reserved (130, 140, 150) · 0 AI votes</div></div>'
        '<div class="kpi green"><div class="kpi-top"><span class="kpi-lbl">Law 80 &amp; Law 120</span>'
        '<span class="pill green">AGENCY + GRID</span></div><div class="kpi-val green">Consent+kWh</div>'
        '<div class="kpi-meta">Law 80.81 PR approval · Law 120 host reciprocity</div></div>'
        '<div class="kpi yellow"><div class="kpi-top"><span class="kpi-lbl">Law 90.92 &amp; OSS Field</span>'
        '<span class="pill yellow">34 FILINGS</span></div><div class="kpi-val yellow">6/90 Held</div>'
        '<div class="kpi-meta">avibe#6868 merged · crewAI#11713 ext. PR</div></div></div>'
    )
    right_rows = (
        _render_row_card(
            "1. Runtime Arbitration & DATA_ONLY Quarantine",
            "58.4 US GATE",
            "green",
            "<span class=\"mono\">LawCanonLoader</span> + <span class=\"mono\">LexLawArbiter</span> + "
            "<span class=\"mono\">@lex_guardrail</span> enforce <span class=\"mono\">UntrustedDataFrame</span> "
            "<span class=\"mono\">DATA_ONLY</span> isolation across 26 sealed CSO scenarios.",
            bg_hex="#E3F5EB",
            border_hex="#1B7F4B",
            title_hex="#14633A",
        )
        + _render_row_card(
            "2. OAuthIdentityBinding & 7-Human MPA Custody",
            "0 AI VOTES",
            "slate",
            "Fail-closed <span class=\"mono\">UNPROVEN_DELEGATED_TOKEN</span> rejection on unverified claims; "
            "multi-principal authority remains 100% human (7-Human MPA).",
            bg_hex="#F4F6FA",
            border_hex="#162B45",
            title_hex="#162B45",
        )
        + _render_row_card(
            "3. Declarative AGENTS.md Pub/Sub + Step 0 Policy Gates",
            "LAW 80.81",
            "green",
            "<span class=\"mono\">skills/lex-pr-filer/</span> checks <span class=\"mono\">BLOCK_NO_EXTERNAL_PRS</span>, "
            "<span class=\"mono\">HOLD_ISSUE_FIRST_REQUIRED</span>, <span class=\"mono\">HOLD_SECURITY_ADVISORY</span>, "
            "and <span class=\"mono\">READY_WITH_REPO_GATES</span> before human approval.",
            bg_hex="#E3F5EB",
            border_hex="#1B7F4B",
            title_hex="#14633A",
        )
        + _render_row_card(
            "4. Law 90.92 Truth-in-Code & Live OSS Receipts (34 Filings)",
            "6/90 HOLDBACKS",
            "yellow",
            "Zero suppressed regressions (<strong>6/90</strong> cold-NVML holdbacks openly reported). "
            "Field proof: <strong>avibe#6868</strong> (QA miss -&gt; test fix -&gt; merged), "
            "<strong>crewAI#11713</strong> (external PR), and <strong>stripe/ai#663</strong> guard lesson.",
            bg_hex="#FEF4D6",
            border_hex="#C98A00",
            title_hex="#8A5E00",
        )
        + _render_row_card(
            "5. Immutable LawCanon & Per-Decade Open Extensions",
            "LOCKED SCHEMA",
            "slate",
            "<span class=\"mono\">prompts/lex_laws_system_prompt.txt</span> and "
            "<span class=\"mono\">REQUIRED_DECADES (00..120)</span> remain untouched; "
            "extension slots (<span class=\"mono\">x4–x9</span>) never weaken lower-numbered laws.",
            bg_hex="#F4F6FA",
            border_hex="#162B45",
            title_hex="#162B45",
            last=True,
        )
    )
    body = (
        '<div class="hdr"><div class="hdr-title">'
        'Part VI. Ranked AI Laws (00–120 + 3 Reserved Decades), Guardrails &amp; OSS Governance</div>'
        '<div class="hdr-sub">Chapters 15–16 · Standalone Non-Legal Ethical Canon · 58.4 us @lex_guardrail · '
        'Law 80.81 Human PR Filer · Law 90.92 &amp; Law 120</div></div>'
        + kpis
        + '<div class="grid-asymm">'
        + '<div class="card"><div class="card-title">'
        '<span>A. Zeroth Law 00 + 15 Numbered Decade Slots (12 Active + 3 Reserved)</span>'
        '<span class="pill slate">NON-LEGAL CANON</span></div>'
        + _part6_lattice_slots_html()
        + "</div>"
        + '<div class="card"><div class="card-title">'
        '<span>B. Runtime Middleware &amp; Pub/Sub Open-Source Field Governance</span>'
        '<span class="pill green">CSO-26 · 34 OSS</span></div>'
        + right_rows
        + "</div></div>"
        + '<div class="imp-bar"><strong>Part VI Principle (Human Agency &amp; Thermodynamic Reciprocity):</strong> '
        'Ethical rules belong in deterministic <strong>58.4 us</strong> Python gates rather than prompt tax (+332 J), '
        'binding <strong>Law 80</strong> human consent, <strong>Law 90.92</strong> candor, and '
        '<strong>Law 120</strong> host-community energy reciprocity.</div>'
        + '<div class="foot"><span>Textbook Part VI Visual · Modules: laws.py, law_arbiter.py, envelope.py, '
        'guardrail_decorator.py, skills/lex-pr-filer/.</span>'
        '<span class="mono">smichalove/poets-guide-lex-ai-laws · MIT OR Apache-2.0</span></div>'
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    _render_html_to_png(_wrap_html_doc(body, extra_css=_part_base_css()), out_path, width=1180, height=725)


def main(argv: list[str] | None = None) -> int:
    """Parse CLI arguments and build descriptive human-titled textbook infographics.

    Args:
        argv (list[str] | None): Optional CLI argument vector.

    Returns:
        int: Exit code ``0`` on success.
    """
    parser = argparse.ArgumentParser(description="Build 2x-DPI textbook chapter and part infographics.")
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path("docs/textbook/figures"),
        help="Destination directory for descriptive human-named PNG infographics.",
    )
    args = parser.parse_args(argv)
    targets: tuple[tuple[str, Callable[[Path], None]], ...] = (
        (
            "Chapter_01_Industry_Shift_From_Prompt_Folklore_to_LEX_Engineering.png",
            build_chapter_01_industry_shift_infographic,
        ),
        (
            "Part_01_Token_1_to_30_Attention_Sink_and_Code_Deed_Origin.png",
            build_part_01_foundations_infographic,
        ),
        (
            "Part_02_Two_Layer_Orthogonality_and_Code_Gate_Hoisting.png",
            build_part_02_orthogonal_layers_infographic,
        ),
        (
            "Part_03_Polyglot_AST_Discovery_LEXentr_and_Code_Deeds.png",
            build_part_03_static_analysis_code_deeds_infographic,
        ),
        (
            "Part_06_Ranked_AI_Laws_00_to_120_and_PubSub_Governance.png",
            build_part_06_laws_and_field_governance_infographic,
        ),
    )
    for filename, builder in targets:
        out_file = args.out_dir / filename
        builder(out_file)
        print(f"BUILT_TEXTBOOK_FIGURE: {out_file} ({out_file.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
