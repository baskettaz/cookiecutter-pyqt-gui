"""Pre-generation hook: validate the answers and protect existing projects.

Runs inside the target project directory *before* any template file is written.

In "existing project" mode it records which files are already there and backs up
every file the template would overwrite. The post-generation hook restores those
backups, so an existing project is never modified, even if cookiecutter was
started without --skip-if-file-exists.
"""

import hashlib
import json
import keyword
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

PROJECT_NAME = "{{ cookiecutter.project_name }}"
PACKAGE_NAME = "{{ cookiecutter.package_name }}"
PROJECT_VERSION = "{{ cookiecutter.project_version }}"
EXISTING_PROJECT = "{{ cookiecutter.existing_project }}"
REPO_DIR = "{{ cookiecutter._repo_dir | default('') | replace('\\', '/') }}"

# Distribution names as accepted by PyPI (PEP 508), also safe as a folder name.
PROJECT_REGEX = re.compile(r"^([A-Za-z0-9]|[A-Za-z0-9][A-Za-z0-9._-]*[A-Za-z0-9])$")
SKIP_DIRS = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".mypy_cache",
    ".ruff_cache",
}
TEMPLATE_DIR_NAME = "{{ '{{cookiecutter.project_name}}' }}"


def is_true(value: str) -> bool:
    return value.strip().lower() in {"true", "yes", "y", "1", "on"}


def state_dir(project_dir: Path) -> Path:
    """Scratch directory shared with the post-generation hook."""
    digest = hashlib.sha1(str(project_dir).encode()).hexdigest()[:16]
    return Path(tempfile.gettempdir()) / "cookiecutter-pyqt-gui" / digest


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    sys.exit(1)


def validate() -> None:
    if not PROJECT_REGEX.match(PROJECT_NAME):
        fail(
            f"project_name {PROJECT_NAME!r} is not a valid project name. Use letters, digits, "
            "'-', '_' or '.', starting and ending with a letter or digit (e.g. my-qt-app)."
        )
    if not PACKAGE_NAME.isidentifier() or keyword.iskeyword(PACKAGE_NAME):
        fail(
            f"package_name {PACKAGE_NAME!r} is not a valid Python module name. "
            "Use lowercase letters, digits and '_' (e.g. my_qt_app)."
        )
    if PACKAGE_NAME != PACKAGE_NAME.lower():
        print(
            f"WARNING: package_name {PACKAGE_NAME!r} is not lowercase (PEP 8 recommends lowercase)."
        )


def walk_files(root: Path) -> list[str]:
    files = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            files.append((Path(dirpath) / name).relative_to(root).as_posix())
    return files


def template_files() -> list[str] | None:
    """Relative paths the template will write, or None if the template dir is unknown."""
    if not REPO_DIR:
        return None
    template_root = Path(REPO_DIR) / TEMPLATE_DIR_NAME
    if not template_root.is_dir():
        return None
    rendered = []
    for rel in walk_files(template_root):
        rendered.append(
            rel.replace("{{ '{{cookiecutter.project_name}}' }}", PROJECT_NAME)
            .replace("{{ '{{cookiecutter.package_name}}' }}", PACKAGE_NAME)
            .replace("{{ '{{cookiecutter.project_version}}' }}", PROJECT_VERSION)
        )
    return rendered


def protect_existing_project(project_dir: Path) -> None:
    existing = walk_files(project_dir)
    state = state_dir(project_dir)
    shutil.rmtree(state, ignore_errors=True)
    backup = state / "backup"
    backup.mkdir(parents=True)

    # Back up what the template would overwrite. If the template file list is not
    # available, back up every existing file (slower, but still safe).
    targets = template_files()
    to_backup = existing if targets is None else sorted(set(existing) & set(targets))
    for rel in to_backup:
        destination = backup / rel
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(project_dir / rel, destination)

    (state / "state.json").write_text(
        json.dumps(
            {
                "existing": existing,
                "backed_up": to_backup,
                "had_git": (project_dir / ".git").exists(),
            }
        ),
        encoding="utf-8",
    )
    print(
        f"Existing project: {len(existing)} files found, {len(to_backup)} would be overwritten and are protected."
    )


def main() -> None:
    validate()
    project_dir = Path.cwd()
    existing = walk_files(project_dir)

    if is_true(EXISTING_PROJECT):
        protect_existing_project(project_dir)
    elif existing or (project_dir / ".git").exists():
        fail(
            f"{project_dir} already contains files. To add the template to an existing project, run again "
            "with existing_project=yes (your files are never overwritten), e.g.\n"
            "  cookiecutter gh:baskettaz/cookiecutter-pyqt-gui -o <parent-dir> -f -s "
            f"project_name={project_dir.name} existing_project=yes"
        )
    else:
        shutil.rmtree(state_dir(project_dir), ignore_errors=True)


if __name__ == "__main__":
    main()
