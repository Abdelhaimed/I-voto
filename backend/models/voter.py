from sqlalchemy import Column, Integer, ForeignKey, String, Boolean, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from models.base import Base

class Voter(Base):
    __tablename__ = 'voters'
    id = Column(Integer, primary_key=True, index=True)
    person_id = Column(Integer, ForeignKey('persons.id'), nullable=False)
    election_id = Column(Integer, ForeignKey('elections.id'), nullable=False)
    eth_address = Column(String, nullable=True, index=True)  # Added for SIWE
    has_voted = Column(Boolean, default=False)
    status = Column(String, default='eligible')  # eligible, voted, disqualified, etc.

    access_token = Column(String, unique=True, nullable=True)
    access_token_expires_at = Column(DateTime(timezone=True), nullable=True)
    access_token_used = Column(Boolean, default=False)
    access_token_created_at = Column(DateTime(timezone=True), server_default=func.now())

    person = relationship('Person')
    election = relationship('Election')
    votes = relationship('Vote', back_populates='voter') 