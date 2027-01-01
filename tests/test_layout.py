"""Check ordered sections, input constraints and edit isolation."""

import pytest
from fastapi.testclient import TestClient

from gleiswerk.railway import EXAMPLE, Railway, Section, World
from gleiswerk.web import create_app


@pytest.mark.parametrize("topology", ["open_line", "closed_loop"])
def test_boundary(topology: str) -> None:
    world = World(
        "Six", tuple(Section(name, 100) for name in "ABCDEF"), EXAMPLE.trains, topology
    )
    railway = Railway(world)
    railway.start()
    for i in [5, 0, 1]:
        railway.toggle(i)
    assert railway.can_confirm == (topology == "closed_loop")
    railway.toggle(1)
    railway.toggle(5)
    railway.toggle(3)
    assert not bool(railway.can_confirm)


def test_laps() -> None:
    railway = Railway(
        World(
            "Loop",
            tuple(Section(s, 100) for s in "ABCDEF"),
            EXAMPLE.trains,
            "closed_loop",
        )
    )
    railway.start()
    railway.toggle(5)
    railway.confirm("InterCity 101", railway.readings, railway.revision)
    for i in [0, 5, 5, 0]:
        railway.toggle(i)
        assert railway.assigned == "InterCity 101"
    assert railway.location == ("F",)


def test_invalid_layout() -> None:
    with pytest.raises(ValueError):
        World(" ", EXAMPLE.sections, ())
    with pytest.raises(ValueError):
        World("Line", (), ())
    with pytest.raises(ValueError):
        World("Line", EXAMPLE.sections, (), "branch")
    with pytest.raises(ValueError):
        World("Line", (Section("Øst", 10), Section(" øst ", 1)), ())
    with pytest.raises(ValueError):
        Section(" ", 1)
    for value in [True, 0, -1]:
        with pytest.raises(ValueError):
            Section("A", value)


def test_apply_layout() -> None:
    with TestClient(create_app()) as client:
        data = {
            "name": "My line",
            "topology": "open_line",
            "sections": [{"name": "East", "length_mm": 100}],
        }
        assert client.post("/api/layout", json=data).is_success
        assert client.post("/api/layout", json=data).status_code == 409
        data["revision"] = client.get("/api/state").json()["revision"]
        assert client.post("/api/layout", json=data).is_success
        client.post("/api/simulation/start")
        data["revision"] = client.get("/api/state").json()["revision"]
        assert client.post("/api/layout", json=data).status_code == 409
        assert (
            client.post(
                "/api/layout",
                json={**data, "sections": [{"name": "A", "length_mm": 0.5}]},
            ).status_code
            == 422
        )


def test_longer_open_line() -> None:
    railway = Railway(
        World("Long", tuple(Section(s, 10) for s in "ZCBAD"), EXAMPLE.trains)
    )
    railway.start()
    railway.toggle(2)
    railway.confirm("InterCity 101", railway.readings, railway.revision)
    for index in (3, 2, 4, 3):
        railway.toggle(index)
    assert railway.location == ("D",)
    railway.toggle(2)
    assert railway.warning
