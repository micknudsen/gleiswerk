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


def test_switch_choices(page: Page, tmp_path: Path) -> None:
    broken = tmp_path / "broken.gleiswerk"
    broken.write_text("{")
    missing = tmp_path / "unavailable" / "line.gleiswerk"
    with application(tmp_path, choices=[None, broken, None, missing]) as url:
        page.goto(url)
        page.locator("#example").click()
        page.locator("#edit").click()
        page.locator("#world-name").fill("Unsaved line")
        page.locator("#apply-layout").click()
        expect(page.locator("#dirty")).to_be_visible()
        page.locator("#simulation").click()
        page.locator(".section").first.click()
        page.locator("#train").select_option("InterCity 101")
        page.locator("#confirm").click()
        expect(page.locator("#tracking")).to_contain_text("Tracking")
        with page.expect_response(url + "api/switch/open") as cancelled:
            page.locator("#open-world").click()
        assert cancelled.value.json() is False
        page.locator("#open-world").click()
        expect(page.locator("#error")).to_contain_text(broken.name)
        expect(page.locator("#unsaved")).to_be_hidden()
        for choice in ["cancel", "save", "save", "discard"]:
            page.locator("#switch-example").click()
            with page.expect_response("**/decision/*/" + choice) as decision:
                page.locator(f"#unsaved [value={choice}]").click()
            if choice != "discard":
                if decision.value.status == 409:
                    expect(page.locator("#error")).to_contain_text("Could not save")
                else:
                    assert decision.value.json() is False
                expect(page.locator("#name")).to_have_text("Unsaved line")
                expect(page.locator("#dirty")).to_be_visible()
                expect(page.locator("#tracking")).to_contain_text("Tracking")
        expect(page.locator("#name")).to_have_text("A–B–C")
        expect(page.locator("#train")).to_have_value("")
        expect(page.locator("#events li")).to_have_count(0)
        page.locator("#close-world").click()
        expect(page.locator("#welcome")).to_be_visible()


def test_independent_worlds(page: Page, tmp_path: Path) -> None:
    line, loop = tmp_path / "line.gleiswerk", tmp_path / "loop.gleiswerk"
    with application(tmp_path, choices=[line, line, loop]) as url:
        page.goto(url)
        page.locator("#example").click()
        page.locator("#edit").click()
        page.locator("#ip").fill("192.0.2.1")
        page.locator(".module").first.fill("1")
        page.locator(".input").first.fill("1")
        page.locator("#apply-layout").click()
        expect(page.locator("#dirty")).to_be_visible()
        page.locator("#simulation").click()
        page.locator(".section").first.click()
        page.locator("#train").select_option("InterCity 101")
        page.locator("#confirm").click()
        expect(page.locator("#tracking")).to_contain_text("Tracking")
        page.locator("#new-world").click()
        page.locator("#world-name").fill("Loop")
        page.locator("#kind").select_option("closed_loop")
        page.locator("#ip").fill("192.0.2.2")
        for i, name in enumerate("ABCDEFGH"):
            if i:
                page.locator("#add-section").click()
            row = page.locator(".section-row").last
            row.get_by_label("Section name").fill(name)
            row.get_by_label("Length").fill("900")
            row.get_by_label("Module").fill("1")
            row.get_by_label("Input").fill(str(i + 1))
        page.locator("#apply-layout").click()
        page.locator("#unsaved [value=save]").click()
        expect(page.locator("#name")).to_have_text("Loop")
        expect(page.locator("#train option")).to_have_count(1)
        expect(page.locator("#tracking")).to_have_text("No train assigned")
        expect(page.locator("#events li")).to_have_count(0)
        page.locator("#edit-roster").click()
        page.locator("#add-train").click()
        page.get_by_label("Train name").fill("InterCity 101")
        page.locator(".train-row").get_by_label("Length").fill("700")
        page.locator("#apply-roster").click()
        expect(page.locator("#train option")).to_have_count(2)
        page.locator("#edit").click()
        page.locator(".section-row").first.get_by_text("Down").click()
        page.locator("#apply-layout").click()
        expect(page.locator("#track b").first).to_have_text("B")
        page.locator("#open-world").click()
        page.locator("#unsaved [value=save]").click()
        expect(page.locator("#filename")).to_have_text(line.name)

    copied = tmp_path / "standalone"
    copied.mkdir()
    backup = copied / "copy.gleiswerk"
    backup.write_bytes(loop.read_bytes())
    with application(copied, str(backup), choices=[line, line, backup]) as url:
        page.goto(url)
        cases: list[tuple[str, str, str, str, list[int | None]]] = [
            ("Loop", "BACDEFGH", "+200 mm", "192.0.2.2", [2, 1, 3, 4, 5, 6, 7, 8]),
            ("A–B–C", "ABC", "+250 mm", "192.0.2.1", [1, None, None]),
        ]
        for name, order, fit, ip, inputs in cases:
            if name != "Loop":
                page.locator("#open-world").click()
            expect(page.locator("#name")).to_have_text(name)
            expect(page.locator("#track b")).to_have_text(list(order))
            expect(page.locator("#mode")).to_have_text("Disconnected")
            expect(page.locator("#train")).to_have_value("")
            expect(page.locator("#events li")).to_have_count(0)
            page.locator("#train").select_option("InterCity 101")
            expect(page.locator(".fit").first).to_have_text(fit)
            world = page.request.get(url + "api/state").json()["world"]
            assert world["cs3_ip"] == ip
            assert world["topology"] == (
                "closed_loop" if name == "Loop" else "open_line"
            )
            assert [s["s88"] for s in world["sections"]] == [
                {"module": 1, "input": i} if i else None for i in inputs
            ]
        page.locator("#open-world").click()
        expect(page.locator("#train")).to_have_value("")
        page.locator("#close-world").click()
        page.locator("#open").click()
        expect(page.locator("#name")).to_have_text("Loop")
        page.locator("#simulation").click()
        page.locator(".section").first.click()
        page.locator("#train").select_option("InterCity 101")
        page.locator("#confirm").click()
        expect(page.locator("#tracking")).to_contain_text("Tracking InterCity 101 · B")
