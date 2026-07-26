from app.scraper.fallback_scraper import FallbackScraper

scraper = FallbackScraper()

test_queries = [
    "IT Companies in London",
    "Dental Clinics in New York",
    "Restaurants in Paris",
    "Plumbers in Chicago"
]

print("=== TESTING DYNAMIC MULTI-QUERY SCRAPING ===")

for q in test_queries:
    results = scraper.search_businesses(q, limit=2)
    print(f"\nQUERY: '{q}' -> Found {len(results)} leads:")
    for r in results:
        print(f"  - [{r['category']}] {r['name']} | Website: {r['website']} | Phone: {r['phone']} | Email: {r['email']}")

print("\n=== TEST COMPLETED SUCCESSFULLY ===")
