"""Run each operator scenario in a fresh installed application."""

from collections.abc import Iterator
from pathlib import Path

import pytest

from .server import application


@pytest.fixture
def app_url(tmp_path: Path) -> Iterator[str]:
    with application(tmp_path) as url:
        yield url
