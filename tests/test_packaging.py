"""The wheel holds the web UI."""
import sys
from fnmatch import fnmatch
from pathlib import Path

import ovos_busmon
from ovos_busmon.service import STATIC_DIR

if sys.version_info >= (3, 11):
    import tomllib
else:
    import tomli as tomllib  # a dependency of pytest

PACKAGE = Path(ovos_busmon.__file__).resolve().parent
PYPROJECT = Path(__file__).resolve().parent.parent / "pyproject.toml"


def test_the_ui_is_inside_the_package():
    assert (STATIC_DIR / "index.html").is_file()
    assert PACKAGE in STATIC_DIR.resolve().parents


def test_every_ui_file_is_package_data():
    setuptools = tomllib.loads(PYPROJECT.read_text())["tool"]["setuptools"]
    patterns = setuptools["package-data"]["ovos_busmon"]
    files = [f.relative_to(PACKAGE).as_posix() for f in STATIC_DIR.rglob("*") if f.is_file()]
    assert "static/index.html" in files
    assert [f for f in files if not any(fnmatch(f, p) for p in patterns)] == []
