"""FastAPI provider contract and installed-service proof."""

from __future__ import annotations

import ast
import json
import re
import shlex
import subprocess
import time
import tomllib
from http.client import HTTPConnection
from typing import TYPE_CHECKING

import pytest

from forge_template import (
    EngineErrorCode,
    ForgeEngineError,
    discover_components,
    parse_project_spec,
    plan_update,
    render_project,
    verify_generation_metadata,
)
from tests.batch_harness import bounded, stage
from tests.composition_fingerprints import sweep_payload
from tests.composition_matrix import Composition, valid_compositions

if TYPE_CHECKING:
    from pathlib import Path

    from forge_template import ProjectSpec

_PACKAGE = "composition_sweep_fixture"
_APP = f"src/{_PACKAGE}/app.py"


def _spec(
    *,
    enable_docs: bool | None = None,
    python: str = "3.13",
    capabilities: tuple[str, ...] = (),
    platforms: tuple[str, ...] = (),
) -> ProjectSpec:
    payload = sweep_payload(Composition("fastapi", capabilities, platforms))
    payload["python"] = {"minimum": "3.11", "development": python}
    if enable_docs is not None:
        options = payload["component_options"]
        assert isinstance(options, dict)
        options["fastapi"] = {"enable_docs": enable_docs}
    return parse_project_spec(payload)


def test_catalogue_exposes_fastapi_service_and_its_option() -> None:
    fastapi = next(c for c in discover_components() if c.id == "fastapi")

    assert (fastapi.name, fastapi.kind, fastapi.version) == (
        "FastAPI Service",
        "archetype",
        "1.0.0",
    )
    assert fastapi.projectspec_protocols == (1,)
    assert fastapi.requires_python == ">=3.11"
    assert (fastapi.requires, fastapi.conflicts) == ((), ())
    (option,) = fastapi.options
    assert (option.name, option.type, option.default) == (
        "enable_docs",
        "boolean",
        True,
    )
    assert not option.required


@pytest.mark.parametrize("value", ["false", 0])
def test_documentation_option_requires_a_boolean(value: str | int) -> None:
    payload = sweep_payload(Composition("fastapi", (), ()))
    payload["component_options"] = {"fastapi": {"enable_docs": value}}

    with pytest.raises(ForgeEngineError) as caught:
        render_project(parse_project_spec(payload))

    assert caught.value.code == EngineErrorCode.INVALID_COMPONENT_OPTIONS


def test_unicode_service_title_is_a_python_string_literal() -> None:
    payload = sweep_payload(Composition("fastapi", (), ()))
    project = payload["project"]
    assert isinstance(project, dict)
    title = 'Weather "Lab" ☀️🌦️'
    project["name"] = title

    rendered = render_project(parse_project_spec(payload))
    module = ast.parse(next(f.content for f in rendered.files if f.target == _APP))
    (assignment,) = [
        node
        for node in module.body
        if isinstance(node, ast.Assign)
        and isinstance(node.targets[0], ast.Name)
        and node.targets[0].id == "_TITLE"
    ]

    assert ast.literal_eval(assignment.value) == title


def test_fastapi_inherits_existing_composition_rules() -> None:
    accepted = [c for c in valid_compositions() if c.archetype == "fastapi"]

    assert len(accepted) == 640
    assert Composition("fastapi", (), ()) in accepted
    assert (
        Composition(
            "fastapi", ("dependabot", "jupyter", "scientific-python"), ("github",)
        )
        in accepted
    )
    assert all("documentation" not in c.capabilities for c in accepted)
    assert all(
        c.platforms == ("github",) and "renovate" not in c.capabilities
        for c in accepted
        if "dependabot" in c.capabilities
    )


def test_documentation_option_round_trips_through_provider_update() -> None:
    before = render_project(_spec())
    opted_in = render_project(_spec(enable_docs=True))
    opted_out = render_project(_spec(enable_docs=False))
    assert before.metadata is not None
    assert opted_out.metadata is not None
    old_files = {item.target: item.content for item in before.files}
    assert old_files == {item.target: item.content for item in opted_in.files}

    reproduced = render_project(parse_project_spec(opted_out.metadata.spec))
    verify_generation_metadata(opted_out.metadata, reproduced)

    recorded = before.metadata.to_json()
    noop = plan_update(recorded, old=old_files, new=before)
    assert {target.classification for target in noop.targets} == {"unchanged"}
    assert noop.reproduction.mode == "exact"

    change = plan_update(recorded, old=old_files, new=opted_out)
    assert change.reproduction.mode == "exact"
    assert {
        target.target for target in change.targets if target.classification == "changed"
    } == {_APP, "README.md", "tests/test_app.py"}
    assert {target.classification for target in change.targets} == {
        "changed",
        "unchanged",
    }


def _run(project: Path, *command: str) -> None:
    result = bounded(
        list(command), project, timeout=600, env={"UV_PROJECT_ENVIRONMENT": ".venv"}
    )
    assert result.returncode == 0, result.stdout + result.stderr


def _assert_serves_health(python: Path, project: Path, startup_log: Path) -> None:
    config = tomllib.loads((project / "pyproject.toml").read_text(encoding="utf-8"))
    task = shlex.split(config["tool"]["poe"]["tasks"]["run"])
    assert task == [
        "uvicorn",
        f"{_PACKAGE}.app:app",
        "--host",
        "127.0.0.1",
        "--port",
        "8000",
    ]

    # Use an OS-assigned port so parallel builds cannot race for port 8000.
    command = [str(python), "-m", *task[:-1], "0"]
    with (
        startup_log.open("w", encoding="utf-8") as log,
        subprocess.Popen(command, cwd=project, stdout=log, stderr=log) as server,
    ):
        try:
            deadline = time.monotonic() + 20
            while server.poll() is None and time.monotonic() < deadline:
                output = startup_log.read_text(encoding="utf-8")
                address = re.search(
                    r"Uvicorn running on http://127\.0\.0\.1:(\d+)", output
                )
                if address is not None:
                    connection = HTTPConnection("127.0.0.1", int(address[1]), timeout=5)
                    try:
                        connection.request("GET", "/health")
                        response = connection.getresponse()
                        assert response.status == 200
                        assert json.loads(response.read()) == {"status": "ok"}
                    finally:
                        connection.close()
                    return
                time.sleep(0.05)
            pytest.fail(startup_log.read_text(encoding="utf-8"))
        finally:
            if server.poll() is None:
                server.terminate()
                try:
                    server.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    server.kill()
                    server.wait(timeout=5)


@pytest.mark.archetype
@pytest.mark.parametrize(
    ("python", "enable_docs", "capabilities", "platforms"),
    [
        pytest.param("3.11", None, (), (), id="3.11-default"),
        pytest.param(
            "3.14",
            False,
            ("coverage", "jupyter", "scientific-python"),
            ("github",),
            id="3.14-with-capabilities",
        ),
    ],
)
def test_generated_service_runs_from_an_installed_wheel(
    python: str,
    enable_docs: bool | None,
    capabilities: tuple[str, ...],
    platforms: tuple[str, ...],
    tmp_path: Path,
) -> None:
    project = tmp_path / "project"
    stage(
        _spec(
            enable_docs=enable_docs,
            python=python,
            capabilities=capabilities,
            platforms=platforms,
        ),
        project,
    )
    _run(project, "uv", "lock", "--python", python)
    _run(project, "uv", "sync", "--locked", "--python", python)
    _run(project, "uv", "run", "--locked", "poe", "check")
    _run(project, "uv", "build")
    (wheel,) = (project / "dist").glob("*.whl")
    (sdist,) = (project / "dist").glob("*.tar.gz")
    assert sdist.stat().st_size > 0

    venv = tmp_path / "installed"
    _run(project, "uv", "venv", "--python", python, str(venv))
    _run(project, "uv", "pip", "install", "--python", str(venv), str(wheel))
    executable = (
        venv / "Scripts" / "python.exe"
        if (venv / "Scripts").is_dir()
        else venv / "bin" / "python"
    )
    _assert_serves_health(executable, project, tmp_path / "server.log")
