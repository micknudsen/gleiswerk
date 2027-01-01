"""Exercise explicit saves with deterministic desktop selections."""

from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from gleiswerk.files import read_world
from gleiswerk.web import create_app


def test_save_as(tmp_path: Path) -> None:
    original = tmp_path / "original.gleiswerk"
    copy = tmp_path / "copy.gleiswerk"
    with TestClient(create_app()) as client:
        client.post("/api/example")
        with patch("gleiswerk.web.choose", side_effect=[original, copy]) as chooser:
            assert client.post("/api/save").is_success
            assert client.post("/api/save?as_copy=true").is_success
            old = client.get("/api/state").json()
            client.post(
                "/api/roster",
                json={
                    "revision": old["revision"],
                    "trains": [{"name": "Local", "length_mm": 300}],
                },
            )
            assert client.get("/api/state").json()["dirty"]
            assert client.post("/api/save").is_success
            assert chooser.call_count == 2
        assert read_world(original).trains[0].length_mm == 1250
        assert read_world(copy).trains[0].length_mm == 300
        assert not client.get("/api/state").json()["dirty"]


def test_cancel_and_failure(tmp_path: Path) -> None:
    with TestClient(create_app()) as client:
        client.post(
            "/api/layout",
            json={
                "name": "Test",
                "topology": "open_line",
                "sections": [{"name": "A", "length_mm": 42}],
            },
        )
        old = client.get("/api/state").json()
        assert old["dirty"]
        with patch(
            "gleiswerk.web.choose",
            side_effect=[None, tmp_path / "absent" / "new.gleiswerk"],
        ):
            assert client.post("/api/save").json() is False
            assert client.post("/api/save").status_code == 409
        assert client.get("/api/state").json() == old


def test_desktop(tmp_path: Path) -> None:
    from gleiswerk.dialog import choose, desktop

    with (
        patch("gleiswerk.dialog.tk.Tk") as root,
        patch("gleiswerk.dialog.filedialog.asksaveasfilename", return_value=""),
    ):
        assert not desktop()
        root.return_value.destroy.assert_called_once()
    with patch("gleiswerk.dialog.subprocess.run") as run:
        run.return_value.stdout = '""'
        assert choose() is None
        run.return_value.stdout = '"test.gleiswerk"'
        assert choose() == Path("test.gleiswerk")


def test_failed_replacement(tmp_path: Path) -> None:
    from gleiswerk.files import write_world
    from gleiswerk.railway import EXAMPLE

    with pytest.raises(ValueError):
        write_world(EXAMPLE, tmp_path / "other.txt")
    folder = tmp_path / "readonly.gleiswerk"
    folder.mkdir()
    with pytest.raises(OSError):
        write_world(EXAMPLE, folder)
    assert list(tmp_path.iterdir()) == [folder]


def test_changed_during_dialog(tmp_path: Path) -> None:
    with TestClient(create_app()) as client:
        client.post("/api/example")

        def select() -> Path:
            old = client.get("/api/state").json()
            client.post("/api/roster", json={"revision": old["revision"], "trains": []})
            return tmp_path / "stale.gleiswerk"

        with patch("gleiswerk.web.choose", side_effect=select):
            assert client.post("/api/save").status_code == 409
            assert not (tmp_path / "stale.gleiswerk").exists()


def test_save_from_local_interface_only() -> None:
    with (
        TestClient(create_app()) as client,
        patch("gleiswerk.web.choose", return_value=None) as dialog,
    ):
        client.post("/api/example")
        assert (
            client.post(
                "/api/save", headers={"Origin": "http://elsewhere.invalid"}
            ).status_code
            == 403
        )
        dialog.assert_not_called()
        assert client.post(
            "/api/save", headers={"Origin": "http://testserver"}
        ).is_success
