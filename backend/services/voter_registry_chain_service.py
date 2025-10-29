import os
from typing import Optional
from web3 import Web3


class VoterRegistryChainService:
    """
    Web3 client for VoterRegistry smart contract.

    Env vars required:
    - RPC_URL: HTTP RPC endpoint
    - VOTER_REGISTRY_ADDRESS: Deployed VoterRegistry contract address
    - PRIVATE_KEY: Org admin private key (must be registered org)
    """

    _MIN_ABI = [
        {
            "inputs": [
                {"internalType": "uint256", "name": "_voterId", "type": "uint256"},
                {"internalType": "uint256", "name": "_electionId", "type": "uint256"},
                {"internalType": "string", "name": "_token", "type": "string"},
                {"internalType": "uint256", "name": "_orgId", "type": "uint256"},
            ],
            "name": "createVoteToken",
            "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
            "stateMutability": "nonpayable",
            "type": "function",
        },
        {
            "inputs": [
                {"internalType": "uint256", "name": "_electionId", "type": "uint256"},
                {"internalType": "string", "name": "_token", "type": "string"},
            ],
            "name": "useVoteToken",
            "outputs": [{"internalType": "bool", "name": "", "type": "bool"}],
            "stateMutability": "nonpayable",
            "type": "function",
        },
        {
            "inputs": [
                {"internalType": "uint256", "name": "_electionId", "type": "uint256"},
                {"internalType": "string", "name": "_token", "type": "string"},
            ],
            "name": "isTokenUsed",
            "outputs": [{"internalType": "bool", "name": "", "type": "bool"}],
            "stateMutability": "view",
            "type": "function",
        },
        {
            "inputs": [
                {"internalType": "uint256", "name": "_voterId", "type": "uint256"},
                {"internalType": "uint256", "name": "_electionId", "type": "uint256"},
            ],
            "name": "hasVoteToken",
            "outputs": [{"internalType": "bool", "name": "", "type": "bool"}],
            "stateMutability": "view",
            "type": "function",
        },
    ]

    def __init__(self, rpc_url: Optional[str] = None, contract_address: Optional[str] = None, private_key: Optional[str] = None):
        self.rpc_url = rpc_url or os.getenv("RPC_URL")
        self.contract_address = contract_address or os.getenv("VOTER_REGISTRY_ADDRESS")
        self.private_key = private_key or os.getenv("PRIVATE_KEY")

        if not self.rpc_url or not self.contract_address or not self.private_key:
            raise ValueError("RPC_URL, VOTER_REGISTRY_ADDRESS, and PRIVATE_KEY must be set")

        self.w3 = Web3(Web3.HTTPProvider(self.rpc_url))
        if not self.w3.is_connected():
            raise ConnectionError("Failed to connect to RPC provider")

        self.account = self.w3.eth.account.from_key(self.private_key)
        self.contract = self.w3.eth.contract(address=Web3.to_checksum_address(self.contract_address), abi=self._MIN_ABI)

    def create_vote_token(self, voter_id: int, election_id: int, token: str, org_id: int) -> str:
        """Create a vote token on-chain. Returns transaction hash."""
        nonce = self.w3.eth.get_transaction_count(self.account.address)
        tx = self.contract.functions.createVoteToken(
            int(voter_id), 
            int(election_id), 
            token, 
            int(org_id)
        ).build_transaction({
            "from": self.account.address,
            "nonce": nonce,
            "gas": 300000,
            "gasPrice": self.w3.eth.gas_price,
        })
        
        signed_tx = self.w3.eth.account.sign_transaction(tx, self.account.key)
        tx_hash = self.w3.eth.send_raw_transaction(signed_tx.rawTransaction)
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        return receipt.transactionHash.hex()

    def use_vote_token(self, election_id: int, token: str) -> str:
        """Use a vote token on-chain. Returns transaction hash."""
        nonce = self.w3.eth.get_transaction_count(self.account.address)
        tx = self.contract.functions.useVoteToken(
            int(election_id), 
            token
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

    def is_token_used(self, election_id: int, token: str) -> bool:
        """Check if a token is used on-chain."""
        return self.contract.functions.isTokenUsed(int(election_id), token).call()

    def has_vote_token(self, voter_id: int, election_id: int) -> bool:
        """Check if voter has a token for election on-chain."""
        return self.contract.functions.hasVoteToken(int(voter_id), int(election_id)).call()
