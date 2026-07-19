from sqlalchemy.orm import Session
from app.models.business import Business
from app.schemas.business import BusinessCreate,BusinessUpdate
def create_business(db: Session, business: BusinessCreate):
    db_business = Business(
        name=business.name,
        category=business.category,
        website=business.website,
        phone=business.phone,
        email=business.email,
        address=business.address,
        rating=business.rating,
        reviews=business.reviews,
        website_summary=business.website_summary,
    )
    db.add(db_business)
    db.commit()
    db.refresh(db_business)
    return db_business
def get_all_businesses(db: Session):
    return db.query(Business).all()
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