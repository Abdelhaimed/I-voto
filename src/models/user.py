from sqlalchemy import Column, Integer, String, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from .base import Base, TimestampMixin

class Person(Base, TimestampMixin):
    __tablename__ = "persons"
    
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    
    # Relationships
    organization = relationship("Organization", back_populates="persons")
    user = relationship("User", back_populates="person", uselist=False)
    voter = relationship("Voter", back_populates="person", uselist=False)
    admin = relationship("Admin", back_populates="person", uselist=False)

class User(Base, TimestampMixin):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    person_id = Column(Integer, ForeignKey("persons.id"), unique=True, nullable=False)
    
    # Relationships
    person = relationship("Person", back_populates="user")

class Admin(Base, TimestampMixin):
    __tablename__ = "admins"
    
    id = Column(Integer, primary_key=True)
    person_id = Column(Integer, ForeignKey("persons.id"), unique=True, nullable=False)
    is_super_admin = Column(Boolean, default=False)
    
    # Relationships
    person = relationship("Person", back_populates="admin")

class Voter(Base, TimestampMixin):
    __tablename__ = "voters"
    
    id = Column(Integer, primary_key=True)
    person_id = Column(Integer, ForeignKey("persons.id"), unique=True, nullable=False)
    is_verified = Column(Boolean, default=False)
    
    # Relationships
    person = relationship("Person", back_populates="voter")
    access_tokens = relationship("AccessToken", back_populates="voter")
    sessions = relationship("Session", back_populates="voter")
    votes = relationship("Vote", back_populates="voter") 