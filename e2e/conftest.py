"""Run each operator scenario in a fresh installed application."""

import subprocess
import time
from collections.abc import Iterator
from pathlib import Path

import pytest


@pytest.fixture
def app_url(tmp_path: Path) -> Iterator[str]:
    log = tmp_path / "server.log"
    with (
        log.open("w") as stream,
        subprocess.Popen(
            ["gleiswerk", "--no-browser"], cwd=tmp_path, stdout=stream
        ) as server,
    ):
        try:
            for _ in range(200):
                url = log.read_text().strip()
                if url.startswith("http://127.0.0.1:"):
                    yield url
                    return
                if server.poll() is not None:
                    break
                time.sleep(0.05)
            pytest.fail("The installed server did not announce its loopback URL")
        finally:
            server.terminate()
