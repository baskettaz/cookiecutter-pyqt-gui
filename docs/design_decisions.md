# Design Decisions

This template is opinionated. Here's why it makes the choices it does.

## No pre-commit hooks

CI is the enforcement layer, not your commit history. `just qa` runs the same checks locally when you want them. The difference is that `just qa` doesn't stand between you and saving your work.

Pre-commit hooks punish frequent committers. If you commit every 5 minutes (good), you pay 12x the hook tax of someone who commits once an hour. They break during interactive rebases, firing on every replayed commit. And they're bypassable with `--no-verify`, so you can't rely on them anyway. CI is where enforcement actually happens.

## justfile, not Makefile

[just](https://github.com/casey/just) is a command runner, not a build system. It doesn't track file timestamps or have implicit rules. `just qa` means "run these commands in order," which is exactly what you want for a development workflow. Makefiles can do this too, but you're fighting the tool's assumptions about build artifacts the whole time.

## ruff, not black + isort + flake8

[ruff](https://docs.astral.sh/ruff/) replaces three tools with one. It formats (replacing black), sorts imports (replacing isort), and lints (replacing flake8 and its plugin ecosystem). Configuration is one `[tool.ruff]` section in `pyproject.toml` instead of three separate configs.

## ty, not mypy

[ty](https://docs.astral.sh/ty/) is a new type checker from the Astral team (the same people behind ruff and uv). It's fast, has all rules enabled by default, and supports watch mode (`just type-check-watch`). It's newer than mypy and the ecosystem is still catching up, but for a new project starting fresh, it's the right default.

## uv, not pip + virtualenv + pip-tools

[uv](https://docs.astral.sh/uv/) handles virtual environments, dependency resolution, locking, and Python version management in one tool. No more `python -m venv`, `pip install -r requirements-dev.txt`, `pip-compile`. Just `uv sync`.

## No tox

`uv run --python=3.15 pytest` runs the tests on another Python version, and CI has a version matrix
(`python_version` by default). tox was valuable when managing multiple virtualenvs was hard; uv makes it trivial.

## Zensical, not Sphinx

[Zensical](https://zensical.org/) builds on MkDocs with the Material theme. You write Markdown, not reStructuredText. The docs site deploys to GitHub Pages, not Read the Docs. It is optional (`include_docs`), because many desktop apps don't need one.

## Trusted Publishers, not API tokens

PyPI publishing uses [Trusted Publishers](https://docs.pypi.org/trusted-publishers/) with OIDC. GitHub Actions proves its identity to PyPI cryptographically. No API tokens to create, rotate, or accidentally leak. Push a `v*` tag and the package ships.

## SHA-pinned actions, not version tags

Every GitHub Action is pinned by commit SHA, not by version tag like `v4`. Version tags are mutable. A compromised action could move its `v4` tag to point at malicious code, and every repo using `actions/checkout@v4` would run it on the next trigger. SHA pins are immutable. Dependabot keeps them current, with a 7-day cooldown so new releases get community vetting before they reach your repo.

## No cache in release builds

The publish workflow disables uv's built-in cache. GitHub Actions caches aren't isolated between workflows, so any workflow with code execution can write cache entries that a release workflow later restores. This is a real attack vector: in early 2026, [Cline's production releases were compromised](https://adnanthekhan.com/posts/clinejection/) through exactly this kind of cache poisoning. Building from scratch on every release costs a few extra seconds but eliminates the risk entirely.

## Built-in coverage, not codecov or coveralls

Coverage runs in CI with branch coverage and parallel mode, and the data of every matrix entry is combined. The report posts to the GitHub Actions summary. No external service to sign up for, no tokens to configure, no third-party access to your repo.

## src layout, not flat layout

Your package code lives under `src/<package>/`, not at the repo root. This prevents tests from accidentally importing local source files instead of the installed package, and eliminates an entire class of "works on my machine" bugs.

## Files on disk, not .qrc resources

PyQt6 removed `pyrcc`, the tool that compiled `.qrc` files into Python modules. Instead of depending on
PySide's `rcc` or a hand-written compiler, icons and pictures are ordinary package data loaded with
`importlib.resources`. That works the same from source, from a wheel and from a PyInstaller bundle, and
there is no generated file to keep in sync.

## pytest-qt and offscreen Qt

GUI code is tested with [pytest-qt](https://pytest-qt.readthedocs.io/). In CI, Qt runs with
`QT_QPA_PLATFORM=offscreen`, so no X server or Xvfb is needed.

## Existing projects are never modified

`existing_project=yes` backs up every file the template would overwrite and restores it afterwards, skips
the example code when the project already has Python code, and never runs git or GitHub commands. Adding
tooling to a private repository should never be able to damage it.

## GitHub repo creation is opt-in and never touches existing repos

The post-generation hook only creates a repository when you choose `private` or `public`. If the repository
already exists it is left alone: no push, no Pages or environment changes.

## Focused .gitignore, not the kitchen sink

The generated `.gitignore` covers what a Python package actually produces: `__pycache__`, `.venv`, `dist/`, `*.egg-info`, coverage files, and docs build output.
GitHub's default Python `.gitignore` is 200+ lines of entries for tools you might never use.
