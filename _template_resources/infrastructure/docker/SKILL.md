---
name: infrastructure-docker
description: Reference-only mirror of the template container build and compose assets. Use when checking the canonical Docker layout or understanding why the vendored Compose context cannot build in place.
---

# Skill Descriptor — infrastructure/docker

## Module Overview

Vendored, reference-only copy of the template's containerization assets. The
canonical maintained versions live in the template repository's
`infrastructure/docker/`.

## Capabilities

- **Docker container build**: `Dockerfile` documents the canonical build inputs
  (`pyproject.toml`, `uv.lock`, project sources)
- **Multi-service orchestration**: `docker-compose.yml` documents the canonical
  dev and optional Ollama services

## Use Cases

1. **Reference**: inspect the expected container layout and COPY inputs
2. **Materialization**: copy `infrastructure/` into a project root that has
   `pyproject.toml` and `uv.lock` before running Compose

## Integration Points

- Not wired into the default Python pipeline stages
- [`README.md`](README.md) records the build-context prerequisites, the
  reference-only status of this `_template_resources/` copy, and bond's sibling
  `bond-coordinator` / `bond-utilities` path dependencies

## See Also

- [`README.md`](README.md)
- [`infrastructure/docker/Dockerfile`](Dockerfile)
- [`infrastructure/docker/docker-compose.yml`](docker-compose.yml)
