from pydantic import BaseModel, EmailStr
from typing import Optional
from models.user import UserType

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    user_type: UserType
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    document_id: Optional[str] = None
    phone_number: Optional[str] = None
    address: Optional[str] = None
    organization_id: Optional[int] = None  # Required for org_admin, voter, and candidate

class AuthResponse(BaseModel):
    access_token: str
    token_type: str
    user_id: int
    email: str
    user_type: UserType 