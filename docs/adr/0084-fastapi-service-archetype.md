# 84. Add a FastAPI service archetype

Date: 2026-12-09

## Status

Accepted. Tracks [forge-template #248](https://github.com/Sandsy09/forge-template/issues/248).

## Context

Forge generates packaged applications and jobs. An HTTP service needs an
importable ASGI application, a local launch command, and a test that exercises
the application without binding a port during the ordinary quality checks.

## Decision

Add the `fastapi` archetype with an installable `src/` package, one JSON health
endpoint, and a loopback-only Uvicorn run task. Add the optional Boolean
`enable_docs` setting to control the generated Swagger UI, ReDoc and OpenAPI
routes together. Use the existing Foundation extension points and the standard
component option and composition rules. Keep the generated tests in-process.

The [FastAPI service contract](../fastapi-archetype.md) defines the file shape,
composition rules, and acceptance checks. Use archetype version `1.0.0`,
manifest protocol `2`, and ProjectSpec protocol `1`. The first public provider
release is `0.8.0` under the minor-scoped compatibility policy.

## Consequences

The provider adds 640 accepted compositions. Its CI uses the existing
exhaustive sweeps and checks the generated service at the Python window edges.
The completed provider release enables downstream
[create-forge #274](https://github.com/Sandsy09/create-forge/issues/274).
