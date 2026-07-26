from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class CampaignCreate(BaseModel):
    business_id: int
    subject: Optional[str] = None
    body: Optional[str] = None

class CampaignUpdate(BaseModel):
    subject: Optional[str] = None
    body: Optional[str] = None
    status: Optional[str] = None

class CampaignResponse(BaseModel):
    id: int
    business_id: int
    subject: Optional[str] = None
    body: Optional[str] = None
    status: str
    retry_count: int
    created_at: Optional[datetime] = None
    sent_at: Optional[datetime] = None

    class Config:
        from_attributes = True
