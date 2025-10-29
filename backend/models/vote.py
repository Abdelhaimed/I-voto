from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Text, Boolean, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from models.base import Base


class Vote(Base):
    """Model for storing votes with on-chain transaction hashes."""
    __tablename__ = "votes"

    id = Column(Integer, primary_key=True, index=True)
    voter_id = Column(Integer, ForeignKey('voters.id'), nullable=False, index=True)
    election_id = Column(Integer, ForeignKey('elections.id'), nullable=False, index=True)
    
    # Multi-candidate voting (up to 15 candidates)
    candidate_ids = Column(JSON, nullable=False)  # List of candidate IDs in preference order
    candidate_votes = Column(JSON, nullable=True)  # Vote weights/scores for each candidate
    
    # On-chain data
    tx_hash = Column(String, unique=True, nullable=False, index=True)
    block_number = Column(Integer, nullable=True)
    gas_used = Column(Integer, nullable=True)
    
    # Vote data
    vote_data = Column(Text, nullable=True)  # JSON string of additional vote details
    zk_proof = Column(Text, nullable=True)  # Zero-knowledge proof if used
    
    # Status tracking
    confirmed = Column(Boolean, default=False, nullable=False)
    token_burned = Column(Boolean, default=False, nullable=False)  # Track if token was burned
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    confirmed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    voter = relationship('Voter', back_populates='votes')
    election = relationship('Election', back_populates='votes')