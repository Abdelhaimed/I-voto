from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from .candidate_list import CandidateListResponse, CandidateListCreate

class ElectionBase(BaseModel):
    title: str
    description: Optional[str] = None
    organization_id: int
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None

class ElectionCreate(ElectionBase):
    candidate_lists: List[CandidateListCreate] = []
    candidate_addresses: Optional[List[str]] = None

class ElectionUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    organization_id: Optional[int] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    candidate_lists: List[CandidateListCreate] = []

class ElectionResponse(ElectionBase):
    id: int
    tx_hash: Optional[str] = None  # On-chain transaction hash
    candidate_lists: List[CandidateListResponse] = []
    class Config:
        orm_mode = True

class CandidateInVote(BaseModel):
    candidate_id: int

class VoteCreate(BaseModel):
    election_id: int
    candidates: List[CandidateInVote]  # Up to 15
    proof: str 