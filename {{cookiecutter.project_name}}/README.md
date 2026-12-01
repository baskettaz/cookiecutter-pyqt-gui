# {{ cookiecutter.project_name }}

{{ cookiecutter.project_description }}

## Run it

```bash
uv sync
just run            # or: uv run python -m {{ cookiecutter.package_name }}
```

## Develop

| Command | What it does |
|---|---|
| `just qa` | Format, lint, type-check and test |
| `just test` | Run the tests (`just test -k window` passes arguments to pytest) |
| `just coverage` | Tests with coverage, HTML report in `htmlcov/` |
| `just bundle` | Standalone app with PyInstaller in `dist/{{ cookiecutter.project_name }}/` |
| `just release` | Tag the version in `pyproject.toml` and create a GitHub release |
| `just list` | All commands |

Code lives in `src/{{ cookiecutter.package_name }}/`:

- `app.py` creates the `QApplication` and shows the main window
- `gui/` holds windows and widgets; put icons in `gui/icons/` and pictures in `gui/pictures/`,
  then load them with `gui.resources.icon("name.svg")` / `pixmap("name.png")`
- `core/`, `containers/`, `cli/` are for logic, data classes and command-line helpers

Tests use [pytest-qt](https://pytest-qt.readthedocs.io/). On a machine without a display, run them with
`QT_QPA_PLATFORM=offscreen`.

## License

MIT, see [LICENSE](LICENSE).

---

Created by [{{ cookiecutter.full_name }}](https://github.com/{{ cookiecutter.github_username }}) with
[cookiecutter-pyqt-gui](https://github.com/baskettaz/cookiecutter-pyqt-gui).
