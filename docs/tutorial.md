# Tutorial

By the end of this tutorial you'll have a PyQt6 application that runs, is tested in CI and can be bundled
into a standalone app. It takes about 10 minutes.

Already have a project? See [Existing projects](existing_project.md) instead.

## Prerequisites

- [uv](https://docs.astral.sh/uv/getting-started/installation/) (it installs Python for you)
- [just](https://github.com/casey/just#installation) (also available as `uvx --from rust-just just`)
- [git](https://git-scm.com/)
- Optional: [gh](https://cli.github.com/) to create the GitHub repo automatically

## Step 1: Generate the project

```bash
uvx cookiecutter gh:baskettaz/cookiecutter-pyqt-gui
```

Answer the [prompts](prompts.md):

```
  [1/12] Your full name (author, LICENSE) (Your Name): Jane Doe
  [2/12] Your email (author) (you@example.com): jane@example.com
  [3/12] GitHub user or organisation that owns the repo (your-github-username): janedoe
  [4/12] Project / distribution name = folder name (e.g. my-qt-app) (my-qt-app): image-viewer
  [5/12] Python import name (must be a valid identifier) (image_viewer):
  ...
  [10/12] Create a GitHub repo? (new projects only)
    1 - No, I'll do it myself
    2 - Yes, private
    3 - Yes, public
```

The post-generation hook then creates `uv.lock`, initialises git with a first commit and, if you chose
`private` or `public`, creates the GitHub repository and pushes. It never modifies a repository that
already exists on GitHub.

## Step 2: Run it

```bash
cd image-viewer
uv sync
just run
```

A window titled *image-viewer* opens.

## Step 3: Look around

| Path | What it is |
|---|---|
| `src/image_viewer/app.py` | Creates the `QApplication`, sets name/version/icon, shows the window |
| `src/image_viewer/gui/main_window.py` | The main window (menu, central widget, status bar) |
| `src/image_viewer/gui/resources.py` | `icon()` / `pixmap()` helpers for bundled files |
| `src/image_viewer/gui/icons/`, `gui/pictures/` | Your images |
| `src/image_viewer/core/`, `containers/`, `cli/` | Logic, data classes, command-line helpers |
| `tests/` | pytest-qt tests |
| `image_viewer.spec` | PyInstaller build recipe |
| `justfile` | All commands (`just list`) |

See [Project structure](project_structure.md) for everything.

## Step 4: Change something

Add an icon to `src/image_viewer/gui/icons/open.svg` and use it in `main_window.py`:

```python
from image_viewer.gui.resources import icon

self.open_action = QAction(icon("open.svg"), "&Open...", self)
```

Add a test in `tests/test_main_window.py`:

```python
def test_open_action_has_icon(qtbot: QtBot) -> None:
    window = MainWindow()
    qtbot.addWidget(window)
    assert not window.open_action.icon().isNull()
```

Run `just qa`. It formats, lints, type-checks and runs the tests.

## Step 5: Bundle it

```bash
just bundle
```

The application is in `dist/image-viewer/`. Zip that folder to ship it. If you add new data folders,
add them to `datas` in the `.spec` file.

## Step 6: Release

1. Write the notes in `CHANGELOG/<version>.md` (optional: without it GitHub generates them).
2. Bump the version: `uv version --bump patch` and commit.
3. `just release` tags the version, pushes the tag and creates the GitHub release.

With `publish_to_pypi=yes` the tag also triggers the publish workflow. See the
[PyPI release checklist](pypi_release_checklist.md) for the one-time setup.
