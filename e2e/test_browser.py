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
    expect(observer.locator(".reading")).to_have_text(
        ["Occupied by an unknown train", "Free", "Occupied by an unknown train"]
    )
    page.reload()
    page.locator(".section").nth(1).click()
    expect(observer.locator(".reading")).to_have_text(
        ["Occupied by an unknown train"] * 3
    )
    page.get_by_role("button", name="Stop simulation").click()
    expect(observer.locator(".reading")).to_have_text(["Unknown occupancy"] * 3)
    expect(observer.locator(".section").first).to_be_disabled()


def test_confirm_and_clear(page: Page, app_url: str) -> None:
    start(page, app_url)
    for index in [0, 1]:
        page.locator(".section").nth(index).click()
    confirm = page.locator("#confirm")
    expect(confirm).to_be_disabled()
    page.locator("#train").select_option("InterCity 101")
    for _ in range(2):
        confirm.click()
        expect(page.locator(".reading")).to_have_text(["InterCity 101"] * 2 + ["Free"])
        page.get_by_role("button", name="Clear assignment").click()
        expect(page.locator(".reading")).to_have_text(
            ["Occupied by an unknown train"] * 2 + ["Free"]
        )


def test_movement_and_recovery(page: Page, app_url: str) -> None:
    start(page, app_url)
    tiles = page.locator(".section")
    train = "InterCity 101"
    tiles.first.click()
    page.locator("#train").select_option(train)
    confirm = page.locator("#confirm")
    confirm.click()
    for index, occupied in zip(
        [1, 0, 2, 2, 0, 1, 1, 2],
        ["AB", "B", "BC", "B", "AB", "A", "AB", "ABC"],
        strict=True,
    ):
        tiles.nth(index).click()
        expect(page.locator(".reading")).to_have_text(
            [train if s in occupied else "Free" for s in "ABC"]
        )
    page.reload()
    expect(page.locator(".reading")).to_have_text([train] * 3)
    page.locator("#train").select_option(train)
    for count in (2, 0):
        tiles.nth(1).click()
        expect(page.locator("#warning")).to_contain_text("suspended")
        expect(confirm).to_be_disabled()
        expect(page.get_by_text("Occupied by an unknown train")).to_have_count(count)
        tiles.nth(1).click()
        expect(page.locator("#warning")).to_be_visible()
        expect(page.get_by_text("Occupied by an unknown train")).to_have_count(
            count + 1
        )
        confirm.click()
        expect(page.locator("#warning")).to_be_hidden()
        if count:
            tiles.first.click()
            tiles.last.click()
            expect(page.locator(".reading")).to_have_text(["Free", train, "Free"])


def test_log(page: Page, app_url: str) -> None:
    start(page, app_url)
    tiles = page.locator(".section")
    for index in range(3):
        tiles.nth(index).click()
    page.locator("#train").select_option("InterCity 101")
    page.locator("#confirm").click()
    expect(page.locator("#clear")).to_be_visible()
    page.locator("#clear-log").click()
    expect(page.locator("#events li")).to_have_count(0)
    tiles.nth(1).click()
    expect(page.locator("#events b")).to_have_text(["SENSOR", "WARNING", "TRACKING"])
    tiles.nth(1).click()
    page.locator("#confirm").click()
    page.locator("#clear").click()
    page.reload()
    expect(page.locator("#events b")).to_have_text(
        ["SENSOR", "WARNING", "TRACKING", "SENSOR", "OPERATOR", "TRACKING", "OPERATOR"]
    )
    page.locator("#clear-log").click()
    expect(page.locator("#events li")).to_have_count(0)
    page.reload()
    expect(page.locator("#mode")).to_have_text("Simulation")
    expect(page.locator("#events li")).to_have_count(0)
