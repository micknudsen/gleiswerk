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
