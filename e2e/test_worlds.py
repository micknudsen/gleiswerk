"""Open a standalone file using the installed command."""

import json
from pathlib import Path

from playwright.sync_api import Page, expect

from .server import application


def test_command_line(page: Page, tmp_path: Path) -> None:
    path = tmp_path / "test line.gleiswerk"
    path.write_text(
        json.dumps(
            {
                "name": "Test layout",
                "format_version": 1,
                "layout": {
                    "topology": "closed_loop",
                    "sections": [
                        {
                            "name": "North",
                            "length_mm": 300,
                            "s88": {"module": 1, "input": 8},
                        },
                        {"name": "South", "length_mm": 200},
                    ],
                },
                "trains": [{"name": "Local", "length_mm": 450}],
            }
        )
    )
    with application(tmp_path, str(path)) as url:
        page.goto(url)
        expect(page.locator("#name")).to_have_text("Test layout")
        expect(page.locator("#topology")).to_have_text("Closed loop")
        expect(page.locator("#track b")).to_have_text(["North", "South"])
        expect(page.locator("#missing")).to_have_text(
            "Missing connections · CS3+ IP address, South"
        )
        expect(page.locator("#train")).to_have_value("")
        expect(page.locator("#mode")).to_have_text("Disconnected")
        path.rename(tmp_path / "moved.gleiswerk")
        page.locator("#simulation").click()
        page.locator(".section").first.click()
        page.locator("#train").select_option("Local")
        page.locator("#confirm").click()
        expect(page.locator(".reading").first).to_have_text("Local")


def test_save_copy(page: Page, tmp_path: Path) -> None:
    original = tmp_path / "first.gleiswerk"
    copy = tmp_path / "second.gleiswerk"
    with application(tmp_path, choices=[None, original, copy]) as url:
        page.goto(url)
        page.locator("#new").click()
        page.locator("#world-name").fill("My line")
        for i, name in enumerate("AB"):
            if i:
                page.locator("#add-section").click()
            row = page.locator(".section-row").last
            row.get_by_label("Section name").fill(name)
            row.get_by_label("Length").fill("500")
        page.locator("#apply-layout").click()
        expect(page.locator("#dirty")).to_be_visible()
        with page.expect_response(url + "api/save") as cancelled:
            page.locator("#save").click()
        assert cancelled.value.json() is False
        expect(page.locator("#dirty")).to_be_visible()
        page.locator("#edit-roster").click()
        page.locator("#add-train").click()
        page.get_by_label("Train name").fill("Local")
        page.locator(".train-row").get_by_label("Length").fill("400")
        page.locator("#apply-roster").click()
        page.locator("#save").click()
        expect(page.locator("#filename")).to_have_text(original.name)
        expect(page.locator("#dirty")).to_be_hidden()
        page.locator("#save-as").click()
        expect(page.locator("#filename")).to_have_text(copy.name)
        page.locator("#edit-roster").click()
        page.locator(".train-row").get_by_label("Length").fill("600")
        page.locator("#apply-roster").click()
        expect(page.locator("#dirty")).to_be_visible()
        page.locator("#save").click()
        expect(page.locator("#dirty")).to_be_hidden()
        assert json.loads(original.read_text())["trains"][0]["length_mm"] == 400
        assert json.loads(copy.read_text())["trains"][0]["length_mm"] == 600
        data = copy.read_bytes()
        page.locator("#train").select_option("Local")
        page.locator("#simulation").click()
        page.locator(".section").first.click()
        page.locator(".section").last.click()
        page.locator("#confirm").click()
        expect(page.locator("#tracking")).to_contain_text("A + B")
        with page.expect_response(url + "api/save") as saved:
            page.locator("#save").click()
        assert saved.value.json() is True
        expect(page.locator("#tracking")).to_contain_text("A + B")
        assert copy.read_bytes() == data
