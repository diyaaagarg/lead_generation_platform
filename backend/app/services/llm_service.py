import os
from dotenv import load_dotenv
load_dotenv()
# Dual SDK import support (google-genai vs google-generativeai)
genai_client = None
genai_sdk_type = None
try:
    from google import genai
    genai_sdk_type = "google-genai"
except ImportError:
    try:
        import google.generativeai as genai_legacy
        genai_sdk_type = "google-generativeai"
    except ImportError:
        genai_sdk_type = None
class LLMService:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY") or os.getenv("gemini_api_key")
        self.sdk_type = genai_sdk_type
        self.client = None
        if self.api_key and self.sdk_type == "google-genai":
            try:
                self.client = genai.Client(api_key=self.api_key)
            except Exception as e:
                print(f"[LLM Init Warning] google-genai client init failed: {e}")
        elif self.api_key and self.sdk_type == "google-generativeai":
            try:
                genai_legacy.configure(api_key=self.api_key)
                self.client = genai_legacy.GenerativeModel("gemini-1.5-flash")
            except Exception as e:
                print(f"[LLM Init Warning] google-generativeai init failed: {e}")

    def generate_raw(self, prompt: str) -> str:
        if not self.api_key or not self.client:
            return ""

        try:
            if self.sdk_type == "google-genai":
                response = self.client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt
                )
                return response.text.strip() if response and response.text else ""

            elif self.sdk_type == "google-generativeai":
                response = self.client.generate_content(prompt)
                return response.text.strip() if response and response.text else ""

        except Exception as e:
            print(f"[Gemini Generate Error] {e}")
            return ""
        
        return ""

    def summarize(self, website_text: str) -> str:
        if not website_text:
            return ""

        if not self.api_key or not self.client:
            return website_text[:300]

        prompt = f"""
You are an expert business intelligence assistant.
Analyze the following website text and write a concise 3-4 sentence company overview covering:
- Main products or services offered
- Target customer base or market
- Key unique selling points

Website Content:
{website_text[:10000]}
"""
        result = self.generate_raw(prompt)
        return result if result else website_text[:300]

    def generate_outreach_email(self, business_name: str, category: str = "", summary: str = "", services: str = "", usp: str = "") -> dict:
        """
        Generates a personalized outreach email subject & body.
        Returns a dict: {"subject": "...", "body": "..."}
        """
        fallback_subject = f"Digital & AI Solutions for {business_name}"
        fallback_body = f"Hi Team at {business_name},\n\nWe noticed your great work in {category or 'your industry'}. We help businesses scale with AI automation, modern web applications, and software solutions.\n\nWould you be open to a quick 10-minute chat this week?\n\nBest regards,\nOutreach Team"

        if not self.api_key or not self.client:
            return {
                "subject": fallback_subject,
                "body": fallback_body
            }

        prompt = f"""
You are a top-tier B2B cold email copywriter.
Write a highly compelling, personalized sales outreach email to a business owner.

Business Name: {business_name}
Industry/Category: {category}
Company Summary: {summary}
Company Services: {services}
Unique Selling Points: {usp}

Requirements:
- Create a catchy, click-worthy Subject Line.
- Provide a personalized greeting.
- Mention something specific about their business from the summary or services.
- Briefly highlight how AI Automation, Modern Web Development, and Custom Software can address key industry pain points and increase revenue.
- Keep the body concise (100-140 words).
- End with a low-friction Call to Action (CTA) asking for a quick 10-minute discovery call.

Return your response formatted strictly as:
SUBJECT: <Subject Line Here>
BODY:
<Email Body Here>
"""
        raw_text = self.generate_raw(prompt)

        if not raw_text:
            return {"subject": fallback_subject, "body": fallback_body}

        subject = fallback_subject
        body = raw_text

        if "SUBJECT:" in raw_text and "BODY:" in raw_text:
            parts = raw_text.split("BODY:")
            subject_part = parts[0].replace("SUBJECT:", "").strip()
            if subject_part:
                subject = subject_part
            body = parts[1].strip()

        return {
            "subject": subject,
            "body": body
        }