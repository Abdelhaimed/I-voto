from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from models.vote_token import VoteToken
from models.voter import Voter
from models.organization import Organization
from services.vote_token_service import VoteTokenService
from services.voter_registry_chain_service import VoterRegistryChainService
from typing import Optional, Dict, Any


class HybridVoteTokenService:
    """
    Hybrid service that combines database and blockchain operations for vote tokens.
    Provides fallback mechanisms and synchronization between on-chain and off-chain data.
    """
    
    def __init__(self, db: Session):
        self.db = db
        self.db_service = VoteTokenService(db)
        self.chain_service = None
        
        # Initialize chain service if blockchain is configured
        try:
            self.chain_service = VoterRegistryChainService()
        except Exception as e:
            print(f"Warning: Blockchain not configured: {e}")
    
    def issue_token_hybrid(self, voter_id: int, election_id: int) -> Dict[str, Any]:
        """
        Issue a vote token with both database and blockchain registration.
        Returns comprehensive status information.
        """
        result = {
            "db_success": False,
            "chain_success": False,
            "token": None,
            "db_token_id": None,
            "chain_tx_hash": None,
            "errors": []
        }
        
        # Step 1: Create token in database
        try:
            db_token = self.db_service.issue_token(voter_id, election_id)
            result["db_success"] = True
            result["token"] = db_token.token
            result["db_token_id"] = db_token.id
        except Exception as e:
            result["errors"].append(f"Database error: {str(e)}")
            return result
        
        # Step 2: Register on blockchain if available
        if self.chain_service:
            try:
                # Get organization ID for the election
                from models.election import Election
                election = self.db.query(Election).filter_by(id=election_id).first()
                if election:
                    org = self.db.query(Organization).filter_by(id=election.organization_id).first()
                    if org:
                        tx_hash = self.chain_service.create_vote_token(
                            voter_id=voter_id,
                            election_id=election_id,
                            token=db_token.token,
                            org_id=org.id
                        )
                        result["chain_success"] = True
                        result["chain_tx_hash"] = tx_hash
                    else:
                        result["errors"].append("Organization not found")
                else:
                    result["errors"].append("Election not found")
            except Exception as e:
                result["errors"].append(f"Blockchain error: {str(e)}")
        
        return result
    
    def verify_token_hybrid(self, election_id: int, token: str) -> Dict[str, Any]:
        """
        Verify a token against both database and blockchain.
        Returns comprehensive verification status.
        """
        result = {
            "db_valid": False,
            "chain_valid": False,
            "db_used": False,
            "chain_used": False,
            "token_data": None,
            "errors": []
        }
        
        # Step 1: Check database
        try:
            db_token = self.db_service.verify_token(election_id, token)
            if db_token:
                result["db_valid"] = True
                result["db_used"] = db_token.used
                result["token_data"] = {
                    "id": db_token.id,
                    "voter_id": db_token.voter_id,
                    "election_id": db_token.election_id,
                    "used": db_token.used,
                    "created_at": db_token.created_at,
                    "used_at": db_token.used_at
                }
            else:
                result["db_valid"] = False
        except Exception as e:
            result["errors"].append(f"Database error: {str(e)}")
        
        # Step 2: Check blockchain if available
        if self.chain_service:
            try:
                chain_used = self.chain_service.is_token_used(election_id, token)
                result["chain_valid"] = True
                result["chain_used"] = chain_used
                
                # Sync if there's a mismatch
                if result["db_valid"] and result["db_used"] != chain_used:
                    if chain_used and not result["db_used"]:
                        # Token used on-chain but not in DB - sync DB
                        db_token = self.db.query(VoteToken).filter_by(
                            election_id=election_id, token=token
                        ).first()
                        if db_token:
                            db_token.used = True
                            from datetime import datetime, timezone
                            db_token.used_at = datetime.now(timezone.utc)
                            self.db.commit()
                            result["db_used"] = True
                            result["errors"].append("Synced DB with blockchain state")
            except Exception as e:
                result["errors"].append(f"Blockchain error: {str(e)}")
        
        return result
    
    def consume_token_hybrid(self, election_id: int, token: str) -> Dict[str, Any]:
        """
        Consume a token in both database and blockchain.
        Returns comprehensive consumption status.
        """
        result = {
            "db_success": False,
            "chain_success": False,
            "token_data": None,
            "chain_tx_hash": None,
            "errors": []
        }
        
        # Step 1: Consume in database
        try:
            db_token = self.db_service.consume_token(election_id, token)
            result["db_success"] = True
            result["token_data"] = {
                "id": db_token.id,
                "voter_id": db_token.voter_id,
                "election_id": db_token.election_id,
                "used": db_token.used,
                "used_at": db_token.used_at
            }
        except Exception as e:
            result["errors"].append(f"Database error: {str(e)}")
            return result
        
        # Step 2: Consume on blockchain if available
        if self.chain_service:
            try:
                tx_hash = self.chain_service.use_vote_token(election_id, token)
                result["chain_success"] = True
                result["chain_tx_hash"] = tx_hash
            except Exception as e:
                result["errors"].append(f"Blockchain error: {str(e)}")
        
        return result
    
    def sync_token_status(self, election_id: int, token: str) -> Dict[str, Any]:
        """
        Synchronize token status between database and blockchain.
        """
        result = {
            "synced": False,
            "db_state": None,
            "chain_state": None,
            "action_taken": None,
            "errors": []
        }
        
        # Get database state
        try:
            db_token = self.db.query(VoteToken).filter_by(
                election_id=election_id, token=token
            ).first()
            result["db_state"] = {
                "exists": db_token is not None,
                "used": db_token.used if db_token else None
            }
        except Exception as e:
            result["errors"].append(f"Database error: {str(e)}")
            return result
        
        # Get blockchain state
        if self.chain_service:
            try:
                chain_used = self.chain_service.is_token_used(election_id, token)
                result["chain_state"] = {"used": chain_used}
                
                # Sync if needed
                if db_token and db_token.used != chain_used:
                    if chain_used and not db_token.used:
                        # Blockchain says used, DB says not - sync DB
                        db_token.used = True
                        from datetime import datetime, timezone
                        db_token.used_at = datetime.now(timezone.utc)
                        self.db.commit()
                        result["action_taken"] = "Synced DB to blockchain state"
                        result["synced"] = True
                    elif not chain_used and db_token.used:
                        # DB says used, blockchain says not - log warning
                        result["action_taken"] = "Warning: DB and blockchain states differ"
                        result["errors"].append("DB shows token used but blockchain shows unused")
                else:
                    result["synced"] = True
            except Exception as e:
                result["errors"].append(f"Blockchain error: {str(e)}")
        
        return result
