from web3 import Web3
from typing import Dict, List
import json
from pathlib import Path

class Web3Submitter:
    def __init__(self, rpc_url: str, contract_address: str, private_key: str):
        self.w3 = Web3(Web3.HTTPProvider(rpc_url))
        self.contract_address = contract_address
        self.account = self.w3.eth.account.from_key(private_key)
        
        # Load contract ABI
        with open(Path("contracts/VoteVerifier.json")) as f:
            contract_json = json.load(f)
            self.contract_abi = contract_json["abi"]
        
        self.contract = self.w3.eth.contract(
            address=self.contract_address,
            abi=self.contract_abi
        )

    def submit_merkle_root(self, merkle_root: str, election_id: int) -> str:
        """Submit a new Merkle root to the blockchain."""
        nonce = self.w3.eth.get_transaction_count(self.account.address)
        
        # Build transaction
        tx = self.contract.functions.submitMerkleRoot(
            election_id,
            merkle_root
        ).build_transaction({
            'from': self.account.address,
            'nonce': nonce,
            'gas': 2000000,
            'gasPrice': self.w3.eth.gas_price
        })
        
        # Sign and send transaction
        signed_tx = self.w3.eth.account.sign_transaction(tx, self.account.key)
        tx_hash = self.w3.eth.send_raw_transaction(signed_tx.rawTransaction)
        
        # Wait for transaction receipt
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        return receipt.transactionHash.hex()

    def submit_proof(self, 
                    election_id: int,
                    proof: Dict,
                    public_inputs: List[str]) -> str:
        """Submit a zero-knowledge proof to the blockchain."""
        nonce = self.w3.eth.get_transaction_count(self.account.address)
        
        # Format proof for smart contract
        formatted_proof = [
            [int(proof["pi_a"][0]), int(proof["pi_a"][1])],
            [[int(x) for x in proof["pi_b"][0]], [int(x) for x in proof["pi_b"][1]]],
            [int(proof["pi_c"][0]), int(proof["pi_c"][1])]
        ]
        
        # Build transaction
        tx = self.contract.functions.verifyAndSubmitProof(
            election_id,
            formatted_proof,
            [int(x) for x in public_inputs]
        ).build_transaction({
            'from': self.account.address,
            'nonce': nonce,
            'gas': 2000000,
            'gasPrice': self.w3.eth.gas_price
        })
        
        # Sign and send transaction
        signed_tx = self.w3.eth.account.sign_transaction(tx, self.account.key)
        tx_hash = self.w3.eth.send_raw_transaction(signed_tx.rawTransaction)
        
        # Wait for transaction receipt
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        return receipt.transactionHash.hex()

    def get_merkle_root(self, election_id: int) -> str:
        """Get the current Merkle root for an election from the blockchain."""
        return self.contract.functions.getMerkleRoot(election_id).call()

    def verify_proof_on_chain(self,
                            election_id: int,
                            proof: Dict,
                            public_inputs: List[str]) -> bool:
        """Verify a proof on the blockchain."""
        formatted_proof = [
            [int(proof["pi_a"][0]), int(proof["pi_a"][1])],
            [[int(x) for x in proof["pi_b"][0]], [int(x) for x in proof["pi_b"][1]]],
            [int(proof["pi_c"][0]), int(proof["pi_c"][1])]
        ]
        
        return self.contract.functions.verifyProof(
            election_id,
            formatted_proof,
            [int(x) for x in public_inputs]
        ).call() 