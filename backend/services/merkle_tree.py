from typing import List, Dict
import hashlib
from collections import deque

class MerkleTree:
    def __init__(self):
        self.leaves: List[str] = []
        self.levels: List[List[str]] = []
        self._build_tree()

    def _hash_pair(self, left: str, right: str) -> str:
        """Hash a pair of nodes."""
        return hashlib.sha256((left + right).encode()).hexdigest()

    def add_leaf(self, leaf: str) -> None:
        """Add a new leaf to the tree."""
        self.leaves.append(leaf)
        self._build_tree()

    def _build_tree(self) -> None:
        """Build the Merkle tree from the leaves."""
        if not self.leaves:
            self.levels = []
            return

        # Start with the leaves
        current_level = self.leaves.copy()
        self.levels = [current_level]

        # Build the tree level by level
        while len(current_level) > 1:
            next_level = []
            for i in range(0, len(current_level), 2):
                if i + 1 == len(current_level):
                    # If there's an odd number of nodes, duplicate the last one
                    next_level.append(self._hash_pair(current_level[i], current_level[i]))
                else:
                    next_level.append(self._hash_pair(current_level[i], current_level[i + 1]))
            current_level = next_level
            self.levels.append(current_level)

    def get_root(self) -> str:
        """Get the root of the Merkle tree."""
        if not self.levels:
            return ""
        return self.levels[-1][0]

    def get_proof(self, leaf: str) -> List[str]:
        """Get the Merkle proof for a leaf."""
        if leaf not in self.leaves:
            raise ValueError("Leaf not found in tree")

        proof = []
        index = self.leaves.index(leaf)
        
        for level in self.levels[:-1]:  # Exclude the root level
            if index % 2 == 0:
                # If the index is even, the sibling is to the right
                if index + 1 < len(level):
                    proof.append(level[index + 1])
                else:
                    # If there's no sibling, use the node itself
                    proof.append(level[index])
            else:
                # If the index is odd, the sibling is to the left
                proof.append(level[index - 1])
            index //= 2

        return proof

    def verify_proof(self, leaf: str, proof: List[str], root: str) -> bool:
        """Verify a Merkle proof."""
        current = leaf
        for sibling in proof:
            if int(current, 16) < int(sibling, 16):
                current = self._hash_pair(current, sibling)
            else:
                current = self._hash_pair(sibling, current)
        return current == root 