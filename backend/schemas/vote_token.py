from datetime import datetime
from pydantic import BaseModel


class VoteTokenIssueRequest(BaseModel):
    voter_id: int
    election_id: int


class VoteTokenResponse(BaseModel):
    id: int
    voter_id: int
    election_id: int
    token: str
    used: bool
    created_at: datetime | None = None
    used_at: datetime | None = None

    class Config:
        orm_mode = True


class VoteTokenVerifyRequest(BaseModel):
    election_id: int
    token: str


class VoteTokenConsumeRequest(BaseModel):
    election_id: int
    token: str

