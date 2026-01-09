from models.base import Base
from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

class Person(Base):
    __tablename__ = "persons"

    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False, index=True)
    document_id = Column(String, unique=True, nullable=False, index=True)  # National ID or similar
    phone_number = Column(String)
    address = Column(String)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    organization = relationship("Organization", back_populates="persons")
    user = relationship("User", back_populates="person", uselist=True)  # Allow multiple users per person
    candidate = relationship('Candidate', back_populates='person', uselist=False) 