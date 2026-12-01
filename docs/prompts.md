# Prompts

When you generate a project, cookiecutter asks for these values. Pass any of them on the command line
as `key=value` to skip the question, e.g. `include_docs=no`.

| Prompt | Default | Used for |
|---|---|---|
| `full_name` | `Your Name` | `pyproject.toml` author, LICENSE, docs |
| `email` | `you@example.com` | `pyproject.toml` author |
| `github_username` | `your-github-username` | Repository URLs, GitHub repo creation |
| `project_name` | `my-qt-app` | Distribution name, folder name, window title, GitHub repo name |
| `package_name` | derived from `project_name` | Import name: `src/<package_name>/` |
| `project_description` | `A PyQt6 desktop application.` | `pyproject.toml`, README, docs |
| `project_version` | `0.1.0` | `pyproject.toml`, first `CHANGELOG/<version>.md` |
| `python_version` | `3.14` | `requires-python`, `.python-version`, CI matrix |
| `existing_project` | `no` | Add the tooling to an existing project, see [Existing projects](existing_project.md) |
| `github_repo` | `none` | `private` / `public` creates the repo with `gh` and pushes (new projects only) |
| `include_docs` | `yes` | Zensical docs site + GitHub Pages workflow |
| `publish_to_pypi` | `no` | Publish workflow on `v*` tags + `pypi` environment |

## Names

`project_name` may contain letters, digits, `-`, `_` and `.`, and must start and end with a letter or digit
(the rules PyPI uses). `package_name` defaults to `project_name` in lowercase with `-`, `.` and spaces turned
into `_`, and must be a valid Python identifier that is not a keyword. Both are checked before anything is
generated.

| `project_name` | `package_name` (default) |
|---|---|
| `my-qt-app` | `my_qt_app` |
| `Image.Viewer` | `image_viewer` |

## Your own defaults

Instead of typing your name and email every time, put them in `~/.cookiecutterrc`:

```yaml
default_context:
  full_name: "Your Name"
  email: "you@example.com"
  github_username: "your-github-username"
  github_repo: "private"
```
