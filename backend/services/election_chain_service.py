import os
from typing import List, Optional
from web3 import Web3


class ElectionChainService:
    """
    Minimal Web3 client for ElectionRegistry smart contract.

    Env vars required:
    - RPC_URL: HTTP RPC endpoint
    - ELECTION_REGISTRY_ADDRESS: Deployed ElectionRegistry contract address
    - PRIVATE_KEY: Org admin private key (must be registered org)
    """

    _MIN_ABI = [
        {
            "inputs": [
                {"internalType": "uint256", "name": "_electionId", "type": "uint256"},
                {"internalType": "uint256", "name": "_startTime", "type": "uint256"},
                {"internalType": "uint256", "name": "_endTime", "type": "uint256"},
                {"internalType": "uint256", "name": "_orgId", "type": "uint256"},
                {"internalType": "address[]", "name": "_candidates", "type": "address[]"},
            ],
            "name": "registerElection",
            "outputs": [],
            "stateMutability": "nonpayable",
            "type": "function",
        },
        {
            "inputs": [
                {"internalType": "uint256", "name": "_electionId", "type": "uint256"},
                {"internalType": "uint256", "name": "_newStartTime", "type": "uint256"},
                {"internalType": "uint256", "name": "_newEndTime", "type": "uint256"},
                {"internalType": "address[]", "name": "_newCandidates", "type": "address[]"},
            ],
            "name": "updateElection",
            "outputs": [],
            "stateMutability": "nonpayable",
            "type": "function",
        },
    ]

    def __init__(self, rpc_url: Optional[str] = None, contract_address: Optional[str] = None, private_key: Optional[str] = None):
        self.rpc_url = rpc_url or os.getenv("RPC_URL")
        self.contract_address = contract_address or os.getenv("ELECTION_REGISTRY_ADDRESS")
        self.private_key = private_key or os.getenv("PRIVATE_KEY")

        if not self.rpc_url or not self.contract_address or not self.private_key:
            raise ValueError("RPC_URL, ELECTION_REGISTRY_ADDRESS, and PRIVATE_KEY must be set")

        self.w3 = Web3(Web3.HTTPProvider(self.rpc_url))
        if not self.w3.is_connected():
            raise ConnectionError("Failed to connect to RPC provider")

        self.account = self.w3.eth.account.from_key(self.private_key)
        self.contract = self.w3.eth.contract(address=Web3.to_checksum_address(self.contract_address), abi=self._MIN_ABI)

    def register_election(self, election_id: int, start_time: int, end_time: int, org_id: int, candidate_addresses: List[str]) -> str:
        checksum_candidates = [Web3.to_checksum_address(a) for a in candidate_addresses]
        nonce = self.w3.eth.get_transaction_count(self.account.address)
        tx = self.contract.functions.registerElection(int(election_id), int(start_time), int(end_time), int(org_id), checksum_candidates).build_transaction({
            "from": self.account.address,
            "nonce": nonce,
            "gas": 600000,
            "gasPrice": self.w3.eth.gas_price,
        })
        signed_tx = self.w3.eth.account.sign_transaction(tx, self.account.key)
        tx_hash = self.w3.eth.send_raw_transaction(signed_tx.rawTransaction)
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        return receipt.transactionHash.hex()

    def update_election(self, election_id: int, new_start_time: int, new_end_time: int, candidate_addresses: List[str]) -> str:
        """Update an election on-chain. Can only be called before the election starts."""
        checksum_candidates = [Web3.to_checksum_address(a) for a in candidate_addresses]
        nonce = self.w3.eth.get_transaction_count(self.account.address)
        tx = self.contract.functions.updateElection(
            int(election_id),
            int(new_start_time),
            int(new_end_time),
            checksum_candidates
        ).build_transaction({
            "from": self.account.address,
            "nonce": nonce,
            "gas": 600000,
            "gasPrice": self.w3.eth.gas_price,
        })
        signed_tx = self.w3.eth.account.sign_transaction(tx, self.account.key)
        tx_hash = self.w3.eth.send_raw_transaction(signed_tx.rawTransaction)
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        return receipt.transactionHash.hex()


