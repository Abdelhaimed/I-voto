from sqlalchemy import Column, String, DateTime, Boolean, Integer
from sqlalchemy.sql import func
from models.base import Base


class Nonce(Base):
    """Model for storing SIWE nonces."""
    __tablename__ = "nonces"

    id = Column(Integer, primary_key=True, index=True)
    nonce = Column(String, unique=True, index=True, nullable=False)
    used = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), nullable=False)
    used_at = Column(DateTime(timezone=True), nullable=True)
