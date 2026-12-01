# Troubleshooting

## `just: command not found`

[just](https://github.com/casey/just#installation) is installed into the project environment by
`uv sync` (as `rust-just`), so `uv run just qa` always works. To call `just` directly, install it
globally, e.g. `uv tool install rust-just` or `brew install just`.

## "... already contains files" when generating

You generated into a folder that is not empty. To add the template to that project, run again with
`existing_project=yes` (your files are never overwritten). See [Existing projects](existing_project.md).

## Tests fail with "could not connect to display" or `libEGL.so.1` missing

On a machine without a display (CI, SSH, containers) run Qt with the offscreen platform:

```bash
QT_QPA_PLATFORM=offscreen just test
```

On Debian/Ubuntu, Qt also needs some system libraries:

```bash
sudo apt-get install libegl1 libgl1 libxkbcommon0 libfontconfig1 libdbus-1-3
```

The CI workflow already does both.

## An icon does not show up

`icon("name.svg")` raises `FileNotFoundError` when the file is missing from `gui/icons/`. If it shows when
running from source but not in the PyInstaller bundle, check that its folder is listed in `datas` in the
`.spec` file. SVG icons need Qt's SVG plugin, which the PyQt6 wheels include.

## Docs site shows 404

GitHub Pages must deploy from **GitHub Actions**: Settings > Pages > Source > GitHub Actions. Then re-run
the "Documentation" workflow. On private repositories Pages needs a paid GitHub plan.

## CodeQL or zizmor fail on a private repository

Uploading results to code scanning needs GitHub Advanced Security on private repositories. The generated
workflows detect private repos: CodeQL is skipped and zizmor reports in the job log instead. The weekly
scheduled CodeQL run cannot see the repository visibility; delete the `schedule` trigger in `codeql.yml`
if it fails for you.

## `just release` says the tag already exists

Bump the version first: `uv version --bump patch`, commit, then `just release`.

## Tag push didn't publish to PyPI

- The repository must be registered as a trusted publisher on PyPI, see the
  [PyPI release checklist](pypi_release_checklist.md).
- The `pypi` environment must exist (Settings > Environments).
- Tags must match `v*`, e.g. `v0.1.0`. `just release` creates them in that form.

## Type checker reports errors

[ty](https://docs.astral.sh/ty/) is still young. You can downgrade a rule to a warning in
`pyproject.toml`, using the rule name ty prints next to the error:

```toml
[tool.ty.rules]
rule-name-from-the-error = "warn"
```
