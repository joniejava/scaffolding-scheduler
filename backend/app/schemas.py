from pydantic import BaseModel, EmailStr
from typing import Optional

class CustomerIn(BaseModel):
    name: str
    billing_email: Optional[EmailStr] = None
    billing_phone: Optional[str] = None
    billing_address: Optional[str] = None

class CustomerOut(CustomerIn):
    id: int
    class Config:
        from_attributes = True
