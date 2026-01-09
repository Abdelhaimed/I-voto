from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from database import get_db
from dependencies.auth import get_current_user
from models.election import Election
from models.person import Person
from models.user import User

router = APIRouter(
    prefix="/api",
    tags=["voters"]
)

@router.get("/elections/{election_id}/voter-users")
def get_voter_users_for_election(
    election_id: int,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get all users with VOTER role from the same organization as the election.
    Returns users with their person information and eth address.
    """
    # Get election
    election = db.query(Election).filter_by(id=election_id).first()
    if not election:
        raise HTTPException(status_code=404, detail="Election not found")
    
    # Get all persons in the election's organization
    # Show ALL persons who can potentially become voters, not just existing VOTER type users
    persons = db.query(Person).filter_by(organization_id=election.organization_id).all()
    
    voter_users = []
    for person in persons:
        # Include person if they have a user account (any type)
        # person.user is now a list, iterate through all users
        if person.user:
            from services.user_management_service import UserManagementService
            user_mgmt = UserManagementService(db)
            
            # Handle both list and single user (for backward compatibility)
            users = person.user if isinstance(person.user, list) else [person.user] if person.user else []
            
            for user in users:
                addresses = user_mgmt.get_user_addresses(user.id)
                eth_address = addresses[0].eth_address if addresses else None
                
                voter_users.append({
                    "user_id": user.id,
                    "person_id": person.id,
                    "person_name": f"{person.first_name} {person.last_name}",
                    "email": user.email,
                    "eth_address": eth_address,
                    "document_id": person.document_id
                })
        else:
            # Also show persons without user accounts (they'll get a user created when added as voter)
            voter_users.append({
                "user_id": None,
                "person_id": person.id,
                "person_name": f"{person.first_name} {person.last_name}",
                "email": person.email,  # Person always has email field
                "eth_address": None,
                "document_id": person.document_id
            })
    
    return {
        "election_id": election_id,
        "organization_id": election.organization_id,
        "voter_users": voter_users
    }

