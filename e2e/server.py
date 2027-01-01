"""Run each operator scenario in a fresh installed application."""

import json
import subprocess
import sys
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import pytest


@contextmanager
def application(
    tmp_path: Path, *args: str, choices: list[Path | None] | None = None
) -> Iterator[str]:
    """Start an installed application and yield its URL."""
    command = ["gleiswerk", "--no-browser", *args]
    if choices is not None:
        responses = json.dumps([str(p) if p else None for p in choices])
        command = [
            sys.executable,
            "-I",
            str(Path(__file__).with_name("chooser.py")),
            responses,
            *command[1:],
        ]
    log = tmp_path / "server.log"
    with (
        log.open("w") as stream,
        subprocess.Popen(command, cwd=tmp_path, stdout=stream) as server,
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
