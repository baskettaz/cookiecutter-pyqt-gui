# cookiecutter-pyqt-gui

A Cookiecutter template for PyQt6 desktop applications. It started as a fork of
[cookiecutter-pypackage](https://github.com/audreyfeldroy/cookiecutter-pypackage) and is reworked for GUI
applications (highly opinionated).

It works in two ways:

- **New project**: answer a few [prompts](prompts.md) and get a project that runs, tests and builds,
  with git and (optionally) a GitHub repo already set up.
- **Existing project**: add the tooling to a project you already have. Your files are never overwritten,
  your code is left alone and no git or GitHub commands are run. See
  [Existing projects](existing_project.md).

## What a generated project contains

**A GUI that runs.** `src/<package>/app.py` creates the `QApplication`, `gui/main_window.py` has a main
window with a menu and status bar. `just run` starts it.

**Resources without a build step.** Put icons in `gui/icons/` and pictures in `gui/pictures/` and load
them with `gui.resources.icon("name.svg")`. No `.qrc` file and no `rcc`, because PyQt6 no longer ships
`pyrcc`. The same code works from source, from an installed wheel and from a PyInstaller bundle.

**A real development workflow.** [uv](https://docs.astral.sh/uv/) manages dependencies,
[just](https://github.com/casey/just) runs the commands: `just qa` formats and lints with
[ruff](https://docs.astral.sh/ruff/), type-checks with [ty](https://docs.astral.sh/ty/) and runs
[pytest](https://docs.pytest.org/) with [pytest-qt](https://pytest-qt.readthedocs.io/).

**A standalone app.** `just bundle` builds a folder you can ship with
[PyInstaller](https://pyinstaller.org/), using the `<package>.spec` file in the project.

**CI that understands Qt.** Tests run headless on GitHub Actions with the `offscreen` Qt platform.
Actions are pinned by SHA, permissions are minimal, and CodeQL and zizmor adapt to private repositories.
See [GitHub Actions](github_actions.md).

**Optional parts.** A [Zensical](https://zensical.org/) documentation site deployed to GitHub Pages and
PyPI publishing with [Trusted Publishers](https://docs.pypi.org/trusted-publishers/) are both prompts.

## Get started

The [Tutorial](tutorial.md) walks through generating a project, running it and releasing it.
If something goes wrong, check [Troubleshooting](troubleshooting.md).
