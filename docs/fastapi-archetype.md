# FastAPI Service archetype

[ADR 0084](adr/0084-fastapi-service-archetype.md) records the decision for
[forge-template #248](https://github.com/Sandsy09/forge-template/issues/248).

## Project shape

Select `fastapi` as the single ProjectSpec archetype. It generates a typed,
installable `uv_build` package with initial version `0.1.0`. The supported
Python window is 3.11–3.14. The archetype owns these files:

| File | Purpose |
| --- | --- |
| `src/<package_name>/__init__.py` | Package version from distribution metadata |
| `src/<package_name>/app.py` | Importable ASGI application at `<package_name>.app:app` |
| `src/<package_name>/py.typed` | Typing marker |
| `tests/__init__.py` | Generated test package |
| `tests/test_app.py` | Health and documentation route tests through FastAPI's TestClient |

`uv run poe run` starts Uvicorn on `127.0.0.1:8000`. A `GET /health` request
returns HTTP 200 with `{"status":"ok"}`. The application title is the project
display name. `uv run --locked poe check` runs the generated tests in process
and terminates without starting Uvicorn. The local run task is for development.

## Options and composition

| ProjectSpec option | Type | Default | Effect |
| --- | --- | --- | --- |
| `component_options.fastapi.enable_docs` | Boolean | `true` | Enables `/docs`, `/redoc` and `/openapi.json`. All three return 404 when set to `false`. |

The archetype runs alone and adds no selection requirements or conflicts.
`github`, `jupyter` and `scientific-python` are compatible, including together.
Other selected components apply their existing rules. In particular,
`documentation` requires `library`, `dependabot` requires `github`, and
`dependabot` conflicts with `renovate`. The catalogue admits 640 FastAPI
selections at the default option value.

The archetype contributes packaging metadata, build configuration, classifiers,
FastAPI and Uvicorn runtime dependencies, the development-only TestClient HTTP
dependency, the run task and README usage through existing Foundation
extension points. The generated package and development environment are
independent of Forge. Direct Copier generation keeps its existing library
contract.

## Acceptance and release

- The provider's fast tests cover discovery, option validation, metadata
  reproduction, and an update that changes `enable_docs`.
- The provider tests generate the default service at Python 3.11 and a service
  with documentation disabled and additional components at Python 3.14. Each
  installs, passes `poe check`, builds distributions and serves a real
  loopback health request from an installed wheel.
- The provider wheel and sdist ship the manifest, option schema and templates.
  The independent client and engine composition sweeps cover all 4,160 valid
  selections. The existing fingerprints pin earlier archetypes. The local
  provider wheel measured 134,431 bytes with the FastAPI files. Its ceiling
  is 136 KiB, and the sdist ceiling is 2 MiB.
- The first public release follows the reviewed version bump and the provider's
  release checks. Downstream CLI adoption is tracked in
  [create-forge #274](https://github.com/Sandsy09/create-forge/issues/274).
