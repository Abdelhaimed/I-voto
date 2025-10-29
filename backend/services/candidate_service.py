from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from models.candidate import Candidate
from schemas.candidate import CandidateCreate
from models.user import UserType

class CandidateService:
    def __init__(self, db: Session):
        self.db = db

    def validate_super_admin(self, user) -> None:
        """Validate if user is a super admin."""
        if not user:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Authentication required"
            )
        
        # Check if user has super admin role or user_type
        user_type = user.get("user_type") if isinstance(user, dict) else getattr(user, "user_type", None)
        roles = user.get("roles", []) if isinstance(user, dict) else getattr(user, "roles", [])
        
        if user_type != UserType.SUPER_ADMIN and "super_admin" not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only super administrators can perform this action"
            )

    def create_candidate(self, user, candidate: CandidateCreate) -> Candidate:
        """Create a new candidate. Only super admin can do this."""
        self.validate_super_admin(user)
        # Ensure unique person-election pair
        existing = self.db.query(Candidate).filter_by(person_id=candidate.person_id, election_id=candidate.election_id).first()
        if existing:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Candidate already exists for this person and election")
        db_candidate = Candidate(person_id=candidate.person_id, election_id=candidate.election_id, onchain_address=candidate.onchain_address)
        self.db.add(db_candidate)
        self.db.commit()
        self.db.refresh(db_candidate)
        return db_candidate

    def get_candidate(self, candidate_id: int) -> Candidate:
        candidate = self.db.query(Candidate).filter_by(id=candidate_id).first()
        if not candidate:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Candidate not found")
        return candidate

    def get_candidates(self, user, skip: int = 0, limit: int = 10):
        """Get all candidates with pagination. Only super admin can do this."""
        from models.person import Person
        
        self.validate_super_admin(user)
        candidates = self.db.query(Candidate).offset(skip).limit(limit).all()
        
        # Add person information to each candidate
        result = []
        for candidate in candidates:
            person = self.db.query(Person).filter_by(id=candidate.person_id).first()
            candidate_data = {
                "id": candidate.id,
                "person_id": candidate.person_id,
                "onchain_address": candidate.onchain_address,
                "person_name": f"{person.first_name} {person.last_name}" if person else "Unknown",
                "eth_address": candidate.onchain_address
            }
            result.append(candidate_data)
        
        return result

    def delete_candidate(self, user, candidate_id: int) -> bool:
        """Delete a candidate. Only super admin can do this."""
        self.validate_super_admin(user)
        candidate = self.db.query(Candidate).filter_by(id=candidate_id).first()
        if not candidate:
            return False
        self.db.delete(candidate)
        self.db.commit()
        return True 