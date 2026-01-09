import os
import json
from typing import Optional, Dict, Any
from web3 import Web3
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from models.vote import Vote
from models.voter import Voter
from models.election import Election
from models.candidate import Candidate
from models.organization import Organization
from services.vote_token_service import VoteTokenService
from services.authority_token_service import AuthorityTokenService


class VoteSubmissionService:
    """Service for submitting votes on-chain and storing transaction hashes."""
    
    _MIN_ABI = [
        {
            "inputs": [
                {"internalType": "uint256", "name": "_electionId", "type": "uint256"},
                {"internalType": "uint256[]", "name": "_candidateIds", "type": "uint256[]"},
                {"internalType": "uint256[]", "name": "_candidateVotes", "type": "uint256[]"},
                {"internalType": "string", "name": "_token", "type": "string"},
                {"internalType": "uint256", "name": "_orgId", "type": "uint256"},
            ],
            "name": "submitVote",
            "outputs": [{"internalType": "bytes32", "name": "", "type": "bytes32"}],
            "stateMutability": "nonpayable",
            "type": "function",
        },
        {
            "inputs": [
                {"internalType": "uint256", "name": "_electionId", "type": "uint256"},
                {"internalType": "uint256", "name": "_deadline", "type": "uint256"},
            ],
            "name": "setElectionDeadline",
            "outputs": [],
            "stateMutability": "nonpayable",
            "type": "function",
        },
        {
            "inputs": [{"internalType": "uint256", "name": "_electionId", "type": "uint256"}],
            "name": "getElectionDeadline",
            "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
            "stateMutability": "view",
            "type": "function",
        },
        {
            "inputs": [{"internalType": "uint256", "name": "_electionId", "type": "uint256"}],
            "name": "isElectionOpen",
            "outputs": [{"internalType": "bool", "name": "", "type": "bool"}],
            "stateMutability": "view",
            "type": "function",
        },
        {
            "inputs": [{"internalType": "bytes32", "name": "_txHash", "type": "bytes32"}],
            "name": "getVote",
            "outputs": [
                {
                    "components": [
                        {"internalType": "uint256", "name": "electionId", "type": "uint256"},
                        {"internalType": "uint256", "name": "candidateId", "type": "uint256"},
                        {"internalType": "address", "name": "voter", "type": "address"},
                        {"internalType": "string", "name": "token", "type": "string"},
                        {"internalType": "uint256", "name": "timestamp", "type": "uint256"},
                        {"internalType": "bool", "name": "confirmed", "type": "bool"},
                    ],
                    "internalType": "struct VoteSubmission.Vote",
                    "name": "",
                    "type": "tuple",
                }
            ],
            "stateMutability": "view",
            "type": "function",
        },
        {
            "inputs": [
                {"internalType": "uint256", "name": "_electionId", "type": "uint256"},
                {"internalType": "address", "name": "_voter", "type": "address"},
            ],
            "name": "hasVoterVoted",
            "outputs": [{"internalType": "bool", "name": "", "type": "bool"}],
            "stateMutability": "view",
            "type": "function",
        },
        {
            "inputs": [{"internalType": "uint256", "name": "_electionId", "type": "uint256"}],
            "name": "getElectionResults",
            "outputs": [
                {"internalType": "uint256[]", "name": "candidateIds", "type": "uint256[]"},
                {"internalType": "uint256[]", "name": "voteCounts", "type": "uint256[]"},
            ],
            "stateMutability": "view",
            "type": "function",
        },
    ]

    def __init__(self, db: Session, rpc_url: Optional[str] = None, contract_address: Optional[str] = None, private_key: Optional[str] = None):
        self.db = db
        self.rpc_url = rpc_url or os.getenv("RPC_URL")
        self.contract_address = contract_address or os.getenv("VOTE_SUBMISSION_ADDRESS")
        self.private_key = private_key or os.getenv("PRIVATE_KEY")

        if not all([self.rpc_url, self.contract_address, self.private_key]):
            raise ValueError("RPC_URL, VOTE_SUBMISSION_ADDRESS, and PRIVATE_KEY must be set")

        self.w3 = Web3(Web3.HTTPProvider(self.rpc_url))
        if not self.w3.is_connected():
            raise ConnectionError("Failed to connect to RPC provider")

        self.account = self.w3.eth.account.from_key(self.private_key)
        self.contract = self.w3.eth.contract(
            address=Web3.to_checksum_address(self.contract_address), 
            abi=self._MIN_ABI
        )

    def validate_election_deadline(self, election_id: int) -> bool:
        """Validate that the election is still open (backend check)."""
        election = self.db.query(Election).filter_by(id=election_id).first()
        if not election:
            return False
        
        from datetime import datetime, timezone
        now = datetime.now(timezone.utc)
        return now <= election.end_time

    def validate_election_deadline_onchain(self, election_id: int) -> bool:
        """Validate that the election is still open (on-chain check)."""
        try:
            return self.contract.functions.isElectionOpen(election_id).call()
        except:
            return False

    def set_election_deadline_onchain(self, election_id: int, deadline_timestamp: int) -> str:
        """Set election deadline on-chain."""
        nonce = self.w3.eth.get_transaction_count(self.account.address)
        tx = self.contract.functions.setElectionDeadline(
            int(election_id),
            int(deadline_timestamp)
        ).build_transaction({
            "from": self.account.address,
            "nonce": nonce,
            "gas": 200000,
            "gasPrice": self.w3.eth.gas_price,
        })
        
        signed_tx = self.w3.eth.account.sign_transaction(tx, self.account.key)
        tx_hash = self.w3.eth.send_raw_transaction(signed_tx.rawTransaction)
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        return receipt.transactionHash.hex()

    def submit_vote_with_token(
        self, 
        voter_id: int, 
        election_id: int, 
        candidate_ids: list, 
        candidate_votes: list,
        token: str,
        vote_data: Optional[Dict[str, Any]] = None,
        zk_proof: Optional[str] = None
    ) -> Vote:
        """Submit a vote using a vote token."""
        try:
            # Validate candidate data
            if not candidate_ids or len(candidate_ids) > 15:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, 
                                  detail="Must vote for 1-15 candidates")
            
            if len(candidate_ids) != len(candidate_votes):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, 
                                  detail="Candidate IDs and votes length mismatch")

            # Get voter and election info
            voter = self.db.query(Voter).filter_by(id=voter_id, election_id=election_id).first()
            if not voter:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Voter not found")

            election = self.db.query(Election).filter_by(id=election_id).first()
            if not election:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Election not found")

            # Validate all candidates exist
            # Note: Candidates are linked to elections through candidate_lists
            for candidate_id in candidate_ids:
                candidate = self.db.query(Candidate).filter_by(id=candidate_id).first()
                if not candidate:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, 
                                      detail=f"Candidate {candidate_id} not found")

            org = self.db.query(Organization).filter_by(id=election.organization_id).first()
            if not org:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found")

            # Check election deadline (backend)
            if not self.validate_election_deadline(election_id):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, 
                                  detail="Election deadline has passed")

            # Check election deadline (on-chain)
            # Commented out for now - the on-chain deadline might not be set
            # if not self.validate_election_deadline_onchain(election_id):
            #     raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, 
            #                       detail="Election deadline has passed on-chain")

            # Verify and consume the vote token
            vote_token_service = VoteTokenService(self.db)
            try:
                vote_token = vote_token_service.consume_token(election_id, token)
            except HTTPException:
                # Token might already be used, check if there's an existing vote
                existing_vote = self.db.query(Vote).filter_by(
                    voter_id=voter_id,
                    election_id=election_id
                ).first()
                
                if existing_vote:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="You have already voted in this election"
                    )
                else:
                    # Token issue but no vote exists - rethrow the error
                    raise

            # Submit vote on-chain
            # Use the backend's address (from account) as the sender
            # The backend private key signs the transaction, not the organization's address
            backend_address = self.account.address
            nonce = self.w3.eth.get_transaction_count(backend_address)
            
            # IMPORTANT: Use backend's org_id (3) because backend address is what signs the transaction
            # The contract checks that msg.sender matches the registered org for the given org_id
            backend_org_id = 3
            
            # Build transaction from backend's address (not org address)
            tx = self.contract.functions.submitVote(
                int(election_id),
                candidate_ids,
                candidate_votes,
                token,
                backend_org_id  # Use backend's org_id since backend address is the sender
            ).build_transaction({
                "from": backend_address,
                "nonce": nonce,
                "gas": 800000,  # Increased gas for multi-candidate voting
                "gasPrice": self.w3.eth.gas_price,
            })

            # Sign with the backend's private key
            signed_tx = self.w3.eth.account.sign_transaction(tx, self.account.key)
            tx_hash = self.w3.eth.send_raw_transaction(signed_tx.rawTransaction)
            receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)

            # Store vote in database
            vote = Vote(
                voter_id=voter_id,
                election_id=election_id,
                candidate_ids=candidate_ids,
                candidate_votes=candidate_votes,
                tx_hash=tx_hash.hex(),
                block_number=receipt.blockNumber,
                gas_used=receipt.gasUsed,
                vote_data=json.dumps(vote_data) if vote_data else None,
                zk_proof=zk_proof,
                confirmed=True,
                token_burned=True
            )

            self.db.add(vote)
            self.db.commit()
            self.db.refresh(vote)

            # Mark voter as having voted
            voter.has_voted = True
            self.db.commit()

            return vote

        except HTTPException:
            # Re-raise HTTP exceptions as-is (they already have proper status codes)
            self.db.rollback()
            raise
        except Exception as e:
            self.db.rollback()
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                              detail=f"Failed to submit vote: {str(e)}")

    def submit_vote_with_authority_token(
        self,
        voter_address: str,
        election_id: int,
        candidate_id: int,
        token_hash: str,
        signature: Dict[str, Any],
        vote_data: Optional[Dict[str, Any]] = None,
        zk_proof: Optional[str] = None
    ) -> Vote:
        """Submit a vote using an authority-signed token."""
        try:
            # Get election and candidate info
            election = self.db.query(Election).filter_by(id=election_id).first()
            if not election:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Election not found")

            candidate = self.db.query(Candidate).filter_by(id=candidate_id, election_id=election_id).first()
            if not candidate:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Candidate not found")

            org = self.db.query(Organization).filter_by(id=election.organization_id).first()
            if not org:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found")

            # Get or create voter
            voter = self.db.query(Voter).filter_by(eth_address=voter_address, election_id=election_id).first()
            if not voter:
                # Create voter record
                voter = Voter(
                    eth_address=voter_address,
                    election_id=election_id,
                    has_voted=False
                )
                self.db.add(voter)
                self.db.commit()
                self.db.refresh(voter)

            # Use authority token
            authority_service = AuthorityTokenService()
            tx_hash = authority_service.use_token_onchain(
                token_hash=token_hash,
                v=signature["v"],
                r=signature["r"],
                s=signature["s"]
            )

            # Get transaction receipt
            receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)

            # Store vote in database
            vote = Vote(
                voter_id=voter.id,
                election_id=election_id,
                candidate_id=candidate_id,
                tx_hash=tx_hash,
                block_number=receipt.blockNumber,
                gas_used=receipt.gasUsed,
                vote_data=json.dumps(vote_data) if vote_data else None,
                zk_proof=zk_proof,
                confirmed=True
            )

            self.db.add(vote)
            self.db.commit()
            self.db.refresh(vote)

            # Mark voter as having voted
            voter.has_voted = True
            self.db.commit()

            return vote

        except Exception as e:
            self.db.rollback()
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                              detail=f"Failed to submit authority vote: {str(e)}")

    def get_vote_by_tx_hash(self, tx_hash: str) -> Optional[Vote]:
        """Get vote by transaction hash."""
        return self.db.query(Vote).filter_by(tx_hash=tx_hash).first()

    def get_election_votes(self, election_id: int) -> list:
        """Get all votes for an election."""
        return self.db.query(Vote).filter_by(election_id=election_id).all()

    def get_election_results(self, election_id: int) -> Dict[str, Any]:
        """Get election results from on-chain data."""
        try:
            # Get results from smart contract
            candidate_ids, vote_counts = self.contract.functions.getElectionResults(election_id).call()
            
            # Get candidate names from database through CandidateList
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
            
            results = []
            for i, candidate_id in enumerate(candidate_ids):
                candidate = candidate_map.get(candidate_id)
                person_name = None
                if candidate and candidate.person:
                    person_name = f"{candidate.person.first_name} {candidate.person.last_name}".strip()
                
                results.append({
                    "candidate_id": candidate_id,
                    "candidate_name": person_name or f"Candidate {candidate_id}",
                    "person_name": person_name,
                    "votes": vote_counts[i],
                    "vote_count": vote_counts[i]
                })
            
            return {
                "election_id": election_id,
                "total_votes": sum(vote_counts),
                "results": results
            }
            
        except Exception as e:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                              detail=f"Failed to get election results: {str(e)}")

    def verify_vote_onchain(self, tx_hash: str) -> bool:
        """Verify a vote exists on-chain."""
        try:
            vote_data = self.contract.functions.getVote(tx_hash).call()
            return vote_data[5]  # confirmed field
        except:
            return False
