# Getting started — bond

Python >= 3.11 with the dependencies declared in `pyproject.toml` (numpy, matplotlib, pyyaml, defusedxml, scipy, and the BOND suite packages). CI installs them with `uv pip install --system` and runs `pytest tests/ -q` and `ruff check src scripts tests`.

## Repository layout

- `docs/` — documentation, guides, manuscript, API notes, release notes
- `tests/` — test suite
- `.github/workflows/` — continuous integration
- stack manifest: `pyproject.toml`

## First checks

```bash
pytest tests/ -q
python scripts/check_versioning.py --root .
python scripts/render_manuscript.py --root . --validate-only
```

See [../verification.md](../verification.md) for what each command proves and
[../repository-standard.md](../repository-standard.md) for the standard.
