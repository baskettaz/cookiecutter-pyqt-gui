# /// script
# requires-python = ">=3.11"
# ///
"""Tag the current version and create a GitHub release.

Release notes come from CHANGELOG/<version>.md when that file exists
(a leading "# Title" line becomes the release title); otherwise GitHub
generates the notes from the merged pull requests.
"""

import subprocess
import sys
import tomllib
from pathlib import Path


def execute(*cmd: str) -> None:
    print(f"$ {' '.join(cmd)}")
    subprocess.run(cmd, check=True)


def main() -> None:
    pyproject = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))
    name = pyproject["project"]["name"]
    version = pyproject["project"]["version"]
    tag = f"v{version}"
    title = f"{name} {version}"

    existing = subprocess.run(
        ["git", "tag", "--list", tag], capture_output=True, text=True, check=True
    )
    if existing.stdout.strip():
        sys.exit(
            f"Tag {tag} already exists. Bump the version first (uv version --bump patch)."
        )

    notes_args = ["--generate-notes"]
    notes_path = Path("CHANGELOG") / f"{version}.md"
    if notes_path.is_file():
        lines = notes_path.read_text(encoding="utf-8").splitlines(keepends=True)
        if lines and lines[0].startswith("# "):
            title = lines[0].lstrip("# ").strip()
            lines = lines[1:]
        notes_args = ["--notes", "".join(lines).strip()]
    else:
        print(f"No {notes_path} found, letting GitHub generate the release notes.")

    execute("git", "tag", "-a", tag, "-m", f"Release {tag}")
    execute("git", "push", "origin", tag)
    execute(
        "gh", "release", "create", tag, "--verify-tag", "--title", title, *notes_args
    )


if __name__ == "__main__":
    main()
