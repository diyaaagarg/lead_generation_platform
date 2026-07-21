# import re
# from playwright.sync_api import sync_playwright
# from app.database.connection import SessionLocal
# from app.services.business_service import save_business
# from app.scraper.parser import parse_business_card
# from app.scraper.browser import BrowserManager
# from app.scraper.website_scraper import WebsiteScraper
# class GoogleMapsScraper:
#     def __init__(self):
#         self.browser = BrowserManager(headless=False)
#         self.page = None
#     def start(self):
#         self.page = self.browser.start()
#     def open_google_maps(self):
#         print("Opening Google Maps...")

#         self.page.goto(
#         "https://www.google.com/maps",
#         wait_until="domcontentloaded",
#         timeout=60000
#     )

#         self.page.wait_for_timeout(5000)                                  
#         print("Title:", self.page.title())
#         print("URL:", self.page.url)
#     def search(self, query: str):
#         print("Searching...")

#         search_box = self.page.get_by_role(
#             "combobox",
#             name="Search Google Maps"
#         )

#         search_box.wait_for(timeout=60000)

#         search_box.click()

#         search_box.fill(query)

#         self.page.wait_for_timeout(1000)

#         # IMPORTANT: Press Enter from the page keyboard
#         self.page.keyboard.press("Enter")

#         print("Waiting for search results...")

#         self.page.wait_for_timeout(10000)

#         print("Search completed.")
#     def close(self):
#         self.browser.stop()
#     def get_business_cards(self):
#         cards = self.page.locator("div.Nv2PK")
#         print("Businesses found:", cards.count())
#         return cards
#     def open_business(self, card):
#         try:
#             card.scroll_into_view_if_needed()
#             self.page.wait_for_timeout(1000)
#             card.click(force=True)
#             self.page.wait_for_selector("h1.DUwDvf", timeout=15000)
#             name = self.page.locator("h1.DUwDvf").inner_text()
#             print(f"\nOpened: {name}")
#             return True
#         except Exception as e:
#             print("Error opening business:", e)
#             return False

#     def print_first_five_businesses(self):

#         cards = self.get_business_cards()

#         total = min(cards.count(), 5)

#         for i in range(total):

#             print("\n" + "=" * 60)

#             text = cards.nth(i).inner_text()

#             lines = [line.strip() for line in text.split("\n") if line.strip()]

#             print(lines)

#             name = lines[0] if len(lines) > 0 else ""

#             rating = ""
#             reviews = ""

#             match = re.search(r'(\d+\.\d)\(([\d,]+)\)', text)

#             if match:
#                 rating = match.group(1)
#                 reviews = match.group(2)

#             category = ""
#             for line in lines:
#                 if re.search(r"\d+\.\d\(", line):
#                     continue
#                 if "·" in line:
#                     category = line.split("·")[0].strip()
#                     break
#             print("Name :", name)
#             print("Rating :", rating)
#             print("Reviews :", reviews)
#             print("Category :", category)
#     def extract_business_details(self):

#         print("\nExtracting details...\n")

#     # ---------- Name ----------
#         try:
#             name = self.page.locator("h1.DUwDvf").inner_text().strip()
#         except:
#             name = ""

#         # ---------- Category ----------
#         try:
#             category = self.page.locator("button.DkEaL").first.inner_text().strip()
#         except:
#             category = ""

#         # ---------- Rating & Reviews ----------
#         rating = ""
#         reviews = ""

#         try:
#             spans = self.page.locator("span").all_inner_texts()

#             for text in spans:
#                 text = text.strip()

#                 if not rating:
#                     m = re.fullmatch(r"\d\.\d", text)
#                     if m:
#                         rating = m.group()

#                 if not reviews:
#                     m = re.fullmatch(r"\(([\d,]+)\)", text)
#                     if m:
#                         reviews = m.group(1)

#                 if rating and reviews:
#                     break
#         except:
#             pass

#         # ---------- Address ----------
#         try:
#             address = self.page.get_by_label(
#                 re.compile("Address")
#             ).inner_text()

#             address = address.replace("Address:", "")
#             address = address.replace("", "").strip()

#             if "\n" in address:
#                 address = address.split("\n")[-1].strip()

#         except:
#             address = ""

#         # ---------- Phone ----------
#         phone = ""

#         try:
#             phone_locator = self.page.locator('button[data-item-id*="phone"]').first

#             if phone_locator.count() > 0:
#                 phone = phone_locator.inner_text()
#                 phone = phone.replace("", "").strip()

#         except:
#             phone = ""

#         # ---------- Website ----------
#         website = ""

#         try:
#             website_locator = self.page.locator('a[data-item-id="authority"]').first

#             href = website_locator.get_attribute("href")

#             if href and href.startswith("http"):
#                 website = href
#             else:
#                 website = website_locator.inner_text()
#                 website = website.replace("", "").strip()

#                 if website and not website.startswith("http"):
#                     website = "https://" + website

#         except:
#             website = ""

#         # ---------- Google Maps URL ----------
#         google_maps_url = self.page.url

#         print("=" * 60)
#         print("Name     :", name)
#         print("Category :", category)
#         print("Rating   :", rating)
#         print("Reviews  :", reviews)
#         print("Address  :", address)
#         print("Phone    :", phone)
#         print("Website  :", website)
#         print("URL      :", google_maps_url)
#         print("=" * 60)

#         return {
#             "name": name,
#             "category": category,
#             "rating": rating,
#             "reviews": reviews,
#             "address": address,
#             "phone": phone,
#             "website": website,
#             "google_maps_url": google_maps_url,
#         }
# def main():

#     scraper = GoogleMapsScraper()
#     scraper.start()
#     scraper.open_google_maps()
#     scraper.search("restaurants bhopal")
#     input("Press Enter to close...")
#     db = SessionLocal()

#     try:

#         total = min(scraper.get_business_cards().count(), 5)

#         print(f"\nProcessing {total} businesses...")

#         for i in range(total):

#             print(f"\nBusiness {i+1}/{total}")

#             # Refresh cards every iteration
#             cards = scraper.get_business_cards()
#             card = cards.nth(i)

#             if not scraper.open_business(card):
#                 continue

#             # Google Maps data
#             data = scraper.extract_business_details()

#             # Website data
#             if data["website"]:

#                 print("Scraping website...")

#                 ws = WebsiteScraper(data["website"])

#                 website_data = ws.scrape()

#                 if website_data:
#                     data.update(website_data)

#             # Save
#             save_business(db, data)

#             print("Saved to PostgreSQL.")

#             # Return to search results
#             scraper.page.go_back()

#             scraper.page.wait_for_timeout(4000)

#     finally:

#         db.close()

#         scraper.close()

#     print("Done.")
# if __name__ == "__main__":
#     main()
from app.scraper.browser import BrowserManager
from app.scraper.parser import parse_business_card
import re
from app.database.connection import SessionLocal
from app.services.business_service import save_business
from app.scraper.website_scraper import WebsiteScraper


class GoogleMapsScraper:

    def __init__(self):
        self.browser = BrowserManager(headless=False)
        self.page = None

    def start(self):
        self.page = self.browser.start()

    def open_google_maps(self):
        print("Opening Google Maps...")

        self.page.goto(
            "https://www.google.com/maps",
            wait_until="domcontentloaded",
            timeout=60000
        )

        self.page.wait_for_timeout(5000)

        print("Title:", self.page.title())
        print("URL:", self.page.url)

    def search(self, query: str):

        print("Searching...")

        search_box = self.page.get_by_role(
            "combobox",
            name="Search Google Maps"
        )

        search_box.wait_for(state="visible", timeout=60000)

        search_box.click()
        search_box.fill(query)

# Small pause
        self.page.wait_for_timeout(500)

# Press Enter from the keyboard
        self.page.keyboard.press("Enter")

        print("Waiting for search results...")

        self.page.wait_for_selector("div.Nv2PK", timeout=60000)

        self.page.wait_for_timeout(5000)

        print("Search completed.")

    def get_business_cards(self):
        feed = self.page.locator('div[role="feed"]')
        feed.wait_for(timeout=30000)
        cards = feed.locator('a[href*="/place/"]')
        print(f"Businesses found: {cards.count()}")
        return cards
    def open_business(self, card):
        try:
            name = card.inner_text().split("\n")[0]
            print(f"\nOpening: {name}")
            card.click()
            self.page.wait_for_timeout(5000)
            return True
        except Exception as e:
            print(e)
            return False
    def extract_business_details(self):
        print("\nExtracting details...\n")
        # ---------- Name ----------
        try:
            name = self.page.locator("h1.DUwDvf").inner_text()
        except:
            name = ""
        # ---------- Category ----------
        try:
            category = self.page.locator("button.DkEaL").first.inner_text()
        except:
            category = ""
        

        rating = ""
        reviews = ""

        spans = self.page.locator("span").all_inner_texts()
        for text in spans:
            text = text.strip()

            # Rating
            if not rating:
                m = re.fullmatch(r"\d\.\d", text)
                if m:
                    rating = m.group()

            # Reviews
            if not reviews:
                m = re.fullmatch(r"\(([\d,]+)\)", text)
                if m:
                    reviews = m.group(1)

            if rating and reviews:
                break
        # ---------- Address ----------
        try:
            address = self.page.get_by_label(
                re.compile("Address")
            ).inner_text()
            address = address.replace("Address:", "")
            address = address.replace("", "")
            address = address.strip()
            if "\n" in address:
                address = address.split("\n")[-1].strip()
        except:
            address = ""
        # ---------- Phone ----------
        phone = ""
        for button in self.page.locator("button").all():
            aria = button.get_attribute("aria-label") or ""
            if aria.startswith("Phone:"):
                phone = aria.replace("Phone:", "").strip()
                break
        # ---------- Website ----------
        # try:
        #      website = self.page.locator('a[data-item-id="authority"]').first.get_attribute("href")
        # except:
        #     website = ""
        website = ""
        try:
            # website_locator = self.page.locator('a[data-item-id="authority"]').first
            # href = website_locator.get_attribute("href")
            # if href:
            #     website = href
            # else:
            #     website = website_locator.inner_text().strip()
            #     if website and not website.startswith("http"):
            #         website = "https://" + website
            links = self.page.locator("a").all()
            for link in links:
                href = link.get_attribute("href")
                if href and href.startswith("http"):
                    if "google." not in href and "maps" not in href:
                        website = href
                        break
        except:
            website = ""
        # ---------- Google Maps URL ----------
        url = self.page.url
        print("=" * 60)
        print("Name     :", name)
        print("Category :", category)
        print("Rating   :", rating)
        print("Reviews  :", reviews)
        print("Address  :", address)
        print("Phone    :", phone)
        print("Website  :", website)
        print("URL      :", url)
        print("=" * 60)
        return {
            "name": name,
            "category": category,
            "rating": rating,
            "reviews": reviews,
            "address": address,
            "phone": phone,
            "website": website,
            "url": url,
        }
    def collect_business_urls(self, limit=5):
        cards = self.get_business_cards()
        urls = []
        total = min(cards.count(), limit)
        print(f"\nCollecting {total} business URLs...")
        for i in range(total):
            cards = self.get_business_cards()
            card = cards.nth(i)
            card.scroll_into_view_if_needed()
            card.click()
            self.page.wait_for_selector("h1.DUwDvf", timeout=30000)
            self.page.wait_for_timeout(2000)
            urls.append(self.page.url)
            print(f"{i+1}. {self.page.url}")
        return urls
    def open_business_url(self, url):
        self.page.goto(
            url,
            wait_until="domcontentloaded",
            timeout=60000
        )
        self.page.wait_for_selector("h1.DUwDvf", timeout=30000)
        self.page.wait_for_timeout(2000)
    def print_first_five_businesses(self):
        cards = self.get_business_cards()
        total = min(cards.count(), 5)
        print(f"\nFound {total} businesses\n")
        for i in range(total):
            print("=" * 60)
            card = cards.nth(i)
            text = card.inner_text()
            business = parse_business_card(text)
            print(business)                
            print("=" * 60)

    def close(self):
        self.browser.stop()


def main():
    print("Step 1")
    scraper = GoogleMapsScraper()
    print("Step 2")
    scraper.start()
    print("Step 3")
    scraper.open_google_maps()
    print("Step 4")
    scraper.search("restaurants bhopal")

    # print("Step 5")
    # db = SessionLocal() 
    # scraper.print_first_five_businesses()
    # cards = scraper.get_business_cards()
    # total = min(cards.count(), 5)
    # for i in range(total):
    #     print(f"\nBusiness {i+1}/{total}")
    #     cards = scraper.get_business_cards()
    #     card = cards.nth(i)
    #     if scraper.open_business(card):
    #         data = scraper.extract_business_details()
    #         from app.scraper.website_scraper import WebsiteScraper

    #         if data["website"]:
    #             print("Scraping website...")
    #             ws = WebsiteScraper(data["website"])
    #             website_data = ws.scrape()
    #             if website_data:
    #                 data.update(website_data)
    #         else:
    #             print("No website found.")
    #             data.update({
    #                 "email": "",
    #                 "website_summary": "",
    #                 "linkedin": "",
    #                 "facebook": "",
    #                 "instagram": ""
    #             })
    #         save_business(db, data)
    #         print("Saved.\n")
    #         scraper.page.go_back()
    #         scraper.page.wait_for_timeout(5000)
    # db.close()
    # print("Saved to PostgreSQL.")
    # print("Step 6")
    # input("Press Enter...")
    # scraper.close()
    db = SessionLocal()
    try:
        urls = scraper.collect_business_urls(limit=5)
        print("\nCollected URLs:", len(urls))
        for i, url in enumerate(urls):
            print(f"\nBusiness {i+1}")
            scraper.open_business_url(url)
            data = scraper.extract_business_details()
            if data["website"]:
                print("Scraping Website...")
                ws = WebsiteScraper(data["website"])
                website_data = ws.scrape()
                if website_data:
                    data.update(website_data)
            else:
                print("No website found.")
            save_business(db, data)
            print("Saved.")

    finally:
        db.close()
        scraper.close()
if __name__ == "__main__":
    main()