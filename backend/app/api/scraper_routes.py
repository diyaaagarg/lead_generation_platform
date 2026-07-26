from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

from app.database.connection import get_db
from app.models.business import Business
from app.models.campaign import Campaign
from app.scraper.google_maps import GoogleMapsScraper
from app.scraper.website_scraper import WebsiteScraper
from app.services.email_service import generate_email
from app.services.smtp_service import SMTPService
from app.services.logger_service import log_activity

router = APIRouter(prefix="/scraper", tags=["Scraper"])

class MapsScrapeRequest(BaseModel):
    query: str
    limit: Optional[int] = 5
    deep_scrape: Optional[bool] = True

class AutopilotRequest(BaseModel):
    query: str
    limit: Optional[int] = 5
    auto_generate_ai: Optional[bool] = True
    auto_send_email: Optional[bool] = True

@router.post("/google-maps")
def scrape_google_maps(req: MapsScrapeRequest, db: Session = Depends(get_db)):
    if not req.query:
        raise HTTPException(status_code=400, detail="Search query is required.")

    scraper = GoogleMapsScraper(headless=True)
    results = scraper.search_and_scrape(
        query=req.query,
        limit=req.limit or 5,
        db=db,
        deep_scrape=req.deep_scrape
    )
    return {
        "message": f"Successfully scraped {len(results)} businesses for '{req.query}'",
        "count": len(results),
        "results": results
    }

@router.post("/autopilot")
def run_autopilot_pipeline(req: AutopilotRequest, db: Session = Depends(get_db)):
    """
    AUTOPILOT PIPELINE (MoM Workflow):
    1. Scrape businesses matching query (e.g. 'Restaurants in Bangalore').
    2. Deep scrape websites & search web for email addresses.
    3. Generate personalized AI outreach email via Gemini.
    4. Auto-send email via SMTP (if auto_send_email is True and email exists).
    5. Return complete progress report.
    """
    if not req.query:
        raise HTTPException(status_code=400, detail="Search query is required.")

    log_activity(db, "Lead Scraped", f"🚀 AUTOPILOT STARTED for query: '{req.query}' (limit: {req.limit})")

    # Step 1 & 2: Scrape & Enrich Leads
    scraper = GoogleMapsScraper(headless=True)
    scraped_leads = scraper.search_and_scrape(
        query=req.query,
        limit=req.limit or 5,
        db=db,
        deep_scrape=True
    )

    emails_generated = 0
    emails_sent = 0
    errors = []

    smtp = SMTPService(db=db)

    # Step 3 & 4: Auto AI Generation & Auto Send
    for item in scraped_leads:
        business_id = item.get("id")
        if not business_id:
            continue

        business = db.query(Business).filter(Business.id == business_id).first()
        if not business:
            continue

        # Generate AI Email
        if req.auto_generate_ai or not business.ai_email:
            try:
                ai_res = generate_email(business)
                business.ai_email = f"Subject: {ai_res['subject']}\n\n{ai_res['body']}"
                db.commit()
                emails_generated += 1
                log_activity(db, "Email Generated", f"Autopilot drafted AI outreach for: {business.name}", f"Subject: {ai_res['subject']}")
            except Exception as ai_err:
                print(f"[Autopilot AI Error] {ai_err}")

        # Send Email
        if req.auto_send_email and business.email:
            try:
                subject = f"Outreach for {business.name}"
                body = business.ai_email

                if "Subject:" in business.ai_email:
                    parts = business.ai_email.split("\n\n", 1)
                    subject = parts[0].replace("Subject:", "").strip()
                    if len(parts) > 1:
                        body = parts[1].strip()

                campaign = Campaign(
                    business_id=business.id,
                    subject=subject,
                    body=body,
                    status="Sending"
                )
                db.add(campaign)
                db.commit()

                send_res = smtp.send_email(
                    receiver=business.email,
                    subject=subject,
                    body=body,
                    campaign_id=campaign.id,
                    business_id=business.id
                )

                if send_res["success"]:
                    campaign.status = "Sent"
                    campaign.sent_at = datetime.now()
                    business.email_status = "Sent"
                    business.email_sent_at = datetime.now()
                    emails_sent += 1
                else:
                    campaign.status = "Failed"
                    business.email_status = "Failed"
                    errors.append(f"{business.name}: {send_res.get('error')}")

                db.commit()

            except Exception as send_err:
                errors.append(f"{business.name}: {send_err}")

    log_activity(
        db, 
        "Email Sent" if emails_sent > 0 else "Lead Scraped", 
        f"🏁 AUTOPILOT COMPLETED for '{req.query}'", 
        f"Leads: {len(scraped_leads)}, AI Emails: {emails_generated}, Sent: {emails_sent}"
    )

    return {
        "message": f"Autopilot completed successfully for '{req.query}'",
        "leads_discovered": len(scraped_leads),
        "emails_generated": emails_generated,
        "emails_sent": emails_sent,
        "errors": errors,
        "results": scraped_leads
    }

@router.post("/website/{business_id}")
def scrape_business_website(business_id: int, db: Session = Depends(get_db)):
    business = db.query(Business).filter(Business.id == business_id).first()
    if not business:
        raise HTTPException(status_code=404, detail="Business not found.")
    
    if not business.website:
        raise HTTPException(status_code=400, detail="Business does not have a website URL.")

    log_activity(db, "Website Processed", f"Triggered website scrape for {business.name}", f"URL: {business.website}")
    
    scraper = WebsiteScraper(business.website)
    site_data = scraper.scrape()

    if site_data.get("email") and not business.email:
        business.email = site_data["email"]
    if site_data.get("phone") and not business.phone:
        business.phone = site_data["phone"]
    if site_data.get("website_summary"):
        business.website_summary = site_data["website_summary"]
    if site_data.get("services"):
        business.services = site_data["services"]
    if site_data.get("tech_stack"):
        business.tech_stack = site_data["tech_stack"]
    if site_data.get("usp"):
        business.usp = site_data["usp"]
    if site_data.get("linkedin"):
        business.linkedin = site_data["linkedin"]
    if site_data.get("facebook"):
        business.facebook = site_data["facebook"]
    if site_data.get("instagram"):
        business.instagram = site_data["instagram"]

    db.commit()
    db.refresh(business)

    return {
        "message": "Website scraped and business profile updated successfully.",
        "scraped_data": site_data,
        "business": business
    }
