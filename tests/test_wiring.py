"""Check optional wiring independently of a command station."""

from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from gleiswerk.feedback import Address
from gleiswerk.railway import Railway, Section, World
from gleiswerk.web import create_app


def test_active_lookup() -> None:
    address = Address(2, 1)
    first = World(
        "First", (Section("A", 10, Address(1, 16)), Section("B", 10, address)), ()
    )
    second = World("Second", (Section("C", 50, address),), (), cs3_ip="192.0.2.1")
    railway = Railway(first)
    assert railway.lookup[address].name == "B"
    assert railway.missing_connections == ["CS3+ IP address"]
    railway.configure(second, railway.revision)
    assert railway.lookup == {address: second.sections[0]}
    assert not railway.missing_connections
    with pytest.raises(ValueError):
        World("Bad", (Section("A", 10, address), Section("B", 10, address)), ())
    with pytest.raises(ValueError):
        World("Bad", first.sections, (), cs3_ip="not-an-ip")


@pytest.mark.parametrize(
    "mapping",
    [
        {"input": 1},
        {"module": 1},
        {"module": 0, "input": 1},
        {"module": 1, "input": 0},
        {"module": 1, "input": 17},
    ],
)
def test_bad_pair(mapping: dict[str, int]) -> None:
    with TestClient(create_app()) as client:
        response = client.post(
            "/api/layout",
            json={
                "name": "Test",
                "topology": "open_line",
                "sections": [{"name": "A", "length_mm": 1, "s88": mapping}],
            },
        )
        assert response.status_code in {409, 422}
        assert client.get("/api/state").json() == {"world": None}


def test_no_station_access() -> None:
    with (
        TestClient(create_app()) as client,
        patch("asyncio.open_connection") as connect,
    ):
        response = client.post(
            "/api/layout",
            json={
                "name": "Layout",
                "cs3_ip": "192.0.2.1",
                "topology": "open_line",
                "sections": [
                    {"name": "A", "length_mm": 10, "s88": {"module": 1, "input": 1}},
                    {"name": "B", "length_mm": 10},
                ],
            },
        )
        assert response.is_success
        assert client.get("/api/state").json()["missing"] == ["B"]
        client.post("/api/simulation/start")
        client.post("/api/toggle/1")
        connect.assert_not_called()
