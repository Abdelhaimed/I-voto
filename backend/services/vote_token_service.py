import secrets
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from models.vote_token import VoteToken
from models.voter import Voter
from models.organization import Organization
from services.voter_registry_chain_service import VoterRegistryChainService
from services.authority_token_service import AuthorityTokenService
from typing import Optional, Dict, Any


class VoteTokenService:
    def __init__(self, db: Session):
        self.db = db

    def _generate_token(self) -> str:
        return secrets.token_urlsafe(32)

    def issue_token(self, voter_id: int, election_id: int) -> VoteToken:
        # Ensure voter exists and belongs to the election
        voter = self.db.query(Voter).filter_by(id=voter_id, election_id=election_id).first()
        if not voter:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Voter not found for this election")

        # If token already exists and unused, return it (idempotent issue)
        existing = (
            self.db.query(VoteToken)
            .filter_by(voter_id=voter_id, election_id=election_id, used=False)
            .first()
        )
        if existing:
            return existing

        token = self._generate_token()
        vote_token = VoteToken(voter_id=voter_id, election_id=election_id, token=token)
        self.db.add(vote_token)
        self.db.commit()
        self.db.refresh(vote_token)

        # Register token on-chain if blockchain is configured
        try:
            # Get organization ID for the election
            from models.election import Election
            election = self.db.query(Election).filter_by(id=election_id).first()
            if election:
                org = self.db.query(Organization).filter_by(id=election.organization_id).first()
                if org:
                    chain_service = VoterRegistryChainService()
                    chain_service.create_vote_token(
                        voter_id=voter_id,
                        election_id=election_id,
                        token=token,
                        org_id=org.id
                    )
        except Exception as e:
            # Log error but don't fail the token creation
            print(f"Warning: Failed to register token on-chain: {e}")

        return vote_token

    def verify_token(self, election_id: int, token: str) -> Optional[VoteToken]:
        vote_token = self.db.query(VoteToken).filter_by(election_id=election_id, token=token).first()
        if not vote_token or vote_token.used:
            return None
        
        # Also verify on-chain if blockchain is configured
        try:
            chain_service = VoterRegistryChainService()
            is_used_onchain = chain_service.is_token_used(election_id, token)
            if is_used_onchain:
                # Sync with on-chain state
                vote_token.used = True
                from datetime import datetime, timezone
                vote_token.used_at = datetime.now(timezone.utc)
                self.db.commit()
                return None
        except Exception as e:
            # Log error but continue with DB verification
            print(f"Warning: Failed to verify token on-chain: {e}")
        
        return vote_token

    def consume_token(self, election_id: int, token: str) -> VoteToken:
        vote_token = self.db.query(VoteToken).filter_by(election_id=election_id, token=token).first()
        if not vote_token:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Token not found")
        if vote_token.used:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Token already used")
        
        # Mark as used in database
        vote_token.used = True
        from datetime import datetime, timezone
        vote_token.used_at = datetime.now(timezone.utc)
        self.db.commit()
        self.db.refresh(vote_token)

        # Also mark as used on-chain if blockchain is configured
        try:
            chain_service = VoterRegistryChainService()
            chain_service.use_vote_token(election_id, token)
        except Exception as e:
            # Log error but don't fail the consumption
            print(f"Warning: Failed to mark token as used on-chain: {e}")
        
        return vote_token


