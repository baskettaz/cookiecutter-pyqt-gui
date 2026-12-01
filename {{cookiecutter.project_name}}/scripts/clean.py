# /// script
# requires-python = ">=3.10"
# ///
"""Remove build, test and Python artifacts. Works on Windows, macOS and Linux.

Usage: python scripts/clean.py [build] [pyc] [test]   (no argument = everything)
"""

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP = {".git", ".venv"}

PATTERNS = {
    "build": ["build", "dist", ".eggs", "*.egg-info", "src/*.egg-info", "site"],
    "pyc": ["__pycache__", "*.pyc", "*.pyo", "*~"],
    "test": [".coverage", ".coverage.*", "htmlcov", ".pytest_cache", ".ruff_cache"],
}


def remove(path: Path) -> None:
    if any(part in SKIP for part in path.relative_to(ROOT).parts):
        return
    print(f"removing {path.relative_to(ROOT)}")
    if path.is_dir():
        shutil.rmtree(path, ignore_errors=True)
    else:
        path.unlink(missing_ok=True)


def main(groups: list[str]) -> None:
    for group in groups or list(PATTERNS):
        if group not in PATTERNS:
            sys.exit(f"unknown group {group!r}, choose from {', '.join(PATTERNS)}")
        recursive = group == "pyc"
        for pattern in PATTERNS[group]:
            matches = ROOT.rglob(pattern) if recursive else ROOT.glob(pattern)
            for path in list(matches):
                if path.exists():
                    remove(path)


if __name__ == "__main__":
    main(sys.argv[1:])
