from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database.connection import get_db
from app.models.business import Business
from app.models.campaign import Campaign
from app.models.activity_log import ActivityLog
from app.models.email_log import EmailLog

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("/stats")
def get_dashboard_stats(db: Session = Depends(get_db)):
    total_leads = db.query(Business).count()
    scraped_leads = db.query(Business).filter(Business.website_summary.isnot(None)).count()
    emails_generated = db.query(Business).filter(Business.ai_email.isnot(None)).count()
    emails_sent = db.query(Business).filter(Business.email_status == "Sent").count()
    emails_failed = db.query(Business).filter(Business.email_status == "Failed").count()

    categories_count = db.query(
        Business.category, func.count(Business.id)
    ).group_by(Business.category).all()

    category_stats = {cat or "Uncategorized": count for cat, count in categories_count}

    return {
        "total_leads": total_leads,
        "scraped_leads": scraped_leads,
        "emails_generated": emails_generated,
        "emails_sent": emails_sent,
        "emails_failed": emails_failed,
        "success_rate": round((emails_sent / (emails_sent + emails_failed) * 100), 1) if (emails_sent + emails_failed) > 0 else 0,
        "category_stats": category_stats
    }

@router.get("/logs")
def get_activity_logs(limit: int = 50, db: Session = Depends(get_db)):
    logs = db.query(ActivityLog).order_by(ActivityLog.id.desc()).limit(limit).all()
    return logs
