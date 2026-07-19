from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)

    page = browser.new_page()

    page.goto("https://www.google.com/maps")

    box = page.get_by_role("combobox", name="Search Google Maps")

    box.wait_for(timeout=60000)

    box.click()

    box.fill("restaurants bhopal")

    page.wait_for_timeout(1000)

    page.keyboard.press("Enter")

    page.wait_for_timeout(10000)

    input("Press Enter to close...")

    browser.close()