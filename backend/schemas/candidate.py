from pydantic import BaseModel
from typing import Optional, List
from .candidate_list import CandidateListResponse

class CandidateBase(BaseModel):
    person_id: int
    onchain_address: str

class CandidateCreate(CandidateBase):
    pass

class CandidateResponse(CandidateBase):
    id: int
    person_name: Optional[str] = None
    eth_address: Optional[str] = None

    class Config:
        orm_mode = True

class CandidateInVote(BaseModel):
    candidate_id: int 