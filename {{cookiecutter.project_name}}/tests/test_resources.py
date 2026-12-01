import pytest
from pytestqt.qtbot import QtBot

from {{ cookiecutter.package_name }}.gui.resources import icon, resource_path


def test_app_icon_is_bundled(qtbot: QtBot) -> None:
    assert resource_path("icons", "app.svg").endswith("app.svg")
    assert not icon("app.svg").isNull()


def test_missing_resource_raises() -> None:
    with pytest.raises(FileNotFoundError):
        resource_path("icons", "does-not-exist.png")
