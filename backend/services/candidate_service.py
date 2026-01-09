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

    def get_candidates(self, user, skip: int = 0, limit: int = 10, organization_id: int = None, election_id: int = None):
        """Get all candidates with pagination and optional filters. Only super admin can do this."""
        from models.person import Person
        from models.candidate_list import CandidateList
        from models.candidate import candidate_list_candidates
        
        self.validate_super_admin(user)
        
        # Build query with filters
        query = self.db.query(Candidate)
        
        # Filter by election_id if provided (through candidate_lists)
        if election_id:
            # Join through candidate_lists to filter by election_id
            query = query.join(
                candidate_list_candidates,
                Candidate.id == candidate_list_candidates.c.candidate_id
            ).join(
                CandidateList,
                candidate_list_candidates.c.candidate_list_id == CandidateList.id
            ).filter(
                CandidateList.election_id == election_id
            ).distinct()
        
        # Filter by organization_id if provided (through person)
        if organization_id:
            query = query.join(Person, Candidate.person_id == Person.id).filter(Person.organization_id == organization_id)
        
        # Apply pagination and get results, ordered by newest first
        candidates = query.order_by(Candidate.id.desc()).offset(skip).limit(limit).all()
        
        # Add person information to each candidate
        result = []
        for candidate in candidates:
            person = self.db.query(Person).filter_by(id=candidate.person_id).first()
            
            # Get election_id from candidate_lists if needed
            candidate_election_ids = []
            if candidate.candidate_lists:
                candidate_election_ids = [cl.election_id for cl in candidate.candidate_lists]
            
            candidate_data = {
                "id": candidate.id,
                "person_id": candidate.person_id,
                "onchain_address": candidate.onchain_address,
                "person_name": f"{person.first_name} {person.last_name}" if person else "Unknown",
                "eth_address": candidate.onchain_address,
                "election_ids": candidate_election_ids  # List of election IDs this candidate is in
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