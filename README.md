# forge-template

[![PyPI](https://img.shields.io/pypi/v/forge-template)](https://pypi.org/project/forge-template/)

Project templates and a Python composition engine for libraries, command-line
applications, Data Science projects, Streamlit apps, Batch jobs, and FastAPI services.

**[Read the Forge user guide](https://sandsy09.github.io/create-forge/)**
for installation, project recipes, and troubleshooting.

## How the repositories fit together

| Repository | What it provides |
| --- | --- |
| **forge-template** | The generated project content and composition engine. |
| [create-forge](https://github.com/Sandsy09/create-forge) | The CLI for selecting templates, answering questions, and writing projects. |

The CLI installs the engine automatically. These examples use
`create-forge 0.6.1` with `forge-template 0.7.0`. The CLI supports
`forge-template>=0.7,<0.8`. Generated projects have their own dependencies.
[CLI release](https://pypi.org/project/create-forge/0.6.1/) ·
[Engine release](https://pypi.org/project/forge-template/0.7.0/)

## Generate a project

Install Git and a uv version in the range `>=0.13.4,<0.14`. The CLI needs
Python 3.11 or newer, which uv can install. Set your Git name and email before
generating so the CLI can create the initial commit.
[Install uv](https://docs.astral.sh/uv/getting-started/installation/)

Run `uvx create-forge@0.6.1 new` to choose a project type interactively. Use
`--archetype` with `--yes` to generate without prompts.

```bash
uvx create-forge@0.6.1 new "My Library" --archetype library --yes --data license=mit
cd my-library
uv run --locked poe check
```

For regular use, install the exact pair and run `create-forge` directly.

```bash
uv tool install "create-forge==0.6.1" --with "forge-template==0.7.0"
```

Check the install with `create-forge --version`. If your shell cannot find
the command, run `uv tool update-shell` and open a new terminal.

## Supported archetypes

The released CLI pair above supports `create-forge new` and
`create-forge update` for the following archetypes.

| Archetype | `--archetype` | Generated starting point |
| --- | --- | --- |
| Library | `library` | Installable package with three packaging modes. |
| CLI Application | `cli` | Typer application, console command, and command tests. |
| Data Science | `data-science` | Starter notebook and ignored data and model directories. Requires Jupyter. |
| [Streamlit](docs/streamlit-archetype.md) | `streamlit` | Streamlit app with a test that renders the starter page. |
| [Batch Job](docs/batch-archetype.md) | `batch` | Runnable job with tracked sample input and an execution test. |

The source provider also includes [FastAPI Service](docs/fastapi-archetype.md)
for the `0.8.0` release. CLI support is tracked in
[create-forge #274](https://github.com/Sandsy09/create-forge/issues/274).

Each includes a Python package, a uv lockfile, Ruff, mypy, pytest, and Poe
tasks. Use `--capability jupyter` for notebook tooling and
`--capability scientific-python` for NumPy, pandas, Matplotlib, and
scikit-learn. Use `uvx create-forge@0.6.1 list` to see the available components.

```bash
uvx create-forge@0.6.1 new "My Analysis" --archetype data-science --capability jupyter --yes --data license=mit
cd my-analysis
uv run --locked poe check
```

Keep `.forge/generation.json` committed. From a clean project directory,
`uvx create-forge@0.6.1 update --dry-run` shows the planned file changes.
Run `uvx create-forge@0.6.1 update` to apply them, then review the diff.
[Project recipes](https://sandsy09.github.io/create-forge/projects/) ·
[Update guide](https://sandsy09.github.io/create-forge/updates/)

## Generate a Library with Copier directly

The direct Copier template generates an updatable Library from a Git tag.

```bash
uvx copier copy gh:Sandsy09/forge-template copier-library \
  --trust --vcs-ref v0.7.0 --defaults --data "project_name=Copier Library"
cd copier-library
uv run poe check
```

Remove `--defaults` to answer the template's questions interactively.
`--trust` allows the template's tasks to initialise Git, make local commits,
install dependencies, and install hooks. Only run template code you trust.
Keep `.copier-answers.yml` committed and run `uvx copier update --trust`
from the project directory when you want to move to a newer tag.
[Copier through create-forge](https://sandsy09.github.io/create-forge/installation/#add-the-legacy-copier-route)

## Use the engine from Python

For your own generator or organisation-specific client:

```bash
uv add "forge-template==0.7.0"
```

The [public engine API](docs/template-engine-api.md) discovers components,
validates requests, and renders files in memory. Your client handles
filesystem writes and command execution. Start with the
[reference index](https://sandsy09.github.io/create-forge/reference/) and its
independent downstream-client example.

## What's next

Follow [open work](https://github.com/Sandsy09/forge-template/issues) and
[releases](https://github.com/Sandsy09/forge-template/releases), or suggest a
useful project type or capability.

## Feedback and contributing

- [Report generated-content bugs or request capabilities](https://github.com/Sandsy09/forge-template/issues/new/choose).
- [Correct this repo's documentation](https://github.com/Sandsy09/forge-template/issues/new?template=documentation.yml).
- [Suggest a shared guide or example](https://github.com/Sandsy09/create-forge/issues/new?template=documentation.yml).
- [Report a CLI problem](https://github.com/Sandsy09/create-forge/issues/new/choose).

See [CONTRIBUTING.md](CONTRIBUTING.md) for development and PR checks and
[docs/invariants.md](docs/invariants.md) before changing generated content.
Report vulnerabilities through [SECURITY.md](SECURITY.md).

## License

MIT — see [LICENSE](LICENSE).
