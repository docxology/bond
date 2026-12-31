"""Regression guards for the vendored Compose/Docker reference assets (issue #40)."""

from __future__ import annotations

import re
import shlex
import tomllib
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
DOCKER_DIR = ROOT / "_template_resources" / "infrastructure" / "docker"


def _compose_build() -> dict[str, str]:
    compose = yaml.safe_load((DOCKER_DIR / "docker-compose.yml").read_text(encoding="utf-8"))
    return compose["services"]["research-template"]["build"]


def _dockerfile_copy_sources() -> list[str]:
    sources: list[str] = []
    text = (DOCKER_DIR / "Dockerfile").read_text(encoding="utf-8")
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped.upper().startswith("COPY "):
            continue
        if "--from=" in stripped:
            continue
        tokens = shlex.split(stripped)[1:]
        tokens = [token for token in tokens if not token.startswith("--")]
        sources.extend(token for token in tokens[:-1] if token != ".")
    return sources


def test_compose_context_and_dockerfile_resolve_for_canonical_layout() -> None:
    build = _compose_build()
    context = (DOCKER_DIR / build["context"]).resolve()
    assert context == DOCKER_DIR.parents[1] == ROOT / "_template_resources"
    dockerfile = (context / build["dockerfile"]).resolve()
    assert dockerfile == (DOCKER_DIR / "Dockerfile").resolve()
    # The mirror location does not supply the project metadata the Dockerfile copies.
    assert not (context / "pyproject.toml").exists()
    assert not (context / "uv.lock").exists()


def test_dockerfile_copy_inputs_match_documented_prerequisites() -> None:
    readme = (DOCKER_DIR / "README.md").read_text(encoding="utf-8")
    sources = _dockerfile_copy_sources()
    assert sources == ["pyproject.toml", "uv.lock"]
    for source in sources:
        assert f"`{source}`" in readme
    assert "reference-only" in readme
    dockerfile = (DOCKER_DIR / "Dockerfile").read_text(encoding="utf-8")
    assert re.search(
        r"^COPY\s+--chown=research:research\s+pyproject\.toml\s+uv\.lock\s+\./$",
        dockerfile,
        flags=re.MULTILINE,
    )


def test_bond_sibling_path_dependencies_are_documented() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    parents = sorted(
        {
            Path(source["path"]).parts[1]
            for source in project["tool"]["uv"]["sources"].values()
            if "path" in source
        }
    )
    assert parents == ["bond-coordinator", "bond-utilities"]
    readme = (DOCKER_DIR / "README.md").read_text(encoding="utf-8")
    maintenance = (ROOT / "docs" / "package-maintenance.md").read_text(encoding="utf-8")
    for parent in parents:
        assert parent in readme
        assert parent in maintenance
    assert "../bond-coordinator/vendor/bond-api" in readme
