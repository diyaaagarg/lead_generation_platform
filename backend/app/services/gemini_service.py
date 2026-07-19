import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def summarize_website(text):
    if not text.strip():
        return ""

    prompt = f"""
Summarize the following company's website in 5-6 lines.

{text[:12000]}
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash-native-audio-preview-12-2025",
        contents=prompt
    )

    return response.text