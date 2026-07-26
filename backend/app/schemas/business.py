from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class BusinessBase(BaseModel):
    name: str
    category: Optional[str] = None
    website: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    rating: Optional[float] = None
    reviews: Optional[int] = None
    opening_hours: Optional[str] = None
    business_description: Optional[str] = None
    
    website_summary: Optional[str] = None
    services: Optional[str] = None
    tech_stack: Optional[str] = None
    usp: Optional[str] = None
    linkedin: Optional[str] = None
    facebook: Optional[str] = None
    instagram: Optional[str] = None
    contact_person: Optional[str] = None
    industry: Optional[str] = None
    
    email_status: Optional[str] = "Pending"
    ai_email: Optional[str] = None
    google_maps_url: Optional[str] = None

class BusinessCreate(BusinessBase):
    pass

class BusinessUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    website: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    rating: Optional[float] = None
    reviews: Optional[int] = None
    opening_hours: Optional[str] = None
    business_description: Optional[str] = None
    website_summary: Optional[str] = None
    services: Optional[str] = None
    tech_stack: Optional[str] = None
    usp: Optional[str] = None
    linkedin: Optional[str] = None
    facebook: Optional[str] = None
    instagram: Optional[str] = None
    contact_person: Optional[str] = None
    industry: Optional[str] = None
    email_status: Optional[str] = None
    ai_email: Optional[str] = None

class BusinessResponse(BusinessBase):
    id: int
    created_at: Optional[datetime] = None
    scraped_at: Optional[datetime] = None
    email_sent_at: Optional[datetime] = None

    class Config:
        from_attributes = True