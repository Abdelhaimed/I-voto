from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from models.user import UserType
from models.user_address import AddressType

class PersonInfo(BaseModel):
    """Person information for user response."""
    id: int
    first_name: str
    last_name: str

class CreateUserRequest(BaseModel):
    """Request to create a new user with MetaMask address."""
    email: str = Field(..., description="User email (can be eth_address for SIWE)")
    eth_address: str = Field(..., description="Primary MetaMask address")
    user_type: UserType = Field(..., description="Type of user")
    person_id: Optional[int] = Field(None, description="Link to person record")
    organization_id: Optional[int] = Field(None, description="Organization for org admin")
    election_id: Optional[int] = Field(None, description="Election for candidate")

class AddAddressRequest(BaseModel):
    """Request to add a new address to an existing user."""
    eth_address: str = Field(..., description="MetaMask address to add")
    address_type: AddressType = Field(..., description="Type of address")
    organization_id: Optional[int] = Field(None, description="Organization for admin address")
    election_id: Optional[int] = Field(None, description="Election for candidate address")

class MakeOrgAdminRequest(BaseModel):
    """Request to make a user an organization admin."""
    organization_id: int = Field(..., description="Organization ID")
    admin_address: Optional[str] = Field(None, description="Admin address (uses primary if not provided)")

class MakeCandidateRequest(BaseModel):
    """Request to make a user a candidate."""
    election_id: int = Field(..., description="Election ID")
    candidate_address: Optional[str] = Field(None, description="Candidate address (uses primary if not provided)")

class UserResponse(BaseModel):
    """Response for user information."""
    id: int
    email: str
    user_type: UserType
    is_active: bool
    created_at: datetime
    person: Optional[PersonInfo] = None
    
    class Config:
        from_attributes = True

class UserAddressResponse(BaseModel):
    """Response for user address information."""
    id: int
    eth_address: str
    address_type: AddressType
    organization_id: Optional[int]
    election_id: Optional[int]
    is_active: bool

class UserRolesResponse(BaseModel):
    """Response for user roles and permissions."""
    user_id: int
    eth_address: str
    roles: list[str]
    organizations: list[dict]
    elections_as_candidate: list[dict]
