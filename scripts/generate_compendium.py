#!/usr/bin/env python3
"""Generate the PROJECT BOND compendium manuscript (thin orchestrator).

Imports every package's manuscript into a single top-level manuscript under
``docs/manuscript/``: introduction, generated architecture
chapter, one imported chapter per package, closing, and a unified
BibTeX bibliography merged from all 33 packages.

Usage (from this directory):
    uv run python scripts/generate_compendium.py [--bond-root SUITE_ROOT]
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]  # -> projects/working/bond/bond-manuscript
sys.path.insert(0, str(REPO / "src"))

from bond_manuscript import (  # noqa: E402
    build_architecture_section,
    build_package_section,
    build_references_section,
    discover_packages,
    merge_references,
    parse_references,
)

#: Section filename patterns the generator owns and may overwrite.  Hand-authored
#: boundaries (00_abstract, 01_introduction, 90_closing) and support files
#: (preamble.md, SYNTAX.md, config.yaml.*, AGENTS.md, README.md) are protected.
_GENERATED_02 = re.compile(r"^02_suite_architecture\.md$")
_GENERATED_PKG = re.compile(r"^(0[34])_\d{2}_.+\.md$")
_GENERATED_99 = re.compile(r"^99_references\.md$")


def _is_owned(name: str) -> bool:
    return bool(_GENERATED_02.match(name) or _GENERATED_PKG.match(name) or _GENERATED_99.match(name))


def _commit_staged(
    staged_manuscript: Path,
    staged_figures: Path,
    manuscript: Path,
    figures_dir: Path,
) -> None:
    """Swap a fully built staged tree into the published manuscript.

    Everything is built in a temporary directory first, so an exception or a
    fail-loud abort leaves the committed generated chapters untouched.
    """
    manuscript.mkdir(parents=True, exist_ok=True)
    for existing in manuscript.iterdir():
        if existing.is_file() and _is_owned(existing.name):
            existing.unlink()
    for staged in sorted(staged_manuscript.iterdir()):
        shutil.move(str(staged), manuscript / staged.name)
    if figures_dir.exists():
        shutil.rmtree(figures_dir)
    figures_dir.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(staged_figures), figures_dir)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate the BOND compendium manuscript")
    parser.add_argument("--bond-root", default=str(REPO.parent), help="PROJECT BOND workspace root")
    args = parser.parse_args()
    bond_root = Path(args.bond_root).resolve()
    manuscript = REPO / "docs" / "manuscript"
    figures_dir = REPO / "output" / "figures"

    packages = discover_packages(bond_root)
    architecture = build_architecture_section(packages, bond_root)
    bibtext, all_refs, conflicts = merge_references(packages, bond_root)
    for conflict in conflicts:
        print(
            f"WARNING: duplicate reference key '{conflict.key}' — "
            f"'{conflict.kept_package}' replaces '{conflict.dropped_package}'",
            file=sys.stderr,
        )

    film_n = infra_n = 0
    n_figures = 0
    with tempfile.TemporaryDirectory(prefix=".compendium-staging-", dir=REPO) as tmp:
        staging = Path(tmp)
        staged_manuscript = staging / "manuscript"
        staged_manuscript.mkdir()
        staged_figures = staging / "figures"
        staged_figures.mkdir()

        # 1) Unified bibliography first (chapters cite its keys).
        (staged_manuscript / "references.bib").write_text(bibtext)

        # 2) Architecture + roster chapter.
        (staged_manuscript / "02_suite_architecture.md").write_text(architecture + "\n")

        # 3) One imported chapter per package (films 03_xx, infra 04_xx). Each
        #    chapter carries the package's FULL manuscript (abstract + every
        #    authored section) and its figures, copied into output/figures/ under
        #    a slug-namespaced name so the combined PDF resolves them without
        #    colliding across 33 packages.
        for pkg in packages:
            keys = [ref.key for ref in parse_references(bond_root / pkg.slug, pkg.slug)]
            if pkg.kind == "film":
                film_n += 1
                filename = f"{'03'}_{film_n:02d}_{pkg.slug}.md"
            else:
                infra_n += 1
                filename = f"{'04'}_{infra_n:02d}_{pkg.slug}.md"
            chapter = build_package_section(pkg, bond_root / pkg.slug, keys, film_n + infra_n)
            (staged_manuscript / filename).write_text(chapter.body + "\n")
            for abs_src, dest in chapter.figures:
                shutil.copy2(abs_src, staged_figures / dest)
                n_figures += 1
            # FAIL-LOUD: a discovered package that yields almost no content means
            # its manuscript could not be imported. Never ship a hollow chapter.
            if len(chapter.body.splitlines()) < 10:
                print(f"ERROR: chapter for {pkg.slug} imported almost no content", file=sys.stderr)
                return 1

        # 4) References chapter listing the unified bibliography.
        (staged_manuscript / "99_references.md").write_text(
            "\n".join(build_references_section(all_refs).splitlines()) + "\n"
        )

        # A provider that stops importing costs its chapter the mission brief line.
        # That used to happen silently; the build now fails loudly instead, because
        # a compendium missing content it should carry is not a successful build.
        # Checked before the swap so the committed tree keeps its previous build.
        from bond_manuscript.compendium import BRIEF_FAILURES

        if BRIEF_FAILURES:
            print("\nERROR: could not load MissionProvider for:", file=sys.stderr)
            for slug, err in sorted(BRIEF_FAILURES.items()):
                print(f"  {slug}: {err}", file=sys.stderr)
            print(
                "These chapters lost their mission brief line. Install the missing "
                "dependency into this package's environment and re-run.",
                file=sys.stderr,
            )
            return 1

        _commit_staged(staged_manuscript, staged_figures, manuscript, figures_dir)

    print(
        f"compendium written: {len(packages)} packages, {len(all_refs)} references, "
        f"{film_n} film chapters, {infra_n} infra chapters, "
        f"{n_figures} figures -> {manuscript}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
