from pydantic import BaseModel, EmailStr, validator
from typing import Optional

class ContactCreate(BaseModel):
    firstname: str
    lastname: str
    email: EmailStr
    
    @validator('firstname', 'lastname')
    def validate_names(cls, v):
        if not v or not v.strip():
            raise ValueError('Name fields cannot be empty')
        if len(v.strip()) < 2:
            raise ValueError('Name must be at least 2 characters long')
        return v.strip().title()

class ContactResponse(BaseModel):
    success: bool
    contact_id: Optional[str] = None
    error: Optional[str] = None

class WebhookEvent(BaseModel):
    subscriptionType: str
    objectId: int
    propertyName: Optional[str] = None
    changeSource: Optional[str] = None
