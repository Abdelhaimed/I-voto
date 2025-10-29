from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class VoteSubmissionRequest(BaseModel):
    """Request to submit a vote with a token."""
    election_id: int
    candidate_ids: list[int]  # Up to 15 candidates
    candidate_votes: list[int]  # Vote weights for each candidate
    token: str
    vote_data: Optional[Dict[str, Any]] = None
    zk_proof: Optional[str] = None


class AuthorityVoteSubmissionRequest(BaseModel):
    """Request to submit a vote with an authority token."""
    election_id: int
    candidate_ids: list[int]  # Up to 15 candidates
    candidate_votes: list[int]  # Vote weights for each candidate
    token_hash: str
    signature: Dict[str, Any]
    vote_data: Optional[Dict[str, Any]] = None
    zk_proof: Optional[str] = None


class VoteResponse(BaseModel):
    """Response after successful vote submission."""
    id: int
    voter_id: int
    election_id: int
    candidate_ids: list[int]
    candidate_votes: list[int]
    tx_hash: str
    block_number: Optional[int] = None
    gas_used: Optional[int] = None
    vote_data: Optional[Dict[str, Any]] = None
    zk_proof: Optional[str] = None
    confirmed: bool
    token_burned: bool
    created_at: datetime
    confirmed_at: Optional[datetime] = None

    class Config:
        orm_mode = True


class ElectionResultsResponse(BaseModel):
    """Response containing election results."""
    election_id: int
    total_votes: int
    results: list


class VoteVerificationRequest(BaseModel):
    """Request to verify a vote on-chain."""
    tx_hash: str


class VoteVerificationResponse(BaseModel):
    """Response after vote verification."""
    tx_hash: str
    exists_onchain: bool
    confirmed: bool
    block_number: Optional[int] = None
