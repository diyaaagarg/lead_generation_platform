from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.models.business import Business
from app.schemas.business import BusinessCreate, BusinessUpdate
from datetime import datetime

def create_business(db: Session, business: BusinessCreate):
    db_business = Business(**business.model_dump(exclude_unset=True))
    db.add(db_business)
    db.commit()
    db.refresh(db_business)
    return db_business

def get_all_businesses(db: Session, skip: int = 0, limit: int = 100, category: str = None, status: str = None, search: str = None):
    query = db.query(Business)
    
    if category:
        query = query.filter(Business.category.ilike(f"%{category}%"))
    if status:
        query = query.filter(Business.email_status == status)
    if search:
        query = query.filter(
            or_(
                Business.name.ilike(f"%{search}%"),
                Business.email.ilike(f"%{search}%"),
                Business.address.ilike(f"%{search}%"),
                Business.category.ilike(f"%{search}%")
            )
        )
        
    return query.order_by(Business.id.desc()).offset(skip).limit(limit).all()

def get_business_by_id(db: Session, business_id: int):
    return db.query(Business).filter(Business.id == business_id).first()

def update_business(db: Session, business_id: int, business_data: BusinessUpdate):
    business = db.query(Business).filter(Business.id == business_id).first()
    if not business:
        return None
    update_data = business_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(business, key, value)
    db.commit()
    db.refresh(business)
    return business

def delete_business(db: Session, business_id: int):
    business = db.query(Business).filter(Business.id == business_id).first()
    if not business:
        return False
    db.delete(business)
    db.commit()
    return True