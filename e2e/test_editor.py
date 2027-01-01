"""Exercise the browser's in-memory layout form."""

from playwright.sync_api import Page, expect


def test_new_line(page: Page, app_url: str) -> None:
    page.goto(app_url)
    page.locator("#new").click()
    page.locator("#world-name").fill("My line")
    for index, name in enumerate("ABC"):
        if index:
            page.locator("#add-section").click()
        row = page.locator(".section-row").nth(index)
        row.get_by_label("Section name").fill(name)
        row.get_by_label("Length").fill(str((index + 1) * 100))
    page.locator(".section-row").last.get_by_text("Up").click()
    page.locator("#apply-layout").click()
    expect(page.locator("#track b")).to_have_text(["A", "C", "B"])
    expect(page.locator(".section").nth(1)).to_contain_text("300 mm")
    page.locator("#edit").click()
    page.locator(".section-row").last.get_by_text("Remove").click()
    page.locator("#cancel-layout").click()
    expect(page.locator("#track b")).to_have_text(["A", "C", "B"])
    page.locator("#simulation").click()
    expect(page.locator("#edit")).to_be_disabled()
    for i in [0, 1]:
        page.locator(".section").nth(i).click()
    expect(page.locator(".section.occupied")).to_have_count(2)


def test_edit_example(page: Page, app_url: str) -> None:
    page.goto(app_url)
    page.locator("#example").click()
    page.locator("#edit").click()
    name = page.locator(".section-name").first
    length = page.locator(".section-row input[type=number]").first
    for invalid in [" ", " b "]:
        name.fill(invalid)
        page.locator("#apply-layout").click()
        expect(page.locator("#error")).to_be_visible()
    name.fill("Øst")
    for number in ["0", "-1", "1.5"]:
        length.fill(number)
        assert not length.evaluate("field => field.checkValidity()")
    length.fill("1500")
    page.locator("#kind").select_option("closed_loop")
    page.locator("#apply-layout").click()
    expect(page.locator("#topology")).to_have_text("Closed loop")
    page.locator("#simulation").click()
    page.locator(".section").first.click()
    page.locator(".section").last.click()
    page.locator("#train").select_option("InterCity 101")
    page.locator("#confirm").click()
    expect(page.locator("#tracking")).to_contain_text("Øst + C")
