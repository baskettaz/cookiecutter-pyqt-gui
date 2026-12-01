"""Access to the icons and pictures shipped inside the package.

Files are loaded straight from the package directory with ``importlib.resources``,
so there is no ``.qrc`` file to regenerate and no ``rcc`` step (PyQt6 no longer
ships ``pyrcc``). Drop a file into ``gui/icons`` or ``gui/pictures`` and use it:

    icon("save.svg")
    pixmap("splash.png")

The same paths work from a source checkout, an installed wheel and a PyInstaller
bundle (the ``.spec`` file copies both folders).
"""

from importlib.resources import files

from PyQt6.QtGui import QIcon, QPixmap

_ROOT = files("{{ cookiecutter.package_name }}.gui")


def resource_path(*parts: str) -> str:
    """Return the absolute path of a bundled file, e.g. ``resource_path("icons", "app.svg")``."""
    path = _ROOT.joinpath(*parts)
    if not path.is_file():
        raise FileNotFoundError(f"Bundled resource not found: {'/'.join(parts)}")
    return str(path)


def icon(name: str) -> QIcon:
    """Load an icon from ``gui/icons``."""
    return QIcon(resource_path("icons", name))


def pixmap(name: str) -> QPixmap:
    """Load a picture from ``gui/pictures``."""
    return QPixmap(resource_path("pictures", name))
