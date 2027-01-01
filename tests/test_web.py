"""Exercise the local application through HTTP without a browser."""

from unittest.mock import patch

from fastapi.testclient import TestClient

from gleiswerk.web import create_app, main


def test_example() -> None:
    with TestClient(create_app()) as client:
        assert client.get("/api/state").json() == {"world": None}
        assert client.get("/").status_code == 200
        assert client.get("/api/missing").status_code == 404
        assert client.post("/api/example").status_code == 200
        state = client.get("/api/state").json()
        assert state["world"]["name"] == "A–B–C"
        assert state["mode"] == "Disconnected"
        assert state["readings"] == [None] * 3
        assert client.post("/api/example").status_code == 409
        assert client.get("/api/state").json() == state


def test_launch() -> None:
    with (
        patch("gleiswerk.web.webbrowser.open") as browser,
        patch("gleiswerk.web.uvicorn.Server.run") as run,
    ):
        main([])
        assert browser.call_args.args[0].startswith("http://127.0.0.1:")
        run.assert_called_once()
        main(["--no-browser"])
        browser.assert_called_once()


def test_live_simulation_updates() -> None:
    with TestClient(create_app()) as client:
        assert client.post("/api/simulation/start").status_code == 409
        with client.websocket_connect("/api/updates") as socket:
            assert socket.receive_json() == {"world": None}
            socket.send_text("refresh")
            assert socket.receive_json() == {"world": None}
            client.post("/api/example")
            assert socket.receive_json()["mode"] == "Disconnected"
            assert client.post("/api/toggle/0").status_code == 409
            client.post("/api/simulation/start")
            assert socket.receive_json()["readings"] == [False] * 3
            for index in [-1, 3]:
                assert client.post(f"/api/toggle/{index}").status_code == 409
            client.post("/api/toggle/2")
            assert socket.receive_json()["readings"] == [False, False, True]
        with client.websocket_connect("/api/updates") as reopened:
            assert reopened.receive_json() == client.get("/api/state").json()
            client.post("/api/simulation/stop")
            assert reopened.receive_json()["readings"] == [None] * 3


def test_stale_review() -> None:
    with TestClient(create_app()) as client:
        client.post("/api/example")
        client.post("/api/simulation/start")
        for index in [0, 1]:
            client.post(f"/api/toggle/{index}")
        for changed in [0, 1]:
            previous = client.get("/api/state").json()
            client.post(f"/api/toggle/{changed}")
            request = {
                "train": "InterCity 101",
                "readings": previous["readings"],
                "revision": previous["revision"],
            }
            response = client.post("/api/confirm", json=request)
            assert response.status_code == 409
            assert "Reviewed" in response.json()["detail"]
            current = client.get("/api/state").json()
            assert current["assigned"] is None
            assert current["can_confirm"] == (changed == 0)
            if changed == 0:
                request.update(
                    readings=current["readings"], revision=current["revision"]
                )
                assert client.post("/api/confirm", json=request).is_success
                assert client.post("/api/clear").is_success
                client.post("/api/toggle/0")
                client.post("/api/toggle/2")


def test_history_on_reopen() -> None:
    with TestClient(create_app()) as client:
        for path in ["example", "simulation/start", "events/clear"]:
            client.post("/api/" + path)
        for _ in range(1001):
            client.post("/api/toggle/0")
        with client.websocket_connect("/api/updates") as socket:
            entries = socket.receive_json()["events"]
            assert [entry["number"] for entry in entries] == list(range(2, 1002))
