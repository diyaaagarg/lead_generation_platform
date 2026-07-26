from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.api.campaign_routes import send_single_email

router = APIRouter(tags=["Send Email"])

@router.post("/send-email/{business_id}")
def send_email_legacy(business_id: int, db: Session = Depends(get_db)):
    return send_single_email(business_id=business_id, db=db)