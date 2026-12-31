## `infrastructure/docker/`

Docker assets for running the template in a container. In this repository the
directory is a **reference-only mirror** under `_template_resources/`, not the
canonical template location. Read the build-context prerequisites below before
copying or invoking it.

### Canonical layout and required build context

The checked-in `docker-compose.yml` and `Dockerfile` assume the canonical
template layout: the Compose file lives at
`<project-root>/infrastructure/docker/docker-compose.yml`. Relative to that
directory:

- `build.context: ../../` resolves to `<project-root>`.
- `build.dockerfile: infrastructure/docker/Dockerfile` resolves to the
  Dockerfile inside that context.
- The bind mount `../../:/home/research/template` mounts `<project-root>` at the
  image workspace.

The Dockerfile reads these inputs from the build context:

| Dockerfile instruction | Source | Required at build-context root |
| --- | --- | --- |
| `COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/` | image stage | no context file |
| `COPY pyproject.toml uv.lock ./` | build context | `pyproject.toml`, `uv.lock` |
| `COPY . .` | build context | project sources |

Both `uv sync --frozen --no-dev` and `uv sync --frozen` resolve the copied
`pyproject.toml` and `uv.lock` from `/home/research/template`, so those files
must exist at the build-context root and must be resolvable inside the build
context. Any local path dependency recorded in `uv.lock` (for example
`../<sibling>`) must also be visible inside the build context; otherwise
`uv sync --frozen` fails even when `pyproject.toml` and `uv.lock` are present.

### Why this mirror is reference-only in this repository

`_template_resources/infrastructure/docker/` is not at the canonical
`infrastructure/docker/` depth. Resolved from the mirror location:

- `build.context: ../../` is `_template_resources/`, which has **no**
  `pyproject.toml`, `uv.lock`, or project source tree. The
  `COPY pyproject.toml uv.lock ./` layer and both `uv sync --frozen` steps
  cannot succeed.
- The bind mount mounts `_template_resources/` over `/home/research/template`
  instead of a project checkout.

Do not run `docker compose -f _template_resources/infrastructure/docker/docker-compose.yml`
in place. The copy inputs are consistent only after materialization into a
project-root layout.

### Materialization

For a normal template-derived project, materialize the bundled infrastructure
at the project root (or use the canonical template repository's
`infrastructure/docker/`), so the layout is:

```text
<project-root>/
  pyproject.toml
  uv.lock
  infrastructure/docker/docker-compose.yml
  infrastructure/docker/Dockerfile
```

Then run Compose from `<project-root>`:

```bash
docker compose -f infrastructure/docker/docker-compose.yml --profile dev up -d --build
```

### Prerequisites for bond itself

`bond-manuscript` adds local path dependencies that are outside the repository:
`pyproject.toml` (`[tool.uv.sources]`) and `uv.lock` resolve
`bond-coordinator` from `../bond-coordinator` (which vendors `bond-api` at
`../bond-coordinator/vendor/bond-api`) and `bond-utilities` from
`../bond-utilities`. Pointing the build context at the bond repository root
alone still leaves both sibling checkouts outside the context, so the stock
Dockerfile cannot complete `uv sync --frozen` from a standalone bond clone.

Building bond in a container therefore requires materializing a complete suite
build context in which `bond`, `bond-coordinator`, and `bond-utilities` are
siblings at the paths `uv.lock` records, and adapting the Dockerfile's build
context and `WORKDIR` to that layout. Alternatively, prepare the locked Python
environment on the host using the suite checkout; see
[`docs/package-maintenance.md`](../../../docs/package-maintenance.md).

### Canonical template references

The upstream template repository owns the maintained Docker assets and its
`docs/operational/docker.md` / `docs/CLOUD_DEPLOY.md` guides. The mirror's
`AGENTS.md` and `SKILL.md` keep only local scope notes.
