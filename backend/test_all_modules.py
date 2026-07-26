import os
import sys

print("Testing all platform modules...")

# Test 1: Models & DB
from app.database.connection import engine, SessionLocal
import app.models as models
models.Base.metadata.create_all(bind=engine)
print("[OK] Database connection & tables initialization successful.")

# Test 2: Website Scraper
from app.scraper.website_scraper import WebsiteScraper
scraper = WebsiteScraper("https://example.com")
res = scraper.scrape()
print(f"[OK] Website Scraper initialized. Scraped example.com -> Overview length: {len(res['website_summary'])}")

# Test 3: LLM Service
from app.services.llm_service import LLMService
llm = LLMService()
outreach = llm.generate_outreach_email("Acme Tech Solutions", "Software Development", "Provides cloud software.", "SaaS, Web Apps", "Fast delivery")
print(f"[OK] LLM Service generated outreach -> Subject: {outreach['subject']}")

# Test 4: SMTP Service
from app.services.smtp_service import SMTPService
db = SessionLocal()
smtp = SMTPService(db=db)
print(f"[OK] SMTP Service loaded. Server: {smtp.host}:{smtp.port}")
db.close()

# Test 5: FastAPI App Initialization
from app.main import app
print(f"[OK] FastAPI app initialized successfully with {len(app.routes)} routes.")

print("\nALL PLATFORM MODULES VERIFIED SUCCESSFULLY!")
