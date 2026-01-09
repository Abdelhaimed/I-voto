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
    """
    Schema for updating an election.
    Can edit: title, description, start_time, end_time, and candidate_addresses.
    Only allowed before the election starts.
    """
    title: Optional[str] = None
    description: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    candidate_addresses: Optional[List[str]] = None
    # The following fields are kept for backward compatibility but will be ignored during update
    organization_id: Optional[int] = None
    candidate_lists: List[CandidateListCreate] = []

class ElectionResponse(ElectionBase):
    id: int
    tx_hash: Optional[str] = None  # On-chain transaction hash
    created_at: Optional[datetime] = None  # Creation timestamp
    candidate_lists: List[CandidateListResponse] = []
    class Config:
        orm_mode = True

class CandidateInVote(BaseModel):
    candidate_id: int

class VoteCreate(BaseModel):
    election_id: int
    candidates: List[CandidateInVote]  # Up to 15
    proof: str 