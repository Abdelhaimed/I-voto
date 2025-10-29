from sqlalchemy.orm import Session
from models.candidate_list import CandidateList
from schemas.candidate_list import CandidateListCreate

class CandidateListService:
    def __init__(self, db: Session):
        self.db = db

    def create_candidate_list(self, candidate_list: CandidateListCreate) -> CandidateList:
        db_candidate_list = CandidateList(**candidate_list.dict())
        self.db.add(db_candidate_list)
        self.db.commit()
        self.db.refresh(db_candidate_list)
        return db_candidate_list

    def get_candidate_list(self, candidate_list_id: int) -> CandidateList:
        return self.db.query(CandidateList).filter(CandidateList.id == candidate_list_id).first()

    def get_candidate_lists(self, election_id: int = None):
        query = self.db.query(CandidateList)
        if election_id:
            query = query.filter(CandidateList.election_id == election_id)
        return query.all()

    def delete_candidate_list(self, candidate_list_id: int) -> bool:
        candidate_list = self.get_candidate_list(candidate_list_id)
        if candidate_list:
            self.db.delete(candidate_list)
            self.db.commit()
            return True
        return False 