from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from database import get_db
from services.user_management_service import UserManagementService
from models.user import User, UserType
from models.user_address import AddressType
from models.person import Person
from schemas.user_management import (
    CreateUserRequest,
    AddAddressRequest,
    UserResponse,
    UserAddressResponse,
    MakeOrgAdminRequest,
    MakeCandidateRequest
)
from dependencies.auth import require_admin, require_org_admin, get_current_user
from typing import Dict, Any

router = APIRouter(prefix="/user-management", tags=["User Management"])

@router.post("/users", response_model=UserResponse)
def create_user(
    request: CreateUserRequest,
    current_user: Dict[str, Any] = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Create a new user with MetaMask address."""
    import logging
    logging.info(f"Creating user with email={request.email}, user_type={request.user_type}")
    user_mgmt = UserManagementService(db)
    
    user = user_mgmt.create_user_with_address(
        email=request.email,
        eth_address=request.eth_address,
        user_type=request.user_type,
        person_id=request.person_id,
        organization_id=request.organization_id,
        election_id=request.election_id
    )
    
    return UserResponse(
        id=user.id,
        email=user.email,
        user_type=user.user_type,
        is_active=user.is_active,
        created_at=user.created_at
    )

@router.post("/users/{user_id}/addresses", response_model=UserAddressResponse)
def add_address_to_user(
    user_id: int,
    request: AddAddressRequest,
    current_user: Dict[str, Any] = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Add a new MetaMask address to an existing user."""
    user_mgmt = UserManagementService(db)
    
    user_address = user_mgmt.add_address_to_user(
        user_id=user_id,
        eth_address=request.eth_address,
        address_type=request.address_type,
        organization_id=request.organization_id,
        election_id=request.election_id
    )
    
    return UserAddressResponse(
        id=user_address.id,
        eth_address=user_address.eth_address,
        address_type=user_address.address_type,
        organization_id=user_address.organization_id,
        election_id=user_address.election_id,
        is_active=user_address.is_active
    )

@router.post("/users/{user_id}/org-admin")
def make_user_org_admin(
    user_id: int,
    request: MakeOrgAdminRequest,
    current_user: Dict[str, Any] = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Make a user an admin of a specific organization."""
    user_mgmt = UserManagementService(db)
    
    user_address = user_mgmt.make_user_org_admin(
        user_id=user_id,
        organization_id=request.organization_id,
        admin_address=request.admin_address
    )
    
    return {
        "message": "User made organization admin successfully",
        "user_address_id": user_address.id,
        "eth_address": user_address.eth_address,
        "organization_id": user_address.organization_id
    }

@router.post("/users/{user_id}/candidate")
def make_user_candidate(
    user_id: int,
    request: MakeCandidateRequest,
    current_user: Dict[str, Any] = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Make a user a candidate in a specific election."""
    user_mgmt = UserManagementService(db)
    
    user_address = user_mgmt.make_user_candidate(
        user_id=user_id,
        election_id=request.election_id,
        candidate_address=request.candidate_address
    )
    
    return {
        "message": "User made candidate successfully",
        "user_address_id": user_address.id,
        "eth_address": user_address.eth_address,
        "election_id": user_address.election_id
    }

@router.get("/address/{eth_address}/roles")
def get_roles_by_address(
    eth_address: str,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all roles for a MetaMask address."""
    user_mgmt = UserManagementService(db)
    
    roles = user_mgmt.get_user_roles_by_address(eth_address)
    organizations = user_mgmt.get_user_organizations(eth_address)
    elections = user_mgmt.get_user_elections_as_candidate(eth_address)
    
    return {
        "eth_address": eth_address,
        "roles": roles,
        "organizations": [{"id": org.id, "name": org.name} for org in organizations],
        "elections_as_candidate": [{"id": election.id, "title": election.title} for election in elections]
    }

@router.get("/users/{user_id}/addresses")
def get_user_addresses(
    user_id: int,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all addresses for a user."""
    user_mgmt = UserManagementService(db)
    
    addresses = user_mgmt.get_user_addresses(user_id)
    
    return {
        "user_id": user_id,
        "addresses": [
            {
                "id": addr.id,
                "eth_address": addr.eth_address,
                "address_type": addr.address_type,
                "organization_id": addr.organization_id,
                "election_id": addr.election_id,
                "is_active": addr.is_active
            }
            for addr in addresses
        ]
    }

@router.delete("/addresses/{eth_address}")
def deactivate_address(
    eth_address: str,
    current_user: Dict[str, Any] = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Deactivate a MetaMask address."""
    user_mgmt = UserManagementService(db)
    
    success = user_mgmt.deactivate_address(eth_address)
    
    if success:
        return {"message": "Address deactivated successfully"}
    else:
        raise HTTPException(404, "Address not found")

@router.get("/organization/{organization_id}/candidate-addresses")
def get_organization_candidate_addresses(
    organization_id: int,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all candidate addresses for persons in an organization."""
    user_mgmt = UserManagementService(db)
    
    # Get all persons in the organization
    persons = db.query(Person).filter(Person.organization_id == organization_id).all()
    
    candidate_addresses = []
    for person in persons:
        # person.user is now a list, iterate through all users
        if person.user:
            # Handle both list and single user (for backward compatibility)
            users = person.user if isinstance(person.user, list) else [person.user] if person.user else []
            
            for user in users:
                # Get all addresses for this user
                addresses = user_mgmt.get_user_addresses(user.id)
                for addr in addresses:
                    if addr.eth_address not in candidate_addresses:
                        candidate_addresses.append({
                            "eth_address": addr.eth_address,
                            "user_id": user.id,
                            "person_name": f"{person.first_name} {person.last_name}"
                        })
    
    return {"candidate_addresses": candidate_addresses}

@router.get("/me/roles")
def get_my_roles(
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user's roles and permissions."""
    user_mgmt = UserManagementService(db)
    
    eth_address = current_user.get("eth_address")
    if not eth_address:
        raise HTTPException(400, "No MetaMask address found in token")
    
    roles = user_mgmt.get_user_roles_by_address(eth_address)
    organizations = user_mgmt.get_user_organizations(eth_address)
    elections = user_mgmt.get_user_elections_as_candidate(eth_address)
    
    return {
        "user_id": current_user.get("id"),
        "eth_address": eth_address,
        "roles": roles,
        "organizations": [{"id": org.id, "name": org.name} for org in organizations],
        "elections_as_candidate": [{"id": election.id, "title": election.title} for election in elections]
    }

@router.get("/users/{user_id}")
def get_user(
    user_id: int,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a user by ID."""
    user = db.query(User).filter_by(id=user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Load person info
    person = db.query(Person).filter_by(id=user.person_id).first() if user.person_id else None
    
    return {
        "id": user.id,
        "email": user.email,
        "user_type": user.user_type,
        "is_active": user.is_active,
        "created_at": user.created_at,
        "person": {
            "id": person.id,
            "first_name": person.first_name,
            "last_name": person.last_name
        } if person else None
    }

@router.put("/users/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    email: Optional[str] = None,
    user_type: Optional[UserType] = None,
    is_active: Optional[bool] = None,
    current_user: Dict[str, Any] = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Update a user account."""
    user_mgmt = UserManagementService(db)
    
    updated_user = user_mgmt.update_user(
        user_id=user_id,
        email=email,
        user_type=user_type,
        is_active=is_active
    )
    
    if not updated_user:
        raise HTTPException(404, "User not found")
    
    return UserResponse(
        id=updated_user.id,
        email=updated_user.email,
        user_type=updated_user.user_type,
        is_active=updated_user.is_active,
        created_at=updated_user.created_at
    )

@router.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    current_user: Dict[str, Any] = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Delete a user account."""
    user_mgmt = UserManagementService(db)
    
    success = user_mgmt.delete_user(user_id)
    
    if success:
        return {"message": "User deleted successfully"}
    else:
        raise HTTPException(404, "User not found")