from app.scraper.website_scraper import WebsiteScraper

website = input("Enter website URL: ").strip()

scraper = WebsiteScraper(website)

data = scraper.scrape()

print("\n========== Website Data ==========\n")

for key, value in data.items():
    print(f"{key}: {value}")