"""Bake the template and check the generated project.

Fast tests render the template with cookiecutter and inspect the result.
Tests marked ``slow`` also run the generated project's own tool chain
(uv sync, ruff, ty, pytest, uv build) and need network access.
"""

import os
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest
from cookiecutter.exceptions import FailedHookException
from cookiecutter.main import cookiecutter

TEMPLATE = Path(__file__).resolve().parent.parent
TEXT_SUFFIXES = {".py", ".toml", ".md", ".yml", ".yaml", ".spec", ".svg", ".txt", ""}


@pytest.fixture(autouse=True)
def isolated_env(monkeypatch: pytest.MonkeyPatch) -> None:
    # Let `git commit` in the hook work on CI runners without a git identity,
    # and keep the hook's `uv lock` from hitting the network in the fast tests.
    for var in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{var}_NAME", "Test")
        monkeypatch.setenv(f"GIT_{var}_EMAIL", "test@example.com")
    monkeypatch.setenv("UV_OFFLINE", "1")


def bake(output_dir: Path, **context: object) -> Path:
    context.setdefault("project_name", "my-qt-app")
    result = cookiecutter(
        str(TEMPLATE),
        no_input=True,
        extra_context=context,
        output_dir=str(output_dir),
        overwrite_if_exists=bool(context.get("existing_project")),
    )
    return Path(result)


def files_in(root: Path) -> set[str]:
    return {
        p.relative_to(root).as_posix()
        for p in root.rglob("*")
        if p.is_file() and ".git" not in p.parts
    }


# --------------------------------------------------------------------------- new project


def test_default_project_layout(tmp_path: Path) -> None:
    project = bake(tmp_path)
    files = files_in(project)

    for expected in [
        "README.md",
        "LICENSE",
        "pyproject.toml",
        "justfile",
        "my_qt_app.spec",
        "CHANGELOG/0.1.0.md",
        "src/my_qt_app/__init__.py",
        "src/my_qt_app/__main__.py",
        "src/my_qt_app/app.py",
        "src/my_qt_app/py.typed",
        "src/my_qt_app/gui/main_window.py",
        "src/my_qt_app/gui/resources.py",
        "src/my_qt_app/gui/icons/app.svg",
        "tests/test_main_window.py",
        "docs/index.md",
        "zensical.toml",
        ".github/workflows/ci.yml",
        ".github/workflows/docs.yml",
        ".github/dependabot.yml",
    ]:
        assert expected in files, expected

    assert (
        ".github/workflows/publish.yml" not in files
    )  # publish_to_pypi defaults to no
    assert "uv.lock" not in files or (project / "uv.lock").stat().st_size > 0
    assert not any(f.endswith(".qrc") for f in files)
    assert (project / ".git").is_dir()


def test_no_unrendered_template_syntax(tmp_path: Path) -> None:
    project = bake(tmp_path)
    for rel in files_in(project):
        path = project / rel
        if path.suffix not in TEXT_SUFFIXES:
            continue
        text = path.read_text(encoding="utf-8")
        assert "cookiecutter." not in text.replace("cookiecutter-pyqt-gui", ""), rel
        assert "{%" not in text, rel
        assert "{{cookiecutter" not in rel and "{{ cookiecutter" not in rel


def test_generated_files_are_valid(tmp_path: Path) -> None:
    project = bake(
        tmp_path, project_name="Fancy.App-2", project_description='Says "hi" \\o/'
    )
    pyproject = tomllib.loads((project / "pyproject.toml").read_text(encoding="utf-8"))
    assert pyproject["project"]["name"] == "Fancy.App-2"
    assert pyproject["project"]["description"] == 'Says "hi" \\o/'
    assert pyproject["project"]["dependencies"] == ["pyqt6>=6.11.0"]
    assert pyproject["project"]["gui-scripts"]["Fancy.App-2"] == "fancy_app_2.app:main"
    assert pyproject["tool"]["hatch"]["build"]["targets"]["wheel"]["packages"] == [
        "src/fancy_app_2"
    ]
    tomllib.loads((project / "zensical.toml").read_text(encoding="utf-8"))

    for path in project.rglob("*.py"):
        compile(path.read_text(encoding="utf-8"), str(path), "exec")


def test_github_files_are_valid_yaml(tmp_path: Path) -> None:
    yaml = pytest.importorskip("yaml")  # installed with cookiecutter
    project = bake(tmp_path, publish_to_pypi=True)
    for path in (project / ".github").rglob("*.yml"):
        assert isinstance(yaml.safe_load(path.read_text(encoding="utf-8")), dict), path


def test_generated_project_passes_ruff(tmp_path: Path) -> None:
    project = bake(tmp_path)
    ruff = [sys.executable, "-m", "ruff"]
    subprocess.run([*ruff, "check", "."], cwd=project, check=True)
    subprocess.run([*ruff, "format", "--check", "."], cwd=project, check=True)


def test_optional_parts_can_be_switched(tmp_path: Path) -> None:
    project = bake(tmp_path, include_docs=False, publish_to_pypi=True)
    files = files_in(project)
    assert "zensical.toml" not in files
    assert not (project / "docs").exists()
    assert ".github/workflows/docs.yml" not in files
    assert ".github/workflows/publish.yml" in files
    assert "docs-serve" not in (project / "justfile").read_text(encoding="utf-8")
    assert "publish:" in (project / "justfile").read_text(encoding="utf-8")
    assert (
        "docs"
        not in tomllib.loads((project / "pyproject.toml").read_text())[
            "dependency-groups"
        ]
    )


@pytest.mark.parametrize(
    "context",
    [
        {"project_name": "bad name"},
        {"project_name": "-leading-dash"},
        {"package_name": "my-pkg"},
        {"package_name": "class"},
        {"package_name": "1abc"},
    ],
)
def test_invalid_names_are_rejected(tmp_path: Path, context: dict[str, str]) -> None:
    with pytest.raises(FailedHookException):
        bake(tmp_path, **context)


def test_single_letter_package_is_allowed(tmp_path: Path) -> None:
    project = bake(tmp_path, project_name="x")
    assert (project / "src" / "x" / "app.py").is_file()


# --------------------------------------------------------------------------- existing project


def make_existing_project(root: Path, with_code: bool = True) -> Path:
    project = root / "legacy-app"
    (project / ".git").mkdir(parents=True)
    (project / ".git" / "HEAD").write_text("ref: refs/heads/main\n")
    (project / "pyproject.toml").write_text(
        '[project]\nname = "legacy-app"\nversion = "9.9.9"\n'
    )
    (project / "README.md").write_text("my own readme\n")
    (project / "LICENSE").write_text("Proprietary\n")
    if with_code:
        (project / "legacy").mkdir()
        (project / "legacy" / "main.py").write_text("print('mine')\n")
    return project


def snapshot(root: Path) -> dict[str, bytes]:
    return {rel: (root / rel).read_bytes() for rel in files_in(root)}


def test_non_empty_folder_needs_existing_project_mode(tmp_path: Path) -> None:
    project = make_existing_project(tmp_path)
    before = snapshot(project)
    with pytest.raises(FailedHookException):
        cookiecutter(
            str(TEMPLATE),
            no_input=True,
            extra_context={"project_name": "legacy-app"},
            output_dir=str(tmp_path),
            overwrite_if_exists=True,
        )
    # cookiecutter has already written files at this point only if the hook let it.
    assert snapshot(project) == before


@pytest.mark.parametrize("skip_if_file_exists", [True, False])
def test_existing_project_files_are_never_changed(
    tmp_path: Path, skip_if_file_exists: bool
) -> None:
    project = make_existing_project(tmp_path)
    before = snapshot(project)

    cookiecutter(
        str(TEMPLATE),
        no_input=True,
        extra_context={
            "project_name": "legacy-app",
            "existing_project": True,
            "github_repo": "public",
        },
        output_dir=str(tmp_path),
        overwrite_if_exists=True,
        skip_if_file_exists=skip_if_file_exists,
    )

    after = snapshot(project)
    for rel, content in before.items():
        assert after[rel] == content, f"{rel} was modified"

    added = set(after) - set(before)
    assert "justfile" in added
    assert ".github/workflows/ci.yml" in added
    # Project already has Python code: no example app or tests are injected.
    assert not any(rel.startswith(("src/", "tests/")) for rel in added)
    assert not (project / "src").exists()
    # No git operations: the fake .git folder is untouched and has no objects.
    assert sorted(p.name for p in (project / ".git").iterdir()) == ["HEAD"]
    assert "uv.lock" not in added
    # Licensing and release history stay the owner's decision.
    assert not added & {"LICENSE", "CODE_OF_CONDUCT.md"}
    assert not any(rel.startswith("CHANGELOG/") for rel in added)


def test_existing_project_without_code_gets_skeleton(tmp_path: Path) -> None:
    project = make_existing_project(tmp_path, with_code=False)
    (project / "LICENSE").unlink()
    bake(tmp_path, project_name="legacy-app", existing_project=True, include_docs=False)
    assert (project / "src" / "legacy_app" / "app.py").is_file()
    assert (project / "tests" / "test_main_window.py").is_file()
    assert (project / "README.md").read_text() == "my own readme\n"
    assert not (project / "zensical.toml").exists()
    assert not (project / "LICENSE").exists()


def test_existing_docs_survive_include_docs_no(tmp_path: Path) -> None:
    project = make_existing_project(tmp_path)
    (project / "docs").mkdir()
    (project / "docs" / "index.md").write_text("my docs\n")
    bake(tmp_path, project_name="legacy-app", existing_project=True, include_docs=False)
    assert (project / "docs" / "index.md").read_text() == "my docs\n"


# --------------------------------------------------------------------------- full tool chain


@pytest.mark.slow
@pytest.mark.skipif(shutil.which("uv") is None, reason="uv not installed")
def test_generated_project_tool_chain(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("UV_OFFLINE")
    monkeypatch.delenv("VIRTUAL_ENV", raising=False)
    project = bake(tmp_path, publish_to_pypi=True)
    env = {**os.environ, "QT_QPA_PLATFORM": "offscreen"}

    def uv(*args: str) -> None:
        subprocess.run(["uv", *args], cwd=project, env=env, check=True)

    uv("sync", "--locked")
    uv("run", "ruff", "format", "--check", ".")
    uv("run", "ruff", "check", ".")
    uv("run", "ty", "check")
    uv("run", "coverage", "run", "-m", "pytest")
    uv("run", "coverage", "combine")
    uv("run", "coverage", "report")
    uv("build")
