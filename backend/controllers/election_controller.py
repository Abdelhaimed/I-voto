from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from schemas.election import ElectionCreate, ElectionUpdate, ElectionResponse
from services.election_service import ElectionService
from database import get_db
from dependencies.unified_auth import get_current_user
from datetime import datetime

router = APIRouter(
    prefix="/elections",
    tags=["elections"]
)

@router.post("/", response_model=ElectionResponse, status_code=status.HTTP_201_CREATED)
def create_election(
    election: ElectionCreate,
    db: Session = Depends(get_db),
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    service = ElectionService(db)
    return service.create_election(current_user, election)

@router.get("/{election_id}", response_model=ElectionResponse)
def get_election(
    election_id: int,
    db: Session = Depends(get_db)
):
    """Get election details - public endpoint for voters"""
    from models.election import Election
    election = db.query(Election).filter_by(id=election_id).first()
    if not election:
        raise HTTPException(status_code=404, detail="Election not found")
    
    # Load candidate lists with candidates for the response
    from models.candidate_list import CandidateList
    from sqlalchemy import select
    from models.candidate import Candidate, candidate_list_candidates
    
    candidate_lists = db.query(CandidateList).filter_by(election_id=election_id).all()
    
    for cl in candidate_lists:
        assoc_query = select(candidate_list_candidates).where(
            candidate_list_candidates.c.candidate_list_id == cl.id
        )
        associations = db.execute(assoc_query).all()
        candidate_ids = [assoc.candidate_id for assoc in associations]
        if candidate_ids:
            candidates = db.query(Candidate).filter(Candidate.id.in_(candidate_ids)).all()
            candidates_data = [
                {
                    "id": c.id,
                    "eth_address": c.onchain_address,
                    "person_name": f"{c.person.first_name} {c.person.last_name}" if c.person else "Unknown"
                }
                for c in candidates
            ]
            setattr(cl, '_candidates_data', candidates_data)
        else:
            setattr(cl, '_candidates_data', [])
        cl._serialized_candidates = getattr(cl, '_candidates_data', [])
    
    election.candidate_lists = candidate_lists
    return election

@router.get("/", response_model=List[ElectionResponse])
def get_elections(
    page: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """Get list of elections - public endpoint for voters to view available elections"""
    from models.election import Election
    from datetime import datetime, timezone
    
    skip = page * limit
    
    # Return all elections (public access for voters)
    elections = db.query(Election).offset(skip).limit(limit).all()
    return elections

@router.put("/{election_id}", response_model=ElectionResponse)
def update_election(
    election_id: int,
    election: ElectionUpdate,
    db: Session = Depends(get_db),
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    service = ElectionService(db)
    return service.update_election(current_user, election_id, election)

@router.delete("/{election_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_election(
    election_id: int,
    db: Session = Depends(get_db),
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    service = ElectionService(db)
    if not service.delete_election(current_user, election_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Election not found") 

 