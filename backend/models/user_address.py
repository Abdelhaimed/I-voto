from models.base import Base
from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum

class AddressType(str, enum.Enum):
    """Types of addresses a user can have."""
    PRIMARY = "primary"        # Main address for the user
    ADMIN = "admin"           # Admin address for organizations
    CANDIDATE = "candidate"   # Candidate address for elections
    VOTER = "voter"          # Voter address for elections

class UserAddress(Base):
    """Links users to their MetaMask addresses with specific roles."""
    __tablename__ = "user_addresses"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    eth_address = Column(String, nullable=False, index=True)
    address_type = Column(Enum(AddressType), nullable=False)
    is_active = Column(Boolean, default=True)
    
    # Optional: Link to specific organization for org admins
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=True)
    
    # Optional: Link to specific election for candidates
    election_id = Column(Integer, ForeignKey("elections.id"), nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="addresses")
    organization = relationship("Organization")
    election = relationship("Election")

    def __repr__(self):
        return f"<UserAddress(user_id={self.user_id}, eth_address={self.eth_address}, type={self.address_type})>"
