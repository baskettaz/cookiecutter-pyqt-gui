# Justfile for developing the cookiecutter-pyqt-gui template itself.

set windows-shell := ["powershell.exe", "-NoLogo", "-NoProfile", "-Command"]

# Show available commands
list:
    @just --list

alias t := test
alias d := docs-serve

# Lint the template repo and run the template tests
qa:
    uv run ruff format .
    uv run ruff check . --fix
    uv run pytest

# Run the template tests (extra arguments go to pytest, e.g. `just test -m "not slow"`)
test *ARGS:
    uv run pytest {{ARGS}}

# Generate a sample project into output/ with the default answers
bake *ARGS:
    uv run cookiecutter . --no-input -f -o output {{ARGS}}

# Add the template to an existing project folder without touching its files
apply DIR *ARGS:
    uv run python scripts/apply.py "{{DIR}}" {{ARGS}}

# Serve the template docs locally with live reload
docs-serve:
    uv run --group docs zensical serve

# Build the template docs
docs-build:
    uv run --group docs zensical build --clean

# Tag the current version and create a GitHub release
release:
    uv run scripts/release.py

# Remove generated sample projects and caches
clean:
    uv run python -c "import shutil; [shutil.rmtree(p, ignore_errors=True) for p in ('output', '.pytest_cache', '.ruff_cache', 'site')]"
