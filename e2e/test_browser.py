"""Check the operator experience through the installed browser assets."""

from playwright.sync_api import Page, expect


def test_example(page: Page, app_url: str) -> None:
    page.goto(app_url)
    page.get_by_role("button", name="Open example").click()
    expect(page.get_by_role("heading", name="A–B–C")).to_be_visible()
    expect(page.locator("#mode")).to_have_text("Disconnected")
    expect(page.locator("#track b")).to_have_text(["A", "B", "C"])
    expect(page.get_by_text("Unknown occupancy")).to_have_count(3)
    expect(page.locator("#train")).to_have_value("")
    expect(page.locator("#train option")).to_have_text(
        ["Select a train", "InterCity 101"]
    )
    context = page.context
    page.close()
    reopened = context.new_page()
    reopened.goto(app_url)
    expect(reopened.get_by_role("heading", name="A–B–C")).to_be_visible()
