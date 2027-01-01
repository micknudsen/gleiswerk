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


def start(page: Page, app_url: str) -> None:
    page.goto(app_url)
    page.get_by_role("button", name="Open example").click()
    expect(page.locator(".section").first).to_be_disabled()
    page.get_by_role("button", name="Start simulation").click()
    expect(page.locator("#mode")).to_have_text("Simulation")


def test_detectors(page: Page, app_url: str) -> None:
    start(page, app_url)
    observer = page.context.new_page()
    observer.goto(app_url)
    expect(observer.locator(".reading")).to_have_text(["Free"] * 3)
    for index in [0, 1, 2, 1]:
        page.locator(".section").nth(index).click()
    expect(observer.locator(".reading")).to_have_text(["Occupied", "Free", "Occupied"])
    page.reload()
    page.locator(".section").nth(1).click()
    expect(observer.locator(".reading")).to_have_text(["Occupied"] * 3)
    page.get_by_role("button", name="Stop simulation").click()
    expect(observer.locator(".reading")).to_have_text(["Unknown occupancy"] * 3)
    expect(observer.locator(".section").first).to_be_disabled()
