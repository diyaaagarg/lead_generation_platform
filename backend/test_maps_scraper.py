from app.scraper.google_maps import GoogleMapsScraper
from app.database.connection import SessionLocal

print("Testing Google Maps Playwright Scraper for 'restaurants in bangalore'...")
scraper = GoogleMapsScraper(headless=True)
db = SessionLocal()

try:
    results = scraper.search_and_scrape("restaurants in bangalore", limit=3, db=db, deep_scrape=True)
    print(f"\n[TEST RESULT] Successfully scraped {len(results)} leads:")
    for r in results:
        print(f" - {r.get('name')} | Category: {r.get('category')} | Phone: {r.get('phone')} | Website: {r.get('website')} | Email: {r.get('email')}")
except Exception as e:
    print(f"[TEST ERROR] {e}")
finally:
    db.close()
