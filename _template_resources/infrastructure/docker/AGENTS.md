## infrastructure/docker/ — Containerization

### Scope

Reference-only mirror of the template's container build and compose
configuration, vendored under `_template_resources/`. Do not invoke Compose in
place here; its build context (`../../`, i.e. `_template_resources/`) lacks
`pyproject.toml` and `uv.lock`, and the Dockerfile's `COPY pyproject.toml
uv.lock ./` inputs are only present after materialization into a project root.
See `README.md` for the canonical layout, COPY inputs, and bond's sibling
`bond-coordinator` / `bond-utilities` prerequisites.

### Files

| File | Purpose |
| --- | --- |
| `Dockerfile` | Container build definition (canonical layout only) |
| `docker-compose.yml` | Multi-service orchestration (canonical layout only) |

### See also

- [`README.md`](README.md) — build-context prerequisites and materialization
