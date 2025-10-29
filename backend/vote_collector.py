from typing import List, Dict
import hashlib
import json
from datetime import datetime
from .models.election import Vote, Ballot
from .services.merkle_tree import MerkleTree

class VoteCollector:
    def __init__(self):
        self.merkle_tree = MerkleTree()
        self.vote_hashes: Dict[str, str] = {}

    def hash_vote(self, vote: Vote, ballot: Ballot) -> str:
        """Hash a vote and its associated ballot data."""
        vote_data = {
            "vote_id": str(vote.id),
            "election_id": str(vote.election_id),
            "timestamp": vote.timestamp.isoformat(),
            "ballot_data": ballot.encrypted_data,
            "selected_candidates": ballot.selected_candidate_ids
        }
        
        # Create a deterministic JSON string
        vote_json = json.dumps(vote_data, sort_keys=True)
        return hashlib.sha256(vote_json.encode()).hexdigest()

    def add_vote(self, vote: Vote, ballot: Ballot) -> str:
        """Add a vote to the Merkle tree and return its hash."""
        vote_hash = self.hash_vote(vote, ballot)
        self.vote_hashes[str(vote.id)] = vote_hash
        self.merkle_tree.add_leaf(vote_hash)
        return vote_hash

    def get_proof(self, vote_id: str) -> List[str]:
        """Get the Merkle proof for a specific vote."""
        if vote_id not in self.vote_hashes:
            raise ValueError(f"Vote {vote_id} not found")
        return self.merkle_tree.get_proof(self.vote_hashes[vote_id])

    def get_root(self) -> str:
        """Get the current Merkle root."""
        return self.merkle_tree.get_root()

    def verify_vote(self, vote_id: str, proof: List[str]) -> bool:
        """Verify if a vote exists in the Merkle tree."""
        if vote_id not in self.vote_hashes:
            return False
        return self.merkle_tree.verify_proof(
            self.vote_hashes[vote_id],
            proof,
            self.get_root()
        ) 