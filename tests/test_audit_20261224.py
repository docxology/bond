"""Regression guards for repository audit findings (issue #28)."""

from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_requests_calls_always_set_timeout() -> None:
    """Every requests.{get,post,put,patch,delete,request} call must pass timeout=."""
    offenders: list[str] = []
    for directory in ("_template_resources", "src", "scripts"):
        for path in sorted((ROOT / directory).rglob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call):
                    continue
                func = node.func
                if not isinstance(func, ast.Attribute) or func.attr not in {
                    "get",
                    "post",
                    "put",
                    "patch",
                    "delete",
                    "request",
                }:
                    continue
                value = func.value
                if not (isinstance(value, ast.Name) and value.id == "requests"):
                    continue
                if not any(kw.arg == "timeout" for kw in node.keywords):
                    offenders.append(f"{path.relative_to(ROOT)}:{node.lineno}")
    assert offenders == []


def test_doctor_detectors_reexports_registry_without_wildcard_import() -> None:
    init = ROOT / "_template_resources" / "infrastructure" / "doctor" / "detectors" / "__init__.py"
    source = init.read_text(encoding="utf-8")
    tree = ast.parse(source)
    wildcards = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom) and any(alias.name == "*" for alias in node.names)
    ]
    assert wildcards == []
    registry_tree = ast.parse(
        (init.parent / "registry.py").read_text(encoding="utf-8")
    )
    registry_all: list[str] = []
    for node in registry_tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id == "__all__" for t in node.targets
        ):
            registry_all = [elt.value for elt in node.value.elts]  # type: ignore[union-attr]
    exported = {
        alias.name
        for node in tree.body
        if isinstance(node, ast.ImportFrom) and node.module.endswith("detectors.registry")
        for alias in node.names
    }
    assert set(registry_all) <= exported


def test_ci_workflow_runs_lint_and_tests() -> None:
    workflow = ROOT / ".github" / "workflows" / "ci.yml"
    text = workflow.read_text(encoding="utf-8")
    assert "ruff check" in text
    assert "pytest tests/" in text
    assert "pull_request" in text and "push" in text


def test_readme_documents_usage() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "## Usage" in readme
    assert "uv sync" in readme and "generate_compendium.py" in readme
