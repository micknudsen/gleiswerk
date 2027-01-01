"""Exercise the installed feedback monitor against a loopback station."""

import asyncio
import socket
import subprocess
from collections.abc import Iterable, Iterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

import pytest

from gleiswerk.monitor import main

HOST = "127.0.0.1"
PORT = 15731
REFERENCES = ["1:16", "2:1", "2:2"]
QUERIES = bytes.fromhex(
    "0022471104 00000010 00000000"
    "0022471104 00000011 00000000"
    "0022471104 00000012 00000000"
)
A = bytes.fromhex("0023030008 00000010 00010000")
B = bytes.fromhex("0023030008 00000011 01000000")
C = bytes.fromhex("0023030008 00000012 00000000")
CLEAR_A = bytes.fromhex("0023030008 00000010 01000000")
OCCUPY_B = bytes.fromhex("0023030008 00000011 00010000")


@pytest.fixture
def station() -> Iterator[socket.socket]:
    with socket.create_server((HOST, PORT)) as listener:
        listener.settimeout(10)
        yield listener


@contextmanager
def monitor(directory: Path) -> Iterator[subprocess.Popen[str]]:
    with subprocess.Popen(
        ["gleiswerk-monitor", HOST, *REFERENCES],
        cwd=directory,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    ) as process:
        try:
            yield process
        finally:
            if process.poll() is None:
                process.kill()


def check_queries(connection: socket.socket) -> None:
    connection.settimeout(5)
    with connection.makefile("rb") as stream:
        assert stream.read(len(QUERIES)) == QUERIES
    connection.settimeout(0.1)
    with pytest.raises(TimeoutError):
        connection.recv(1)


def messages(output: str) -> list[str]:
    result = []
    for line in output.splitlines():
        stamp, message = line.split(" ", 1)
        assert datetime.fromisoformat(stamp).tzinfo is not None
        result.append(message)
    return result


def _through_c(stream: Iterable[str]) -> str:
    lines = []
    for line in stream:
        lines.append(line)
        if line.endswith("2:2 free\n") and len(lines) > 9:
            break
    return "".join(lines)


def test_installed_monitor(station: socket.socket, tmp_path: Path) -> None:
    with monitor(tmp_path) as process:
        connection, _ = station.accept()
        with connection:
            connection.sendall(A[:5])
            check_queries(connection)
            connection.sendall(A[5:] + A + B + bytes(13))
            connection.sendall(bytes.fromhex("0023030008 00000013 00010000"))
            connection.sendall(OCCUPY_B + CLEAR_A + C)
        recovered, _ = station.accept()
        with recovered:
            check_queries(recovered)
            # A changed while offline. C never supplies its new reading.
            recovered.sendall(A + B + OCCUPY_B)
        third, _ = station.accept()
        with third:
            check_queries(third)
            third.sendall(C)
            assert process.stdout is not None
            with ThreadPoolExecutor() as pool:
                lines = pool.submit(_through_c, process.stdout)
                try:
                    output = lines.result(timeout=5)
                finally:
                    process.kill()
    assert messages(output) == [
        "Connected",
        "1:16 unknown",
        "2:1 unknown",
        "2:2 unknown",
        "1:16 occupied",
        "2:1 free",
        "2:1 occupied",
        "1:16 free",
        "2:2 free",
        "Connection lost",
        "1:16 unknown",
        "2:1 unknown",
        "2:2 unknown",
        "Reconnected",
        "1:16 occupied",
        "2:1 free",
        "2:1 occupied",
        "Connection lost",
        "1:16 unknown",
        "2:1 unknown",
        "2:2 unknown",
        "Reconnected",
        "2:2 free",
    ]


@pytest.mark.parametrize(
    "arguments",
    [[], [HOST], ["localhost", "1:1"], [HOST, "1:1", "1:17"], [HOST, "4096:16"]],
)
def test_invalid_arguments(station: socket.socket, arguments: list[str]) -> None:
    with pytest.raises(SystemExit) as error:
        main(arguments)
    assert error.value.code == 2
    station.settimeout(0.05)
    with pytest.raises(TimeoutError):
        station.accept()


def test_operator_interrupt(monkeypatch: pytest.MonkeyPatch) -> None:
    async def interrupt(host: str, port: int) -> None:
        raise KeyboardInterrupt

    monkeypatch.setattr("asyncio.open_connection", interrupt)
    assert main([HOST, "1:1"]) == 0


def test_interrupt_during_recovery(
    station: socket.socket,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    def disconnect() -> None:
        connection, _ = station.accept()
        with connection:
            check_queries(connection)
            connection.sendall(A + A + bytes(13) + B[:3])

    async def stop(delay: float) -> None:
        assert delay > 0
        raise KeyboardInterrupt

    monkeypatch.setattr(asyncio, "sleep", stop)
    with ThreadPoolExecutor() as pool:
        server = pool.submit(disconnect)
        assert main([HOST, *REFERENCES]) == 0
        server.result(timeout=5)
    assert messages(capsys.readouterr().out)[4:] == [
        "1:16 occupied",
        "Connection lost",
        "1:16 unknown",
        "2:1 unknown",
        "2:2 unknown",
    ]
    station.settimeout(0.1)
    with pytest.raises(TimeoutError):
        station.accept()


def test_unavailable_then_recovered(
    station: socket.socket,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    real_connect = asyncio.open_connection
    attempts = 0

    async def connect(
        host: str, port: int
    ) -> tuple[asyncio.StreamReader, asyncio.StreamWriter]:
        nonlocal attempts
        attempts += 1
        if attempts == 1:
            raise ConnectionRefusedError
        if attempts == 4:
            raise KeyboardInterrupt
        return await real_connect(host, port)

    def serve() -> None:
        for frame in [A, CLEAR_A]:
            connection, _ = station.accept()
            with connection:
                check_queries(connection)
                connection.sendall(frame)

    monkeypatch.setattr(asyncio, "open_connection", connect)
    with ThreadPoolExecutor() as pool:
        server = pool.submit(serve)
        assert main([HOST, *REFERENCES]) == 0
        server.result(timeout=5)
    log = messages(capsys.readouterr().out)
    assert log[:2] == ["Station unavailable", "Connected"]
    assert log[5] == "1:16 occupied"
    assert log[10:12] == ["Reconnected", "1:16 free"]
