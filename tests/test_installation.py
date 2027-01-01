"""Check the package installed in the active interpreter."""

import sys
from importlib.metadata import version

import gleiswerk


def test_installed_package() -> None:
    assert sys.implementation.name == "cpython"
    assert sys.version_info[:2] == (3, 15)
    assert gleiswerk.__version__ == version("gleiswerk")
