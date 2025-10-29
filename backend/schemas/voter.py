from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class VoterBase(BaseModel):
    person_id: int
    election_id: int
    eth_address: Optional[str] = None
    has_voted: Optional[bool] = False
    status: Optional[str] = 'eligible'
    access_token: Optional[str] = None
    access_token_expires_at: Optional[datetime] = None
    access_token_used: Optional[bool] = False
    access_token_created_at: Optional[datetime] = None

class VoterCreate(VoterBase):
    pass

class VoterResponse(VoterBase):
    id: int
    name: Optional[str] = None
    email: Optional[str] = None
    class Config:
        orm_mode = True 