"""Check world-owned train names and advisory fit."""

from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from gleiswerk.railway import EXAMPLE, Railway, Train
from gleiswerk.web import create_app


def test_fit_through_short_section() -> None:
    railway = Railway(EXAMPLE)
    train = "InterCity 101"
    assert railway.fit(train) == (250, -350, 0)
    railway.start()
    railway.toggle(0)
    railway.confirm(train, railway.readings, railway.revision)
    for index in (1, 2, 0, 1):
        railway.toggle(index)
        assert railway.assigned == train
    assert railway.location == ("C",)
    railway.stop()
    railway.configure(replace(EXAMPLE, trains=(Train("A", 1400),)), railway.revision)
    assert railway.fit("A")[-1] == -150
    with pytest.raises(ValueError):
        railway.fit(train)
    assert Railway(EXAMPLE).fit(train)[-1] == 0


def test_train_names() -> None:
    with pytest.raises(ValueError):
        replace(EXAMPLE, trains=(*EXAMPLE.trains, Train(" intercity 101 ", 123)))
    with pytest.raises(ValueError):
        Train("  ", 100)
    for value in (True, 0, -1):
        with pytest.raises(ValueError):
            Train("A", value)


def test_update_roster() -> None:
    with TestClient(create_app()) as client:
        client.post("/api/example")
        for trains in [[{"name": "Øresundstog", "length_mm": 300}], []]:
            revision = client.get("/api/state").json()["revision"]
            assert client.post(
                "/api/roster", json={"trains": trains, "revision": revision}
            ).is_success
            assert client.get("/api/state").json()["world"]["trains"] == trains
        client.post("/api/simulation/start")
        revision = client.get("/api/state").json()["revision"]
        assert (
            client.post(
                "/api/roster", json={"trains": [], "revision": revision}
            ).status_code
            == 409
        )
        assert (
            client.post(
                "/api/roster",
                json={
                    "trains": [{"name": "A", "length_mm": 1.5}],
                    "revision": revision,
                },
            ).status_code
            == 422
        )
