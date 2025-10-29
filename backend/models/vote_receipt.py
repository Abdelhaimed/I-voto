from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.sql import func
from models.base import Base

class VoteReceipt(Base):
    __tablename__ = 'vote_receipts'
    id = Column(Integer, primary_key=True, index=True)
    vote_id = Column(Integer, ForeignKey('votes.id'), nullable=False)
    receipt_hash = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now()) 