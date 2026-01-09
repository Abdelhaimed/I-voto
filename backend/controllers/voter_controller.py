from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from services.voter_service import VoterService
from services.user_management_service import UserManagementService
from schemas.voter import VoterCreate, VoterResponse
from typing import List, Optional

router = APIRouter(prefix="/voters", tags=["Voters"])

@router.post("/", response_model=VoterResponse)
def create_voter(voter: VoterCreate, db: Session = Depends(get_db)):
    # Use UserManagementService to properly create voter with user and address management
    user_service = UserManagementService(db)
    created_voter = user_service.create_voter(
        person_id=voter.person_id,
        election_id=voter.election_id,
        eth_address=voter.eth_address
    )
    return created_voter

@router.get("/{voter_id}", response_model=VoterResponse)
def get_voter(voter_id: int, db: Session = Depends(get_db)):
    service = VoterService(db)
    voter = service.get_voter(voter_id)
    if not voter:
        raise HTTPException(status_code=404, detail="Voter not found")
    return voter

@router.get("/", response_model=List[VoterResponse])
def list_voters(
    skip: int = 0, 
    limit: int = 100, 
    organization_id: Optional[int] = None,
    election_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    service = VoterService(db)
    voters = service.get_voters(
        skip=skip, 
        limit=limit,
        organization_id=organization_id,
        election_id=election_id
    )
    
    # Enrich voters with person and user data
    result = []
    for voter in voters:
        voter_dict = voter.__dict__
        if voter.person:
            voter_dict['name'] = f"{voter.person.first_name} {voter.person.last_name}"
            voter_dict['email'] = voter.person.email
            # person.user is now a list, get first user's email if available
            if voter.person.user:
                user = voter.person.user[0] if isinstance(voter.person.user, list) and len(voter.person.user) > 0 else voter.person.user
                if user:
                    voter_dict['email'] = user.email
        result.append(VoterResponse(**voter_dict))
    
    return result

@router.put("/{voter_id}", response_model=VoterResponse)
def update_voter(voter_id: int, updates: dict, db: Session = Depends(get_db)):
    service = VoterService(db)
    voter = service.update_voter(voter_id, updates)
    if not voter:
        raise HTTPException(status_code=404, detail="Voter not found")
    return voter

@router.delete("/{voter_id}", response_model=bool)
def delete_voter(voter_id: int, db: Session = Depends(get_db)):
    service = VoterService(db)
    success = service.delete_voter(voter_id)
    if not success:
        raise HTTPException(status_code=404, detail="Voter not found")
    return True 