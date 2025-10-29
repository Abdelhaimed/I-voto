from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from services.candidate_list_service import CandidateListService
from schemas.candidate_list import CandidateListCreate, CandidateListResponse
from typing import List

router = APIRouter(prefix="/candidate-lists", tags=["Candidate Lists"])

@router.post("/", response_model=CandidateListResponse)
def create_candidate_list(candidate_list: CandidateListCreate, db: Session = Depends(get_db)):
    service = CandidateListService(db)
    return service.create_candidate_list(candidate_list)

@router.get("/{candidate_list_id}", response_model=CandidateListResponse)
def get_candidate_list(candidate_list_id: int, db: Session = Depends(get_db)):
    service = CandidateListService(db)
    result = service.get_candidate_list(candidate_list_id)
    if not result:
        raise HTTPException(status_code=404, detail="Candidate list not found")
    return result

@router.get("/", response_model=List[CandidateListResponse])
def list_candidate_lists(election_id: int = None, db: Session = Depends(get_db)):
    service = CandidateListService(db)
    return service.get_candidate_lists(election_id)

@router.delete("/{candidate_list_id}", response_model=bool)
def delete_candidate_list(candidate_list_id: int, db: Session = Depends(get_db)):
    service = CandidateListService(db)
    success = service.delete_candidate_list(candidate_list_id)
    if not success:
        raise HTTPException(status_code=404, detail="Candidate list not found")
    return True 