# PyInstaller build recipe for {{ cookiecutter.project_name }}.
# Build with:  just bundle   (output in dist/{{ cookiecutter.project_name }}/)
# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path

from PyInstaller.utils.hooks import copy_metadata

ROOT = Path(SPECPATH)  # noqa: F821  (injected by PyInstaller)
PKG = ROOT / "src" / "{{ cookiecutter.package_name }}"

datas = [
    (str(PKG / "gui" / "icons"), "{{ cookiecutter.package_name }}/gui/icons"),
    (str(PKG / "gui" / "pictures"), "{{ cookiecutter.package_name }}/gui/pictures"),
]
# Keeps importlib.metadata.version() (and so __version__) working in the bundle.
datas += copy_metadata("{{ cookiecutter.project_name }}")

a = Analysis(  # noqa: F821
    [str(PKG / "__main__.py")],
    pathex=[str(ROOT / "src")],
    datas=datas,
    hiddenimports=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)  # noqa: F821

exe = EXE(  # noqa: F821
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="{{ cookiecutter.project_name }}",
    console=False,  # GUI app: no terminal window on Windows/macOS
    icon=None,  # set to a .ico (Windows) / .icns (macOS) file if you have one
)

coll = COLLECT(  # noqa: F821
    exe,
    a.binaries,
    a.datas,
    name="{{ cookiecutter.project_name }}",
)
