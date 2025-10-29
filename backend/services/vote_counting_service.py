from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timezone
import logging
from web3 import Web3
import os
from models.election import Election
from models.candidate import Candidate
from models.vote import Vote
from services.vote_submission_service import VoteSubmissionService

class VoteCountingService:
    """
    Service for counting votes and establishing election results.
    Handles both off-chain aggregation and on-chain verification.
    """
    
    def __init__(self, db: Session):
        self.db = db
        self.vote_submission_service = VoteSubmissionService(db)
        
        # Initialize Web3 connection for on-chain verification
        self.rpc_url = os.getenv("RPC_URL", "http://127.0.0.1:7545")
        self.vote_submission_address = os.getenv("VOTE_SUBMISSION_ADDRESS")
        self.private_key = os.getenv("PRIVATE_KEY")
        
        if self.vote_submission_address and self.private_key:
            try:
                self.w3 = Web3(Web3.HTTPProvider(self.rpc_url))
                if self.w3.is_connected():
                    self.account = self.w3.eth.account.from_key(self.private_key)
                    self._setup_contract()
                else:
                    logging.warning("Cannot connect to blockchain for vote verification")
                    self.w3 = None
            except Exception as e:
                logging.warning(f"Failed to initialize blockchain connection: {e}")
                self.w3 = None
        else:
            self.w3 = None
    
    def _setup_contract(self):
        """Setup the VoteSubmission contract for on-chain verification."""
        if not self.w3:
            return
            
        # Minimal ABI for vote counting functions
        vote_submission_abi = [
            {
                "inputs": [{"internalType": "uint256", "name": "_electionId", "type": "uint256"}],
                "name": "getElectionResults",
                "outputs": [
                    {"internalType": "uint256[]", "name": "candidateIds", "type": "uint256[]"},
                    {"internalType": "uint256[]", "name": "voteCounts", "type": "uint256[]"}
                ],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "uint256", "name": "_electionId", "type": "uint256"}],
                "name": "getElectionVotes",
                "outputs": [{"internalType": "bytes32[]", "name": "", "type": "bytes32[]"}],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "bytes32", "name": "_txHash", "type": "bytes32"}],
                "name": "getVote",
                "outputs": [
                    {"internalType": "uint256", "name": "electionId", "type": "uint256"},
                    {"internalType": "uint256[]", "name": "candidateIds", "type": "uint256[]"},
                    {"internalType": "uint256[]", "name": "candidateVotes", "type": "uint256[]"},
                    {"internalType": "address", "name": "voter", "type": "address"},
                    {"internalType": "string", "name": "token", "type": "string"},
                    {"internalType": "uint256", "name": "timestamp", "type": "uint256"},
                    {"internalType": "bool", "name": "confirmed", "type": "bool"},
                    {"internalType": "bool", "name": "tokenBurned", "type": "bool"}
                ],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "uint256", "name": "_electionId", "type": "uint256"}],
                "name": "isElectionOpen",
                "outputs": [{"internalType": "bool", "name": "", "type": "bool"}],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "uint256", "name": "_electionId", "type": "uint256"}],
                "name": "getElectionDeadline",
                "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
                "stateMutability": "view",
                "type": "function"
            }
        ]
        
        try:
            self.contract = self.w3.eth.contract(
                address=Web3.to_checksum_address(self.vote_submission_address),
                abi=vote_submission_abi
            )
        except Exception as e:
            logging.error(f"Failed to setup contract: {e}")
            self.contract = None
    
    def is_election_finished(self, election_id: int) -> bool:
        """Check if election has passed its deadline."""
        try:
            election = self.db.query(Election).filter_by(id=election_id).first()
            if not election:
                return False
            
            # Check database deadline
            if election.end_time and election.end_time <= datetime.now(timezone.utc):
                return True
            
            # Check on-chain deadline if available
            if self.contract:
                try:
                    is_open = self.contract.functions.isElectionOpen(election_id).call()
                    return not is_open
                except Exception as e:
                    logging.warning(f"Failed to check on-chain election status: {e}")
            
            return False
        except Exception as e:
            logging.error(f"Error checking election status: {e}")
            return False
    
    def count_votes_offchain(self, election_id: int) -> Dict[str, Any]:
        """
        Count votes from database and return aggregated results.
        This is the primary counting mechanism for off-chain storage.
        """
        try:
            # Get election details
            election = self.db.query(Election).filter_by(id=election_id).first()
            if not election:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, 
                                  detail="Election not found")
            
            # Get all votes for this election
            votes = self.db.query(Vote).filter_by(election_id=election_id).all()
            
            # Get all candidates for this election through CandidateList
            from models.candidate_list import CandidateList
            from sqlalchemy import select
            from models.candidate import candidate_list_candidates
            
            candidate_lists = self.db.query(CandidateList).filter_by(election_id=election_id).all()
            candidate_ids_set = set()
            for cl in candidate_lists:
                assoc_query = select(candidate_list_candidates).where(
                    candidate_list_candidates.c.candidate_list_id == cl.id
                )
                associations = self.db.execute(assoc_query).all()
                for assoc in associations:
                    candidate_ids_set.add(assoc.candidate_id)
            
            # Get all candidates
            if candidate_ids_set:
                candidates = self.db.query(Candidate).filter(Candidate.id.in_(list(candidate_ids_set))).all()
            else:
                candidates = []
            
            candidate_map = {c.id: c for c in candidates}
            
            # Initialize vote counts
            vote_counts = {}
            total_votes = 0
            vote_details = []
            
            # Count votes from JSON arrays
            for vote in votes:
                if vote.candidate_ids and vote.candidate_votes:
                    # candidate_ids and candidate_votes are JSON arrays
                    candidate_ids_list = vote.candidate_ids if isinstance(vote.candidate_ids, list) else []
                    candidate_votes_list = vote.candidate_votes if isinstance(vote.candidate_votes, list) else []
                    
                    # Make sure arrays match in length
                    min_len = min(len(candidate_ids_list), len(candidate_votes_list))
                    
                    for i in range(min_len):
                        candidate_id = candidate_ids_list[i]
                        vote_weight = int(candidate_votes_list[i]) if candidate_votes_list[i] else 1
                        
                        if candidate_id not in vote_counts:
                            vote_counts[candidate_id] = 0
                        
                        vote_counts[candidate_id] += vote_weight
                        total_votes += vote_weight
                    
                    vote_details.append({
                        "vote_id": vote.id,
                        "candidate_ids": candidate_ids_list[:min_len],
                        "candidate_votes": candidate_votes_list[:min_len],
                        "voter_id": vote.voter_id,
                        "timestamp": vote.created_at.isoformat() if vote.created_at else None,
                        "tx_hash": vote.tx_hash
                    })
            
            # Prepare results
            results = []
            for candidate_id, count in vote_counts.items():
                candidate = candidate_map.get(candidate_id)
                # Get person name from candidate
                person_name = None
                if candidate and candidate.person:
                    person_name = f"{candidate.person.first_name} {candidate.person.last_name}".strip()
                
                results.append({
                    "candidate_id": candidate_id,
                    "candidate_name": person_name or f"Candidate {candidate_id}",
                    "person_name": person_name,
                    "candidate_address": candidate.onchain_address if candidate else None,
                    "votes": count,
                    "vote_count": count,
                    "percentage": round((count / total_votes * 100) if total_votes > 0 else 0, 2)
                })
            
            # Sort by vote count (descending)
            results.sort(key=lambda x: x["votes"], reverse=True)
            
            return {
                "election_id": election_id,
                "election_title": election.title,
                "total_votes": total_votes,
                "total_voters": len(votes),
                "results": results,
                "vote_details": vote_details,
                "counted_at": datetime.now(timezone.utc).isoformat(),
                "election_end_time": election.end_time.isoformat() if election.end_time else None
            }
            
        except Exception as e:
            logging.error(f"Error counting votes off-chain: {e}")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                              detail=f"Failed to count votes: {str(e)}")
    
    def verify_votes_onchain(self, election_id: int) -> Dict[str, Any]:
        """
        Verify vote counts against on-chain data.
        This ensures the off-chain counts match the blockchain records.
        """
        if not self.contract:
            return {
                "verified": False,
                "error": "Blockchain verification not available",
                "onchain_results": None,
                "verification_details": None
            }
        
        try:
            # Get on-chain results
            candidate_ids, vote_counts = self.contract.functions.getElectionResults(election_id).call()
            
            # Get all vote hashes for this election
            vote_hashes = self.contract.functions.getElectionVotes(election_id).call()
            
            # Verify individual votes
            verification_details = []
            for vote_hash in vote_hashes:
                try:
                    vote_data = self.contract.functions.getVote(vote_hash).call()
                    verification_details.append({
                        "tx_hash": vote_hash.hex(),
                        "election_id": vote_data[0],
                        "candidate_ids": vote_data[1],
                        "candidate_votes": vote_data[2],
                        "voter": vote_data[3],
                        "token": vote_data[4],
                        "timestamp": vote_data[5],
                        "confirmed": vote_data[6],
                        "token_burned": vote_data[7]
                    })
                except Exception as e:
                    logging.warning(f"Failed to get vote details for {vote_hash.hex()}: {e}")
            
            # Prepare on-chain results
            onchain_results = []
            for i, candidate_id in enumerate(candidate_ids):
                onchain_results.append({
                    "candidate_id": candidate_id,
                    "votes": vote_counts[i]
                })
            
            return {
                "verified": True,
                "onchain_results": onchain_results,
                "total_onchain_votes": sum(vote_counts),
                "total_onchain_voters": len(vote_hashes),
                "verification_details": verification_details,
                "verification_timestamp": datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            logging.error(f"Error verifying votes on-chain: {e}")
            return {
                "verified": False,
                "error": str(e),
                "onchain_results": None,
                "verification_details": None
            }
    
    def get_election_results_with_verification(self, election_id: int) -> Dict[str, Any]:
        """
        Get election results with both off-chain counting and on-chain verification.
        This is the main function for establishing final results.
        """
        try:
            # Check if election is finished
            if not self.is_election_finished(election_id):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                  detail="Election is still ongoing. Results cannot be calculated until after the deadline.")
            
            # Count votes off-chain
            offchain_results = self.count_votes_offchain(election_id)
            
            # Verify on-chain
            onchain_verification = self.verify_votes_onchain(election_id)
            
            # Compare results if both are available
            verification_status = "not_available"
            if onchain_verification["verified"]:
                offchain_total = offchain_results["total_votes"]
                onchain_total = onchain_verification["total_onchain_votes"]
                
                if offchain_total == onchain_total:
                    verification_status = "verified"
                else:
                    verification_status = "mismatch"
            
            # Determine winner
            winner = None
            if offchain_results["results"]:
                winner = offchain_results["results"][0]  # First result (highest votes)
            
            return {
                "election_id": election_id,
                "election_title": offchain_results["election_title"],
                "election_end_time": offchain_results["election_end_time"],
                "results": offchain_results["results"],
                "total_votes": offchain_results["total_votes"],
                "total_voters": offchain_results["total_voters"],
                "winner": winner,
                "verification_status": verification_status,
                "onchain_verification": onchain_verification,
                "counted_at": offchain_results["counted_at"],
                "finalized": True
            }
            
        except HTTPException:
            raise
        except Exception as e:
            logging.error(f"Error getting election results with verification: {e}")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                              detail=f"Failed to get election results: {str(e)}")
    
    def get_candidate_vote_count(self, election_id: int, candidate_id: int) -> Dict[str, Any]:
        """Get vote count for a specific candidate."""
        try:
            # Get all votes for this election
            votes = self.db.query(Vote).filter_by(election_id=election_id).all()
            
            # Count votes for this candidate from JSON arrays
            total_votes = 0
            for vote in votes:
                if vote.candidate_ids and vote.candidate_votes:
                    candidate_ids_list = vote.candidate_ids if isinstance(vote.candidate_ids, list) else []
                    candidate_votes_list = vote.candidate_votes if isinstance(vote.candidate_votes, list) else []
                    
                    if candidate_id in candidate_ids_list:
                        idx = candidate_ids_list.index(candidate_id)
                        if idx < len(candidate_votes_list):
                            total_votes += int(candidate_votes_list[idx]) if candidate_votes_list[idx] else 1
            
            # Get candidate details
            candidate = self.db.query(Candidate).filter_by(id=candidate_id).first()
            
            if not candidate:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                  detail="Candidate not found")
            
            # Verify on-chain if available
            onchain_count = None
            if self.contract:
                try:
                    onchain_count = self.contract.functions.getCandidateVoteCount(
                        election_id, candidate_id
                    ).call()
                except Exception as e:
                    logging.warning(f"Failed to get on-chain vote count: {e}")
            
            person_name = None
            if candidate and candidate.person:
                person_name = f"{candidate.person.first_name} {candidate.person.last_name}".strip()
            
            return {
                "election_id": election_id,
                "candidate_id": candidate_id,
                "candidate_name": person_name or f"Candidate {candidate_id}",
                "person_name": person_name,
                "candidate_address": candidate.onchain_address,
                "offchain_votes": total_votes,
                "onchain_votes": onchain_count,
                "verified": onchain_count is not None and onchain_count == total_votes,
                "counted_at": datetime.now(timezone.utc).isoformat()
            }
            
        except HTTPException:
            raise
        except Exception as e:
            logging.error(f"Error getting candidate vote count: {e}")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                              detail=f"Failed to get candidate vote count: {str(e)}")
    
    def recalculate_election_results(self, election_id: int) -> Dict[str, Any]:
        """
        Recalculate election results from scratch.
        Useful for auditing or when results need to be refreshed.
        """
        try:
            # Clear any existing results (if you have a results table)
            # For now, we'll just recalculate from votes
            
            # Get fresh results
            results = self.get_election_results_with_verification(election_id)
            
            # Add recalculation metadata
            results["recalculated"] = True
            results["recalculated_at"] = datetime.now(timezone.utc).isoformat()
            
            return results
            
        except Exception as e:
            logging.error(f"Error recalculating election results: {e}")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                              detail=f"Failed to recalculate results: {str(e)}")
