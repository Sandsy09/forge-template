# Documentation

This directory holds documentation about `forge-template` itself, as opposed
to the documentation the `library` archetype generates for scaffolded
projects (that lives under `template/{% if use_docs %}docs{% endif %}/`).

- [invariants.md](invariants.md) — the six hard rules governing changes
  under `template/` and `copier.yml`.
- [terminology.md](terminology.md) — canonical Forge architectural vocabulary
  and authority rules.
- [foundation-guarantees.md](foundation-guarantees.md) — mandatory outcomes
  every generated Forge project receives from Foundation.
- [foundation-scope.md](foundation-scope.md) — inclusion, exclusion, and
  routing rules that keep Foundation conservative and runtime-free.
- [library-archetype.md](library-archetype.md) — the distributable Python
  package contract and accepted requirements for the Stage 08 migration.
- [cli-application-archetype.md](cli-application-archetype.md) — the second
  reference archetype's package, dependency, command, and composition
  contract.
- [data-science-archetype.md](data-science-archetype.md) — the published
  package-plus-notebooks shape and ownership boundary for the third production
  archetype.
- [streamlit-archetype.md](streamlit-archetype.md) — the accepted project
  shape, entry point, packaging, dependency, configuration, task, test and
  exclusion contract for the Streamlit archetype (FT-19.01, ADR 0068), which
  FT-20.01 implemented (ADR 0070) and FT-20.02 completed (ADR 0071), pinned by
  `tests/test_streamlit_contract.py`. FT-20.04 ships it in `0.6.0`.
- [streamlit-compatibility-and-acceptance.md](streamlit-compatibility-and-acceptance.md)
  — FT-19.02's classification of the versioned axes the Streamlit line moves
  (`forge-template` `0.6.0`, component `1.0.0`), the four valid capability
  selections, the Python and dependency evidence, the bounded non-serving
  smoke, the executable acceptance matrix and the provider-first release
  gates, pinned by `tests/test_streamlit_gates.py`.
- [batch-archetype.md](batch-archetype.md) — the accepted project shape,
  entry point, packaging, dependency, idempotency, failure-handling, test and
  exclusion contract for the Batch archetype (FT-27.01, ADR 0080), implemented
  by FT-28.01 (ADR 0082), pinned by `tests/test_batch_contract.py`.
- [batch-compatibility-and-acceptance.md](batch-compatibility-and-acceptance.md)
  — FT-27.02's classification of the versioned axes the batch line moves
  (`forge-template` `0.7.0`, component `1.0.0`), the 640-composition
  capability matrix, the Python and dependency evidence, the bounded
  deterministic smoke, and the executable acceptance matrix for Stage 28
  (FT-EPIC-28, #190) — the component landed at FT-28.01 and FT-28.03
  published the `0.7.0` line — pinned by `tests/test_batch_gates.py`.
- [batch-validation.md](batch-validation.md) — what the `batch` archetype and
  its four capability selections are proven to do as generated projects and
  distributions: restoration from a committed lock, both window-edge Python
  endpoints, the bounded deterministic smoke, module-only artefacts,
  Forge-free installs, the byte-level regression pin across all five
  archetypes, and provenance/update evidence including the
  `data/output.json` exclusion (FT-28.02, ADR 0083).
- [batch-provider-release.md](batch-provider-release.md) — FT-28.03's record of
  the published, reviewed `forge-template` `0.7.0` release: the release chain,
  published artefacts, the audit against the `0.6.0` line, the Copier-floor
  correction, the direct-Copier regression, and the provider hand-off to
  `create-forge`.
- [fastapi-archetype.md](fastapi-archetype.md) — the FastAPI service shape,
  documentation option, supported selections, and provider release checks.
- [data-science-capabilities.md](data-science-capabilities.md) — the accepted
  optionless Jupyter tooling and optional Scientific Python dependency
  contracts, including both production capability implementations on `main`.
- [notebook-data-and-model-safeguards.md](notebook-data-and-model-safeguards.md)
  — fail-closed notebook validation order, deterministic failure identifiers,
  safe diagnostics, and the prose-only working-tree guidance for the Data
  Science archetype.
- [data-science-compatibility-and-acceptance.md](data-science-compatibility-and-acceptance.md)
  — the versioned-axis classification, executable acceptance matrix, valid and
  invalid selections, and cross-repository release gates for the `0.4.0` Data
  Science engine line.
- [capability-composition-validation.md](capability-composition-validation.md)
  — what the `jupyter` and `scientific-python` layer is proven to do across
  every archetype and the invalid selections it fails closed (FT-11.04,
  ADR 0052).
- [data-science-validation.md](data-science-validation.md) — what the
  `data-science` archetype and its capability compositions are proven to do
  as generated projects: deterministic composition, both window-edge Python
  endpoints, the documented rejections, the `library`/`cli` byte-level
  regression pin, and the published `0.4.0` artefact audit (FT-12.03–12.04,
  ADR 0055).
- [streamlit-validation.md](streamlit-validation.md) — what the `streamlit`
  archetype and its four capability selections are proven to do as generated
  projects and distributions: restoration from a committed lock, both
  window-edge Python endpoints, the bounded non-serving smoke and its listen
  guard, module-only artefacts, Forge-free installs, the byte-level regression
  pin across all four archetypes and the source-tree-derived wheel audit
  (FT-20.03, ADR 0072).
- [streamlit-provider-release.md](streamlit-provider-release.md) — FT-20.04's
  record of the published, reviewed `forge-template` `0.6.0` release: the
  release chain, published artefacts, the audit against the `0.5.0` line, the
  direct-Copier regression, and the provider hand-off to `create-forge`.
- [roadmap-v2/](roadmap-v2/) — the Stage 10–14 two-repository roadmap for a
  package-backed Data Science archetype and reusable optional capabilities.
- [roadmap-v1/](roadmap-v1/) — the completed historical Foundation roadmap
  for Stages 00–09.
- [python-support.md](python-support.md) — supported CPython window, generated
  project version semantics, and release-transition policy.
- [editor-integration.md](editor-integration.md) — editor-neutral Foundation
  policy and boundaries for future optional editor capabilities.
- [configuration-ownership.md](configuration-ownership.md) — owner-local typed
  runtime configuration and explicit assembly and injection conventions.
- [environment-variables.md](environment-variables.md) — owner-prefixed
  environment inputs, source precedence, and explicit local dotenv behaviour.
- [structured-logging.md](structured-logging.md) — owner-local events,
  process-wide configuration, structured envelope, and redaction boundaries.
- [paths-and-resources.md](paths-and-resources.md) — owner-local path and
  resource access, context-free runtime code, and explicit writable
  locations.
- [exception-ownership.md](exception-ownership.md) — owner-local exceptions,
  catch/wrap/log-once discipline, and the entrypoint's failure-translation
  boundary.
- [secret-handling.md](secret-handling.md) — neutral secret-ignore
  safeguards, the enforced placeholder-only example, and the optional
  scanning boundary.
- [supply-chain-provenance.md](supply-chain-provenance.md) — desired SBOM and
  release-provenance behaviour, named reference tooling, and the exit
  criteria implementation must satisfy.
- [github-action-pinning.md](github-action-pinning.md) — immutable remote
  workflow references and their reviewed automated or manual update paths.
- [dependency-updates.md](dependency-updates.md) — bounded weekly `uv`
  updates for this repository's own environment, the gated compatibility
  lines, and the repository-versus-generated-project boundary.
- [project-spec.md](project-spec.md) — strict ProjectSpec protocol v1,
  effective selections, provenance, and schema boundaries for the
  composition engine.
- [organisation-policy.md](organisation-policy.md) — strict JSON policy
  protocol v1, deterministic selection precedence, conflict rules, and future
  structured failure semantics.
- [organisation-policy-fixtures.md](organisation-policy-fixtures.md) — the
  test-only reference resolver and placeholder policy documents proving that
  protocol executably.
- [no-copy-inheritance.md](no-copy-inheritance.md) — the executable boundary
  proving downstream clients reuse package-bound Forge content without
  copying it or importing private engine modules.
- [component-manifests.md](component-manifests.md) — strict TOML component
  metadata, compatibility, content ownership, dependencies, and conflicts,
  plus the implicit Foundation content source and manifest protocol `2`'s
  discriminated Foundation/component contribution target.
- [composition-order.md](composition-order.md) — deterministic tier and
  within-tier application order, cross-tier dependency handling, cycle
  rejection, and content-path ordering for the composition engine.
- [file-conflicts.md](file-conflicts.md) — output targets, dispositions,
  extension points, and collision-safety rules for the composition
  engine.
- [extension-points.md](extension-points.md) — the complete sanctioned
  extension surface, the denial of any `override` grant, and the published,
  versioned content extension-point inventory, now sixteen Foundation entries
  (FT-11.01 added three for capability tooling; FT-17.02 / ADR 0063 three for
  host-scoped links; FT-17.03 / ADR 0064 two for named dependency groups) plus
  `ci-jobs` / `ci-steps` on the `github` platform and `api-reference` on the
  `documentation` capability.
- [template-variables.md](template-variables.md) — the rendered
  template-variable namespace, component option declarations, and
  resolution/rejection rules for the composition engine.
- [composition-fixtures.md](composition-fixtures.md) — golden composed-output
  fixtures, invalid-catalogue scenarios, and the determinism guarantee they
  prove for the composition, file-conflict, and template-variable contracts
  together.
- [template-engine-api.md](template-engine-api.md) — supported typed discovery,
  strict ProjectSpec validation, deterministic planning, in-memory rendering,
  extension markers, and structured engine failures.
- [engine-internals.md](engine-internals.md) — FT-25.01's frozen facade and
  output baseline (signatures, schemas, error identities, per-composition
  fingerprints, update classifications), the private module map FT-25.02
  implemented (ADR 0079), and FT-25.03's installed-artefact, independent-client
  and released-client verification (`poe pairing`).
- [generated-project-validation.md](generated-project-validation.md) — the
  side-effect-free plan/output, `pyproject.toml`, and template-completion checks
  every successful engine render passes.
- [composition-architecture-review.md](composition-architecture-review.md) —
  the Stage 14 three-archetype/five-component ownership, duplication,
  Foundation-boundary, extension-point, quality, and client hand-off review.
- [cross-repository-validation.md](cross-repository-validation.md) — FT-14.02's
  proof that current forge-template and create-forge `main` pair and pass
  together through a local, non-PyPI install: every accepted composition,
  deterministic failure cleanup, and re-measured package size.
- [reviewed-engine-release.md](reviewed-engine-release.md) — FT-14.03's record
  of the published, reviewed `forge-template` `0.4.1` release: the release
  chain, published artefacts, and the audit proving the catalogue is
  byte-identical to `0.4.0`.
- [compatibility-policy.md](compatibility-policy.md) — the Forge-Blueprint
  compatibility policy: every versioned engine axis, compatible ranges,
  deprecation windows, and unsupported-version reporting requirements.
- [engine-default-parity.md](engine-default-parity.md) — FT-15.01's
  responsibility matrix: every default-Copier question, file and mechanic
  assigned to provider, client or exclusion, with a cutover tier and an
  implementation owner, pinned by `tests/test_parity_inventory.py`.
- [generation-provenance.md](generation-provenance.md) — FT-15.02's versioned
  provider contract for the metadata that reproduces or updates a generated
  project: the document shape, the reproducibility guarantee, owner-declared
  renames and never-clobber targets, and the two failure codes. FT-17.01 /
  ADR 0062 shipped the document and `parse` / `verify` surface; FT-17.04 /
  ADR 0065 shipped the reproducible-render path (`plan_update`) that consumes
  it, pinned by `tests/test_generation_provenance.py`.
- [platform-and-tooling-parity.md](platform-and-tooling-parity.md) — FT-15.03's
  assignment of every optional-tooling and host-integration parity gap to one
  `github` platform or one of eight capabilities; FT-17.02 / ADR 0063 shipped
  the `github` platform and FT-17.03 / ADR 0064 the eight capabilities and the
  last three reserved extension points, pinned by
  `tests/test_platform_composition.py`, `tests/test_github_platform.py`, and
  the per-capability `tests/test_*_capability.py` modules.
- [cutover-compatibility-and-acceptance.md](cutover-compatibility-and-acceptance.md)
  — FT-15.04's classification of the versioned axes the engine-default cutover
  moves (`forge-template` `0.5.0`, component-manifest protocol `3`, published
  `metadata_version`), the failure and rollback guarantees, the executable
  acceptance matrix and the cross-repository release gates, pinned by
  `tests/test_cutover_gates.py`.
- [provider-acceptance-validation.md](provider-acceptance-validation.md) —
  FT-17.05's execution of the acceptance matrix it owns: real
  full-composition builds (`github` plus every compatible capability), the
  exhaustive composition sweep (2240 when measured; 2880 since the Streamlit
  archetype), the independent-client render proof, and
  the wheel-and-sdist artefact audit, pinned by
  `tests/test_full_composition_build.py`, `tests/test_composition_sweep.py`,
  and `scripts/check_wheel.py`.
- [cutover-provider-release.md](cutover-provider-release.md) — FT-17.06's
  record of the published, reviewed `forge-template` `0.5.0` release: the
  release chain, published artefacts, the audit against the `0.4.1` line, the
  direct-Copier regression, and the provider hand-off to `create-forge`.
- [integrated-cutover-validation.md](integrated-cutover-validation.md) —
  FT-18.01's proof that the immutable released `forge-template` `0.5.0`
  artefacts and the candidate `create-forge` `0.4.0` client pass the
  cross-repository acceptance matrix together, and that a client still
  pinned to `>=0.4.1,<0.5` is unaffected by the publication, pinned by
  `tests/test_released_provider_cutover.py` and
  `tests/test_released_client_compatibility.py`.
- [validation-budget.md](validation-budget.md) — FT-26.01's measured cost of
  composition validation, the approved per-job and critical-path limits and
  their noise treatment, the tiers and guarantee map, and the path-sensitive
  escalation FT-26.02 implemented (fail-closed classification, expected-versus-
  executed sweep evidence, the timing report and gate, infrastructure-versus-
  test failure attribution and the release evidence gate), pinned by
  `tests/test_validation_budget.py`, `tests/test_classify_changes.py` and
  `tests/test_validation_report.py` (ADRs 0076 and 0077).
- [dependency-audit.md](dependency-audit.md) — FT-24.02's contract for auditing
  this repository's locked runtime and full dependency graphs for known
  vulnerabilities with `uv audit`: scope and coverage, outcomes, enforcement
  per surface, reviewed expiring exceptions, remediation and lower-bound
  review, pinned by `tests/test_dependency_audit.py` (ADR 0075).
- [ci-runner-baseline.md](ci-runner-baseline.md) — FT-24.01's contract for
  the GitHub-hosted runner images this repository's workflows run on: the
  pinned `ubuntu-26.04` baseline, the non-blocking `ubuntu-24.04` canary
  (the rollback lane since #206's promotion), ownership, promotion and
  rollback criteria, and the generated-workflow
  exclusion, pinned by `tests/test_runner_baseline.py` (ADR 0074).
- [roadmap-tracking.md](roadmap-tracking.md) — FT-24.03's contract for roadmap
  packs, `roadmap:N` labels, stage milestones, native sub-issue and blocked-by
  relationships, status labels, derived traceability and the mirror rule, pinned
  by `tests/test_roadmap_packs.py` and `tests/test_roadmap_sync.py` (ADR 0078).
- [adr/](adr/) — Architecture Decision Records: why this repo is shaped the
  way it is, not just what it currently looks like.
