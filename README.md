# cookiecutter-pyqt-gui

A [Cookiecutter](https://github.com/cookiecutter/cookiecutter) template for PyQt6 desktop applications,
managed with [uv](https://docs.astral.sh/uv/) and [just](https://github.com/casey/just).

> Still young: expect changes between versions.

## New project

```bash
uvx cookiecutter gh:baskettaz/cookiecutter-pyqt-gui
cd my-qt-app
uv sync
just run
```

You get a `src/` layout package with a working main window, pytest-qt tests, ruff + ty,
coverage, a PyInstaller spec (`just bundle`), GitHub Actions (CI, CodeQL, zizmor, docs, optional PyPI
publishing) and Dependabot.

## Existing project

Add the tooling to a project you already have. Your files are never overwritten, your code is not touched
and no git/GitHub commands are run:

```bash
cd ~/code/my-app
uvx cookiecutter gh:baskettaz/cookiecutter-pyqt-gui -o .. -f -s \
    project_name=my-app existing_project=yes
```

`project_name` must be the folder name. See [docs/existing_project.md](docs/existing_project.md).

## Documentation

- [Tutorial](docs/tutorial.md)
- [Prompts](docs/prompts.md)
- [Project structure](docs/project_structure.md)
- [Using the template on an existing project](docs/existing_project.md)
- [Design decisions](docs/design_decisions.md)
- [GitHub Actions](docs/github_actions.md)
- [Troubleshooting](docs/troubleshooting.md)

## Developing the template

```bash
uv sync
just test        # bakes projects and checks them
just bake        # sample project in output/
```
