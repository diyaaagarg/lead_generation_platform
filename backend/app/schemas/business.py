from pydantic import BaseModel, EmailStr #very schema inherits from: BaseModel ->It tells FastAPI:"Validate incoming JSON."
from typing import Optional
class BusinessCreate(BaseModel):
    name: str
    category: Optional[str] = None
    website: Optional[str] = None #Website is optional.
    phone: Optional[str] = None
    email: Optional[EmailStr] = None #using EmailStr:Now FastAPI automatically checks if the email is valid.
    address: Optional[str] = None
    rating: Optional[float] = None
    reviews: Optional[int] = None
    website_summary: Optional[str] = None
class BusinessResponse(BusinessCreate):
    id: int
    model_config = {
        "from_attributes": True
    }
class BusinessUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    website: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    address: Optional[str] = None
    rating: Optional[float] = None
    reviews: Optional[int] = None
    website_summary: Optional[str] = None