from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.database.connection import get_db
from app.models.business import Business

router = APIRouter(prefix="/businesses", tags=["Businesses"])


@router.get("/")
def get_businesses(db: Session = Depends(get_db)):
    return db.query(Business).all()


@router.get("/{business_id}")
def get_business(business_id: int, db: Session = Depends(get_db)):
    return db.query(Business).filter(
        Business.id == business_id
    ).first()
@router.get("/{business_id}")

def get_business(business_id: int, db: Session = Depends(get_db)):
    business = db.query(Business).filter(
        Business.id == business_id
    ).first()

    if not business:
        raise HTTPException(status_code=404, detail="Business not found")

    return business
@router.delete("/{business_id}")
def delete_business(business_id: int, db: Session = Depends(get_db)):
    business = db.query(Business).filter(
        Business.id == business_id
    ).first()

    if not business:
        raise HTTPException(status_code=404, detail="Business not found")

    db.delete(business)
    db.commit()

    return {"message": "Business deleted successfully"}

from fastapi import Query

@router.get("/search/")
def search_business(
    keyword: str = Query(...),
    db: Session = Depends(get_db)
):
    return db.query(Business).filter(
        Business.name.ilike(f"%{keyword}%")
    ).all()
