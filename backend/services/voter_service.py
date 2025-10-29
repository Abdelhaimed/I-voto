from sqlalchemy.orm import Session
from sqlalchemy import and_
from fastapi import HTTPException, status
from models.voter import Voter
from models.person import Person
from schemas.voter import VoterCreate
from services.voter_registry_chain_service import VoterRegistryChainService
from typing import Optional, List

class VoterService:
    def __init__(self, db: Session):
        self.db = db

    def create_voter(self, voter: VoterCreate) -> Voter:
        db_voter = Voter(**voter.dict())
        self.db.add(db_voter)
        self.db.commit()
        self.db.refresh(db_voter)
        
        # Note: Voter registration on-chain happens when vote tokens are issued
        # This keeps the voter creation lightweight and focused on DB operations
        
        return db_voter

    def get_voter(self, voter_id: int) -> Optional[Voter]:
        voter = self.db.query(Voter).filter(Voter.id == voter_id).first()
        
        # Optionally check on-chain status if blockchain is configured
        if voter:
            try:
                chain_service = VoterRegistryChainService()
                has_token_onchain = chain_service.has_vote_token(voter_id, voter.election_id)
                # You could add this as a computed field or separate method
                # voter.has_token_onchain = has_token_onchain
            except Exception as e:
                # Log error but continue with DB data
                print(f"Warning: Failed to check voter token status on-chain: {e}")
        
        return voter

    def get_voters(self, skip: int = 0, limit: int = 100, organization_id: Optional[int] = None, election_id: Optional[int] = None) -> List[Voter]:
        query = self.db.query(Voter)
        
        # Join with Person if we need to filter by organization
        if organization_id is not None:
            query = query.join(Person).filter(Person.organization_id == organization_id)
        
        # Filter by election if provided
        if election_id is not None:
            query = query.filter(Voter.election_id == election_id)
        
        return query.offset(skip).limit(limit).all()

    def update_voter(self, voter_id: int, updates: dict) -> Optional[Voter]:
        voter = self.get_voter(voter_id)
        if not voter:
            return None
        for key, value in updates.items():
            setattr(voter, key, value)
        self.db.commit()
        self.db.refresh(voter)
        return voter

    def delete_voter(self, voter_id: int) -> bool:
        voter = self.get_voter(voter_id)
        if not voter:
            return False
        self.db.delete(voter)
        self.db.commit()
        return True 