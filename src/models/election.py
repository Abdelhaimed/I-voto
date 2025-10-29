from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Boolean, JSON
from sqlalchemy.orm import relationship
from .base import Base, TimestampMixin

class Organization(Base, TimestampMixin):
    __tablename__ = "organizations"
    
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    description = Column(String)
    
    # Relationships
    persons = relationship("Person", back_populates="organization")
    elections = relationship("Election", back_populates="organization")

class Election(Base, TimestampMixin):
    __tablename__ = "elections"
    
    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    description = Column(String)
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    organization = relationship("Organization", back_populates="elections")
    candidates = relationship("Candidate", back_populates="election")
    candidate_lists = relationship("CandidateList", back_populates="election")
    votes = relationship("Vote", back_populates="election")
    results = relationship("Result", back_populates="election")

class CandidateList(Base, TimestampMixin):
    __tablename__ = "candidate_lists"
    
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    election_id = Column(Integer, ForeignKey("elections.id"), nullable=False)
    
    # Relationships
    election = relationship("Election", back_populates="candidate_lists")
    candidates = relationship("Candidate", back_populates="candidate_list")
    votes = relationship("Vote", back_populates="candidate_list")

class Candidate(Base, TimestampMixin):
    __tablename__ = "candidates"
    
    id = Column(Integer, primary_key=True)
    person_id = Column(Integer, ForeignKey("persons.id"), nullable=False)
    election_id = Column(Integer, ForeignKey("elections.id"), nullable=False)
    candidate_list_id = Column(Integer, ForeignKey("candidate_lists.id"))
    
    # Relationships
    person = relationship("Person")
    election = relationship("Election", back_populates="candidates")
    candidate_list = relationship("CandidateList", back_populates="candidates")

class Vote(Base, TimestampMixin):
    __tablename__ = "votes"
    
    id = Column(Integer, primary_key=True)
    voter_id = Column(Integer, ForeignKey("voters.id"), nullable=False)
    election_id = Column(Integer, ForeignKey("elections.id"), nullable=False)
    candidate_list_id = Column(Integer, ForeignKey("candidate_lists.id"))
    timestamp = Column(DateTime, nullable=False)
    
    # Relationships
    voter = relationship("Voter", back_populates="votes")
    election = relationship("Election", back_populates="votes")
    candidate_list = relationship("CandidateList", back_populates="votes")
    ballot = relationship("Ballot", back_populates="vote", uselist=False)
    receipt = relationship("VoteReceipt", back_populates="vote", uselist=False)

class Ballot(Base, TimestampMixin):
    __tablename__ = "ballots"
    
    id = Column(Integer, primary_key=True)
    vote_id = Column(Integer, ForeignKey("votes.id"), unique=True, nullable=False)
    selected_candidate_ids = Column(JSON, nullable=False)  # List of candidate IDs
    encrypted_data = Column(String, nullable=False)  # Encrypted ballot data
    
    # Relationships
    vote = relationship("Vote", back_populates="ballot")

class VoteReceipt(Base, TimestampMixin):
    __tablename__ = "vote_receipts"
    
    id = Column(Integer, primary_key=True)
    vote_id = Column(Integer, ForeignKey("votes.id"), unique=True, nullable=False)
    receipt_hash = Column(String, nullable=False)
    generated_at = Column(DateTime, nullable=False)
    
    # Relationships
    vote = relationship("Vote", back_populates="receipt")

class Result(Base, TimestampMixin):
    __tablename__ = "results"
    
    id = Column(Integer, primary_key=True)
    election_id = Column(Integer, ForeignKey("elections.id"), nullable=False)
    vote_totals = Column(JSON, nullable=False)  # Store vote counts per candidate/list
    participation_stats = Column(JSON, nullable=False)  # Store participation metrics
    
    # Relationships
    election = relationship("Election", back_populates="results") 