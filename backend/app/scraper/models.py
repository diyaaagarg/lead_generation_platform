from dataclasses import dataclass
from typing import Optional


@dataclass
class BusinessLead:
    name: str
    category: Optional[str] = None
    address: Optional[str] = None
    website: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    rating: Optional[float] = None
    reviews: Optional[int] = None
    google_maps_url: Optional[str] = None