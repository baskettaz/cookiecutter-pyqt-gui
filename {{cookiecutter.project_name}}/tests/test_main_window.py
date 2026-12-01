"""Smoke tests for the main window. ``qtbot`` comes from pytest-qt."""

from pytestqt.qtbot import QtBot

from {{ cookiecutter.package_name }}.gui.main_window import MainWindow


def test_window_title(qtbot: QtBot) -> None:
    window = MainWindow()
    qtbot.addWidget(window)
    window.show()

    assert window.windowTitle() == "{{ cookiecutter.project_name }}"
    assert window.isVisible()


def test_quit_action_closes_window(qtbot: QtBot) -> None:
    window = MainWindow()
    qtbot.addWidget(window)
    window.show()

    window.quit_action.trigger()

    assert not window.isVisible()
