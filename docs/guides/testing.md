# Testing — bond

## Main test command

```bash
pytest tests/ -q
```

`pytest tests/ -q` runs the compendium tests (`test_compendium.py`, `test_gate_manifest.py`, `test_audit_20261224.py`); CI mirrors this command and adds `ruff check src scripts tests`.

## Additional repository gates

```bash
ruff check src scripts tests
```


## Repository-standard test

`tests/test_repository_standard.py` reads real tracked files and verifies the
required standard surfaces, manuscript section contract (no unresolved
placeholders), version consistency across manifests/citation/changelog, and
README/CI/docs presence. Run it with:

```bash
python -m pytest --noconftest tests/test_repository_standard.py -q
```

CI in `.github/workflows/` invokes this test in a `compliance` job alongside
version, manuscript, and API-doc checks.
