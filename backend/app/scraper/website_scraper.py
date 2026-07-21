import requests
from bs4 import BeautifulSoup
import re


class WebsiteScraper:
    def __init__(self, url):
        self.url = url
    def get_soup(self):
        try:
            headers = {
                "User-Agent": "Mozilla/5.0"
            }
            # response = requests.get(
            #     self.url,
            #     headers=headers,
            #     timeout=20
            # )
            import urllib3
            urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
            response = requests.get(
                self.url,
                headers=headers,
                timeout=20,
                 verify=False
            )
            response.raise_for_status()

            return BeautifulSoup(response.text, "lxml")
        #     soup = BeautifulSoup(response.text, "lxml")
        #     text = soup.get_text(" ", strip=True)
        #     return {
        #     "emails": self.extract_email(text),
        #     "phones": self.extract_phone(text),
        #     "social": self.extract_social_links(soup),
        #     "about": self.extract_about_text(soup)
        # }

        except Exception as e:
            print(e)
            return None
    def extract_email(self, text):
        emails = re.findall(
            r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
            text
        )

        return list(set(emails))
    def extract_phone(self, text):
        phones = re.findall(
            r"\+?\d[\d\s()-]{8,}\d",
            text
        )

        return list(set(phones))
    def extract_social_links(self, soup):
        social = {}
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if "facebook.com" in href:
                social["facebook"] = href
            elif "instagram.com" in href:
                social["instagram"] = href
            elif "linkedin.com" in href:
                social["linkedin"] = href
        return social
    def extract_about_text(self, soup):
        paragraphs = soup.find_all("p")
        about = ""
        for p in paragraphs[:10]:
            about += p.get_text(" ", strip=True) + "\n"
        return about[:3000]
    def scrape(self):

        soup = self.get_soup()

        # if soup is None:
        #     return None
        if soup is None:
            return {
                "email": "",
                "website_summary": "",
                "linkedin": "",
                "facebook": "",
                "instagram": ""
            }

        text = soup.get_text(" ", strip=True)

        emails = self.extract_email(text)

        phones = self.extract_phone(text)

        social = self.extract_social_links(soup)
        summary = self.extract_about_text(soup)
        from app.services.llm_service import LLMService
        llm = LLMService()
        summary = llm.summarize(summary)

        try:

            return {
        "emails": emails,
        "phones": phones,
        "linkedin": social.get("linkedin", ""),
        "facebook": social.get("facebook", ""),
        "instagram": social.get("instagram", ""),
        "about":summary
    }
        except Exception as e:
            print("Website scraping failed:", e)

            return {
                "email": ", ".join(emails),
                "website_summary": summary,
                "linkedin": "",
                "facebook": "",
                "instagram": "",
            }