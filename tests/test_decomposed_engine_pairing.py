"""Verify the decomposed engine as installed artefacts -- FT-25.03.

``pairing``-marked (``uv run poe pairing``): network-dependent and slow, a
deliberate local check like ``crossrepo``. Everything runs in fresh virtual
environments through subprocesses, never in this pytest interpreter, and
compares the candidate with the immutable published ``forge-template 0.7.0``
(downloaded from PyPI and digest-verified against
docs/batch-provider-release.md):

1. **Artefacts.** The candidate wheel, and a wheel built from the candidate
   sdist, each install cleanly; the public facade, the private engine
   modules and the package resources are present, and the check-only
   modules are absent.
2. **A minimal independent client** (``tests/independent_client_probe.py``,
   standard library + top-level ``forge_template`` only) compares both candidate
   installs. It also pairs shared compositions with the published 0.7.0
   wheel and verifies the additive FastAPI descriptor and fingerprints.
3. **The released client, on its own line and past it.** The published
   create-forge 0.6.1 resolves a 0.7 engine for its positive control.
   With the candidate installed, ``new`` refuses before generating and
   ``doctor`` reports the out-of-range package with its protocol details.

See docs/engine-internals.md#validation-evidence.
"""

from __future__ import annotations

import json
import shutil
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest

from forge_template.schema import REPO_ROOT
from tests.composition_fingerprints import load_fingerprints, sweep_payload
from tests.composition_matrix import Composition, valid_compositions
from tests.released_provider import (
    ArtefactIdentity,
    assert_success,
    child_env,
    download_verified_artefact,
    make_venv,
    run,
    venv_console_script,
    venv_python,
)

if TYPE_CHECKING:
    import subprocess
    from collections.abc import Iterable, Mapping

pytestmark = pytest.mark.pairing

PUBLISHED_VERSION = "0.7.0"
# docs/batch-provider-release.md, the FT-28.03 published-artefact audit.
PUBLISHED_WHEEL = ArtefactIdentity(
    filename="forge_template-0.7.0-py3-none-any.whl",
    size=128_920,
    sha256="edaf0604fbfdc746c5ba6c5bd4b42b080919b8fa421b04d6f08345b6d89e37a3",
)
RELEASED_CLIENT = "create-forge==0.6.1"
# create-forge #274 tracks adoption of the 0.8 provider line.
RELEASED_CLIENT_ENGINE_RANGE = "forge-template>=0.7,<0.8"

PROBE = Path(__file__).parent / "independent_client_probe.py"

_PRIVATE_MODULES = (
    "_discovery",
    "_errors",
    "_legacy_answers",
    "_models",
    "_provenance",
    "_rendering",
)
_CHECK_ONLY_MODULES = ("adr", "render", "schema", "github_actions")

_ANSWERS: Mapping[str, str] = {
    "project_description": "FT-25.03 decomposed-engine pairing fixture.",
    "license": "mit",
    "author_name": "Engine Pairing",
    "author_email": "engine-pairing@example.invalid",
}


@dataclass(frozen=True)
class Installation:
    label: str
    venv: Path
    python: Path


def _archetypes() -> tuple[str, ...]:
    return tuple(sorted({c.archetype for c in valid_compositions()}))


def _smallest(archetype: str) -> Composition:
    return min(
        (
            c
            for c in valid_compositions()
            if c.archetype == archetype and not c.platforms
        ),
        key=lambda c: (len(c.capabilities), c),
    )


def _largest(archetype: str, *, without: frozenset[str] = frozenset()) -> Composition:
    return max(
        (
            c
            for c in valid_compositions()
            if c.archetype == archetype and not without & set(c.capabilities)
        ),
        key=lambda c: (len(c.capabilities) + len(c.platforms), c),
    )


def _probe_request(
    archetypes: Iterable[str],
) -> tuple[dict[str, Any], dict[str, Composition]]:
    """Per archetype: the smallest, smallest+github and the largest accepted
    composition, plus four update transitions between them."""
    chosen: dict[str, Composition] = {}
    transitions: dict[str, list[str]] = {}
    for archetype in archetypes:
        small = _smallest(archetype)
        hosted = Composition(archetype, small.capabilities, ("github",))
        large = _largest(archetype)
        for composition in (small, hosted, large):
            chosen[composition.slug] = composition
        transitions[f"{archetype}:no-op"] = [small.slug, small.slug]
        transitions[f"{archetype}:grow"] = [small.slug, large.slug]
        transitions[f"{archetype}:shrink"] = [large.slug, small.slug]
        transitions[f"{archetype}:host"] = [small.slug, hosted.slug]
    request = {
        "payloads": {slug: sweep_payload(c) for slug, c in chosen.items()},
        "transitions": transitions,
    }
    return request, chosen


# --- installations -------------------------------------------------------------


@pytest.fixture(scope="module")
def candidate_artefacts(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Path]:
    out = tmp_path_factory.mktemp("candidate-dist")
    built = run(["uv", "build", "--out-dir", str(out)], REPO_ROOT)
    assert_success(built, context="uv build (candidate wheel and sdist)")
    wheels = sorted(out.glob("forge_template-*.whl"))
    sdists = sorted(out.glob("forge_template-*.tar.gz"))
    assert len(wheels) == 1 and len(sdists) == 1, (wheels, sdists)
    return {"wheel": wheels[0], "sdist": sdists[0]}


@pytest.fixture(scope="module")
def published_wheel(tmp_path_factory: pytest.TempPathFactory) -> Path:
    dest = tmp_path_factory.mktemp("published-dist")
    return download_verified_artefact(
        PUBLISHED_WHEEL, dest, version=PUBLISHED_VERSION
    ).path


def _install(root: Path, label: str, *requirements: str) -> Installation:
    venv = root / label
    python = make_venv(venv)
    installed = run(
        ["uv", "pip", "install", "--python", str(python), *requirements], REPO_ROOT
    )
    assert_success(installed, context=f"install {label}: {requirements}")
    return Installation(label=label, venv=venv, python=python)


@pytest.fixture(scope="module")
def installations(
    tmp_path_factory: pytest.TempPathFactory,
    candidate_artefacts: dict[str, Path],
    published_wheel: Path,
) -> dict[str, Installation]:
    root = tmp_path_factory.mktemp("engine-installations")
    return {
        "candidate-wheel": _install(
            root, "candidate-wheel", str(candidate_artefacts["wheel"])
        ),
        # Installing the sdist builds a wheel from it: the path a
        # downstream packager (or a platform with no usable wheel) takes.
        "candidate-sdist": _install(
            root, "candidate-sdist", str(candidate_artefacts["sdist"])
        ),
        "published": _install(root, "published", str(published_wheel)),
    }


# --- 1. artefacts --------------------------------------------------------------

_CONTENTS_PROBE = """
import importlib.util, json, sys
from importlib import resources
import forge_template
root = resources.files("forge_template")
print(json.dumps({
    "file": forge_template.__file__,
    "private": {m: importlib.util.find_spec("forge_template." + m) is not None
                for m in sys.argv[1].split(",")},
    "check_only": {m: importlib.util.find_spec("forge_template." + m) is not None
                   for m in sys.argv[2].split(",")},
    "foundation": root.joinpath("foundation", "foundation.toml").is_file(),
    "py_typed": root.joinpath("py.typed").is_file(),
    "manifests": sorted(
        p.name for p in root.joinpath("components").iterdir()
        if p.joinpath("component.toml").is_file()
    ),
}))
"""


@pytest.mark.parametrize("label", ["candidate-wheel", "candidate-sdist"])
def test_candidate_installs_ship_the_facade_and_exclude_check_only_modules(
    label: str, installations: dict[str, Installation], tmp_path: Path
) -> None:
    installation = installations[label]
    result = run(
        [
            str(installation.python),
            "-c",
            _CONTENTS_PROBE,
            ",".join(_PRIVATE_MODULES),
            ",".join(_CHECK_ONLY_MODULES),
        ],
        tmp_path,
    )
    assert_success(result, context=f"{label} contents probe")
    contents = json.loads(result.stdout)
    assert str(installation.venv) in contents["file"], contents["file"]
    assert all(contents["private"].values()), contents["private"]
    assert not any(contents["check_only"].values()), contents["check_only"]
    assert contents["foundation"] and contents["py_typed"]
    assert contents["manifests"] == sorted(
        {c.archetype for c in valid_compositions()}
        | {cap for c in valid_compositions() for cap in c.capabilities}
        | {p for c in valid_compositions() for p in c.platforms}
    )


# --- 2. the minimal independent client ------------------------------------------


def _observe(installation: Installation, request: dict[str, Any], cwd: Path) -> Any:
    """Run the probe as a standalone script in ``installation``'s interpreter,
    from a directory holding nothing but the script and its request."""
    cwd.mkdir()
    script = cwd / "probe.py"
    shutil.copyfile(PROBE, script)
    request_path = cwd / "request.json"
    request_path.write_text(json.dumps(request), encoding="utf-8")
    driver = (
        "import sys, runpy; "
        f"sys.stdin = open({str(request_path)!r}, encoding='utf-8'); "
        f"runpy.run_path({str(script)!r}, run_name='__main__')"
    )
    observed = run([str(installation.python), "-c", driver], cwd)
    assert_success(observed, context=f"independent client on {installation.label}")
    return json.loads(observed.stdout)


def test_independent_client_observes_additive_release(
    installations: dict[str, Installation], tmp_path: Path
) -> None:
    archetypes = _archetypes()
    request, chosen = _probe_request(archetypes)
    prior_request, prior_chosen = _probe_request(
        archetype for archetype in archetypes if archetype != "fastapi"
    )
    published = _observe(
        installations["published"], prior_request, tmp_path / "published"
    )
    candidate = _observe(
        installations["candidate-wheel"], request, tmp_path / "candidate-wheel"
    )
    rebuilt = _observe(
        installations["candidate-sdist"], request, tmp_path / "candidate-sdist"
    )
    assert candidate == rebuilt
    assert not set(candidate["modules"]) & {
        f"forge_template.{module}" for module in _CHECK_ONLY_MODULES
    }

    published_info = published["engine_info"]
    assert published_info["package_version"] == PUBLISHED_VERSION
    assert candidate["engine_info"] == {
        **published_info,
        "package_version": _candidate_version(),
    }
    assert candidate["public_names"] == published["public_names"]
    assert [item for item in candidate["catalogue"] if item["id"] != "fastapi"] == (
        published["catalogue"]
    )
    (service,) = [item for item in candidate["catalogue"] if item["id"] == "fastapi"]
    assert (service["kind"], service["version"]) == ("archetype", "1.0.0")

    recorded = load_fingerprints()
    assert candidate["compositions"] == {slug: recorded[slug] for slug in chosen}
    assert published["compositions"] == {slug: recorded[slug] for slug in prior_chosen}
    assert all(
        candidate["transitions"][key] == value
        for key, value in published["transitions"].items()
    )
    failures = published["failures"]
    unavailable = failures["unavailable-provider"]
    assert candidate["failures"] == {
        **failures,
        "unavailable-provider": {
            **unavailable,
            "message": unavailable["message"].replace(
                repr(PUBLISHED_VERSION), repr(_candidate_version())
            ),
        },
    }
    assert all(entry["code"] != "did-not-raise" for entry in failures.values())


# --- 3. the supported released client -------------------------------------------


def _candidate_version() -> str:
    with (REPO_ROOT / "pyproject.toml").open("rb") as handle:
        version: str = tomllib.load(handle)["project"]["version"]
    return version


def _run_new(
    installation: Installation, composition: Composition, dest: Path
) -> subprocess.CompletedProcess[str]:
    scripts = venv_python(installation.venv).parent
    env = child_env(dest.parent / ".config", extra_path=scripts)
    args: list[str] = [
        str(venv_console_script(installation.venv, "create-forge")),
        "new",
        "Engine Pairing Fixture",
        "--archetype",
        composition.archetype,
        "--yes",
        "--path",
        str(dest),
    ]
    for key, value in _ANSWERS.items():
        args += ["--data", f"{key}={value}"]
    for capability in composition.capabilities:
        args += ["--capability", capability]
    if not composition.capabilities:
        args.append("--no-capabilities")
    for platform in composition.platforms:
        args += ["--platform", platform]
    if not composition.platforms:
        args.append("--no-platforms")
    if "github" in composition.platforms:
        args += ["--component-option", "github.organisation=pairing-org"]
    if "coverage" in composition.capabilities:
        args += ["--component-option", "coverage.fail_under=80"]
    return run(args, dest.parent, env=env)


def _generate(installation: Installation, composition: Composition, dest: Path) -> None:
    result = _run_new(installation, composition, dest)
    assert_success(
        result, context=f"{installation.label}: create-forge new {composition.slug}"
    )


@pytest.fixture(scope="module")
def released_clients(
    tmp_path_factory: pytest.TempPathFactory, candidate_artefacts: dict[str, Path]
) -> dict[str, Installation]:
    root = tmp_path_factory.mktemp("released-clients")
    published = _install(root, "client-published", RELEASED_CLIENT)
    candidate = _install(root, "client-candidate", RELEASED_CLIENT)
    swapped = run(
        [
            "uv",
            "pip",
            "install",
            "--python",
            str(candidate.python),
            "--reinstall-package",
            "forge-template",
            str(candidate_artefacts["wheel"]),
        ],
        REPO_ROOT,
    )
    assert_success(swapped, context="replace forge-template with the candidate wheel")
    return {"published": published, "candidate": candidate}


def _engine_probe(installation: Installation, cwd: Path, code: str) -> str:
    result = run([str(installation.python), "-c", code], cwd)
    assert_success(result, context=f"{installation.label}: engine probe")
    return result.stdout.strip()


def _engine_origin(installation: Installation, cwd: Path) -> str:
    return _engine_probe(
        installation,
        cwd,
        "import forge_template, importlib.util as u; "
        "print(u.find_spec('forge_template._discovery') is not None)",
    )


def _engine_version(installation: Installation, cwd: Path) -> str:
    return _engine_probe(
        installation,
        cwd,
        "import importlib.metadata as m; print(m.version('forge-template'))",
    )


def test_released_client_still_generates_on_its_own_engine_line(
    released_clients: dict[str, Installation], tmp_path: Path
) -> None:
    """Positive control: the released client resolves a ``0.7`` engine and
    generates with it, so the failure asserted next is the version, not the
    environment."""
    published = released_clients["published"]
    assert _engine_origin(published, tmp_path) == "True"
    assert _engine_version(published, tmp_path).startswith("0.7.")

    parent = tmp_path / "control"
    parent.mkdir()
    dest = parent / "project"
    _generate(published, _smallest("library"), dest)
    assert (dest / ".forge" / "generation.json").is_file()


def test_released_client_fails_closed_on_the_candidate_line(
    released_clients: dict[str, Installation], tmp_path: Path
) -> None:
    """The released CLI rejects the 0.8 provider before creating output."""
    candidate = released_clients["candidate"]
    assert _engine_origin(candidate, tmp_path) == "True"
    version = _candidate_version()
    assert _engine_version(candidate, tmp_path) == version

    for composition in (_smallest("library"), _smallest("fastapi")):
        parent = tmp_path / "refused" / composition.slug
        parent.mkdir(parents=True)
        dest = parent / "project"
        result = _run_new(candidate, composition, dest)
        # The message is wrapped to the terminal width.
        output = " ".join((result.stdout + result.stderr).split())
        assert result.returncode == 3, (composition.slug, output)
        assert f"Detected forge-template {version}" in output, output
        assert RELEASED_CLIENT_ENGINE_RANGE in output, output
        assert not dest.exists(), f"{composition.slug}: a refused run wrote output"


def test_released_client_doctor_reports_the_candidate_negotiation(
    released_clients: dict[str, Installation], tmp_path: Path
) -> None:
    """Doctor reports both the unsupported package and its known protocols."""
    installation = released_clients["candidate"]
    env = child_env(
        tmp_path / ".config", extra_path=venv_python(installation.venv).parent
    )
    result = run(
        [
            str(venv_console_script(installation.venv, "create-forge")),
            "doctor",
            "--json",
        ],
        tmp_path,
        env=env,
    )
    assert result.returncode == 1, result.stdout + result.stderr
    report = json.loads(result.stdout)
    integration = report["integration"]
    assert report["ok"] is False
    assert integration["engine_package"] == _candidate_version()
    assert integration["engine_range"] == RELEASED_CLIENT_ENGINE_RANGE
    assert integration["projectspec_protocol"]["detected"] == "1"
    assert integration["component_manifest_protocol"]["detected"] == "1,2,3"
    assert integration["metadata_version"]["detected"] == 1
    checks = {check["name"]: check["ok"] for check in report["checks"]}
    assert checks["engine"] is False
    assert checks["engine negotiation"] is True
