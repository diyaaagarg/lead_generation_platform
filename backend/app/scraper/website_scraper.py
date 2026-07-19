import re
import requests
import urllib3
from bs4 import BeautifulSoup

from app.services.llm_service import LLMService

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class WebsiteScraper:

    def __init__(self, url):
        self.url = url
        self.llm = LLMService()

    def get_soup(self):
        try:
            headers = {
                "User-Agent": "Mozilla/5.0"
            }

            response = requests.get(
                self.url,
                headers=headers,
                timeout=20,
                verify=False
            )

            response.raise_for_status()

            return BeautifulSoup(response.text, "lxml")

        except Exception as e:
            print("Website Error:", e)
            return None

    def extract_email(self, text):

        emails = re.findall(
            r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
            text
        )

        return ", ".join(sorted(set(emails)))

    def extract_phone(self, text):

        phones = re.findall(
            r"\+?\d[\d\s()-]{8,}\d",
            text
        )

        return ", ".join(sorted(set(phones)))

    def extract_social_links(self, soup):

        linkedin = ""
        facebook = ""
        instagram = ""

        for a in soup.find_all("a", href=True):

            href = a["href"]

            if "linkedin.com" in href and not linkedin:
                linkedin = href

            elif "facebook.com" in href and not facebook:
                facebook = href

            elif "instagram.com" in href and not instagram:
                instagram = href

        return linkedin, facebook, instagram

    def extract_about_text(self, soup):

        text = ""

        paragraphs = soup.find_all("p")

        for p in paragraphs[:15]:
            text += p.get_text(" ", strip=True) + "\n"

        return text[:5000]

    def scrape(self):

        soup = self.get_soup()

        if soup is None:
            return {
                "email": "",
                "website_summary": "",
                "linkedin": "",
                "facebook": "",
                "instagram": ""
            }

        page_text = soup.get_text(" ", strip=True)

        email = self.extract_email(page_text)

        linkedin, facebook, instagram = self.extract_social_links(soup)

        about_text = self.extract_about_text(soup)

        try:
            summary = self.llm.summarize(about_text)
        except Exception as e:
            print("LLM Error:", e)
            summary = about_text[:800]

        return {
            "email": email,
            "website_summary": summary,
            "linkedin": linkedin,
            "facebook": facebook,
            "instagram": instagram
        }