"""Post-generation hook for cookiecutter-pyqt-gui.

New project:
    removes the optional parts you switched off, creates uv.lock, runs
    ``git init`` + an initial commit and, only if you asked for it, creates the
    GitHub repository (it never touches a repository that already exists).

Existing project (existing_project=yes):
    restores every file the template overwrote, removes the optional parts you
    switched off (only files the template just added), leaves your source code
    alone and does no git or GitHub operations at all.
"""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

OWNER = "{{ cookiecutter.github_username }}"
PROJECT_NAME = "{{ cookiecutter.project_name }}"
PACKAGE_NAME = "{{ cookiecutter.package_name }}"
EXISTING_PROJECT = "{{ cookiecutter.existing_project }}"
GITHUB_REPO = "{{ cookiecutter.github_repo }}"
INCLUDE_DOCS = "{{ cookiecutter.include_docs }}"
PUBLISH_TO_PYPI = "{{ cookiecutter.publish_to_pypi }}"

DOCS_FILES = ["docs/", "zensical.toml", ".github/workflows/docs.yml"]
PYPI_FILES = [".github/workflows/publish.yml"]
CODE_DIRS = ["src/", "tests/"]
# Never added to an existing project: licensing and release history are the
# owner's decision (an MIT LICENSE in a private repo would be wrong).
NOT_FOR_EXISTING = ["LICENSE", "CODE_OF_CONDUCT.md", "CHANGELOG/"]
TEMPLATE_URL = "https://github.com/baskettaz/cookiecutter-pyqt-gui/tree/main/%7B%7Bcookiecutter.project_name%7D%7D"
SKIP_DIRS = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".mypy_cache",
    ".ruff_cache",
}

COMMIT_MESSAGE = f"""\
Initial commit from cookiecutter-pyqt-gui

Generated {PROJECT_NAME} (package {PACKAGE_NAME}) from
https://github.com/baskettaz/cookiecutter-pyqt-gui
"""


def is_true(value: str) -> bool:
    return value.strip().lower() in {"true", "yes", "y", "1", "on"}


def state_dir(project_dir: Path) -> Path:
    digest = hashlib.sha1(str(project_dir).encode()).hexdigest()[:16]
    return Path(tempfile.gettempdir()) / "cookiecutter-pyqt-gui" / digest


def walk_files(root: Path) -> set[str]:
    files = set()
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            files.add((Path(dirpath) / name).relative_to(root).as_posix())
    return files


def matches(rel: str, prefixes: list[str]) -> bool:
    return any(rel == p or (p.endswith("/") and rel.startswith(p)) for p in prefixes)


def remove_files(root: Path, files: list[str]) -> None:
    for rel in files:
        (root / rel).unlink(missing_ok=True)
    # Remove directories left empty by the deletions (deepest first).
    parents = {(root / rel).parent for rel in files}
    for directory in sorted(parents, key=lambda p: len(p.parts), reverse=True):
        while directory != root and directory.is_dir() and not any(directory.iterdir()):
            directory.rmdir()
            directory = directory.parent


DOCS_GROUP = 'docs = [\n    "zensical>=0.0.41",\n]\n'


def drop_docs_dependency_group(project_dir: Path, new_files: set[str]) -> None:
    """Remove the docs dependency group from a pyproject.toml the template created."""
    pyproject = project_dir / "pyproject.toml"
    if (
        is_true(INCLUDE_DOCS)
        or "pyproject.toml" not in new_files
        or not pyproject.is_file()
    ):
        return
    text = pyproject.read_text(encoding="utf-8")
    pyproject.write_text(text.replace(DOCS_GROUP, ""), encoding="utf-8")


def optional_parts_to_remove(new_files: set[str]) -> list[str]:
    prefixes = []
    if not is_true(INCLUDE_DOCS):
        prefixes += DOCS_FILES
    if not is_true(PUBLISH_TO_PYPI):
        prefixes += PYPI_FILES
    return sorted(f for f in new_files if matches(f, prefixes))


def run(*cmd: str, timeout: int = 120) -> subprocess.CompletedProcess[str] | None:
    """Run a command, returning None when the tool is missing or times out."""
    if not shutil.which(cmd[0]):
        return None
    try:
        return subprocess.run(
            cmd, capture_output=True, text=True, check=False, timeout=timeout
        )
    except (OSError, subprocess.TimeoutExpired):
        return None


# --------------------------------------------------------------------------- existing project


def finish_existing_project(project_dir: Path) -> None:
    state = state_dir(project_dir)
    state_file = state / "state.json"
    if not state_file.is_file():
        print(
            "ERROR: state from the pre-generation hook is missing, cannot verify your files.",
            file=sys.stderr,
        )
        sys.exit(1)
    data = json.loads(state_file.read_text(encoding="utf-8"))
    existing: set[str] = set(data["existing"])

    # 1. Put back every file the template overwrote: existing files win.
    for rel in data["backed_up"]:
        shutil.copy2(state / "backup" / rel, project_dir / rel)

    new_files = walk_files(project_dir) - existing

    # 2. Drop optional parts you switched off (only files the template just added).
    to_remove = optional_parts_to_remove(new_files)
    to_remove += sorted(f for f in new_files if matches(f, NOT_FOR_EXISTING))

    # 3. Leave your code alone: if the project already has Python code, do not add the
    #    example application and tests next to it.
    has_python_code = any(f.endswith(".py") for f in existing)
    skeleton_removed = False
    if has_python_code:
        skeleton = sorted(f for f in new_files if matches(f, CODE_DIRS))
        to_remove += skeleton
        skeleton_removed = bool(skeleton)

    remove_files(project_dir, to_remove)
    drop_docs_dependency_group(project_dir, new_files)
    added = sorted(new_files - set(to_remove))
    kept = sorted(set(data["backed_up"]))
    shutil.rmtree(state, ignore_errors=True)

    print()
    print(f"Added {len(added)} file(s) to {project_dir}:")
    for rel in added:
        print(f"  + {rel}")
    if kept:
        print(f"Kept your version of {len(kept)} file(s) the template also provides:")
        for rel in kept:
            print(f"  = {rel}")
    if skeleton_removed:
        print(
            "Your project already has Python code, so the example app in src/ and tests/ was not added."
        )
        print(
            f"Point {PACKAGE_NAME}.spec at your entry script before running `just bundle`."
        )
    print()
    print(
        "No git or GitHub changes were made. Review the new files with `git status`, then:"
    )
    if kept:
        print(
            "  - merge what you need from the template's versions of the kept files, e.g."
        )
        print("    the dependency groups and [tool.*] sections of pyproject.toml:")
        print(f"    {TEMPLATE_URL}")
    print("  - on a private repo without GitHub Advanced Security, CodeQL is skipped")
    print("  - uv sync && just qa")


# --------------------------------------------------------------------------- new project


def create_lock_file() -> None:
    result = run("uv", "lock", timeout=300)
    if result is None:
        print("  uv not found (or timed out), run `uv lock` yourself.")
    elif result.returncode == 0:
        print("  uv.lock created")
    else:
        print(f"  Could not create uv.lock: {result.stderr.strip()}")


def git_init_and_commit() -> bool:
    if run("git", "--version") is None:
        print("  git not found, skipping repository initialisation.")
        return False
    for cmd in (
        ("git", "init", "-b", "main"),
        ("git", "add", "."),
        ("git", "commit", "-m", COMMIT_MESSAGE),
    ):
        result = run(*cmd)
        if result is None or result.returncode != 0:
            error = result.stderr.strip() if result else "command failed"
            print(f"  `{' '.join(cmd[:2])}` failed: {error}")
            print("  Finish by hand: git init -b main && git add . && git commit")
            return False
    print("  Git repository initialised with an initial commit")
    return True


def project_description() -> str:
    try:
        pyproject = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))
        return str(pyproject["project"].get("description", ""))
    except (OSError, KeyError, tomllib.TOMLDecodeError):
        return ""


def create_github_repo() -> bool:
    """Create the repo from the local one and push. Never modifies an existing repo."""
    repo = f"{OWNER}/{PROJECT_NAME}"
    if run("gh", "--version") is None:
        print(
            f"  gh CLI not found. Create the repo by hand: https://github.com/new?name={PROJECT_NAME}&owner={OWNER}"
        )
        return False
    exists = run("gh", "repo", "view", repo, "--json", "name")
    if exists is not None and exists.returncode == 0:
        print(f"  {repo} already exists on GitHub, leaving it untouched.")
        print(
            f"  Connect it yourself: git remote add origin https://github.com/{repo}.git && git push -u origin main"
        )
        return False
    result = run(
        "gh", "repo", "create", repo, f"--{GITHUB_REPO}",
        "--description", project_description(), "--source", ".", "--remote", "origin", "--push",
    )  # fmt: skip
    if result is None or result.returncode != 0:
        print(
            f"  Could not create {repo}: {result.stderr.strip() if result else 'gh failed'}"
        )
        return False
    print(f"  Created {GITHUB_REPO} repo https://github.com/{repo} and pushed main")
    return True


def configure_github(repo: str) -> None:
    if is_true(INCLUDE_DOCS):
        result = run(
            "gh",
            "api",
            f"repos/{repo}/pages",
            "-X",
            "POST",
            "-f",
            "build_type=workflow",
        )
        if result is not None and result.returncode == 0:
            print("  GitHub Pages enabled (source: GitHub Actions)")
        else:
            print("  Enable Pages by hand: Settings > Pages > Source > GitHub Actions")
            if GITHUB_REPO == "private":
                print("  (Pages on private repos needs a paid GitHub plan.)")
    if is_true(PUBLISH_TO_PYPI):
        result = run("gh", "api", f"repos/{repo}/environments/pypi", "-X", "PUT")
        if result is not None and result.returncode == 0:
            print("  GitHub environment 'pypi' created")
        else:
            print(
                "  Create the environment by hand: Settings > Environments > New environment > pypi"
            )


def print_pypi_instructions() -> None:
    print()
    print("  To publish to PyPI, add a pending trusted publisher at")
    print("  https://pypi.org/manage/account/publishing/ with:")
    print(f"    PyPI project name:  {PROJECT_NAME}")
    print(f"    Owner:              {OWNER}")
    print(f"    Repository:         {PROJECT_NAME}")
    print("    Workflow:           publish.yml")
    print("    Environment:        pypi")
    print("  Then release with: just release")


def finish_new_project(project_dir: Path) -> None:
    files = walk_files(project_dir)
    remove_files(project_dir, optional_parts_to_remove(files))
    drop_docs_dependency_group(project_dir, files)
    create_lock_file()
    committed = git_init_and_commit()
    if committed and GITHUB_REPO in {"private", "public"} and create_github_repo():
        configure_github(f"{OWNER}/{PROJECT_NAME}")
    if is_true(PUBLISH_TO_PYPI):
        print_pypi_instructions()
    print()
    print(f"Done! cd {PROJECT_NAME} && uv sync && just run")


if __name__ == "__main__":
    directory = Path.cwd()
    if is_true(EXISTING_PROJECT):
        finish_existing_project(directory)
    else:
        finish_new_project(directory)
