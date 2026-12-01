# Existing projects

You can add this template's tooling (justfile, GitHub workflows, Dependabot, ruff/ty/pytest configuration,
PyInstaller spec, docs site, ...) to a project you are already working on, including a private repository.

## Guarantees

With `existing_project=yes`:

- **No existing file is changed.** Before generating, the pre-generation hook backs up every file the
  template would overwrite; the post-generation hook puts them back. This holds even if you forget
  `-s` / `--skip-if-file-exists`.
- **Your code is left alone.** If the project already contains Python files, the example application in
  `src/` and its tests in `tests/` are not added.
- **No licensing or release history is added.** `LICENSE`, `CODE_OF_CONDUCT.md` and `CHANGELOG/` are
  skipped, because they are the owner's decision.
- **No git or GitHub commands are run.** No `git init`, no commit, no repo creation, no settings changes.
  `github_repo` is ignored.
- **Optional parts you switch off are removed only if the template just added them.** With
  `include_docs=no`, your own `docs/` folder is kept.

Without `existing_project=yes`, generating into a folder that already has files stops with an error,
so you cannot overwrite a project by accident.

## How to run it

`project_name` must be the name of the project folder, and the output directory is its parent:

```bash
cd ~/code/my-app
uvx cookiecutter gh:baskettaz/cookiecutter-pyqt-gui -o .. -f -s \
    project_name=my-app existing_project=yes
```

`-f` (`--overwrite-if-exists`) lets cookiecutter write into the existing folder, `-s`
(`--skip-if-file-exists`) makes it skip files that are already there.

From a clone of this template there is a shortcut that fills in those flags:

```bash
just apply ~/code/my-app                        # asks the remaining questions
just apply ~/code/my-app --no-input include_docs=no
```

## What you get

The hook prints what it added and which files it kept. Typically:

```
Added 17 file(s) to /home/me/code/my-app:
  + .editorconfig
  + .github/workflows/ci.yml
  + justfile
  + my_app.spec
  ...
Kept your version of 2 file(s) the template also provides:
  = README.md
  = pyproject.toml
```

## After applying

1. Review with `git status` / `git diff`. Nothing is committed.
2. Merge what you want from the template's
   [`pyproject.toml`](https://github.com/baskettaz/cookiecutter-pyqt-gui/blob/main/%7B%7Bcookiecutter.project_name%7D%7D/pyproject.toml)
   into yours: the `[dependency-groups]` (lint, test, tools, docs, bundle), `[tool.ruff]`,
   `[tool.coverage]` and `[tool.pytest.ini_options]` sections.
3. If your code is not in `src/<package>/`, change the paths in `<package>.spec` (entry script and
   `datas`) and `source_pkgs` in `[tool.coverage.run]`.
4. Run `uv sync` and `just qa`.

## Private repositories

- CodeQL needs GitHub Advanced Security on private repositories, so the CodeQL job is skipped there.
- zizmor reports in the job log (and fails on findings) instead of uploading to code scanning.
- GitHub Pages on a private repository needs a paid plan. Use `include_docs=no` if you do not have one.
