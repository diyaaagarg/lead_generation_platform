from app.scraper.browser import BrowserManager
def main():
    browser = BrowserManager(
        headless=False
    )
    page = browser.start()
    page.goto("https://www.google.com")
    input("Press Enter to close browser...")
    browser.stop()
if __name__ == "__main__":
    main()