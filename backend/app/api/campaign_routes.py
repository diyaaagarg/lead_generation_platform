from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.database.connection import get_db
from app.models.business import Business
from app.models.campaign import Campaign
from app.services.smtp_service import SMTPService
from app.services.email_service import generate_email

router = APIRouter(prefix="/campaigns", tags=["Campaigns"])

class BatchSendRequest(BaseModel):
    business_ids: List[int]

@router.post("/send-single/{business_id}")
def send_single_email(business_id: int, db: Session = Depends(get_db)):
    business = db.query(Business).filter(Business.id == business_id).first()
    if not business:
        raise HTTPException(status_code=404, detail="Business not found")

    if not business.email:
        raise HTTPException(status_code=400, detail="Business email address is missing.")

    # Generate email if not already present
    if not business.ai_email:
        gen = generate_email(business)
        business.ai_email = f"Subject: {gen['subject']}\n\n{gen['body']}"
        db.commit()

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
    db.refresh(campaign)

    smtp = SMTPService(db=db)
    result = smtp.send_email(
        receiver=business.email,
        subject=subject,
        body=body,
        campaign_id=campaign.id,
        business_id=business.id
    )

    if result["success"]:
        campaign.status = "Sent"
        campaign.sent_at = datetime.now()
        business.email_status = "Sent"
        business.email_sent_at = datetime.now()
        db.commit()
        return {"message": "Email sent successfully!", "campaign_id": campaign.id}
    else:
        campaign.status = "Failed"
        business.email_status = "Failed"
        db.commit()
        error_msg = result.get("error", "SMTP delivery failed.")
        raise HTTPException(status_code=400, detail=error_msg)

@router.post("/send-batch")
def send_batch_emails(req: BatchSendRequest, db: Session = Depends(get_db)):
    if not req.business_ids:
        raise HTTPException(status_code=400, detail="No business IDs provided.")

    successful = 0
    failed = 0
    errors = []

    smtp = SMTPService(db=db)

    for b_id in req.business_ids:
        business = db.query(Business).filter(Business.id == b_id).first()
        if not business or not business.email:
            failed += 1
            continue

        if not business.ai_email:
            gen = generate_email(business)
            business.ai_email = f"Subject: {gen['subject']}\n\n{gen['body']}"
            db.commit()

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
        db.refresh(campaign)

        res = smtp.send_email(
            receiver=business.email,
            subject=subject,
            body=body,
            campaign_id=campaign.id,
            business_id=business.id
        )

        if res["success"]:
            campaign.status = "Sent"
            campaign.sent_at = datetime.now()
            business.email_status = "Sent"
            business.email_sent_at = datetime.now()
            successful += 1
        else:
            campaign.status = "Failed"
            business.email_status = "Failed"
            failed += 1
            errors.append(f"{business.name}: {res.get('error')}")

        db.commit()

    return {
        "message": f"Batch process completed. Sent: {successful}, Failed: {failed}",
        "sent_count": successful,
        "failed_count": failed,
        "errors": errors
    }

@router.get("/")
def get_campaigns(db: Session = Depends(get_db)):
    return db.query(Campaign).order_by(Campaign.id.desc()).all()
