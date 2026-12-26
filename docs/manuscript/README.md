# docs/manuscript/ — the PROJECT BOND compendium

The wrapper manuscript for the 33-package BOND suite: three hand-authored
sections framing 35 generated sections (1 architecture chapter, 27 film
chapters, 6 infrastructure chapters, 1 references chapter) and a unified
bibliography.

## Structure

| Section | Origin |
| --- | --- |
| `00_abstract.md` | hand-authored — what the suite is, with injected counts |
| `01_introduction.md` | hand-authored — the two layers, the quality bar, the reader's guide |
| `02_suite_architecture.md` | generated — layer table, roster, measured gate |
| `03_01_…` … `03_27_…` | generated — one chapter per Bond film, in canon order |
| `04_01_…` … `04_06_…` | generated — one chapter per infrastructure package |
| `90_closing.md` | hand-authored — synthesis across the fleet |
| `99_references.md` | generated — the unified bibliography, by source package |

Each generated package chapter carries the package's title and mission codename,
its concepts, its abstract imported from its own manuscript, and its citation
keys against the merged `references.bib`.

Support files: `references.bib` (generated), `config.yaml` (paper metadata),
`preamble.md` (LaTeX), `config.yaml.example`, `layer_contract.yaml`.

Two trees here are **not** maintained source: `output/manuscript/` (tokens
hydrated by `scripts/z_generate_manuscript_variables.py`) is generated output,
and `../../_template_resources/` is the pinned renderer/fixture material kept
for standalone checkouts.

## Sections

| File | Section |
| --- | --- |
| [00_abstract.md](00_abstract.md) | Abstract |
| [01_introduction.md](01_introduction.md) | Introduction |
| [02_suite_architecture.md](02_suite_architecture.md) | Suite Architecture |
| [03_01_dr_no.md](03_01_dr_no.md) | Dr. No (1962) — CRAB KEY |
| [03_02_from_russia_with_love.md](03_02_from_russia_with_love.md) | From Russia with Love (1963) — LEKTOR |
| [03_03_goldfinger.md](03_03_goldfinger.md) | Goldfinger (1964) — GRAND SLAM |
| [03_04_thunderball.md](03_04_thunderball.md) | Thunderball (1965) — THUNDERBALL |
| [03_05_you_only_live_twice.md](03_05_you_only_live_twice.md) | You Only Live Twice (1967) — BIRD ONE |
| [03_06_on_her_majestys_secret_service.md](03_06_on_her_majestys_secret_service.md) | On Her Majesty's Secret Service (1969) — BEDLAM |
| [03_07_diamonds_are_forever.md](03_07_diamonds_are_forever.md) | Diamonds Are Forever (1971) — DIAMOND NET |
| [03_08_live_and_let_die.md](03_08_live_and_let_die.md) | Live and Let Die (1973) — SAN MONIQUE |
| [03_09_the_man_with_the_golden_gun.md](03_09_the_man_with_the_golden_gun.md) | The Man with the Golden Gun (1974) — SOLEX |
| [03_10_the_spy_who_loved_me.md](03_10_the_spy_who_loved_me.md) | The Spy Who Loved Me (1977) — LIPARUS |
| [03_11_moonraker.md](03_11_moonraker.md) | Moonraker (1979) — MOONRAKER |
| [03_12_for_your_eyes_only.md](03_12_for_your_eyes_only.md) | For Your Eyes Only (1981) — ATAC |
| [03_13_octopussy.md](03_13_octopussy.md) | Octopussy (1983) — FABERGE |
| [03_14_a_view_to_a_kill.md](03_14_a_view_to_a_kill.md) | A View to a Kill (1985) — MAIN STRIKE |
| [03_15_the_living_daylights.md](03_15_the_living_daylights.md) | The Living Daylights (1987) — LIVING DAYLIGHTS |
| [03_16_licence_to_kill.md](03_16_licence_to_kill.md) | Licence to Kill (1989) — WAVEKREST |
| [03_17_goldeneye.md](03_17_goldeneye.md) | GoldenEye (1995) — ARKANGEL |
| [03_18_tomorrow_never_dies.md](03_18_tomorrow_never_dies.md) | Tomorrow Never Dies (1997) — CARVER |
| [03_19_the_world_is_not_enough.md](03_19_the_world_is_not_enough.md) | The World Is Not Enough (1999) — ELEKTRA |
| [03_20_die_another_day.md](03_20_die_another_day.md) | Die Another Day (2002) — ICARUS |
| [03_21_casino_royale_2006.md](03_21_casino_royale_2006.md) | Casino Royale (2006) — LE CHIFFRE |
| [03_22_quantum_of_solace.md](03_22_quantum_of_solace.md) | Quantum of Solace (2008) — QUANTUM |
| [03_23_skyfall.md](03_23_skyfall.md) | Skyfall (2012) — SKYFALL |
| [03_24_spectre.md](03_24_spectre.md) | Spectre (2015) — NINE EYES |
| [03_25_no_time_to_die.md](03_25_no_time_to_die.md) | No Time to Die (2021) — HERACLES |
| [03_26_casino_royale_1967.md](03_26_casino_royale_1967.md) | Casino Royale (1967) — FIVE BONDS |
| [03_27_never_say_never_again.md](03_27_never_say_never_again.md) | Never Say Never Again (1983) — REPLAY |
| [04_01_bond-utilities.md](04_01_bond-utilities.md) | Bond Utilities — Q-BRANCH |
| [04_02_bond-api.md](04_02_bond-api.md) | Bond API — THE PROTOCOL |
| [04_03_bond-coordinator.md](04_03_bond-coordinator.md) | Bond Coordinator — MISSION CONTROL |
| [04_04_bond-orchestrator.md](04_04_bond-orchestrator.md) | Bond Orchestrator — DAG 00 |
| [04_05_bond-cli.md](04_05_bond-cli.md) | Bond CLI — THE FRONT DOOR |
| [04_06_bond-ops.md](04_06_bond-ops.md) | Bond Operations — QUARTERMASTER |
| [90_closing.md](90_closing.md) | Closing |
| [99_references.md](99_references.md) | References |

## Build

```bash
cd projects/working/bond/bond-manuscript
uv run python scripts/generate_compendium.py                # chapters + unified bib
uv run python scripts/z_generate_manuscript_variables.py    # tokens -> output/manuscript/

# from the template repository root
uv run python scripts/pipeline/stage_03_render.py --project working/bond/bond-manuscript
```

Output: `output/pdf/bond-manuscript_combined.pdf`, per-section HTML under
`output/web/`, per-section Beamer decks under `output/slides/`.

## Before you edit

The 35 generated sections and `references.bib` are rewritten on every build. A
correction to a film belongs in that film's package, not here.
[`AGENTS.md`](AGENTS.md) has the full table of what is editable and where each
kind of fix belongs; [`SYNTAX.md`](SYNTAX.md) covers tokens, citations, and the
cross-reference constraint.

## Render

Prerequisites: Python 3.11+ with `uv`; Pandoc 3.x and XeLaTeX for the PDF.

```bash
cd projects/working/bond/bond-manuscript
uv run python scripts/generate_compendium.py
uv run python scripts/z_generate_manuscript_variables.py
uv run python scripts/pipeline/stage_03_render.py --project working/bond/bond-manuscript
```

Output: `output/pdf/bond-manuscript_combined.pdf`, with per-section HTML under
`output/web/` and per-section Beamer decks under `output/slides/`.

## See also

- [`../README.md`](../README.md) — what the compendium is
- [Package maintenance](../package-maintenance.md) — dependency provenance and citation records
- repository manuscript semantics (referenced guide `docs/guides/manuscript-semantics.md` not present in repo — needs owner input)

## Repository-standard render path

`docs/manuscript/config.yaml` lists the canonical ordered section `files` for the docxology public-repository standard. Validate and render an offline Markdown/HTML edition with `python scripts/render_manuscript.py --root . --validate-only` and `python scripts/render_manuscript.py --root . --formats md,html`; rendered output and `render_manifest.json` go to `output/manuscript/` and are regenerable.
The wrapper manuscript imports one chapter per BOND package; its top-level sources contain `{{TOKEN}}` markers hydrated by `scripts/z_generate_manuscript_variables.py`. `config.yaml` lists the token-free hydrated sections in `docs/manuscript/resolved/` for the standard renderer; use `python scripts/render_manuscript.py --root . --formats md,html` for an offline render.

