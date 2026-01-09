from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from schemas.candidate import CandidateCreate, CandidateResponse
from services.candidate_service import CandidateService
from database import get_db
from dependencies.unified_auth import get_current_user

router = APIRouter(
    prefix="/candidates",
    tags=["candidates"]
)

@router.post("/", response_model=CandidateResponse, status_code=status.HTTP_201_CREATED)
def create_candidate(
    candidate: CandidateCreate,
    db: Session = Depends(get_db),
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    service = CandidateService(db)
    return service.create_candidate(current_user, candidate)

@router.get("/{candidate_id}", response_model=CandidateResponse)
def get_candidate(
    candidate_id: int,
    db: Session = Depends(get_db),
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    service = CandidateService(db)
    return service.get_candidate(candidate_id)

@router.get("/", response_model=List[CandidateResponse])
def get_candidates(
    page: int = 0,
    limit: int = 10,
    organization_id: int = None,
    election_id: int = None,
    db: Session = Depends(get_db),
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    service = CandidateService(db)
    skip = page * limit
    return service.get_candidates(
        current_user, 
        skip=skip, 
        limit=limit,
        organization_id=organization_id,
        election_id=election_id
    )

@router.delete("/{candidate_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_candidate(
    candidate_id: int,
    db: Session = Depends(get_db),
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    service = CandidateService(db)
    if not service.delete_candidate(current_user, candidate_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Candidate not found") 