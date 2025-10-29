from pydantic import BaseModel
from typing import Optional, List, Dict

class CandidateListBase(BaseModel):
    name: str
    election_id: int

class CandidateListCreate(BaseModel):
    name: str
    candidates: List[str] = []  # List of Ethereum addresses
    election_id: int = 0  # Will be set when creating election

class CandidateListResponse(CandidateListBase):
    id: int
    candidates: List[Dict] = []  # List of candidate info (as dicts)
    class Config:
        orm_mode = True
        
    @classmethod
    def from_orm(cls, obj):
        """Custom from_orm to handle candidates attribute."""
        data = {
            'name': obj.name,
            'election_id': obj.election_id,
            'id': obj.id,
            'candidates': getattr(obj, '_serialized_candidates', [])
        }
        return cls(**data) 