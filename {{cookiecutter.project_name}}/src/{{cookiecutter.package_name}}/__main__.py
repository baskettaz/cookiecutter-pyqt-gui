"""Allow ``python -m {{ cookiecutter.package_name }}``.

This file is also the PyInstaller entry point, so it uses an absolute import.
"""

import sys

from {{ cookiecutter.package_name }}.app import main

if __name__ == "__main__":
    sys.exit(main())
