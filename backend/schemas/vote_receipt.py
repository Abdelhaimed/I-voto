from pydantic import BaseModel
from datetime import datetime

class VoteReceiptBase(BaseModel):
    vote_id: int
    receipt_hash: str

class VoteReceiptCreate(VoteReceiptBase):
    pass

class VoteReceiptResponse(VoteReceiptBase):
    id: int
    created_at: datetime
    class Config:
        orm_mode = True 