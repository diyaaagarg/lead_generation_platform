from app.scraper.google_maps import GoogleMapsScraper

scraper = GoogleMapsScraper(headless=True)

test_queries = [
    "IT Companies in London",
    "Dental Clinics in New York",
    "Plumbers in Chicago",
    "Restaurants in Bangalore"
]

print("=== TESTING PLAYWRIGHT GOOGLE MAPS ON DYNAMIC QUERIES ===")

for q in test_queries:
    print(f"\n---> Testing Query: '{q}'...")
    try:
        results = scraper.search_and_scrape(q, limit=3, deep_scrape=False)
        print(f"Results for '{q}': {len(results)} items found:")
        for r in results:
            print(f"  * {r['name']} | Category: {r['category']} | Phone: {r['phone']} | Website: {r['website']}")
    except Exception as e:
        print(f"Error on '{q}': {e}")

print("\n=== PLAYWRIGHT MULTI-QUERY TEST FINISHED ===")
