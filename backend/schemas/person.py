from pydantic import BaseModel, EmailStr
from typing import Optional, List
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
    user: Optional[UserInfo] = None  # Keep for backward compatibility (first user)
    users: Optional[List[UserInfo]] = None  # List of all users for this person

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
        
        # Handle user serialization (person can have multiple users)
        if hasattr(obj, 'user') and obj.user:
            # person.user is now a list, get all users
            users = obj.user if isinstance(obj.user, list) else [obj.user] if obj.user else []
            
            if users:
                # Return first user for backward compatibility
                first_user = users[0]
                data['user'] = {
                    'id': first_user.id,
                    'email': first_user.email,
                    'user_type': first_user.user_type.value if hasattr(first_user.user_type, 'value') else str(first_user.user_type),
                    'is_active': first_user.is_active,
                    'created_at': first_user.created_at
                }
                
                # Return all users as a list
                data['users'] = [
                    {
                        'id': user.id,
                        'email': user.email,
                        'user_type': user.user_type.value if hasattr(user.user_type, 'value') else str(user.user_type),
                        'is_active': user.is_active,
                        'created_at': user.created_at
                    }
                    for user in users
                ]
        
        return cls(**data) 