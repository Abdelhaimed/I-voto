from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from models.base import Base


class VoteToken(Base):
    __tablename__ = 'vote_tokens'

    id = Column(Integer, primary_key=True, index=True)
    voter_id = Column(Integer, ForeignKey('voters.id'), nullable=False, index=True)
    election_id = Column(Integer, ForeignKey('elections.id'), nullable=False, index=True)
    token = Column(String, nullable=False, index=True)
    used = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    used_at = Column(DateTime(timezone=True), nullable=True)

    voter = relationship('Voter')
    election = relationship('Election')


