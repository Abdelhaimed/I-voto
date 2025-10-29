from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class OrganizationInfo(BaseModel):
    id: int
    name: str
    description: Optional[str] = None

class PersonBase(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    document_id: str
    phone_number: Optional[str] = None
    address: Optional[str] = None
    organization_id: int

class PersonCreate(PersonBase):
    pass

class PersonUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone_number: Optional[str] = None
    address: Optional[str] = None

class UserInfo(BaseModel):
    id: int
    email: str
    user_type: str
    is_active: bool
    created_at: datetime

class PersonResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    email: str  # Changed to str to support non-standard email addresses
    document_id: str
    phone_number: Optional[str] = None
    address: Optional[str] = None
    organization_id: int
    created_at: datetime
    updated_at: datetime
    organization: Optional[OrganizationInfo] = None
    user: Optional[UserInfo] = None

    class Config:
        orm_mode = True
        
    @classmethod
    def from_orm(cls, obj):
        """Custom from_orm to handle organization and user serialization."""
        from models.user import User
        data = {
            'id': obj.id,
            'first_name': obj.first_name,
            'last_name': obj.last_name,
            'email': obj.email,
            'document_id': obj.document_id,
            'phone_number': obj.phone_number,
            'address': obj.address,
            'organization_id': obj.organization_id,
            'created_at': obj.created_at,
            'updated_at': obj.updated_at,
        }
        
        # Handle organization serialization
        if hasattr(obj, 'organization') and obj.organization:
            data['organization'] = {
                'id': obj.organization.id,
                'name': obj.organization.name,
                'description': obj.organization.description
            }
        
        # Handle user serialization
        if hasattr(obj, 'user') and obj.user:
            data['user'] = {
                'id': obj.user.id,
                'email': obj.user.email,
                'user_type': obj.user.user_type.value if hasattr(obj.user.user_type, 'value') else str(obj.user.user_type),
                'is_active': obj.user.is_active,
                'created_at': obj.user.created_at
            }
        
        return cls(**data) 