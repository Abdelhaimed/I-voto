from fastapi import APIRouter, Depends, HTTPException, status, Body
from sqlalchemy.orm import Session
from typing import Dict, Any, List
from database import get_db
from pydantic import BaseModel
from dependencies.auth import get_current_user
from services.vote_token_service import VoteTokenService
from services.user_management_service import UserManagementService
from models.election import Election
from models.user import User, UserType
from models.person import Person
from models.voter import Voter
from models.vote_token import VoteToken

router = APIRouter(
    prefix="/vote-tokens",
    tags=["vote-tokens"]
)

class VoterTokenRequest(BaseModel):
    eth_address: str

@router.post("/elections/{election_id}/issue-all")
def issue_tokens_to_all_voters(
    election_id: int,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Issue vote tokens to all eligible voters for an election.
    Creates tokens for users with VOTER role in the election's organization.
    """
    # Get election
    election = db.query(Election).filter_by(id=election_id).first()
    if not election:
        raise HTTPException(status_code=404, detail="Election not found")
    
    # Get all persons in the election's organization
    persons = db.query(Person).filter_by(organization_id=election.organization_id).all()
    
    issued_tokens = []
    errors = []
    
    vote_token_service = VoteTokenService(db)
    user_mgmt = UserManagementService(db)
    
    for person in persons:
        # person.user is now a list, get first user if available
        user = person.user[0] if isinstance(person.user, list) and len(person.user) > 0 else (person.user if person.user else None)
        if not user:
            continue
            
        # Get user addresses for this person
        user_addresses = user_mgmt.get_user_addresses(user.id)
        
        # Check if user is a voter for this election
        voter = db.query(Voter).filter_by(person_id=person.id, election_id=election_id).first()
        
        if voter:
            # Get voter's eth address
            eth_address = voter.eth_address
            if not eth_address and user_addresses:
                eth_address = user_addresses[0].eth_address if user_addresses else None
            
            # Issue vote token
            try:
                vote_token = vote_token_service.issue_token(
                    voter_id=voter.id,
                    election_id=election_id
                )
                
                issued_tokens.append({
                    "voter_id": voter.id,
                    "person_name": f"{person.first_name} {person.last_name}",
                    "eth_address": eth_address,
                    "token": vote_token.token,
                    "issued_at": vote_token.created_at.isoformat() if vote_token.created_at else None
                })
            except Exception as e:
                errors.append({
                    "person_name": f"{person.first_name} {person.last_name}",
                    "error": str(e)
                })
    
    return {
        "election_id": election_id,
        "total_eligible": len(persons),
        "tokens_issued": len(issued_tokens),
        "tokens": issued_tokens,
        "errors": errors
    }

@router.post("/elections/{election_id}/voters/{voter_id}/issue")
def issue_token_to_voter(
    election_id: int,
    voter_id: int,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Issue a vote token to a specific voter."""
    vote_token_service = VoteTokenService(db)
    
    try:
        vote_token = vote_token_service.issue_token(
            voter_id=voter_id,
            election_id=election_id
        )
        
        # Get voter info
        voter = db.query(Voter).filter_by(id=voter_id).first()
        person = db.query(Person).filter_by(id=voter.person_id).first() if voter else None
        
        return {
            "voter_id": voter_id,
            "election_id": election_id,
            "person_name": f"{person.first_name} {person.last_name}" if person else "Unknown",
            "token": vote_token.token,
            "issued_at": vote_token.created_at.isoformat() if vote_token.created_at else None
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/elections/{election_id}/my-token")
def get_my_vote_token(
    election_id: int,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get vote token for the authenticated voter. Can only be used once."""
    vote_token_service = VoteTokenService(db)
    
    try:
        # Get user ID from current_user (SIWE auth returns id field)
        user_id = current_user.get("id")
        if not user_id:
            raise HTTPException(status_code=401, detail="User ID not found in token")
        
        # Get voter record for this election - find voter via User -> Person -> Voter
        user = db.query(User).filter_by(id=user_id).first()
        if not user or not user.person_id:
            raise HTTPException(status_code=404, detail="User or person not found")
        
        voter = db.query(Voter).filter_by(
            person_id=user.person_id,
            election_id=election_id
        ).first()
        
        if not voter:
            raise HTTPException(status_code=404, detail="You are not registered as a voter for this election")
        
        # Check if voter already has a token
        existing_token = db.query(VoteToken).filter_by(
            voter_id=voter.id,
            election_id=election_id,
            used=False
        ).first()
        
        if existing_token:
            return {
                "token": existing_token.token,
                "issued_at": existing_token.created_at.isoformat() if existing_token.created_at else None,
                "can_use": True
            }
        
        # Issue new token
        vote_token = vote_token_service.issue_token(
            voter_id=voter.id,
            election_id=election_id
        )
        
        person = db.query(Person).filter_by(id=voter.person_id).first()
        
        return {
            "voter_id": voter.id,
            "election_id": election_id,
            "person_name": f"{person.first_name} {person.last_name}" if person else "Unknown",
            "token": vote_token.token,
            "issued_at": vote_token.created_at.isoformat() if vote_token.created_at else None,
            "can_use": True
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/elections/{election_id}/voter-token")
def get_voter_token(
    election_id: int,
    request: VoterTokenRequest = Body(...),
    db: Session = Depends(get_db)
):
    """Get vote token for a voter by eth address (for testing)."""
    try:
        from sqlalchemy import func
        from models.user_address import UserAddress
        
        # First, try to find voter by eth_address directly in Voter table
        voter = db.query(Voter).filter(
            func.lower(Voter.eth_address) == func.lower(request.eth_address),
            Voter.election_id == election_id
        ).first()
        
        # If not found, try to find via UserAddress table (person can have multiple users)
        if not voter:
            from models.user import User
            # Find user by eth_address
            user_address = db.query(UserAddress).filter(
                func.lower(UserAddress.eth_address) == func.lower(request.eth_address),
                UserAddress.is_active == True
            ).first()
            
            if user_address:
                # Get the user
                user = db.query(User).filter_by(id=user_address.user_id).first()
                
                if user and user.person_id:
                    # Find voter by person_id and election_id
                    voter = db.query(Voter).filter_by(
                        person_id=user.person_id,
                        election_id=election_id
                    ).first()
                    
                    # If voter exists but eth_address is different/null, update it
                    if voter and voter.eth_address != request.eth_address:
                        voter.eth_address = request.eth_address
                        db.commit()
                        db.refresh(voter)
        
        if not voter:
            raise HTTPException(status_code=404, detail="Voter not found for this election")
        
        # Check if voter has already voted
        from models.vote import Vote
        existing_vote = db.query(Vote).filter_by(
            voter_id=voter.id,
            election_id=election_id
        ).first()
        
        if existing_vote:
            return {
                "token": None,
                "issued_at": None,
                "can_use": False,
                "already_voted": True,
                "vote_details": {
                    "tx_hash": existing_vote.tx_hash,
                    "block_number": existing_vote.block_number,
                    "created_at": existing_vote.created_at.isoformat() if existing_vote.created_at else None
                },
                "message": "You have already voted in this election. Cannot vote twice."
            }
        
        # Check if voter already has an unused token
        existing_token = db.query(VoteToken).filter_by(
            voter_id=voter.id,
            election_id=election_id,
            used=False
        ).first()
        
        if existing_token:
            return {
                "token": existing_token.token,
                "issued_at": existing_token.created_at.isoformat() if existing_token.created_at else None,
                "can_use": True,
                "already_voted": False
            }
        
        # Create new token
        vote_token_service = VoteTokenService(db)
        vote_token = vote_token_service.issue_token(
            voter_id=voter.id,
            election_id=election_id
        )
        
        return {
            "voter_id": voter.id,
            "election_id": election_id,
            "token": vote_token.token,
            "issued_at": vote_token.created_at.isoformat() if vote_token.created_at else None,
            "can_use": True,
            "already_voted": False
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

class VerifyTokenRequest(BaseModel):
    election_id: int
    token: str

@router.post("/verify")
def verify_token(
    request: VerifyTokenRequest = Body(...),
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Verify a vote token."""
    election_id = request.election_id
    token = request.token
    vote_token_service = VoteTokenService(db)
    
    vote_token = vote_token_service.verify_token(election_id, token)
    if not vote_token:
        raise HTTPException(status_code=404, detail="Token not found or already used")
    
    return {
        "token": vote_token.token,
        "voter_id": vote_token.voter_id,
        "election_id": vote_token.election_id,
        "used": vote_token.used
    }
