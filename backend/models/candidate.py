from sqlalchemy import Column, Integer, ForeignKey, String, Table
from sqlalchemy.orm import relationship
from models.base import Base

# Association table for many-to-many relationship between CandidateList and Candidate
candidate_list_candidates = Table(
    'candidate_list_candidates',
    Base.metadata,
    Column('candidate_list_id', Integer, ForeignKey('candidate_lists.id'), primary_key=True),
    Column('candidate_id', Integer, ForeignKey('candidates.id'), primary_key=True)
)

class Candidate(Base):
    __tablename__ = 'candidates'
    id = Column(Integer, primary_key=True, index=True)
    person_id = Column(Integer, ForeignKey('persons.id'), nullable=False)
    onchain_address = Column(String, nullable=False, index=True)

    person = relationship('Person', back_populates='candidate')
    candidate_lists = relationship('CandidateList', secondary=candidate_list_candidates, back_populates='candidates') 