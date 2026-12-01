# /// script
# requires-python = ">=3.11"
# dependencies = ["cookiecutter>=2.7.1"]
# ///
"""Add the template's tooling to an existing project without changing its files.

    uv run scripts/apply.py ~/code/my-app                       # asks the remaining questions
    uv run scripts/apply.py ~/code/my-app --no-input include_docs=no
    uv run scripts/apply.py ~/code/my-app --template gh:baskettaz/cookiecutter-pyqt-gui

The folder name becomes ``project_name``. Existing files always win: the template
only adds files that are missing, and never runs git or GitHub commands.
"""

import argparse
from pathlib import Path

from cookiecutter.main import cookiecutter

DEFAULT_TEMPLATE = str(Path(__file__).resolve().parent.parent)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("project_dir", type=Path, help="existing project folder")
    parser.add_argument(
        "extra", nargs="*", metavar="key=value", help="answers, e.g. include_docs=no"
    )
    parser.add_argument(
        "--template", default=DEFAULT_TEMPLATE, help="template path or gh:owner/repo"
    )
    parser.add_argument(
        "--no-input", action="store_true", help="use defaults for unanswered questions"
    )
    args = parser.parse_args()

    project_dir: Path = args.project_dir.expanduser().resolve()
    if not project_dir.is_dir():
        parser.error(f"{project_dir} is not a directory")

    extra_context = {
        "project_name": project_dir.name,
        "existing_project": True,
        "github_repo": "none",
    }
    for item in args.extra:
        key, sep, value = item.partition("=")
        if not sep:
            parser.error(f"expected key=value, got {item!r}")
        extra_context[key] = value

    if not args.no_input:
        print(
            f"Keep project_name = {project_dir.name!r} (it must match the folder name) and existing_project = yes."
        )
    cookiecutter(
        args.template,
        no_input=args.no_input,
        extra_context=extra_context,
        output_dir=str(project_dir.parent),
        overwrite_if_exists=True,
        skip_if_file_exists=True,
    )


if __name__ == "__main__":
    main()
