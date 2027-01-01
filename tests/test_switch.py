"""Check validation and transactional replacement of the active railway."""

import json
from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from gleiswerk.dialog import desktop
from gleiswerk.files import dumps_world, read_world
from gleiswerk.railway import EXAMPLE
from gleiswerk.web import create_app, main

NEW = {
    "name": "My line",
    "sections": [{"name": "A", "length_mm": 300}],
    "topology": "open_line",
}


def test_validate_before_discard(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    invalid = tmp_path / "broken.gleiswerk"
    with (
        TestClient(create_app()) as client,
        patch("gleiswerk.web.choose", return_value=invalid),
    ):
        client.post("/api/example")
        old = client.get("/api/state").json()
        client.post("/api/layout", json={**NEW, "revision": old["revision"]})
        client.post("/api/simulation/start")
        client.post("/api/toggle/0")
        state = client.get("/api/state").json()
        client.post(
            "/api/confirm",
            json={
                "train": "InterCity 101",
                "readings": [True],
                "revision": state["revision"],
            },
        )
        state = client.get("/api/state").json()
        assert state["assigned"] and state["dirty"]
        data = json.loads(dumps_world(EXAMPLE))
        a, b, c = data["layout"]["sections"]
        b["length_mm"] = -1
        a["s88"] = c["s88"] = {"module": 2, "input": 8}
        for text in ["{", '{"format_version":2}', json.dumps(data)]:
            invalid.write_text(text, encoding="utf-8")
            with pytest.raises(SystemExit):
                main([str(invalid)])
            response = client.post("/api/switch/open")
            assert response.status_code == 409
            assert response.json()["detail"] in capsys.readouterr().err
            assert client.get("/api/state").json() == state


def test_stale_decision(tmp_path: Path) -> None:
    with (
        TestClient(create_app()) as client,
        patch("gleiswerk.web.choose", return_value=tmp_path / "line.gleiswerk"),
    ):
        client.post("/api/layout", json=NEW)
        ticket = client.post("/api/switch/close").json()["decision"]
        revision = client.get("/api/state").json()["revision"]
        client.post("/api/layout", json={**NEW, "revision": revision, "name": "Edited"})
        assert client.post(f"/api/decision/{ticket}/discard").status_code == 409
        ticket = client.post("/api/switch/close").json()["decision"]
        assert client.post("/api/save").json() is True
        assert client.post(f"/api/decision/{ticket}/discard").status_code == 409
        assert client.get("/api/state").json()["world"]["name"] == "Edited"


@pytest.mark.parametrize("action", ["new", "open", "close", "example"])
def test_unsaved_choices(tmp_path: Path, action: str) -> None:
    candidate = tmp_path / "example.gleiswerk"
    candidate.write_text(dumps_world(EXAMPLE), encoding="utf-8")
    with (
        TestClient(create_app()) as client,
        patch("gleiswerk.web.choose", return_value=candidate),
    ):
        client.post("/api/layout", json=NEW)
        before = client.get("/api/state").json()
        for choice in ["cancel", "discard"]:
            result = client.post(
                "/api/switch/" + action,
                json={**NEW, "name": "Other"} if action == "new" else None,
            )
            ticket = result.json()["decision"]
            response = client.post(f"/api/decision/{ticket}/{choice}")
            if choice == "cancel":
                assert response.json() is False
                assert client.get("/api/state").json() == before
        after = client.get("/api/state").json()
        if action == "close":
            assert after == {"world": None}
        else:
            assert after["mode"] == "Disconnected"
            assert after["dirty"] == (action == "new")
            assert after["assigned"] is None and not after["events"]


def test_save_before_close(tmp_path: Path) -> None:
    target = tmp_path / "new.gleiswerk"
    with (
        TestClient(create_app()) as client,
        patch(
            "gleiswerk.web.choose",
            side_effect=[None, tmp_path / "unavailable" / target.name, target],
        ),
    ):
        client.post("/api/layout", json=NEW)
        before = client.get("/api/state").json()
        for kind in ["cancel", "failure", "success"]:
            ticket = client.post("/api/switch/close").json()["decision"]
            response = client.post(f"/api/decision/{ticket}/save")
            if kind != "success":
                assert client.get("/api/state").json() == before
                assert response.status_code == (409 if kind == "failure" else 200)
        assert client.get("/api/state").json() == {"world": None}
        assert read_world(target).name == "My line"


def test_open_and_cancel(tmp_path: Path) -> None:
    path = tmp_path / "first.gleiswerk"
    data = json.loads(dumps_world(EXAMPLE))
    data["cs3_ip"] = "192.0.2.1"
    for i, section in enumerate(data["layout"]["sections"], 1):
        section["s88"] = {"module": 1, "input": i}
    path.write_text(json.dumps(data), encoding="utf-8")
    with (
        TestClient(create_app()) as client,
        patch("asyncio.open_connection") as connect,
        patch(
            "gleiswerk.web.choose", side_effect=[None, path, OSError("chooser failure")]
        ),
    ):
        assert client.post("/api/switch/open").json() is False
        assert client.post("/api/switch/open").json() is True
        assert client.get("/api/state").json()["missing"] == []
        connect.assert_not_called()
        assert client.post("/api/switch/open").status_code == 409
        assert client.post("/api/switch/new").status_code == 409
        assert client.post("/api/decision/stale/discard").status_code == 409
        assert client.post("/api/switch/close").json() is True
    with (
        patch("gleiswerk.dialog.tk.Tk"),
        patch(
            "gleiswerk.dialog.filedialog.askopenfilename", return_value="test.gleiswerk"
        ),
    ):
        assert desktop(opening=True) == "test.gleiswerk"


def test_reopen_same_file_after_saving(tmp_path: Path) -> None:
    path = tmp_path / "line.gleiswerk"
    path.write_text(dumps_world(EXAMPLE), encoding="utf-8")
    with (
        TestClient(create_app(path)) as client,
        patch("gleiswerk.web.choose", return_value=path),
    ):
        state = client.get("/api/state").json()
        client.post("/api/layout", json={**NEW, "revision": state["revision"]})
        ticket = client.post("/api/switch/open").json()["decision"]
        assert client.post(f"/api/decision/{ticket}/save").json() is True
        assert client.get("/api/state").json()["world"]["name"] == "My line"
        client.post("/api/switch/close")
        assert (
            client.post(
                "/api/layout", json={**NEW, "revision": state["revision"]}
            ).status_code
            == 409
        )
