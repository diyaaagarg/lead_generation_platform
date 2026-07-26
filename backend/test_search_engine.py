import requests
from bs4 import BeautifulSoup
import urllib.parse
import re

def test_duckduckgo(query):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "Referer": "https://html.duckduckgo.com/"
    }
    url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(query)}"
    resp = requests.post("https://html.duckduckgo.com/html/", data={"q": query}, headers=headers)
    print(f"Status: {resp.status_code}")
    if resp.status_code == 200:
        soup = BeautifulSoup(resp.text, "lxml")
        results = []
        for a in soup.find_all("a", class_="result__url"):
            href = a.get("href", "").strip()
            title = a.get_text(strip=True)
            results.append((title, href))
        print(f"Found {len(results)} items for '{query}'")
        for r in results[:5]:
            print("  -", r)

if __name__ == "__main__":
    test_duckduckgo("IT Companies in London")
    test_duckduckgo("Dental Clinics in New York")
