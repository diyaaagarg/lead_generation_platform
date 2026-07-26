from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.business import Business
from app.services.email_service import generate_email
from app.services.logger_service import log_activity

router = APIRouter(prefix="/emails", tags=["Emails"])

@router.post("/generate/{business_id}")
def generate_business_email(business_id: int, db: Session = Depends(get_db)):
    business = db.query(Business).filter(Business.id == business_id).first()
    if not business:
        raise HTTPException(status_code=404, detail="Business not found")

    result = generate_email(business)
    email_text = f"Subject: {result['subject']}\n\n{result['body']}"

    business.ai_email = email_text
    db.commit()
    db.refresh(business)

    log_activity(db, "Email Generated", f"Generated AI cold outreach email for {business.name}", f"Subject: {result['subject']}")

    return {
        "message": "Email generated successfully",
        "subject": result["subject"],
        "body": result["body"],
        "ai_email": email_text
    }