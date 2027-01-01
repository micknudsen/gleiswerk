"""Validate standalone configuration files and command-line loading."""

import json
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from gleiswerk.feedback import Address
from gleiswerk.files import dumps_world, read_world
from gleiswerk.railway import EXAMPLE, Railway, Section
from gleiswerk.web import create_app, main


@pytest.mark.parametrize("topology", ["open_line", "closed_loop"])
@pytest.mark.parametrize("wired", [0, 1, 3])
def test_round_trip(tmp_path: Path, topology: str, wired: int) -> None:
    world = replace(
        EXAMPLE,
        topology=topology,
        cs3_ip="192.0.2.1" if wired else None,
        sections=tuple(
            Section(s.name, s.length_mm, Address(1, i + 1) if i < wired else None)
            for i, s in enumerate(EXAMPLE.sections)
        ),
    )
    path = tmp_path / "test.gleiswerk"
    path.write_text(dumps_world(world), encoding="utf-8")
    data = json.loads(path.read_text(encoding="utf-8"))
    assert set(data) == {"name", "layout", "format_version", "trains"} | (
        {"cs3_ip"} if wired else set()
    )
    assert data["format_version"] == 1
    assert sum("s88" in s for s in data["layout"]["sections"]) == wired
    railway = Railway(read_world(path))
    assert railway.world == world
    railway.start()
    railway.toggle(0)
    railway.confirm("InterCity 101", railway.readings, railway.revision)
    railway.toggle(1)
    assert dumps_world(railway.world) == path.read_text(encoding="utf-8")
    with TestClient(create_app(path)) as client:
        state = client.get("/api/state").json()
        assert state["mode"] == "Disconnected"
        assert state["assigned"] is None and not state["events"]
        assert state["readings"] == [None] * 3


def test_multiple_errors(tmp_path: Path) -> None:
    path = tmp_path / "bad.gleiswerk"
    data = json.loads(dumps_world(EXAMPLE))
    a, b, c = data["layout"]["sections"]
    a["s88"] = c["s88"] = {"module": 2, "input": 8}
    b["length_mm"] = -2
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError) as error:
        read_world(path)
    for detail in ["bad.gleiswerk", "2:8", "length_mm", "sections.1"]:
        assert detail in str(error.value)


@pytest.mark.parametrize(
    "text",
    [
        "{",
        "1",
        '{"format_version":2}',
        "{}",
        '{"layout":{"sections":false}}',
        '{"format_version":1,"format_version":1}',
    ],
)
def test_invalid_document(tmp_path: Path, text: str) -> None:
    path = tmp_path / "invalid.gleiswerk"
    path.write_text(text)
    with pytest.raises(ValueError, match=r"invalid\.gleiswerk"):
        read_world(path)


@pytest.mark.parametrize(
    "name,value",
    [
        ("format_version", True),
        ("format_version", 2),
        ("name", " "),
        ("trains", [{}]),
        ("cs3_ip", None),
        ("cs3_ip", "bad"),
        ("assigned", "A"),
        ("layout", {"topology": "open_line", "sections": []}),
    ],
)
def test_invalid_field(tmp_path: Path, name: str, value: object) -> None:
    path = tmp_path / "broken.gleiswerk"
    path.write_text(json.dumps({**json.loads(dumps_world(EXAMPLE)), name: value}))
    with pytest.raises(ValueError, match=name):
        read_world(path)


def test_cli(tmp_path: Path) -> None:
    path = tmp_path / "cli.gleiswerk"
    with pytest.raises(SystemExit):
        main([str(path)])
    path.write_text(dumps_world(EXAMPLE), encoding="utf-8")
    with patch("gleiswerk.web.uvicorn.Server.run") as run:
        main(["--no-browser", str(path)])
        run.assert_called_once()


@pytest.mark.parametrize(
    "section",
    [{"name": " a ", "length_mm": 1}, {"name": "D", "length_mm": 1, "s88": None}],
)
def test_bad_section(tmp_path: Path, section: dict[str, object]) -> None:
    data = json.loads(dumps_world(EXAMPLE))
    data["layout"]["sections"].append(section)
    path = tmp_path / "line.gleiswerk"
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError, match=r"sections\.3"):
        read_world(path)
