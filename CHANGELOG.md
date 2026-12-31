# Changelog

All notable changes to `bond` are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed

- Document that the vendored Compose/Docker assets under
  `_template_resources/infrastructure/docker/` are reference-only, record the
  `pyproject.toml`/`uv.lock` COPY inputs and materialization layout, and list
  bond's sibling `bond-coordinator`/`bond-utilities` build-context prerequisites.
- Standalone tests skip checks that require sibling manuscripts or an
  unavailable coordinator registry. The full suite retains its fleet checks.
- The README gives the test command, and both manuscript guides link to the
  repository's syntax guide.
- The standalone lint check covers script imports while preserving numbered
  pipeline filenames and the manifest reader's validation errors.

## [1.0.0] - 2026-12-26

### Added

- Docxology public-repository standard surfaces: `docs/`, `docs/manuscript/`,
  `docs/api/`, `docs/guides/`, verification notes, citation metadata, tests/CI
  baseline, and version alignment.
