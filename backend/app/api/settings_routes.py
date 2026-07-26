from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.user_settings import UserSettings
from app.schemas.settings import UserSettingsSchema

router = APIRouter(prefix="/settings", tags=["Settings"])

@router.get("/", response_model=UserSettingsSchema)
def get_user_settings(db: Session = Depends(get_db)):
    settings = db.query(UserSettings).first()
    if not settings:
        settings = UserSettings(
            smtp_server="smtp.gmail.com",
            smtp_port=587,
            sender_name="Lead Generation Team",
            daily_email_limit=100
        )
        db.add(settings)
        db.commit()
        db.refresh(settings)
    return settings

@router.post("/", response_model=UserSettingsSchema)
def update_user_settings(data: UserSettingsSchema, db: Session = Depends(get_db)):
    settings = db.query(UserSettings).first()
    if not settings:
        settings = UserSettings()
        db.add(settings)
    
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(settings, key, value)
        
    db.commit()
    db.refresh(settings)
    return settings
