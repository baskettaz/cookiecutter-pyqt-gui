"""The application's main window."""

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QAction, QKeySequence
from PyQt6.QtWidgets import (
    QApplication,
    QLabel,
    QMainWindow,
    QMenu,
    QMenuBar,
    QMessageBox,
    QStatusBar,
    QWidget,
)


class MainWindow(QMainWindow):
    """Top-level window with a menu bar, a central widget and a status bar."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("{{ cookiecutter.project_name }}")
        self.resize(800, 600)

        self.label = QLabel("Hello from {{ cookiecutter.project_name }}!", self)
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setCentralWidget(self.label)

        self.quit_action = QAction("&Quit", self)
        self.quit_action.setShortcut(QKeySequence.StandardKey.Quit)
        self.quit_action.triggered.connect(self.close)

        self.about_action = QAction("&About", self)
        self.about_action.triggered.connect(self.show_about)

        menu_bar = QMenuBar(self)
        file_menu = QMenu("&File", self)
        file_menu.addAction(self.quit_action)
        help_menu = QMenu("&Help", self)
        help_menu.addAction(self.about_action)
        menu_bar.addMenu(file_menu)
        menu_bar.addMenu(help_menu)
        self.setMenuBar(menu_bar)

        status_bar = QStatusBar(self)
        status_bar.showMessage("Ready")
        self.setStatusBar(status_bar)

    def show_about(self) -> None:
        """Show the About dialog."""
        version = QApplication.applicationVersion() or "dev"
        QMessageBox.about(
            self,
            "About {{ cookiecutter.project_name }}",
            f"{{ cookiecutter.project_name }} {version}",
        )
