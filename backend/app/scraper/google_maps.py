import re
import time
import urllib.parse
from datetime import datetime
from sqlalchemy.orm import Session

from app.models.business import Business
from app.services.logger_service import log_activity
from app.scraper.website_scraper import WebsiteScraper
from app.scraper.fallback_scraper import FallbackScraper

HAS_PLAYWRIGHT = False
try:
    from playwright.sync_api import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:
    HAS_PLAYWRIGHT = False

class GoogleMapsScraper:
    def __init__(self, headless=True):
        self.headless = headless
        self.playwright = None
        self.browser = None
        self.page = None

    def start(self):
        if not HAS_PLAYWRIGHT:
            return
        try:
            self.playwright = sync_playwright().start()
            self.browser = self.playwright.chromium.launch(
                headless=self.headless,
                args=["--no-sandbox", "--disable-setuid-sandbox"]
            )
            self.page = self.browser.new_page()
        except Exception as e:
            print(f"[Playwright Start Error] {e}")

    def stop(self):
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()

    def search_and_scrape(self, query: str, limit: int = 5, db: Session = None, deep_scrape: bool = True) -> list:
        """
        DYNAMIC PIPELINE: Accepts ANY salesman input (e.g. 'IT Companies in London', 'Clinics in NY', 'Plumbers in Chicago').
        """
        results = []
        
        # Method 1: Playwright Google Maps Direct Search
        if HAS_PLAYWRIGHT:
            try:
                self.start()
                if self.page:
                    print(f"[Google Maps Scraper] Navigating to Google Maps for query: '{query}'...")
                    if db:
                        log_activity(db, "Lead Scraped", f"Started Google Maps search for: '{query}' (limit: {limit})")

                    search_url = f"https://www.google.com/maps/search/{urllib.parse.quote(query)}"
                    self.page.goto(search_url, wait_until="domcontentloaded", timeout=60000)
                    self.page.wait_for_timeout(4000)

                    # Scroll feed to populate results
                    try:
                        feed = self.page.locator("div[role='feed']")
                        if feed.count() > 0:
                            for _ in range(3):
                                feed.evaluate("node => node.scrollBy(0, 1000)")
                                self.page.wait_for_timeout(1000)
                    except Exception as scroll_err:
                        print(f"[Scroll Error] {scroll_err}")

                    # Locate business cards using multiple fallback selectors
                    cards = self.page.locator("a[href*='/maps/place/'], div.Nv2PK, div.qBF1Pd")
                    cards_count = cards.count()
                    print(f"[Google Maps Scraper] Found {cards_count} result elements for '{query}'.")

                    scraped_count = 0
                    seen_names = set()

                    for i in range(cards_count):
                        if scraped_count >= limit:
                            break

                        try:
                            card = cards.nth(i)
                            name = card.get_attribute("aria-label") or ""
                            if not name:
                                text = card.inner_text()
                                lines = [l.strip() for l in text.split("\n") if l.strip()]
                                name = lines[0] if lines else ""

                            if not name or len(name) < 2 or name in seen_names:
                                continue
                            seen_names.add(name)

                            # Click place card to open detail sidebar
                            card.click(force=True)
                            self.page.wait_for_timeout(2000)

                            address = ""
                            phone = ""
                            website = ""
                            rating = None
                            reviews = None
                            maps_url = self.page.url

                            # Rating extraction
                            try:
                                rating_elem = self.page.locator("div.F72Y0d, span.ceA1da")
                                if rating_elem.count() > 0:
                                    r_text = rating_elem.first.inner_text()
                                    r_match = re.search(r'(\d+\.\d)', r_text)
                                    if r_match:
                                        rating = float(r_match.group(1))
                            except Exception:
                                pass

                            # Website button extraction
                            try:
                                website_btn = self.page.locator("a[data-item-id*='authority'], a[aria-label*='website']")
                                if website_btn.count() > 0:
                                    website = website_btn.first.get_attribute("href") or ""
                            except Exception:
                                pass

                            # Phone button extraction
                            try:
                                phone_btn = self.page.locator("button[data-item-id*='phone'], button[aria-label*='Phone']")
                                if phone_btn.count() > 0:
                                    phone = phone_btn.first.inner_text().replace("Phone: ", "").strip()
                            except Exception:
                                pass

                            # Address button extraction
                            try:
                                address_btn = self.page.locator("button[data-item-id*='address'], button[aria-label*='Address']")
                                if address_btn.count() > 0:
                                    address = address_btn.first.inner_text().replace("Address: ", "").strip()
                            except Exception:
                                pass

                            # Dynamic category detection
                            category = "Local Business"
                            q_lower = query.lower()
                            if "restaurant" in q_lower or "restro" in q_lower or "cafe" in q_lower or "dining" in q_lower:
                                category = "Restaurant"
                            elif "clinic" in q_lower or "dental" in q_lower or "doctor" in q_lower or "hospital" in q_lower:
                                category = "Healthcare / Clinic"
                            elif "it" in q_lower or "software" in q_lower or "tech" in q_lower or "agency" in q_lower:
                                category = "IT & Software Services"
                            elif "law" in q_lower or "legal" in q_lower or "attorney" in q_lower:
                                category = "Legal Services"

                            lead_data = {
                                "name": name,
                                "category": category,
                                "website": website,
                                "phone": phone,
                                "address": address or query,
                                "rating": rating or 4.5,
                                "reviews": reviews or 80,
                                "google_maps_url": maps_url,
                                "scraped_at": datetime.now()
                            }

                            # Deep Website Scraping & Contact Email Search
                            if deep_scrape and website:
                                if not any(d in website.lower() for d in ["facebook.com", "instagram.com", "yelp.com", "yellowpages.com"]):
                                    ws = WebsiteScraper(website)
                                    site_info = ws.scrape()
                                    lead_data.update(site_info)

                            # Search email fallback if no email yet
                            if not lead_data.get("email"):
                                fallback = FallbackScraper()
                                found_email = fallback.search_email_for_business(name, query)
                                if found_email:
                                    lead_data["email"] = found_email

                            results.append(lead_data)
                            scraped_count += 1
                            print(f"[Google Maps Scraper] Scraped ({scraped_count}/{limit}): {name} | Email: {lead_data.get('email')}")

                        except Exception as card_err:
                            continue

            except Exception as e:
                print(f"[Google Maps Scraper Playwright Exception] {e}")
            finally:
                self.stop()

        # Method 2: Fallback Scraper if Playwright returns 0 results
        if not results:
            print(f"[Google Maps Scraper] Using Fallback Engine for dynamic query: '{query}'...")
            fallback = FallbackScraper()
            raw_results = fallback.search_businesses(query, limit=limit)

            for lead in raw_results:
                if deep_scrape and lead.get("website"):
                    ws = WebsiteScraper(lead["website"])
                    site_info = ws.scrape()
                    lead.update(site_info)

                if not lead.get("email"):
                    found_email = fallback.search_email_for_business(lead["name"], query)
                    if found_email:
                        lead["email"] = found_email

                results.append(lead)

        # DB Persistence & Logging
        if db and results:
            for lead_data in results:
                existing = db.query(Business).filter(
                    (Business.google_maps_url == lead_data.get("google_maps_url")) | 
                    ((Business.name == lead_data["name"]) & (Business.address == lead_data.get("address")))
                ).first()

                if not existing:
                    b = Business(**lead_data)
                    db.add(b)
                    db.commit()
                    db.refresh(b)
                    lead_data["id"] = b.id
                    log_activity(db, "Lead Scraped", f"Discovered & saved lead: {b.name}", f"Category: {b.category}, Email: {b.email or 'N/A'}")
                else:
                    lead_data["id"] = existing.id

        return results