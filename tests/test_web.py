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
