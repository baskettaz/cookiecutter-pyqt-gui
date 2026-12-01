# Project structure

A project generated with the default answers (`project_name=my-qt-app`):

```
my-qt-app/
├── .github/
│   ├── ISSUE_TEMPLATE/            bug report, feature request
│   ├── workflows/
│   │   ├── ci.yml                 lint, type check, tests (headless Qt), coverage
│   │   ├── codeql.yml             code scanning (skipped on private repos)
│   │   ├── docs.yml               docs site to GitHub Pages     (include_docs)
│   │   ├── publish.yml            PyPI on v* tags               (publish_to_pypi)
│   │   └── zizmor.yml             workflow security audit
│   ├── dependabot.yml             GitHub Actions + uv dependencies
│   └── pull_request_template.md
├── CHANGELOG/0.1.0.md             release notes, read by `just release`
├── docs/index.md                  docs site content          (include_docs)
├── scripts/
│   ├── clean.py                   cross-platform `just clean`
│   └── release.py                 tag + GitHub release
├── src/my_qt_app/
│   ├── __init__.py                __version__ from the installed metadata
│   ├── __main__.py                `python -m my_qt_app`, PyInstaller entry point
│   ├── app.py                     main(): QApplication + main window
│   ├── py.typed
│   ├── cli/                       command-line helpers
│   ├── containers/                dataclasses / models
│   ├── core/                      logic without widgets
│   └── gui/
│       ├── main_window.py
│       ├── resources.py           icon(), pixmap(), resource_path()
│       ├── icons/app.svg
│       └── pictures/
├── tests/
│   ├── test_main_window.py
│   └── test_resources.py
├── .editorconfig  .gitignore  .python-version
├── CODE_OF_CONDUCT.md  LICENSE  README.md
├── justfile
├── my_qt_app.spec                 PyInstaller recipe
├── pyproject.toml
├── uv.lock                        created by the hook
└── zensical.toml                  (include_docs)
```

## src layout

Code lives in `src/<package>/`. Tests import the installed package (uv installs it in editable mode), so a
test can never pass by accident because of a stray file in the project root.

## Resources

PyQt6 dropped the `pyrcc` resource compiler, so the template does not use `.qrc` files. Files in
`gui/icons/` and `gui/pictures/` are part of the package and are loaded through `importlib.resources`:

```python
from my_qt_app.gui.resources import icon, pixmap, resource_path

button.setIcon(icon("save.svg"))
label.setPixmap(pixmap("logo.png"))
style = open(resource_path("icons", "style.qss")).read()
```

The wheel includes them automatically, and the `.spec` file copies both folders into the PyInstaller bundle.

## Justfile commands

| Command | What it does |
|---|---|
| `just run` | Start the application |
| `just qa` | Format, lint, type-check and test (the daily driver) |
| `just lint` | Format check + lint without changing files (what CI runs) |
| `just test [args]` | Run pytest, e.g. `just test -k window` |
| `just pdb [args]` | Run pytest and open the debugger on failure |
| `just type-check` / `type-check-concise` / `type-check-watch` | ty |
| `just coverage` | Tests with coverage, HTML report in `htmlcov/` |
| `just docs-serve` / `docs-build` | Docs site (with `include_docs`) |
| `just build` | sdist + wheel in `dist/` |
| `just bundle` | Standalone app with PyInstaller in `dist/<project_name>/` |
| `just release` | Tag the version and create a GitHub release |
| `just publish` | Manual PyPI upload (with `publish_to_pypi`) |
| `just uv-update` | Upgrade all locked dependencies |
| `just clean` | Remove build, test and cache files |

The justfile sets a PowerShell shell on Windows, and every command goes through `uv run`, so the same
commands work on Windows, macOS and Linux.

## pyproject.toml

- `dependencies` contains only what the app needs at runtime: `pyqt6`.
- Dev tools are in dependency groups: `dev` (= `lint` + `test` + `tools`, installed by `uv sync`), `docs`
  and `bundle` (installed on demand by `just docs-*` and `just bundle`).
- `[project.gui-scripts]` installs a `my-qt-app` launcher.
- The build backend is hatchling, packaging `src/my_qt_app`.
- `[tool.coverage]` measures the package with branch coverage; raise `fail_under` as tests grow.
- `[tool.pytest.ini_options]` sets `qt_api = "pyqt6"` for pytest-qt.
