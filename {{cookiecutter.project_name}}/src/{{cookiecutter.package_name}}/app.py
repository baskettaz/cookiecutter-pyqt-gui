"""Application entry point: creates the QApplication and shows the main window."""

import sys
from collections.abc import Sequence

from PyQt6.QtWidgets import QApplication

from {{ cookiecutter.package_name }} import __version__
from {{ cookiecutter.package_name }}.gui.main_window import MainWindow
from {{ cookiecutter.package_name }}.gui.resources import icon

APP_NAME = "{{ cookiecutter.project_name }}"


def main(argv: Sequence[str] | None = None) -> int:
    """Start the GUI and return the process exit code."""
    app = QApplication(list(sys.argv if argv is None else argv))
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(__version__)
    app.setWindowIcon(icon("app.svg"))

    window = MainWindow()
    window.show()
    return app.exec()
