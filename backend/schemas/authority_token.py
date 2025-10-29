from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class AuthorityTokenCreateRequest(BaseModel):
    voter_address: str
    election_id: int
    org_id: int


class AuthorityTokenResponse(BaseModel):
    token: str
    token_hash: str
    signature: Dict[str, Any]
    voter_address: str
    election_id: int
    tx_hash: str


class AuthorityTokenUseRequest(BaseModel):
    token: str
    token_hash: str
    signature: Dict[str, Any]
    voter_address: str
    election_id: int


class AuthorityTokenVerifyRequest(BaseModel):
    token_hash: str
    voter_address: str
    signature: Dict[str, Any]


class AuthorityTokenStatusResponse(BaseModel):
    token_hash: str
    used: bool
    valid_signature: bool
    voter_address: str
    election_id: int
    created_at: Optional[datetime] = None
    used_at: Optional[datetime] = None
