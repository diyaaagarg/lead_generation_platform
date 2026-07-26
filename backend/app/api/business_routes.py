from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database.connection import get_db
from app.models.business import Business
from app.schemas.business import BusinessResponse, BusinessCreate, BusinessUpdate
from app.crud.business import get_all_businesses, get_business_by_id, create_business, update_business, delete_business

router = APIRouter(prefix="/businesses", tags=["Businesses"])

@router.get("/", response_model=List[BusinessResponse])
def read_businesses(
    skip: int = 0,
    limit: int = 100,
    category: Optional[str] = None,
    status: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    return get_all_businesses(db, skip=skip, limit=limit, category=category, status=status, search=search)

@router.get("/{business_id}", response_model=BusinessResponse)
def read_business(business_id: int, db: Session = Depends(get_db)):
    business = get_business_by_id(db, business_id)
    if not business:
        raise HTTPException(status_code=404, detail="Business not found")
    return business

@router.post("/", response_model=BusinessResponse)
def create_new_business(business: BusinessCreate, db: Session = Depends(get_db)):
    return create_business(db, business)

@router.put("/{business_id}", response_model=BusinessResponse)
def edit_business(business_id: int, business: BusinessUpdate, db: Session = Depends(get_db)):
    updated = update_business(db, business_id, business)
    if not updated:
        raise HTTPException(status_code=404, detail="Business not found")
    return updated

@router.delete("/{business_id}")
def remove_business(business_id: int, db: Session = Depends(get_db)):
    deleted = delete_business(db, business_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Business not found")
    return {"message": "Business deleted successfully"}
