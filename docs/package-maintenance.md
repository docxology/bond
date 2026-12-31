# Maintain the bond-manuscript package

The distribution at this revision is `bond-manuscript` 1.0.0, with
Python compatibility `>=3.11`. This checkout selects Python 3.15 in [`.python-version`](../.python-version).
[Project metadata](../pyproject.toml) declares the package and compatibility.
[The lockfile](../uv.lock) records resolved dependency versions and sources.

## Dependency provenance

- `bond-coordinator` resolves to a sibling checkout at `../bond-coordinator`. The
  lockfile records the relative path. A different checkout at that
  path can supply different source bytes.
- `bond-utilities` resolves to a sibling checkout at `../bond-utilities`. The
  lockfile records the relative path. A different checkout at that
  path can supply different source bytes.
- `bond-api` resolves through the coordinator's vendored copy at
  `../bond-coordinator/vendor/bond-api`.

## Container build context

The Docker assets under
[`_template_resources/infrastructure/docker/`](../_template_resources/infrastructure/docker/README.md)
are a reference-only mirror of the template's canonical
`infrastructure/docker/` directory. The Compose build context (`../../`) and the
Dockerfile's `COPY pyproject.toml uv.lock ./` layer assume a materialized
project root that contains `pyproject.toml`, `uv.lock`, and the project
sources. From the mirror location, `../../` is `_template_resources/`, which
has no `pyproject.toml` or `uv.lock`, so Compose cannot build in place.

For bond, both sibling path checkouts (`../bond-coordinator` and
`../bond-utilities`, including `../bond-coordinator/vendor/bond-api`) must also
be present in the build context at the paths `uv.lock` records; a bond-root
build context alone is not sufficient. See the
[Docker prerequisites](../_template_resources/infrastructure/docker/README.md)
for the canonical layout, COPY inputs, and materialization requirements.

## Citation and release records

The repository records package metadata in:

- [Citation metadata](../CITATION.cff)
- [CodeMeta](../codemeta.json)
- [Zenodo metadata](../.zenodo.json)

Version 1.0.0 has a [GitHub release](https://github.com/docxology/bond/releases/tag/v1.0.0)
and a [versioned Zenodo record](https://doi.org/10.5281/zenodo.21843802).
The [concept DOI](https://doi.org/10.5281/zenodo.21843592) identifies the
series. Use the versioned record when comparing the deposited files.

For a documentation review, run `git diff --check` and verify the relative
links added by the change against the tracked checkout. These checks
provide evidence about the documentation and package records.
