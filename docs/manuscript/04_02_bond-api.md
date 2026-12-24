# Bond API — THE PROTOCOL

*infra package · package codename THE PROTOCOL*.

## Concepts — THE PROTOCOL: domain and operational focus

The frozen MissionProvider protocol, registry, discovery, serialization

## Abstract — THE PROTOCOL: mission summary

(codename **) is the frozen mission protocol contract for the BOND film suite — Layer 1 of the suite. It defines frozen dataclasses and a -method provider contract that film packages must implement. The package ships the machinery every coordinator needs: deterministic JSON round-trip serialization for supported protocol records, a gadget registry and a mission/package registry for discovered providers, slug-based film discovery on `sys.path`, and capability helpers layered on the frozen surface — soft brief validation, plan-step schema checks, provenance hashing, and debrief normalization. The bundled reference film exercises the full lifecycle. The manuscript configuration declares a suite count of film packages. The serializer supports protocol records and JSON-compatible composites, using reserved key `` for type tags. Process-local gadget payloads such as callables fall outside that wire format. The package test configuration measures branch coverage and enforces a % coverage floor on `src/`. This is version of the contract.

## Introduction — THE PROTOCOL: mission framing, the operational problem, and how to read this chapter

The BOND suite is a family of packages that cooperate to run missions:
 lifecycle stages — —
carry a mission from declaration to debrief. For that cooperation to be
possible, every participant must agree on the shape of the artifacts that
cross its boundaries: what a mission brief contains, what a recon report
looks like, what an outcome must prove about itself.

BOND-API exists to make that agreement explicit and durable. It is *the
protocol*: the single contract every film package implements and every
coordinator consumes. Freezing it first — before any of the film packages
are written — means the films are coded against a stable, tested surface
rather than a moving one.

### What this package provides

- **The protocol** (`src/bond_api/protocol.py`): the frozen dataclasses and
 the runtime-checkable `MissionProvider` contract.
- **Discovery** (`src/bond_api/discovery.py`): find film packages on
 `sys.path` by slug convention — a top-level module named by its slug
 exposing `mission.MissionProvider`.
- **Registries** (`src/bond_api/registry.py`): `GadgetRegistry` for
 film-provided gadgets and `MissionRegistry` for discovered providers.
- **Serialization** (`src/bond_api/serialization.py`): deterministic JSON
 round-trips of every protocol object — no pickling.
- **The reference film** (`films//mission.py`): a real, deterministic
 provider that exercises the full lifecycle and demonstrates the contract.

### Reader's guide

Chapter 2 defines the protocol and the discovery/serialization conventions.
Chapter 3 reports conformance evidence from the test suite. Chapters 5–6
document the environment and reproducibility contract. Chapter 8 is the
honest counterweight: the deliberately permissive boundaries, the wire-format
strictness now enforced, and the places where the evidence is bounded.

## Methodology — THE PROTOCOL: the analytical models and algorithms that drive the mission

### The mission lifecycle

The provider contract declares a -stage flow.
`brief` takes no argument beyond the provider instance. The table lists
the declared inputs and outputs for each stage.

| Stage | Input | Output |
|---|---|---|
| `brief` | — | `MissionBrief` |
| `recon` | `ReconRequest` | `ReconReport` |
| `plan` | `MissionBrief` | `MissionPlan` |
| `execute` | `MissionPlan` | `MissionOutcome` |
| `debrief` | `MissionOutcome` | `Debrief` |

: Inputs and outputs of the provider lifecycle.

`run_mission(provider, request)` invokes the stages in this order and
returns the final `Debrief`. The caller supplies the `ReconRequest`.
The helper calls `recon(request)` and discards its return value, then
passes the original brief to `plan(brief)`. A caller that needs the
report can call the stages directly and retain that result.
Deterministic behavior is a provider requirement. The structural check
does not verify that behavior or prevent a provider from retaining state.

### Frozen dataclasses

The protocol records are frozen dataclasses with field-based equality.
Fields cannot be reassigned through the normal dataclass interface.
Contained values can still be mutable. A dictionary payload, for example,
makes its enclosing record unhashable.

Constructors check their declared invariants and raise `ValueError` on
violations. `MissionBrief` requires nonblank `film` and `codename` strings,
a nonempty tuple of nonblank objective strings, and tuples of the declared
asset and constraint types. `Provenance` requires nonblank
`package_version` and `input_hash` strings, a nonnegative non-boolean
integer `seed`, and a finite nonnegative non-boolean number for
`wall_time_s`. `Asset.payload` is opaque at construction. Its contents
are checked by the serializer if the record is encoded.

### The provider contract

`MissionProvider` is a `typing.Protocol` marked `@runtime_checkable`.
Discovery instantiates the provider class exposed as
`<slug>.mission.MissionProvider`. It fills a missing or empty `film` with
the slug before checking the required members with `isinstance`, and
rejects a declared identity that differs from the slug. The runtime check
does not validate call signatures or return values.

### Discovery

`load_provider(slug, search_paths=...)` imports `<slug>.mission` using
Python's import mechanism and the given search paths.
`discover(slugs=..., search_paths=...)` accepts an explicit slug list or
autodetects candidates from top-level directories containing `mission.py`.
The manuscript configuration declares a suite count of;
discovery returns the providers found in the current environment.

#### Failure semantics

Explicit search paths must be existing directories. When callers omit
`search_paths`, discovery filters `sys.path` to nonempty entries that are
directories. Per-slug failures are handled separately.

| Situation | `load_provider` (single film) | `discover` (bulk) |
|---|---|---|
| An explicit search path is not an existing directory | `DiscoveryError` | `DiscoveryError` before loading |
| Slug fails module-name validation | `DiscoveryError` | slug skipped |
| Import raises an exception (including `ImportError`), provider export is missing or is not a class, or constructor raises | `DiscoveryError` | slug skipped |
| Missing provider identity cannot be set | `DiscoveryError` when setting it raises `AttributeError` | slug skipped |
| Provider fails the structural protocol check | `DiscoveryError` | slug skipped |
| Provider declares a film different from its slug | `DiscoveryError` (identity mismatch) | slug skipped |
| Listing an existing directory raises `OSError` | no listing step | autodetection skips that entry |

Bulk discovery catches `DiscoveryError` from each individual load. Explicit
search paths are placed ahead of the rest of `sys.path` in the order supplied,
and the loader restores the original `sys.path` in a `finally` block after
success or failure. The cases are exercised in `tests/test_discovery.py`.

### Serialization

`to_json` and `from_json` handle exact protocol record types and supported
composites. Records, tuples, and lists use type tags under the reserved
key ``, preserving that type information when
decoded. Ordinary payload dictionaries use string keys and cannot use
the reserved key. The encoder raises `SerializationError` for unsupported
values, including non-finite floats and other dataclass types. Output is
key-sorted with fixed indentation. Decode also checks the tag and
constructs records through their field validation.

### Registries

`GadgetRegistry` maps film slugs to named opaque values, including
process-local callables. A second registration merges the named values,
replacing those with matching names. `MissionRegistry` registers provider
objects by their nonblank `film` value and can consume the mapping
returned by `discover` through `register_all`. It does not perform
discovery itself. Looking up a missing key in either registry raises
`KeyError`.

### Capability helpers

The frozen contract is deliberately minimal; capability helpers layer
reusable semantics on top of it without changing a single field or flow
(`src/bond_api/capabilities.py`):

- **Soft brief validation** — `brief_issues` returns a tuple of advisory
 issues. `validate_brief` packages the brief and issues in a `BriefReport`.
 The report is a capability-layer type outside the protocol serializer.
- **Plan-step schema checks** — `plan_schema_issues` reports duplicate names,
 non-string or blank parameter keys, unsupported parameter values, and a
 mismatch with an optional exact step-name sequence. It returns issues as
 a tuple. `require_plan_schema` raises `ValueError` for reported issues
 and returns `None` on success.
- **Provenance fingerprints** — `fingerprint` accepts values supported by
 the protocol serializer and returns a digest string. Unsupported inputs
 raise `SerializationError`. `hash_provenance` fingerprints the four fields of a provenance record.
 `derive_provenance` builds a `Provenance` record from the supplied
 version, seed and timing, with an input digest derived from the ordered
 inputs. Checking that digest requires retaining or reconstructing those
 inputs in the same order.
- **Debrief normalization** — `normalize_lessons` returns a tuple with
 whitespace stripped, empty values removed, and first occurrences
 retained. `normalize_debrief` raises `ValueError` if the outcome is not a
 `MissionOutcome`. Otherwise it returns a new `Debrief` using the same
 outcome and normalized lessons. Protocol records returned by helpers
 can be encoded when their contents are supported.

The [recorded conformance run](https://github.com/docxology/bond-api/blob/1afb6c103526b58d074df4d2dc10fec6dca4d3ea/docs/runbook.md#recorded-conformance-run)
includes the bundled reference provider and the package fixtures covering
these interfaces. That run supplies evidence for the tested package and
fixture on its recorded source and environment.

## Results — THE PROTOCOL: measured outcomes, headline numbers, and what they establish

### Protocol surface

The frozen surface consists of dataclasses —
 — and the -stage
provider flow. The surface is verified by
`protocol_surface` and pinned by `tests/test_protocol.py`, so any accidental
addition or removal of a contract type fails the suite.

### Conformance evidence

Run the conformance suite and write a machine-readable coverage report from
the repository root:

```sh
uv run --extra dev pytest tests/ --cov=src --cov-branch \
 --cov-fail-under= --cov-report=json:coverage.json
```

`pyproject.toml` defines `src/` as the coverage source, enables branch
measurement, and sets the single combined `fail_under` threshold that
supplies the manuscript token.

The [recorded conformance run](https://github.com/docxology/bond-api/blob/main/docs/runbook.md#recorded-conformance-run)
passed the suite with full combined coverage of its measured source.
The runbook identifies the exact source tree, native environment,
coverage counts, and validation artifacts for that observation.

- **Round-trip serialization**: `tests/test_serialization.py` checks exact
 type and value equality for fixtures covering each protocol dataclass
 with supported field values. It also checks that tuples, lists, and
 nested protocol values retain their types, and that unsupported values
 such as a payload dictionary using the reserved key or a distinct
 dataclass with a protocol type's name are rejected during encoding.
 The manuscript takes its wire key (``) from
 `bond_api.serialization.SERIALIZATION_TAG`.
 `test_config_serialization_tag_matches_code` checks the manuscript config's
 declaration against this constant.
- **Registry semantics**: gadget registration/merging/overwrite/drop and
 mission-provider register/lookup/drop are exercised with real providers.
- **Discovery**: the reference film is discovered by
 slug and by autodiscovery. The strict loader raises `DiscoveryError` for
 malformed packages. The directory fixture sets mode `0o000` and verifies
 that the provider in the readable sibling is still discovered. The same
 test also passes when a privileged user can list the empty directory.
- **Determinism**: the reference film runs the full lifecycle with fixed
 seed and zero wall-clock dependence; outcomes are byte-identical across
 runs. The wire text and the fingerprint digests are pinned to checked-in
 literal goldens (`tests/test_golden_determinism.py`) rather than to
 same-process self-comparisons, and the same goldens are re-derived in a
 freshly spawned interpreter under a randomized hash seed — which is what the
 "across processes" half of the claim asserts. Platform independence is
 established only over the platforms the suite actually runs on; a literal
 golden makes a platform-dependent encoding fail there rather than pass
 silently, but no test in this package can assert an untested platform.
- **Capability helpers**: each of the helpers
 has dedicated tests — advisory brief issues,
 plan-schema matches and violations, SHA-256 fingerprint determinism and
 key-order independence, derived provenance records, and lesson
 normalization (strip/drop/dedupe, first-occurrence order).

### Capability-helper surface

The capability helpers layer reusable semantics on
the frozen contract without changing a field. Their names are public API
(pinned by ``CAPABILITY_NAMES`` and exercised by ``tests/test_capabilities.py``);

| Helper(s) | Role |
|---|---|
| `brief_issues` / `validate_brief` | Advisory brief validation — duplicate asset names, duplicate constraint kinds, duplicate objectives, whitespace-slack asset names |
| `plan_schema_issues` / `require_plan_schema` | Plan-step schema checks — duplicate step names, param-key sanity, JSON-serializable params, optional exact step-name sequence |
| `fingerprint` | Deterministic SHA-256 over the canonical JSON encodings of supported input values |
| `hash_provenance` | Fingerprint of a full provenance record (all four fields) |
| `derive_provenance` | Provenance whose `input_hash` derives from the mission inputs |
| `normalize_lessons` / `normalize_debrief` | Strip, drop, and dedupe lessons preserving first-occurrence order; verify the outcome type |

The helper fixtures in `tests/test_capabilities.py` cover these operations.
The issue and lesson helpers produce tuples of strings and fingerprint
helpers produce strings. `require_plan_schema` returns `None` on success and raises `ValueError`
with the collected issues otherwise. `fingerprint` uses canonical UTF-8
JSON followed by a NUL byte for each part. Unsupported parts raise
`SerializationError`. `normalize_debrief` raises `ValueError` when the
outcome is outside the `MissionOutcome` type.
`derive_provenance` and `normalize_debrief` return protocol records that
can use the wire serializer when their contents are supported.
`validate_brief` returns a capabilities-layer `BriefReport`. Its constituent
brief and issue tuple can be encoded separately when their contents are
supported. The serializer does not accept the report object itself.

### Gate integrity

The suite includes controls for the verification gates:

- **The unresolved-token gate is non-vacuous.** `resolve_manuscript_tree`
 scans every `NN_*.md` section for leftover brace-delimited tokens. A
 manuscript directory containing no sections raises in strict mode.
 `test_resolve_manuscript_tree_strict_rejects_empty_section_set` exercises
 a real directory without sections.
- **The empty-surface gate has a positive control.** The check that the
 protocol exposes dataclasses lives in `require_surface`, which is called
 directly in `test_require_surface_rejects_empty_surface`, which checks
 that the gate rejects an empty surface.
- **The determinism assertions pin values, not themselves.** Assertions of the
 form `fingerprint(x) == fingerprint(x)` and `to_json(o) == to_json(o)` hold
 for any deterministic function and cannot fail; they have been replaced by
 literal goldens plus a fresh-interpreter re-derivation.
- **The claim ledger is read by a gate.** The `claims` list in
 `data/claim_ledger.yaml` records identifiers, types, values, sources,
 source tiers, and freshness rules, with optional artifact paths.
 `tests/test_claim_ledger.py` checks the schema and an exact match between
 claim identifiers and registered verifiers, then compares each stored
 value with the value derived by its verifier.

`test_scripts_are_thin_orchestrators` checks the inventoried scripts' ASTs
for `main`, a `bond_api` import, and the absence of top-level classes or
other public top-level functions. This is a structural check. The named
fixture controls exercise package objects, temporary files and subprocesses.

## Conclusion — THE PROTOCOL: findings, verdict, and what the mission establishes

BOND-API defines a versioned interface for film providers. Version
 delivers:

- a validated, frozen protocol surface ( dataclasses,
 provider stages) with construction-time
 checks on declared fields;
- deterministic JSON serialization that coordinators and CLIs can rely on
 for supported records and field values, using the published reserved key
 ``;
- discovery that finds film packages by slug convention and binds them to
 their identity;
- registries that give coordinators a single place to hold gadgets and
 providers;
- capability helpers layered
 on the frozen surface, adding advisory brief validation, plan-schema
 enforcement, provenance fingerprinting, and debrief normalization;
- a reference film and a test suite demonstrating
 the provider lifecycle on a bundled fixture.

### What the freeze buys

A stable declared interface gives providers a common integration target.
The record declarations, field defaults, provider signatures, and stage
order match the [initial contract revision](https://github.com/docxology/bond-api/commit/9e95ce95d7a525bc9072adc380fdd6e080d5fa9d).
The capability helpers extend that interface. The
[Round 2 validation changes](https://github.com/docxology/bond-api/commit/2028d7b70e07dc9cecbd13803954ccb13147a423)
tightened acceptance without changing those declarations. The
`Provenance.wall_time_s` constructor requires a finite nonnegative value;
the encoder also rejects non-finite floats in supported payload structures.
The JSON decoder rejects bare non-finite literals and rejects a tagged
object whose reserved key holds an unrecognized tag. Those checks can reject
inputs an earlier revision accepted. The project calls for a deliberate
migration when changing the frozen interface.

The manuscript configuration declares film packages.
The bundled provider exercises all stages in the
reference-fixture test. The
[recorded conformance run](https://github.com/docxology/bond-api/blob/main/docs/runbook.md#recorded-conformance-run)
passed the native suite on the documented source tree and interpreter.
The coverage and fixture results describe that run. Downstream adoption
and a broader platform matrix require separate evidence.

[Chapter 8](https://github.com/docxology/bond-api/blob/60d44152e42dff614ab35b5ecdef133f754b387f/docs/manuscript/08_limitations_and_uncertainty.md)
covers permissive boundaries, interpreter-bounded determinism, and the
uncertainty of recorded provenance timing.

## Experimental Setup — THE PROTOCOL: canonical scenarios, parameters, and configuration

### Package layout

| Path | Role |
|---|---|
| `src/bond_api/protocol.py` | Frozen dataclasses + `MissionProvider` contract (pure, stdlib only) |
| `src/bond_api/discovery.py` | Slug-based film discovery on `sys.path` |
| `src/bond_api/registry.py` | `GadgetRegistry` + `MissionRegistry` |
| `src/bond_api/serialization.py` | Deterministic JSON round-trips |
| `src/bond_api/capabilities.py` | Soft brief validation, plan schema checks, provenance hashing, debrief normalization |
| `src/bond_api/manuscript_variables.py` | Token hydration from `config.yaml` |
| `films//mission.py` | Reference film implementing the contract |
| `scripts/` | Thin orchestrators (preflight, demo mission, token hydration) |
| `tests/` | Zero-mock test suite |

### Configuration

Protocol parameters live in `docs/manuscript/config.yaml` under `protocol:`
(identity, codename, reference film slug, serialization tag). Token variables
inject them into this manuscript — metrics are never hand-authored in prose.
The current version is.

### Environment

- Python: (the interpreter that generated this text)
- Manuscript date: — read from `docs/manuscript/config.yaml`
 → `paper.date`, a committed value, not a clock read. The generator reads no
 wall clock at all, so regenerating `output/` twice produces byte-identical
 files; see `docs/manuscript/06_reproducibility.md`.
- Only external runtime dependency: `pyyaml` (manuscript config parsing); the
 protocol core is stdlib-only.

### Running the suite

```bash
cd bond-api
uv run --extra dev pytest tests/ --cov=src --cov-fail-under=
uv run python scripts/00_preflight.py
uv run python scripts/demo_mission.py
uv run python scripts/z_generate_manuscript_variables.py
```

## Reproducibility — THE PROTOCOL: verification gates, deterministic regeneration, and artifacts

### Determinism policy

The protocol makes determinism a contract, not a hope:

- every mission outcome carries `Provenance(package_version, seed, input_hash, wall_time_s)`;
- the reference film uses a fixed seed and performs no random draws;
- `to_json` output is key-sorted with fixed indentation, so identical objects
 serialize byte-identically;
- provenance hashing (`fingerprint`, `hash_provenance`, `derive_provenance`)
 uses the SHA-256 secure hash standard [@nist_fips180_4] over the canonical
 JSON encoding, so identical inputs yield identical fingerprints across
 processes and platforms. What is *tested*, in
 `tests/test_golden_determinism.py`: the wire text and four digests are
 pinned to checked-in literals, and re-derived in a freshly spawned
 interpreter under `PYTHONHASHSEED=random`. That binds the cross-process
 claim directly and turns any encoding change into a red test. Platform
 independence is bounded by the platforms the suite is run on — the literals
 fail loudly on a platform that disagrees, but the suite cannot assert a
 platform it has never executed;
- tests use fixed inputs throughout; any future timing assertions must use
 bounds, not exact values, per `docs/testing_philosophy.md`.

### Artifact inventory

| Artifact | Producer |
|---|---|
| `output/data/manuscript_variables.json` | `scripts/z_generate_manuscript_variables.py` |
| `output/manuscript/*.md` (token-resolved sections) | `scripts/z_generate_manuscript_variables.py` |

`output/` is disposable: regenerate, never hand-edit.

#### Regeneration is byte-identical

Both artifacts above are byte-identical across repeated regeneration on one
interpreter: running `scripts/z_generate_manuscript_variables.py` twice writes
the same bytes, no matter how much time passes between the runs. This holds
because `generate_variables` reads **no wall clock**. Every token resolves
from a committed source — the live package surface, `docs/manuscript/config.yaml`,
or the `fail_under` gate in `pyproject.toml`. The manuscript date is
`paper.date` from the config, a value that changes in a diff rather than on
every run.

The scope of that claim, stated exactly:

- **In scope**: repeated runs of the generator on the same interpreter produce
 identical bytes for `output/data/manuscript_variables.json` and every file
 under `output/manuscript/`.
- **Out of scope**: a *different* interpreter. `PYTHON_VERSION` is the one
 environment-derived token, so upgrading Python deliberately changes those
 bytes — that is the token doing its job, and the manuscript says which
 interpreter produced its text.

This is bound by `tests/test_regeneration_determinism.py`, which runs the real
generator script twice into two directories, sleeps across a whole-second
boundary between them so any clock read would show, and compares every output
file byte for byte. A companion `ast` gate fails if a wall-clock call is
reintroduced into the generator module, and that gate carries a positive
control — it is fed a source that *does* read the clock and must flag it, so
it cannot pass by scanning for something it would never find.

### Token hydration

Every token in `docs/manuscript/*.md` resolves through
`src/bond_api/manuscript_variables.py::generate_variables`, which reads
its sources of truth — live code, configuration, and gate declarations —
and never a hand-typed value:

| Token group | Source of truth |
|---|---|
| Identity, surface inventory, capability list | the live package (`protocol_surface`, `CAPABILITY_NAMES`) |
| Version, title, subtitle, reference film, film count | `docs/manuscript/config.yaml` |
| Wire-format tag | `bond_api.serialization.SERIALIZATION_TAG` |
| Coverage floor | the `fail_under` gate in `pyproject.toml` |
| Manuscript date | `docs/manuscript/config.yaml` → `paper.date` (committed, never a clock read) |
| Python version | the running interpreter |

Deriving the coverage floor from `pyproject.toml` rather than from prose or
config means the manuscript quotes the gate that actually runs; deriving the
wire tag from the module means renaming the tag breaks the build rather than
the documentation.

Three checks keep this honest: the strict-mode script fails on any unresolved
token; `tests/test_manuscript_variables.py` cross-references every manuscript
token against the generator; and strict resolution refuses to report success
over an empty section set, so the token gate cannot pass by scanning nothing.

`data/claim_ledger.yaml` is the one place that deliberately restates
code-derived values outside the token map. It is not self-certifying prose:
`tests/test_claim_ledger.py` re-derives every row from the source the row
cites and fails on a row with no verifier.

## Scope and Related Work — THE PROTOCOL: boundaries, positioning, and relationship to the literature

### Scope

BOND-API defines *what* missions are and *how* films plug in; it does not run
missions. Explicitly out of scope for this package:

- mission scheduling, orchestration, or coordination (bond-coordinator,
 bond-orchestrator);
- film content — the film packages implement `mission.MissionProvider`;
- CLI surface and user tooling (bond-cli);
- shared helpers for the suite (bond-utilities), when that package lands;
- any mutation of the protocol after this freeze — changes require a versioned
 migration, not a silent edit.

### Design relationship

- **Film packages**: implement the contract exactly as `films//mission.py`
 does — discoverable by slug, deterministic, self-describing briefs.
- **Coordinators**: consume `discover` + `MissionRegistry`, move artifacts
 with `to_json`/`from_json`, and never import film internals.
- **bond-utilities**: not yet available as a utilities package; BOND-API
 currently depends only on the stdlib plus `pyyaml`. The integration point is
 tracked in `TODO.md`.

### Related standards

The protocol follows the same conventions as the template it was scaffolded
from — frozen dataclasses for value objects, `typing.Protocol` for structural
contracts, deterministic serialization, and a zero-mock test discipline — so
code moving between template projects and the BOND suite keeps its shape.

## Limitations and Uncertainty — THE PROTOCOL: assumptions, threats to validity, and what the numbers do not claim

Every engineering claim in this manuscript is scoped honestly. This section
collects the limits that a hostile reviewer of a protocol library would care
about — where the package is deliberately permissive, where a value is a
declared contract rather than a measurement, and where a reader should not
over-read the evidence.

### Deliberately permissive boundaries (documented, not bugs)

These are accepted design decisions, recorded so nobody re-litigates them:

- **`discover` silently skips an invalid slug.** Slug validation happens
 inside `load_provider`, whose `DiscoveryError` `discover` catches, so
 `discover(slugs=["9bad-slug"])` returns the healthy remainder rather than
 raising — the "one broken film never hides the rest" design. The strict
 entry point is `load_provider`, which raises. A caller who passes a
 typo'd slug to `discover` gets silence, not an error; both sides are pinned
 by `tests/test_discovery.py`.
- **`sys.modules` caches slug imports.** Two film packages sharing a slug in
 different locations cannot both load in one interpreter. Distinct slugs per
 location are required.
- **Discovery mutates `sys.path` for the duration of an import.** It snapshots
 the original list and restores it exactly in a `finally` block, reverting any
 film-side changes. Because the path is shared across threads, use discovery
 during startup.
- **Protocol objects that contain unhashable values are unhashable.** For
 example, an asset with a dictionary payload cannot serve as a dictionary key.
- **`run_mission` executes `recon` but does not thread its report into
 `plan`.** The frozen signature is `plan(brief)`; callers needing the report
 drive the five stages directly.
- **The manuscript PDF is rendered outside this package.** The
 [runbook](https://github.com/docxology/bond-api/blob/7bb8874445cc50ad72b6de89769e4458552019f5/docs/runbook.md#render-and-validate-the-manuscript)
 gives the pinned Template checkout and tool requirements. Hydrate the
 manuscript first, then run Template Stage 03 to render the ordered sources
 and Stage 04 to validate the outputs. The combined PDF is under
 `output/pdf/` and validation and source provenance reports are under
 `output/reports/` in the staged project.

The package tests exercise discovery behavior. The pinned Template stages
verify the rendering workflow separately.

### Wire-format strictness

[The Round 2 change](https://github.com/docxology/bond-api/commit/2028d7b70e07dc9cecbd13803954ccb13147a423)
tightened validation of the existing record and wire formats.

- **Validity is checked at different layers.** The `Provenance` constructor
 requires nonblank `package_version` and `input_hash` strings, a
 nonnegative non-boolean integer `seed`, and a finite nonnegative
 `wall_time_s` supplied as a non-boolean integer or float. The encoder
 separately rejects non-finite floats in any encoded value, including
 nested payloads. `from_json` rejects bare `NaN` and infinity literals.
- **The wire key and its tag values have different roles.** Ordinary payload
 dictionaries use string keys and cannot use ``.
 In a tagged wire object the reserved key must hold a recognized string tag
 for a tuple, list, or protocol record. Malformed data under a recognized
 tag can also fail decoding. The regression suite checks round trips for
 representative supported documents.

### Where the evidence is bounded

- **Coverage is a floor, not a proof.** The enforced gate is
 % coverage on `src/`
 (`--cov-fail-under=`), with branch measurement enabled.
 The suite reports the measured value for each run.
- **Determinism is bounded by the interpreter.** `to_json` output and the
 provenance fingerprints are byte-deterministic and pinned to checked-in
 literal goldens, re-derived in a freshly spawned interpreter under
 `PYTHONHASHSEED=random` (the "across processes" claim). Platform
 independence is established only over the platforms the suite actually runs
 on; no test in this package can assert a platform it has never executed on.
- **Manuscript hydration is checked for byte-identical regeneration.** With
 fixed inputs and interpreter, the regeneration test compares the variable
 JSON and generated Markdown from two runs. `generate_variables`
 reads no wall clock. `` comes from the running interpreter,
 so changing Python can change the hydrated bytes.

### Uncertainty in provenance

`Provenance.wall_time_s` is a recorded duration for auditability, not a
causal claim: nothing in this package asserts a wall-clock bound, and the
reference film stamps `0.0` by design so outcomes are reproducible regardless
of when they run. Where timing is measured by a film package, the same
constructor constraints apply. Interpret measured values with the granularity
and uncertainty of the measurement.

### Versioning uncertainty

For package version,
`tests/test_exports.py::test_version_copies_agree_across_the_package` compares
`pyproject.toml` with `bond_api.__version__`, the manuscript configuration's
`paper.version`, and the reference film's provenance version. The release and
citation metadata in `CITATION.cff`, `codemeta.json`, and `.zenodo.json` also
declare a version and are outside that test's scope. The deferred move to a
single loaded value is recorded in the
[project backlog](https://github.com/docxology/bond-api/blob/7bb8874445cc50ad72b6de89769e4458552019f5/docs/TODO.md#left-for-a-future-round).

## Sources — THE PROTOCOL: bibliography

@pep544; @pep557; @pep484; @rfc8259; @nist_fips180_4; @bond_api

