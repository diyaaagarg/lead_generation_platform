from app.models.business import Business

print(Business)
print(Business.__table__.columns.keys())
from sqlalchemy.orm import Session

from app.models.business import Business



def save_business(db: Session, data: dict):

    business = Business(
    name=data["name"],
    category=data["category"],
    rating=float(data["rating"]) if data["rating"] else None,
    reviews=int(data["reviews"].replace(",", "")) if data["reviews"] else None,
    address=data["address"],
    phone=data["phone"],
    website=data["website"],
    email=data.get("email", ""),
    website_summary=data.get("website_summary", ""),
    linkedin=data.get("linkedin", ""),
    facebook=data.get("facebook", ""),
    instagram=data.get("instagram", ""),
    industry=data.get("industry", ""),
    ai_email=data.get("ai_email", ""),
    email_status=data.get("email_status", "Pending"),
    email_sent_at=data.get("email_sent_at"),
    contact_person=data.get("contact_person", ""),
    google_maps_url=data["google_maps_url"],
)
    existing = db.query(Business).filter(
    Business.google_maps_url == data["google_maps_url"]
).first()

    if existing:
        print("Already exists.")
        return existing

    db.add(business)
    db.commit()
    db.refresh(business)

    return business