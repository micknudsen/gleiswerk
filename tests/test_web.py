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
