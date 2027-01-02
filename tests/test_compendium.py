"""Tests for the bond-manuscript compendium generator (real data, zero mocks).

Covers discovery of all 33 packages, the generated manuscript sections, the
unified BibTeX bibliography, token hydration of imported abstracts,
deterministic regeneration, and the thin CLI.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
from importlib.util import find_spec
from pathlib import Path

import pytest

from bond_manuscript import (
    build_references_bib,
    discover_packages,
    import_package_abstract,
    parse_references,
)
from bond_manuscript.manuscript_variables import generate_variables

WRAPPER = Path(__file__).resolve().parents[1]
BOND = WRAPPER.parent
MANUSCRIPT = WRAPPER / "docs" / "manuscript"
N_FILMS = 27
N_INFRA = 6


def suite_present(bond_root: Path = BOND) -> bool:
    """Require both a film and the coordinator manuscript to identify a suite."""
    return all(
        (bond_root / slug / "manuscript").is_dir()
        for slug in ("goldfinger", "bond-coordinator")
    )


def test_one_sibling_is_not_a_suite(tmp_path: Path) -> None:
    (tmp_path / "goldfinger" / "manuscript").mkdir(parents=True)
    assert not suite_present(tmp_path)


def _entry_count(bib: str) -> int:
    return len(re.findall(r"@\w+\s*\{\s*([\w:.-]+)\s*,", bib))


@pytest.mark.skipif(not suite_present(), reason="sibling BOND packages are not present in a standalone checkout")
def test_discover_33_packages() -> None:
    packages = discover_packages(BOND)
    assert len(packages) == 33
    assert sum(p.kind == "film" for p in packages) == N_FILMS
    assert sum(p.kind == "infra" for p in packages) == N_INFRA
    assert packages[0].slug == "dr_no"  # canon order
    assert {"bond-api", "bond-cli", "bond-ops"}.issubset({p.slug for p in packages})


def test_manuscript_sections_complete() -> None:
    files = {p.name for p in MANUSCRIPT.glob("*.md")}
    assert "00_abstract.md" in files and "01_introduction.md" in files
    assert "02_suite_architecture.md" in files
    assert "90_closing.md" in files and "99_references.md" in files
    film_chapters = [f for f in files if f.startswith("03_")]
    infra_chapters = [f for f in files if f.startswith("04_")]
    assert len(film_chapters) == N_FILMS
    assert len(infra_chapters) == N_INFRA


@pytest.mark.parametrize("page", ["README.md", "SYNTAX.md"])
def test_manuscript_docs_link_to_the_syntax_guide(page: str) -> None:
    """Both entry points lead to the checked-in rules for imported chapters."""
    text = (MANUSCRIPT / page).read_text(encoding="utf-8")
    guide = "../syntax_guide.md"
    assert f"]({guide})" in text
    assert (MANUSCRIPT / guide).is_file()
    assert "manuscript-semantics.md" not in text
    assert "needs owner input" not in text.lower()


def test_readme_reports_test_commands_without_fixed_counts() -> None:
    """The suite size depends on the available sibling packages."""
    readme = (WRAPPER / "README.md").read_text(encoding="utf-8")
    assert "pytest tests/" in readme
    entry = re.search(r"^tests/\s+(.+)$", readme, re.MULTILINE)
    assert entry is not None
    assert not re.search(r"\b\d+\s+tests\b|\d+%", entry.group(1))


@pytest.mark.skipif(not suite_present(), reason="sibling BOND packages are not present in a standalone checkout")
def test_imported_abstract_is_token_resolved() -> None:
    """goldfinger's abstract is imported with {{TOKEN}}s resolved to real values."""
    abstract = import_package_abstract(BOND / "goldfinger")
    assert abstract  # non-empty
    assert "{{" not in abstract  # no leaked tokens
    # Goldfinger's variables resolve to concrete economics.
    assert "corner" in abstract.lower() and "market" in abstract.lower()


@pytest.mark.skipif(not suite_present(), reason="sibling BOND packages are not present in a standalone checkout")
def test_unified_bibliography_merged() -> None:
    _, refs = build_references_bib(discover_packages(BOND), BOND)
    assert len(refs) >= 100  # 100+ unique keys merged from the fleet
    keys = [r.key for r in refs]
    assert len(keys) == len(set(keys))  # all keys unique
    # Every package that ships a bibliography must actually reach the merge.
    # This previously asserted `goldfinger_ref*`, a placeholder key prefix from
    # before the packages carried real citations. Once goldfinger's references
    # became genuine (walras1874elements, kyle1985continuous, ...) the
    # assertion failed — it was pinned to the fake data, so it would also have
    # passed forever had the real references never arrived.
    contributing = {r.source_package for r in refs}
    assert "goldfinger" in contributing
    assert len(contributing) >= 20, sorted(contributing)


def test_generated_bibtex_is_balanced() -> None:
    bib = (MANUSCRIPT / "references.bib").read_text()
    assert bib.count("{") == bib.count("}")
    assert _entry_count(bib) >= 100
    # No plain-text `[n]` fragments leaked into the BibTeX.
    assert not re.search(r"^\s*\[[0-9]+\]", bib, re.MULTILINE)
    keys = re.findall(r"@\w+\s*\{\s*([\w:.-]+)\s*,", bib)
    assert len({key.lower() for key in keys}) == len(keys)
    assert "@article{brandes2001," in bib
    assert "@article{Brandes2001," not in bib
    assert "poison\\_detect" in bib
    assert "Wiley \\& Sons" in bib


@pytest.mark.skipif(not suite_present(), reason="sibling BOND packages are not present in a standalone checkout")
def test_every_package_chapter_present_on_disk() -> None:
    for pkg in discover_packages(BOND):
        if pkg.kind == "film":
            matching = list(MANUSCRIPT.glob(f"03_*_{pkg.slug}.md"))
        else:
            matching = list(MANUSCRIPT.glob(f"04_*_{pkg.slug}.md"))
        assert matching, f"missing chapter for {pkg.slug}"
        text = matching[0].read_text()
        assert pkg.codename in text


def test_references_bib_present() -> None:
    assert (MANUSCRIPT / "references.bib").is_file()
    assert (MANUSCRIPT / "references.bib").read_text().count("@") >= 100


@pytest.mark.skipif(not suite_present(), reason="sibling BOND packages are not present in a standalone checkout")
def test_manuscript_variables_counts() -> None:
    variables = generate_variables(bond_root=BOND)
    assert variables["N_PACKAGES"] == "33"
    assert variables["N_FILMS"] == str(N_FILMS)
    assert variables["N_INFRA"] == str(N_INFRA)
    assert variables["N_GATE_MEASURED"] == str(N_FILMS + N_INFRA)
    assert variables["SUITE_TITLE"] == "PROJECT BOND — The Special-Agent Operations Compendium"
    assert variables["SUITE_TITLE_SHORT"] == "PROJECT BOND Compendium"


def test_degenerate_no_duplicate_abstract_content() -> None:
    # Distinct films should not share identical imported chapters.
    g = (MANUSCRIPT / "03_03_goldfinger.md").read_text()
    d = (MANUSCRIPT / "03_01_dr_no.md").read_text()
    assert g != d


def _regenerate(project: Path) -> None:
    result = subprocess.run(
        [sys.executable, str(project / "scripts" / "generate_compendium.py"), "--bond-root", str(BOND)],
        capture_output=True,
        text=True,
        cwd=project,
        stdin=subprocess.DEVNULL,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def _scratch_wrapper(tmp_path: Path) -> Path:
    (tmp_path / "scripts").mkdir()
    shutil.copy2(WRAPPER / "scripts" / "generate_compendium.py", tmp_path / "scripts")
    return tmp_path


@pytest.mark.skipif(not suite_present(), reason="sibling BOND packages are not present in a standalone checkout")
def test_script_smoke_regen(tmp_path: Path) -> None:
    project = _scratch_wrapper(tmp_path)
    _regenerate(project)
    manuscript = project / "docs" / "manuscript"
    assert len(list(manuscript.glob("03_*.md"))) == N_FILMS
    assert len(list(manuscript.glob("04_*.md"))) == N_INFRA
    assert _entry_count((manuscript / "references.bib").read_text()) >= 100


@pytest.mark.skipif(not suite_present(), reason="sibling BOND packages are not present in a standalone checkout")
def test_regeneration_is_deterministic(tmp_path: Path) -> None:
    project = _scratch_wrapper(tmp_path)
    manuscript = project / "docs" / "manuscript"
    figures = project / "output" / "figures"

    _regenerate(project)
    before = {file: file.read_bytes() for directory in (manuscript, figures) for file in directory.iterdir()}
    assert manuscript / "03_03_goldfinger.md" in before
    assert manuscript / "references.bib" in before
    assert any(file.parent == figures for file in before)

    _regenerate(project)
    after = {file: file.read_bytes() for directory in (manuscript, figures) for file in directory.iterdir()}
    assert after == before


@pytest.mark.skipif(not suite_present(), reason="sibling BOND packages are not present in a standalone checkout")
def test_parse_references_plain_and_bibtex() -> None:
    gold = parse_references(BOND / "goldfinger", "goldfinger")
    # Structural properties, not a placeholder key prefix: every parsed entry
    # must carry a non-empty key, a bibtex body, and its source package.
    assert gold
    assert all(r.key and r.bibtex.startswith("@") for r in gold)
    assert {r.source_package for r in gold} == {"goldfinger"}
    tnd = parse_references(BOND / "the_world_is_not_enough", "the_world_is_not_enough")
    assert tnd and any(k in {r.key for r in tnd} for k in ["ford_fulkerson", "edmonds_karp"])


@pytest.mark.skipif(not suite_present(), reason="sibling BOND packages are not present in a standalone checkout")
def test_brief_line_real_provider() -> None:
    from bond_manuscript import compendium

    line = compendium._brief_line(BOND / "goldfinger", "goldfinger")
    assert "GRAND SLAM" in line
    assert "corner the gold market" in line


@pytest.mark.skipif(not suite_present(), reason="sibling BOND packages are not present in a standalone checkout")
def test_build_package_section_film() -> None:
    from bond_manuscript import compendium

    pkg = discover_packages(BOND)[2]  # goldfinger
    chapter = compendium.build_package_section(pkg, BOND / "goldfinger", ["goldfinger_ref1", "goldfinger_ref2"], 3)
    section = chapter.body
    assert "GRAND SLAM" in section
    assert "## Concepts" in section and "macroeconomic attack" in section
    assert "## Abstract" in section
    assert "## Sources" in section and "@goldfinger_ref1" in section
    # Full-manuscript contract: the chapter carries the package's authored
    # sections (demoted under the chapter header), not an abstract-only excerpt.
    assert "## Methodology" in section
    assert "## Results" in section
    assert isinstance(chapter.figures, tuple)
    for _src, dest in chapter.figures:
        assert isinstance(dest, str) and dest.startswith("goldfinger_")


@pytest.mark.skipif(not suite_present(), reason="sibling BOND packages are not present in a standalone checkout")
def test_build_architecture_section() -> None:
    from bond_manuscript import compendium

    packages = discover_packages(BOND)
    section = compendium.build_architecture_section(packages, BOND)
    assert "# Suite Architecture" in section
    assert "Layer 0 · utilities" in section
    assert "## Complete package roster and mission codenames" in section and "bond-api" in section
    assert "goldfinger" in section
    if (BOND / "output/aggregate/gate_manifest.json").is_file():
        assert "## Aggregate quality gate and coverage evidence" in section


@pytest.mark.skipif(not suite_present(), reason="sibling BOND packages are not present in a standalone checkout")
def test_build_references_section_groups_by_source() -> None:
    from bond_manuscript import compendium

    packages = discover_packages(BOND)
    _, refs = build_references_bib(packages, BOND)
    section = compendium.build_references_section(refs)
    assert "# References" in section
    assert "`goldfinger`" in section  # grouped by source package
    assert refs[0].key in section


def test_import_abstract_fallback_strips_tokens(tmp_path) -> None:
    """A package without hydrated output and without variables -> tokens stripped."""
    fake = tmp_path / "fake_film"
    (fake / "manuscript").mkdir(parents=True)
    (fake / "manuscript" / "00_abstract.md").write_text("# Abstract\nA value of {{SOME_VAR}} and a price of $12.50/oz.")
    abstract = import_package_abstract(fake)
    assert "{{" not in abstract
    assert "price of $12.50/oz" in abstract
    assert "Abstract" not in abstract.replace("abstract", "")  # heading dropped


@pytest.mark.skipif(not suite_present(), reason="sibling BOND packages are not present in a standalone checkout")
def test_build_package_section_infra() -> None:
    from bond_manuscript import compendium

    packages = discover_packages(BOND)
    infra = next(p for p in packages if p.slug == "bond-api")
    chapter = compendium.build_package_section(infra, BOND / "bond-api", ["bond_api_key"], 2)
    section = chapter.body
    assert "THE PROTOCOL" in section
    assert "## Concepts" in section
    assert "## Abstract" in section
    assert "## Methodology" in section


def _plain_bib(tmp_path, body: str):
    pkg = tmp_path / "plainpkg"
    (pkg / "manuscript").mkdir(parents=True)
    (pkg / "manuscript" / "references.bib").write_text(body)
    return pkg


def test_parse_references_plain_list(tmp_path) -> None:
    pkg = _plain_bib(
        tmp_path,
        "[1] Kahn, D., *The Codebreakers*, Scribner, 1996. — History of secret communication.\n"
        "[2] Shannon, C. E., *Communication Theory of Secrecy Systems*, 1949.\n"
        "not a reference line, skipped\n",
    )
    refs = parse_references(pkg, "plainpkg")
    assert [r.key for r in refs] == ["plainpkg_ref1", "plainpkg_ref2"]
    assert all(r.bibtex.startswith("@misc{") for r in refs)
    assert all(r.source_package == "plainpkg" for r in refs)

    first = refs[0].bibtex
    assert "title   = {The Codebreakers}" in first
    assert "year    = {1996}" in first
    assert "note    = {History of secret communication.}" in first
    assert "Kahn, D." in first
    # The italic title must not be duplicated back into the author field.
    author_line = next(ln for ln in first.splitlines() if ln.strip().startswith("author"))
    assert "The Codebreakers" not in author_line

    # An entry with no note omits the note field entirely.
    assert "note" not in refs[1].bibtex


def test_parse_references_plain_untitled_falls_back_to_text(tmp_path) -> None:
    """No italic title: the whole line becomes the title and author is kept."""
    pkg = _plain_bib(tmp_path, "[1] Anonymous technical note, 2011.\n")
    (ref,) = parse_references(pkg, "plainpkg")
    assert "title   = {Anonymous technical note, 2011.}" in ref.bibtex
    assert "year    = {2011}" in ref.bibtex


def test_parse_references_missing_file_returns_empty(tmp_path) -> None:
    empty = tmp_path / "nobib"
    (empty / "manuscript").mkdir(parents=True)
    assert parse_references(empty, "nobib") == []


def test_resolve_tokens_coerces_non_string_values(tmp_path) -> None:
    """manuscript_variables.json carries real JSON types, not just strings.

    A numeric token returned straight from `re.sub` raises "expected str
    instance, int found" and took the whole compendium build down until the
    resolver started coercing. Pinned here so it cannot regress.
    """
    pkg = tmp_path / "numeric"
    (pkg / "manuscript").mkdir(parents=True)
    (pkg / "output" / "data").mkdir(parents=True)
    (pkg / "manuscript" / "00_abstract.md").write_text(
        "# Abstract\nRan {{N_TRIALS}} trials at {{RATE}} with flag {{FLAG}} and {{MISSING}}."
    )
    (pkg / "output" / "data" / "manuscript_variables.json").write_text(
        '{"N_TRIALS": 512, "RATE": 0.75, "FLAG": true, "NOTHING": null}'
    )
    abstract = import_package_abstract(pkg)
    assert "512" in abstract and "0.75" in abstract and "True" in abstract
    assert "{{" not in abstract  # unresolved stragglers stripped


def test_import_abstract_prefers_hydrated_output(tmp_path) -> None:
    pkg = tmp_path / "hydrated"
    (pkg / "manuscript").mkdir(parents=True)
    (pkg / "output" / "manuscript").mkdir(parents=True)
    (pkg / "manuscript" / "00_abstract.md").write_text("# Abstract\nSOURCE version.")
    (pkg / "output" / "manuscript" / "00_abstract.md").write_text("# Abstract\nHYDRATED version.")
    assert "HYDRATED" in import_package_abstract(pkg)


def test_import_abstract_absent_returns_empty(tmp_path) -> None:
    pkg = tmp_path / "noabstract"
    (pkg / "manuscript").mkdir(parents=True)
    assert import_package_abstract(pkg) == ""


def test_import_abstract_survives_corrupt_variables(tmp_path) -> None:
    """Unparseable variables JSON must strip tokens, not raise."""
    pkg = tmp_path / "corrupt"
    (pkg / "manuscript").mkdir(parents=True)
    (pkg / "output" / "data").mkdir(parents=True)
    (pkg / "manuscript" / "00_abstract.md").write_text("# Abstract\nValue {{X}} here.")
    (pkg / "output" / "data" / "manuscript_variables.json").write_text("{not json")
    abstract = import_package_abstract(pkg)
    assert "{{" not in abstract and "Value" in abstract


@pytest.mark.skipif(
    not suite_present() and find_spec("bond_coordinator") is None,
    reason="empty-tree discovery still needs the coordinator registry",
)
def test_discover_packages_skips_absent_manuscripts(tmp_path: Path) -> None:
    """Roster entries without a manuscript directory are not emitted."""
    assert discover_packages(tmp_path) == []


def test_brief_line_missing_provider_returns_empty(tmp_path) -> None:
    from bond_manuscript import compendium

    assert compendium._brief_line(tmp_path / "nope", "nope") == ""


def test_latex_to_text_resolves_accents_without_stray_macros() -> None:
    """Braces cannot be stripped blindly from BibTeX fields.

    `Fran{\\c{c}}ois` with braces deleted becomes `Fran\\ccois`, and `\\cc` is an
    undefined control sequence that failed the Beamer build for the entire
    references section. Real fleet entries are pinned here.
    """
    from bond_manuscript.compendium import latex_to_text

    assert latex_to_text(r"Verhulst, Pierre-Fran{\c{c}}ois") == "Verhulst, Pierre-François"
    assert latex_to_text(r"Avi{\v{z}}ienis, Algirdas") == "Avižienis, Algirdas"
    assert latex_to_text(r"Poincar\'e, Henri") == "Poincaré, Henri"
    assert latex_to_text(r"Erd{\H o}s, P\'al") == "Erdős, Pál"
    assert latex_to_text(r"Stra{\ss}e") == "Straße"
    assert latex_to_text(r"{Mersenne Twister}") == "Mersenne Twister"
    assert latex_to_text(r"\texttt{market\_attack}") == "market_attack"


@pytest.mark.skipif(not suite_present(), reason="sibling BOND packages are not present in a standalone checkout")
def test_references_section_emits_no_latex_backslashes() -> None:
    """The rendered references list must be free of raw LaTeX control sequences."""
    from bond_manuscript import compendium

    _, refs = build_references_bib(discover_packages(BOND), BOND)
    section = compendium.build_references_section(refs)
    assert "\\" not in section, [ln for ln in section.splitlines() if "\\" in ln][:5]


def test_variables_found_under_either_convention(tmp_path) -> None:
    """31 packages write output/data/; bond-cli and bond-ops write output/variables/.

    Reading only the majority path stripped every token from those two abstracts,
    so the compendium rendered "**** (**)" instead of the package name.
    """
    for sub in ("data", "variables"):
        pkg = tmp_path / f"pkg_{sub}"
        (pkg / "manuscript").mkdir(parents=True)
        (pkg / "output" / sub).mkdir(parents=True)
        (pkg / "manuscript" / "00_abstract.md").write_text("# Abstract\nDocuments **{{NAME}}**.")
        (pkg / "output" / sub / "manuscript_variables.json").write_text('{"NAME": "bond-ops"}')
        assert "**bond-ops**" in import_package_abstract(pkg)


@pytest.mark.skipif(not suite_present(), reason="sibling BOND packages are not present in a standalone checkout")
def test_no_empty_bold_in_any_imported_abstract() -> None:
    """No real package abstract may import with its tokens stripped to nothing."""
    offenders = []
    for pkg in discover_packages(BOND):
        abstract = import_package_abstract(BOND / pkg.slug)
        if "****" in abstract or "(**)" in abstract:
            offenders.append(pkg.slug)
    assert not offenders, offenders


@pytest.mark.skipif(not suite_present(), reason="sibling BOND packages are not present in a standalone checkout")
def test_imported_abstracts_carry_no_dangling_crossrefs() -> None:
    """Package-local labels that cannot resolve must not survive into the wrapper.

    Section labels are not imported as anchors into the combined document, so
    ``@sec:`` pointers are converted to prose and ``@fig:``/``@eq:``/``@tbl:``/
    ``@lst:`` pointers are dropped. Formalism references (``def``/``prop``/``thm``/
    ``lem``/``cor``) ARE resolvable — the compendium imports each package's
    formalism blocks with their labels — so every one that survives must name a
    label defined in that package's own manuscript.
    """
    import re as _re

    for pkg in discover_packages(BOND):
        abstract = import_package_abstract(BOND / pkg.slug)
        assert "@sec:" not in abstract, pkg.slug
        assert "@fig:" not in abstract and "@tbl:" not in abstract, pkg.slug
        assert "@eq:" not in abstract and "@lst:" not in abstract, pkg.slug
        # Every surviving formalism citation must point at a label the package
        # itself defines (so it resolves in the combined compendium document).
        formal = _re.findall(r"@(def|prop|thm|lem|cor):([\w:-]+)", abstract)
        if not formal:
            continue
        pkg_manuscript = "".join(f.read_text() for f in (BOND / pkg.slug / "manuscript").glob("[0-9][0-9]_*.md"))
        for kind, label in formal:
            assert f"#{kind}:{label}" in pkg_manuscript, f"{pkg.slug}: @{kind}:{label} cited but never defined"


def test_brief_failures_recorded_not_swallowed(tmp_path) -> None:
    """A provider that fails to import must be reported, not silently skipped.

    die_another_day added a scipy dependency the compendium environment lacked.
    A blanket `except Exception: return ""` turned that ModuleNotFoundError into
    a chapter that simply rendered one line shorter, with nothing reported.
    """
    from bond_manuscript import compendium

    pkg = tmp_path / "brokenpkg"
    (pkg / "src" / "brokenpkg").mkdir(parents=True)
    (pkg / "src" / "brokenpkg" / "__init__.py").write_text("")
    (pkg / "src" / "brokenpkg" / "mission.py").write_text("import a_module_that_does_not_exist\n")

    compendium.BRIEF_FAILURES.pop("brokenpkg", None)
    assert compendium._brief_line(pkg, "brokenpkg") == ""
    assert "brokenpkg" in compendium.BRIEF_FAILURES
    compendium.BRIEF_FAILURES.pop("brokenpkg", None)


def test_every_film_chapter_has_a_mission_brief_line() -> None:
    """All 27 film providers must load; a missing brief line means a broken import."""
    missing = [p.name for p in sorted(MANUSCRIPT.glob("03_*.md")) if "Mission **" not in p.read_text()]
    assert not missing, missing


def test_every_chapter_carries_full_manuscript() -> None:
    """The full-content contract: no 03_*/04_* chapter is an abstract-only excerpt.

    Every package chapter must carry the abstract, the substantive authored
    sections, and its sources.  This is what makes the combined PDF a genuine
    compendium of 33 full manuscripts rather than a set of summaries.
    """
    missing = []
    for f in sorted(MANUSCRIPT.glob("0[34]_*.md")):
        text = f.read_text()
        for heading in (
            "## Abstract",
            "## Introduction",
            "## Methodology",
            "## Results",
            "## Conclusion",
            "## Sources",
        ):
            if heading not in text:
                missing.append((f.name, heading))
    assert not missing, missing
    # Each chapter is substantial — far larger than the old ~16-line excerpts.
    small = [f.name for f in MANUSCRIPT.glob("0[34]_*.md") if len(f.read_text().splitlines()) < 60]
    assert not small, small


@pytest.mark.skipif(not suite_present(), reason="sibling BOND packages are not present in a standalone checkout")
def test_full_manuscript_sections_hydrated_and_structure_preserved() -> None:
    """Sections import with tokens resolved and markdown/LaTeX structure intact."""
    from bond_manuscript import compendium

    keys = [r.key for r in parse_references(BOND / "dr_no", "dr_no")]
    drno = compendium.build_package_section(discover_packages(BOND)[0], BOND / "dr_no", keys, 1)
    body = drno.body
    assert "## Methodology" in body
    assert "### 2.1" in body  # subsection headings demoted, kept
    assert "{{" not in body  # tokens resolved / delimiters folded
    assert "$" in body  # LaTeX math carried through
    assert "## Results" in body
    assert "## Sources" in body
    # Figures were wired to the compendium's figure store and name-spaced by slug.
    assert drno.figures, "dr_no should carry figures"
    for _src, dest in drno.figures:
        assert dest.startswith("dr_no_")


def test_no_dangling_fig_labels_or_crossref_attributes_in_chapters() -> None:
    """No package-local pandoc-crossref attributes survive into the chapters."""
    for f in sorted(MANUSCRIPT.glob("0[34]_*.md")):
        text = f.read_text()
        assert "{#fig:" not in text, f.name
        assert "[@fig:" not in text and "[@tbl:" not in text, f.name
        assert "{#tbl:" not in text, f.name


def test_imported_sections_use_backend_safe_math_macros() -> None:
    text = (MANUSCRIPT / "03_24_spectre.md").read_text()
    assert r"\Cindex" not in text
    assert r"\HHI" not in text
    assert r"\Eff" not in text
    assert r"\mathrm{HHI}" in text
    assert "@Brandes2001" not in text
    assert "@brandes2001" in text


@pytest.mark.skipif(not suite_present(), reason="sibling BOND packages are not present in a standalone checkout")
def test_every_package_figure_embeds_resolve_and_copy() -> None:
    """Every source figure embed must resolve and be copied, never caption-only.

    The fleet mixes three path conventions (manuscript-relative, package-root
    ``output/figures/``, package-root ``figures/``).  The generator must not
    silently degrade an existing figure to a prose caption.
    """
    from bond_manuscript import compendium

    img = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
    for pkg in compendium.discover_packages(BOND):
        pdir = BOND / pkg.slug
        embeds: list[str] = []
        for f in (pdir / "manuscript").glob("[0-9][0-9]_*.md"):
            embeds += [m for m in img.findall(f.read_text()) if "{{" not in m]
        if not embeds:
            continue
        sections, figures = compendium.import_package_sections(pdir, pkg.slug)
        assert figures, f"{pkg.slug}: {len(embeds)} embeds but no figure copied"
        assert "Figure (in the package manuscript)" not in sections, pkg.slug
        for _abs, dest in figures:
            assert dest.startswith(pkg.slug + "_"), (pkg.slug, dest)


def test_spectre_figures_carried_into_combined_chapter() -> None:
    text = (MANUSCRIPT / "03_24_spectre.md").read_text()
    assert "output/figures/spectre_network_flow_centralization.png" in text
    assert "output/figures/spectre_brotherhood_cascade.png" in text
    assert "Figure (in the package manuscript)" not in text


def test_import_package_sections_no_sections_returns_empty(tmp_path) -> None:
    """A package with only an abstract (no numbered content sections) yields no
    section body and no figures."""
    from bond_manuscript.compendium import import_package_sections

    pkg = tmp_path / "minimal"
    (pkg / "manuscript").mkdir(parents=True)
    (pkg / "manuscript" / "00_abstract.md").write_text("# Abstract\nOnly an abstract.\n")
    body, figs = import_package_sections(pkg, "minimal")
    assert body == ""
    assert figs == []


def test_import_package_sections_missing_figure_falls_back_to_caption(tmp_path) -> None:
    """A section embedding a figure whose source file is absent must not break
    the chapter — the caption survives as prose, no broken image path."""
    from bond_manuscript.compendium import import_package_sections

    pkg = tmp_path / "brokenfig"
    (pkg / "manuscript").mkdir(parents=True)
    (pkg / "manuscript" / "03_results.md").write_text(
        "# Results\n\n![A missing figure](../output/figures/nope.png){#fig:nope}\n\ntext\n"
    )
    body, figs = import_package_sections(pkg, "brokenfig")
    assert figs == []  # nothing to copy
    assert "nope.png" not in body  # the broken link is gone
    assert "**Figure (in the package manuscript):**" in body  # caption kept
    assert "{#fig:" not in body


def test_build_package_section_no_abstract_placeholder(tmp_path) -> None:
    """A package without an abstract still renders a chapter, and the empty
    abstract becomes an explicit placeholder rather than a blank."""
    from bond_manuscript import compendium

    pkg = tmp_path / "noabstract"
    (pkg / "manuscript").mkdir(parents=True)
    (pkg / "manuscript" / "01_introduction.md").write_text("# Introduction\nSome text with {{TOKEN}} here.\n")
    info = compendium.PackageInfo(
        slug="noabstract", title="No Abstract", year="2026", codename="NONE", kind="film", concepts=()
    )
    chapter = compendium.build_package_section(info, pkg, [], 1)
    assert "ships no abstract" in chapter.body
    assert "## Introduction" in chapter.body
    assert "{{" not in chapter.body  # unresolved token stripped
    assert chapter.figures == ()


def test_duplicate_bib_key_is_reported_and_grouped_once(tmp_path) -> None:
    """A shared citation key must not split a package into repeated headings.

    The merge previously overwrote the earlier package's entry in place, so its
    source_package changed while its dict position did not. Grouping only
    adjacent entries then emitted the same package heading many times.
    """
    from bond_manuscript import (
        PackageInfo,
        ReferenceConflict,
        build_references_section,
        merge_references,
    )

    bodies = {
        "pkg_alpha": "@article{shared,title={Shared A},author={Author A}}\n"
        "@article{alpha,title={Alpha},author={A}}\n",
        "pkg_beta": "@article{shared,title={Shared B},author={Author B}}\n"
        "@article{beta,title={Beta},author={B}}\n",
    }
    for slug, body in bodies.items():
        (tmp_path / slug / "manuscript").mkdir(parents=True)
        (tmp_path / slug / "manuscript" / "references.bib").write_text(body)

    packages = [
        PackageInfo("pkg_alpha", "Alpha", "2026", "A", "film"),
        PackageInfo("pkg_beta", "Beta", "2026", "B", "film"),
    ]
    _bibtext, refs, conflicts = merge_references(packages, tmp_path)

    assert conflicts == [ReferenceConflict(key="shared", kept_package="pkg_beta", dropped_package="pkg_alpha")]
    section = build_references_section(refs)
    assert section.count("## `pkg_alpha`") == 1
    assert section.count("## `pkg_beta`") == 1
    # Both surviving entries land under the winning package's one heading.
    assert section.index("## `pkg_alpha`") < section.index("- **alpha**")
    assert section.index("## `pkg_beta`") < section.index("- **shared**")


def test_nested_brace_title_and_author_are_not_truncated() -> None:
    """BibTeX capitalisation braces must not cut a field at the first inner }."""
    from bond_manuscript import Reference, build_references_section

    ref = Reference(
        "x",
        "@article{x, title = {Tables of {X}-Ray Mass Attenuation}, "
        "author = {Hubbell, {J.} H. and Seltzer, {S.} M.}}",
        "pkg",
    )
    line = build_references_section([ref])
    assert "*Tables of X-Ray Mass Attenuation*" in line
    assert "Hubbell, J. H. and Seltzer, S. M." in line


def test_committed_references_header_matches_generator() -> None:
    """The committed 99_references.md header must match the generator's wording."""
    text = (MANUSCRIPT / "99_references.md").read_text()
    assert "every package's `manuscript/references.bib`" in text
    assert "every package's `docs/manuscript/references.bib`" not in text
    assert text.count("\n## `") == 33


@pytest.mark.skipif(
    not suite_present(),
    reason="sibling BOND packages are not present in a standalone checkout",
)
def test_committed_generated_manuscript_matches_generator(tmp_path: Path) -> None:
    """A fresh build must equal the committed generated sections.

    test_regeneration_is_deterministic only compared two scratch runs to each
    other, so a stale committed artifact (for example an old 99_references.md)
    passed unnoticed. This compares generator output against what is committed.
    """
    project = _scratch_wrapper(tmp_path)
    _regenerate(project)
    generated = project / "docs" / "manuscript"
    for path in sorted(MANUSCRIPT.glob("*.md")):
        if not re.match(r"^(02_|03_|04_|99_)", path.name):
            continue
        assert path.name in {f.name for f in generated.glob("*.md")}, path.name
        assert (generated / path.name).read_text() == path.read_text(), f"{path.name} is stale"
    assert (generated / "references.bib").read_text() == (MANUSCRIPT / "references.bib").read_text()


def test_reference_listing_falls_back_to_editor_and_organization() -> None:
    """Author-less entries keep their responsible party and never render ``— .``."""
    from bond_manuscript import Reference, build_references_section

    refs = [
        Reference(
            "wertz2011",
            "@book{wertz2011, editor = {Wertz, James R.}, "
            "title = {Space Mission Engineering: The New SMAD}}",
            "pkg",
        ),
        Reference("iso8601", "@misc{iso8601, organization = {ISO}, title = {ISO 8601-1:2019}}", "pkg"),
        Reference("anon", "@misc{anon, title = {No Responsible Party}}", "pkg"),
    ]
    section = build_references_section(refs)
    assert "- **wertz2011** — Wertz, James R. *Space Mission Engineering: The New SMAD*." in section
    assert "- **iso8601** — ISO. *ISO 8601-1:2019*." in section
    assert "- **anon** — *No Responsible Party*." in section
    assert "— . *" not in section
    assert ".." not in section


def test_import_package_sections_strips_package_relative_links(tmp_path: Path) -> None:
    """Package-local file links must not dangle in the wrapper; text survives."""
    from bond_manuscript.compendium import import_package_sections

    pkg = tmp_path / "linked"
    (pkg / "manuscript").mkdir(parents=True)
    (pkg / "manuscript" / "01_introduction.md").write_text(
        "# Introduction\n\n"
        "See [the source](../../src/linked/module.py) and [the counts](../_generated/COUNTS.md).\n\n"
        "External [reference](https://example.org/x) and anchor [section](#intro) stay usable.\n"
    )
    body, _figures = import_package_sections(pkg, "linked")
    assert "../../src/linked/module.py" not in body
    assert "../_generated/COUNTS.md" not in body
    assert "the source" in body and "the counts" in body
    assert "https://example.org/x" in body
    assert "[section](#intro)" not in body
    assert "section" in body


def test_failed_generation_leaves_committed_chapters_intact(tmp_path: Path) -> None:
    """A mid-build exception must not delete or alter the published manuscript."""
    project = _scratch_wrapper(tmp_path)
    manuscript = project / "docs" / "manuscript"
    manuscript.mkdir(parents=True)
    seeded = {
        "00_abstract.md": "# Abstract\nHand-authored.\n",
        "02_suite_architecture.md": "# Architecture\nold build\n",
        "03_03_goldfinger.md": "# Goldfinger\nold chapter\n",
        "99_references.md": "# References\nold list\n",
        "references.bib": "@misc{old, title={Old}}\n",
    }
    for name, text in seeded.items():
        (manuscript / name).write_text(text)

    suite = tmp_path / "suite"
    ok = suite / "goldfinger" / "manuscript"
    ok.mkdir(parents=True)
    (ok / "00_abstract.md").write_text("# Abstract\nGoldfinger abstract.\n")
    (ok / "01_introduction.md").write_text("# Introduction\n\n" + "Sentence.\n" * 12)
    broken = suite / "thunderball" / "manuscript"
    broken.mkdir(parents=True)
    (broken / "00_abstract.md").write_text("# Abstract\nThunderball abstract.\n")
    (broken / "01_introduction.md").mkdir()  # reading this as a file raises

    result = subprocess.run(
        [
            sys.executable,
            str(project / "scripts" / "generate_compendium.py"),
            "--bond-root",
            str(suite),
        ],
        capture_output=True,
        text=True,
        cwd=project,
        stdin=subprocess.DEVNULL,
        check=False,
    )
    assert result.returncode != 0
    for name, text in seeded.items():
        assert (manuscript / name).read_text() == text, name


def test_architecture_without_gate_evidence_reports_only_the_supplied_roster(tmp_path: Path) -> None:
    from bond_manuscript import PackageInfo, build_architecture_section

    packages = [
        PackageInfo("film", "Sample film", "2000", "SAMPLE", "film", concepts=("timing",)),
        PackageInfo("ops", "Sample operations", "2026", "OPS", "infra", phenomena="quality gates"),
    ]

    section = build_architecture_section(packages, tmp_path)

    assert "PROJECT BOND is a 2-package fleet" in section
    assert "| Films | 1 standalone packages" in section
    assert "plus 1 mission-" in section
    assert "| 1 | `film` — Sample film | SAMPLE |" in section
    assert "| 2 | `ops` — Sample operations | OPS |" in section
    assert "Aggregate quality gate and coverage evidence" not in section
    assert "Gate outcome" not in section


def test_imported_chapter_resolves_figures_tokens_and_citations(tmp_path: Path) -> None:
    from matplotlib.image import imsave

    from bond_manuscript import PackageInfo, build_package_section

    manuscript = tmp_path / "manuscript"
    manuscript.mkdir()
    artifacts = tmp_path / "output" / "data"
    artifacts.mkdir(parents=True)
    (artifacts / "manuscript_variables.json").write_text('{"COUNT": 2}', encoding="utf-8")
    image = manuscript / "chart.png"
    imsave(image, [[0.0, 1.0], [1.0, 0.0]])
    (manuscript / "00_abstract.md").write_text(
        "# Abstract\nRun {{COUNT}} trials. See [@sec:results].\n", encoding="utf-8"
    )
    (manuscript / "02_results.md").write_text(
        "# Results {#sec:results}\n\n"
        "Two outcomes [@SOURCE]. An unavailable value: {{MISSING}}. "
        "The protocol accepts `{{RESULT_*}}` and the delimiters `{{` and `}}`.\n\n"
        "![Trial plot](chart.png){#fig:trial}\n\n![](absent.png)\n",
        encoding="utf-8",
    )
    package = PackageInfo("sample", "Sample", "2026", "SAMPLE", "infra", phenomena="trial analysis")

    chapter = build_package_section(package, tmp_path, ["source"], 1)

    assert "Run 2 trials. See the results section." in chapter.body
    assert "trial analysis" in chapter.body
    assert "## Results — SAMPLE:" in chapter.body
    assert "Two outcomes [@source]" in chapter.body
    assert "`{RESULT_*}` and the delimiters `{` and `}`" in chapter.body
    assert "![Trial plot](output/figures/sample_chart.png)" in chapter.body
    assert "absent.png" not in chapter.body
    assert "{{MISSING}}" not in chapter.body
    assert "{#fig:trial}" not in chapter.body
    assert chapter.figures == ((image.resolve(), "sample_chart.png"),)


def test_section_import_recovers_codename_when_metadata_is_unavailable(tmp_path: Path) -> None:
    from bond_manuscript import import_package_sections

    manuscript = tmp_path / "manuscript"
    manuscript.mkdir()
    artifacts = tmp_path / "output" / "data"
    artifacts.mkdir(parents=True)
    (artifacts / "manuscript_variables.json").write_text("{broken", encoding="utf-8")
    (manuscript / "01_introduction.md").write_text(
        "# Sample mission — FIELD UNIT\n\nFirst section.\n", encoding="utf-8"
    )
    (manuscript / "02_results.md").write_text(
        "# Results\n\nA missing value: {{VALUE}}.\n", encoding="utf-8"
    )

    body, figures = import_package_sections(tmp_path, "sample")

    assert body.startswith("## Sample mission — FIELD UNIT")
    assert "## Results — FIELD UNIT:" in body
    assert "{{VALUE}}" not in body
    assert figures == []


def test_reference_listing_imports_quoted_and_unbraced_fields(tmp_path: Path) -> None:
    from bond_manuscript import build_references_section

    manuscript = tmp_path / "manuscript"
    manuscript.mkdir()
    (manuscript / "references.bib").write_text(
        '@comment{ignored, title = {Not a source}}\n'
        '@misc{Archive, title = "Field Notes", organization = Laboratory}\n',
        encoding="utf-8",
    )

    references = parse_references(tmp_path, "sample")
    section = build_references_section(references)

    assert [reference.key for reference in references] == ["archive"]
    assert "## `sample`" in section
    assert "- **archive** — Laboratory. *Field Notes*." in section
    assert "Not a source" not in section
