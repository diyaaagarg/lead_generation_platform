from playwright.sync_api import sync_playwright

with sync_playwright() as p:

    browser = p.chromium.launch(headless=False)

    page = browser.new_page()

    page.goto(
    "https://www.google.com/maps",
    wait_until="domcontentloaded",
    timeout=60000
)

    page.wait_for_timeout(5000)

    print(page.locator("input").count())

    for i in range(page.locator("input").count()):
        try:
            print(i, page.locator("input").nth(i).get_attribute("id"))
        except:
            pass

    input("Press Enter...")