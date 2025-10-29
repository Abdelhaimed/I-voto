from sqlalchemy import Column, Integer, ForeignKey, String
from sqlalchemy.orm import relationship
from models.base import Base

class CandidateList(Base):
    __tablename__ = 'candidate_lists'
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    election_id = Column(Integer, ForeignKey('elections.id'), nullable=False)

    election = relationship('Election', back_populates='candidate_lists')
    candidates = relationship('Candidate', secondary='candidate_list_candidates', back_populates='candidate_lists') 