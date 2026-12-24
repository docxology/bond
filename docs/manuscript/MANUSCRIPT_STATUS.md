# Manuscript Status

- **Project:** bond
- **Manuscript title:** PROJECT BOND — The Special-Agent Operations Compendium
- **Location:** `docs/manuscript/` (canonical source, written by `scripts/generate_compendium.py`). The template pipeline hydrates tokens into `output/manuscript/`; that tree, and the pinned renderer under `_template_resources/`, are generated/fixture material, never hand-edited.
- **Type:** Active publication-target manuscript (38 section files)
- **Status file purpose:** Tracks publication-readiness of the manuscript content in this directory.
- **Current revision:** the commit that last regenerated this directory — read its SHA with `git log -1 -- docs/manuscript/MANUSCRIPT_STATUS.md` (a literal SHA here goes stale as soon as it is committed).
- **Publication decision / evidence boundary:** `config.yaml` `publication:` is the record of record: concept DOI `10.5281/zenodo.21843592` (`doi_status: published`), version DOI `10.5281/zenodo.21843802`, version record and repository. The release/tag narrative lives in the root `README.md`. No other venue or DOI is claimed.
