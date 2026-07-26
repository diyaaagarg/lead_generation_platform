from pydantic import BaseModel
from typing import Optional

class UserSettingsSchema(BaseModel):
    smtp_server: Optional[str] = None
    smtp_port: Optional[int] = 587
    smtp_username: Optional[str] = None
    smtp_password: Optional[str] = None
    sender_email: Optional[str] = None
    sender_name: Optional[str] = None
    email_signature: Optional[str] = None
    daily_email_limit: Optional[int] = 100

    class Config:
        from_attributes = True
