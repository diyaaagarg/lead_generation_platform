from sqlalchemy.orm import Session
from app.models.activity_log import ActivityLog

def log_activity(db: Session, event_type: str, message: str, details: str = None):
    """
    Log system activity events (Lead Scraped, Website Processed, Email Generated, Email Sent, Error).
    """
    try:
        log = ActivityLog(
            event_type=event_type,
            message=message,
            details=details
        )
        db.add(log)
        db.commit()
        db.refresh(log)
        return log
    except Exception as e:
        print(f"[LOG ERROR] Failed to record activity log: {e}")
        db.rollback()
        return None
