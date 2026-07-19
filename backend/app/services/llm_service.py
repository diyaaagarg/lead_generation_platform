import os
from dotenv import load_dotenv
from google import genai

load_dotenv()


class LLMService:

    def __init__(self):
        self.client = genai.Client(
            api_key=os.getenv("GEMINI_API_KEY")
        )

        # Use a model available to your account.
        # If needed, replace this with one printed by list_models.py.
        self.model = "gemini-2.5-flash-lite"

    def summarize(self, website_text):

        if not website_text:
            return ""

        prompt = f"""
You are an AI assistant.

Read the following website content and write a concise business summary.

Return only 4-6 lines describing:
- What the company does
- Its products/services
- Target customers
- Industry

Website Content:

{website_text[:12000]}
"""

        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt
            )

            return response.text.strip()

        except Exception as e:
            print("Gemini Summary Error:", e)
            return website_text[:500]

    def generate_outreach_email(self, business_name, summary):

        prompt = f"""
Write a professional cold outreach email.

Business Name:
{business_name}

Business Summary:
{summary}

Requirements:
- Subject line
- Greeting
- 150-180 words
- Friendly
- Professional
- Include CTA
"""

        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt
            )

            return response.text.strip()

        except Exception as e:
            print("Gemini Email Error:", e)
            return ""