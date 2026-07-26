import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin, urlparse

class WebsiteScraper:
    def __init__(self, url: str):
        if not url.startswith("http://") and not url.startswith("https://"):
            url = "https://" + url
        self.url = url

    def get_soup(self, target_url=None):
        url_to_fetch = target_url or self.url
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }
            import urllib3
            urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
            
            response = requests.get(
                url_to_fetch,
                headers=headers,
                timeout=15,
                verify=False
            )
            response.raise_for_status()
            return BeautifulSoup(response.text, "lxml")
        except Exception as e:
            print(f"[Scraper Error] {url_to_fetch}: {e}")
            return None

    def extract_emails(self, text: str) -> list:
        emails = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
        # Filter out common false positives like image filenames or placeholders
        valid_emails = [e for e in set(emails) if not any(e.endswith(ext) for ext in [".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"])]
        return valid_emails

    def extract_phones(self, text: str) -> list:
        phones = re.findall(r"\+?\d[\d\s()-]{8,}\d", text)
        return list(set(phones))

    def extract_social_links(self, soup: BeautifulSoup) -> dict:
        social = {"facebook": "", "instagram": "", "linkedin": ""}
        if not soup:
            return social
        for a in soup.find_all("a", href=True):
            href = a["href"].lower()
            if "facebook.com" in href and not social["facebook"]:
                social["facebook"] = a["href"]
            elif "instagram.com" in href and not social["instagram"]:
                social["instagram"] = a["href"]
            elif "linkedin.com" in href and not social["linkedin"]:
                social["linkedin"] = a["href"]
        return social

    def detect_tech_stack(self, soup: BeautifulSoup) -> str:
        if not soup:
            return ""
        techs = []
        html_str = str(soup).lower()
        if "wp-content" in html_str or "wordpress" in html_str:
            techs.append("WordPress")
        if "shopify" in html_str:
            techs.append("Shopify")
        if "wix.com" in html_str:
            techs.append("Wix")
        if "squarespace" in html_str:
            techs.append("Squarespace")
        if "react" in html_str or "_next" in html_str:
            techs.append("React / Next.js")
        if "vue" in html_str or "nuxt" in html_str:
            techs.append("Vue.js")
        if "bootstrap" in html_str:
            techs.append("Bootstrap")
        if "tailwind" in html_str:
            techs.append("Tailwind CSS")
        return ", ".join(techs) if techs else "Custom HTML/JS"

    def extract_sections(self, soup: BeautifulSoup) -> dict:
        if not soup:
            return {"overview": "", "services": "", "about": "", "usp": ""}
        
        paragraphs = [p.get_text(" ", strip=True) for p in soup.find_all("p") if len(p.get_text(strip=True)) > 20]
        headings = [h.get_text(" ", strip=True) for h in soup.find_all(["h1", "h2", "h3"]) if len(h.get_text(strip=True)) > 5]

        overview = " ".join(paragraphs[:5])[:2000]
        
        # Look for Services, About, USP headings
        services = []
        about = []
        usp = []

        for h in soup.find_all(["h1", "h2", "h3", "section", "div"]):
            text = h.get_text(" ", strip=True)
            text_lower = text.lower()
            if "service" in text_lower or "what we do" in text_lower:
                services.append(text[:300])
            elif "about us" in text_lower or "who we are" in text_lower or "our story" in text_lower:
                about.append(text[:300])
            elif "why choose us" in text_lower or "why us" in text_lower or "our advantage" in text_lower:
                usp.append(text[:300])

        return {
            "overview": overview,
            "services": "\n".join(services[:3])[:1000] if services else overview[:500],
            "about": "\n".join(about[:3])[:1000] if about else overview[:500],
            "usp": "\n".join(usp[:3])[:500] if usp else ""
        }

    def scrape(self) -> dict:
        soup = self.get_soup()
        if not soup:
            return {
                "email": "",
                "phone": "",
                "website_summary": "",
                "services": "",
                "tech_stack": "",
                "usp": "",
                "linkedin": "",
                "facebook": "",
                "instagram": ""
            }

        text = soup.get_text(" ", strip=True)
        emails = self.extract_emails(text)
        phones = self.extract_phones(text)
        social = self.extract_social_links(soup)
        tech_stack = self.detect_tech_stack(soup)
        sections = self.extract_sections(soup)

        # Check contact page if no email on main page
        if not emails:
            for a in soup.find_all("a", href=True):
                href = a["href"].lower()
                if "contact" in href or "about" in href:
                    contact_url = urljoin(self.url, a["href"])
                    contact_soup = self.get_soup(contact_url)
                    if contact_soup:
                        contact_text = contact_soup.get_text(" ", strip=True)
                        more_emails = self.extract_emails(contact_text)
                        if more_emails:
                            emails.extend(more_emails)
                            break

        # Summarize via LLM if available
        summary = sections["overview"]
        try:
            from app.services.llm_service import LLMService
            llm = LLMService()
            ai_summary = llm.summarize(summary)
            if ai_summary:
                summary = ai_summary
        except Exception as e:
            print(f"[LLM Summarize Fallback] {e}")

        return {
            "email": emails[0] if emails else "",
            "phone": phones[0] if phones else "",
            "website_summary": summary,
            "services": sections["services"],
            "tech_stack": tech_stack,
            "usp": sections["usp"],
            "linkedin": social.get("linkedin", ""),
            "facebook": social.get("facebook", ""),
            "instagram": social.get("instagram", "")
        }