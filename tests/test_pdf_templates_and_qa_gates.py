"""Regression tests for externalized PDF templates, LEXifier CLI guards, and repo-wide QA invariants.

Copyright (c) 2026 Steven Michalove
SPDX-License-Identifier: MIT OR Apache-2.0
Dual-licensed under the MIT License or Apache License, Version 2.0 (see LICENSE-MIT and LICENSE-APACHE).
"""

from __future__ import annotations

import ast
import importlib.util
import re
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent


def _load_script_module(script_rel_path: str, module_name: str) -> ModuleType:
    """Dynamically import a standalone repository script by relative path.

    Args:
        script_rel_path (str): Path to the Python script relative to ``REPO_ROOT``.
        module_name (str): Unique synthetic module name assigned during loading.

    Returns:
        ModuleType: Loaded Python module object ready for inspection or calls.
    """
    script_path = REPO_ROOT / script_rel_path
    spec = importlib.util.spec_from_file_location(module_name, script_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_declaration_pdf_builder_loads_external_templates_and_fails_closed() -> None:
    """Verify Declaration PDF builder renders all 3 external SVGs and fails closed on missing sentinels."""
    mod = _load_script_module(
        "scripts/build_declaration_of_human_agency_pdf.py",
        "_test_decl_pdf_builder",
    )
    html = mod.build_html(None, None)
    assert "<html" in html.lower()
    assert html.count("<svg ") == 3
    assert "__SVG_LATTICE__" not in html
    assert "__SVG_MPA__" not in html
    assert "__SVG_TELEMETRY__" not in html
    assert "__FONT_CSS__" not in html

    with pytest.raises(KeyError):
        mod._render_template("<html></html>", {"<!-- __MISSING__ -->": "x"})


def test_teaching_paper_pdf_builder_loads_external_templates() -> None:
    """Verify Teaching Paper PDF builder renders all 3 external SVGs when present."""
    script_path = REPO_ROOT / "scripts" / "build_lex_teaching_paper_pdf.py"
    if not script_path.exists():
        pytest.skip("Research-only teaching paper PDF builder is not included on lean public branch")
    mod = _load_script_module(
        "scripts/build_lex_teaching_paper_pdf.py",
        "_test_teaching_pdf_builder",
    )
    html = mod.build_html(None, None, mod.DIFY_CONTROL_EXCERPT, mod.DIFY_LEX_EXCERPT)
    assert "<html" in html.lower()
    assert html.count("<svg ") == 3
    assert "__SVG_TRAFFIC_MAP__" not in html
    assert "__SVG_LAYERS_PUBSUB__" not in html
    assert "__SVG_JOULES_CHART__" not in html


def test_portable_lexifier_cli_dry_run_and_invalid_ctx_guards(tmp_path: Path) -> None:
    """Verify portable skills/lexifier CLI honors --dry-run and fails closed on invalid flags.

    Args:
        tmp_path (Path): Pytest temporary directory containing a sample prompt file.
    """
    sample = tmp_path / "sample_prompt.py"
    original = 'SYSTEM_PROMPT = "You are a helpful AI assistant. Please parse {doc} into JSON."\n'
    sample.write_text(original, encoding="utf-8")
    cli = str(REPO_ROOT / "skills" / "lexifier" / "scripts" / "lexify.py")

    ok = subprocess.run(
        [sys.executable, cli, str(sample), "--dry-run", "--no-ollama"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert ok.returncode == 0
    assert sample.read_text(encoding="utf-8") == original

    conflict = subprocess.run(
        [sys.executable, cli, str(sample), "--dry-run", "--apply", "--no-ollama"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert conflict.returncode == 2

    bad_ctx = subprocess.run(
        [sys.executable, cli, str(sample), "--ctx", "0", "--no-ollama"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert bad_ctx.returncode == 2


def test_repo_python_docstrings_typing_spdx_and_no_inline_blobs() -> None:
    """Enforce zero missing SPDX headers, docstrings, Args/Returns, types, and inline >40-line blobs."""
    skip_dirs = {".git", ".venv", "venv", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache"}
    py_files = sorted(
        p for p in REPO_ROOT.rglob("*.py") if not (skip_dirs & set(p.parts))
    )
    assert len(py_files) >= 45

    issues: list[str] = []
    for path in py_files:
        rel = path.relative_to(REPO_ROOT)
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(rel))
        mod_doc = ast.get_docstring(tree)
        if not mod_doc or "SPDX-License-Identifier: MIT OR Apache-2.0" not in mod_doc:
            issues.append(f"{rel}: missing SPDX dual-license in module docstring")

        doc_nodes: set[ast.AST] = set()
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                if (
                    node.body
                    and isinstance(node.body[0], ast.Expr)
                    and isinstance(node.body[0].value, ast.Constant)
                    and isinstance(node.body[0].value.value, str)
                ):
                    doc_nodes.add(node.body[0].value)

        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and node not in doc_nodes:
                line_count = node.value.count("\n") + 1
                if line_count > 40:
                    issues.append(f"{rel}:L{node.lineno}: oversized inline string ({line_count} lines > 40)")
            elif isinstance(node, ast.ClassDef):
                if not ast.get_docstring(node):
                    issues.append(f"{rel}:L{node.lineno}: class {node.name} missing docstring")
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                fdoc = ast.get_docstring(node)
                params = [
                    a.arg
                    for a in (node.args.posonlyargs + node.args.args + node.args.kwonlyargs)
                    if a.arg not in ("self", "cls")
                ]
                if node.args.vararg:
                    params.append(node.args.vararg.arg)
                if node.args.kwarg:
                    params.append(node.args.kwarg.arg)
                if not fdoc:
                    issues.append(f"{rel}:L{node.lineno}: {node.name}() missing docstring")
                else:
                    if params:
                        if "Args:" not in fdoc:
                            issues.append(f"{rel}:L{node.lineno}: {node.name}() docstring missing Args:")
                        else:
                            args_sec = fdoc.split("Args:", 1)[1].split("\n\n", 1)[0]
                            for param in params:
                                if not re.search(rf"\b{re.escape(param)}\b", args_sec):
                                    issues.append(
                                        f"{rel}:L{node.lineno}: {node.name}() param '{param}' missing from Args:"
                                    )
                    if node.returns is not None and ast.unparse(node.returns) != "None":
                        if "Returns:" not in fdoc:
                            issues.append(f"{rel}:L{node.lineno}: {node.name}() docstring missing Returns:")
                if node.returns is None:
                    issues.append(f"{rel}:L{node.lineno}: {node.name}() missing return type annotation")
                for arg in node.args.posonlyargs + node.args.args + node.args.kwonlyargs:
                    if arg.arg not in ("self", "cls") and arg.annotation is None:
                        issues.append(f"{rel}:L{node.lineno}: {node.name}({arg.arg}) missing type annotation")

    assert not issues, "QA gate violations:\n" + "\n".join(issues[:25])


def test_repo_markdown_files_have_spdx_dual_license() -> None:
    """Verify every tracked Markdown file carries its required SPDX license header."""
    skip_dirs = {".git", ".venv", "venv", ".pytest_cache", ".mypy_cache", ".ruff_cache"}
    md_files = sorted(
        p for p in REPO_ROOT.rglob("*.md") if not (skip_dirs & set(p.parts))
    )
    assert len(md_files) >= 8
    missing: list[str] = []
    for p in md_files:
        rel = p.relative_to(REPO_ROOT).as_posix()
        txt = p.read_text(encoding="utf-8")
        if rel.startswith("docs/textbook/"):
            if "SPDX-License-Identifier: MIT" not in txt or "Copyright © 2026–2027 Hakloud.art" not in txt:
                missing.append(rel)
        elif "SPDX-License-Identifier: MIT OR Apache-2.0" not in txt:
            missing.append(rel)
    assert not missing, f"Markdown files missing SPDX header: {missing}"
