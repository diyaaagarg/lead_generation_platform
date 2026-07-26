from sqlalchemy import Column, Integer, String, Float, Text, DateTime
from sqlalchemy.sql import func
from app.database.connection import Base

class Business(Base):
    __tablename__ = "businesses"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    category = Column(String(100), nullable=True)
    website = Column(String(255), nullable=True)
    phone = Column(String(50), nullable=True)
    email = Column(String(255), nullable=True)
    address = Column(Text, nullable=True)
    rating = Column(Float, nullable=True)
    reviews = Column(Integer, nullable=True)
    opening_hours = Column(Text, nullable=True)
    business_description = Column(Text, nullable=True)
    
    # Scraped & Enriched Info
    website_summary = Column(Text, nullable=True)
    services = Column(Text, nullable=True)
    tech_stack = Column(String(255), nullable=True)
    usp = Column(Text, nullable=True)
    linkedin = Column(String(255), nullable=True)
    facebook = Column(String(255), nullable=True)
    instagram = Column(String(255), nullable=True)
    contact_person = Column(String(255), nullable=True)
    industry = Column(String(255), nullable=True)
    
    # Outreach status
    email_status = Column(String(50), default="Pending")
    email_sent_at = Column(DateTime, nullable=True)
    ai_email = Column(Text, nullable=True)
    
    google_maps_url = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    scraped_at = Column(DateTime(timezone=True), nullable=True)