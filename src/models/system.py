from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Boolean, JSON
from sqlalchemy.orm import relationship
from .base import Base, TimestampMixin

class SystemUser(Base, TimestampMixin):
    __tablename__ = "system_users"
    
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    name = Column(String, nullable=False)
    role = Column(String, nullable=False)  # e.g., "super_admin", "support", etc.
    is_active = Column(Boolean, default=True)
    
    # Relationships
    settings = relationship("SystemSetting", back_populates="created_by")

class SystemSetting(Base, TimestampMixin):
    __tablename__ = "system_settings"
    
    id = Column(Integer, primary_key=True)
    setting_key = Column(String, unique=True, nullable=False)
    setting_value = Column(JSON, nullable=False)
    description = Column(String)
    created_by_id = Column(Integer, ForeignKey("system_users.id"), nullable=False)
    
    # Relationships
    created_by = relationship("SystemUser", back_populates="settings")

class AccessToken(Base, TimestampMixin):
    __tablename__ = "access_tokens"
    
    id = Column(Integer, primary_key=True)
    token = Column(String, unique=True, nullable=False)
    voter_id = Column(Integer, ForeignKey("voters.id"), nullable=False)
    expires_at = Column(DateTime, nullable=False)
    used = Column(Boolean, default=False)
    used_at = Column(DateTime)
    
    # Relationships
    voter = relationship("Voter", back_populates="access_tokens")

class Session(Base, TimestampMixin):
    __tablename__ = "sessions"
    
    id = Column(Integer, primary_key=True)
    voter_id = Column(Integer, ForeignKey("voters.id"), nullable=False)
    login_time = Column(DateTime, nullable=False)
    vote_time = Column(DateTime)
    ip_address = Column(String)
    user_agent = Column(String)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    voter = relationship("Voter", back_populates="sessions") 