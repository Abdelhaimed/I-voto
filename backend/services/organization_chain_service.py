import os
from typing import Optional
from web3 import Web3


class OrganizationChainService:
    """
    Minimal Web3 client for OrganizationRegistry smart contract.

    Env vars required:
    - RPC_URL: HTTP RPC endpoint
    - ORG_REGISTRY_ADDRESS: Deployed OrganizationRegistry address
    - PRIVATE_KEY: Admin private key (must be contract admin)
    """

    # Minimal ABI with only functions used
    _MIN_ABI = [
        {
            "inputs": [
                {"internalType": "address", "name": "_orgAddress", "type": "address"},
                {"internalType": "uint256", "name": "_orgId", "type": "uint256"},
            ],
            "name": "registerOrganization",
            "outputs": [],
            "stateMutability": "nonpayable",
            "type": "function",
        },
        {
            "inputs": [
                {"internalType": "address", "name": "_orgAddress", "type": "address"}
            ],
            "name": "getOrgId",
            "outputs": [
                {"internalType": "uint256", "name": "", "type": "uint256"}
            ],
            "stateMutability": "view",
            "type": "function",
        },
    ]

    def __init__(self, rpc_url: Optional[str] = None, contract_address: Optional[str] = None, private_key: Optional[str] = None):
        self.rpc_url = rpc_url or os.getenv("RPC_URL")
        self.contract_address = contract_address or os.getenv("ORG_REGISTRY_ADDRESS")
        self.private_key = private_key or os.getenv("PRIVATE_KEY")

        if not self.rpc_url or not self.contract_address or not self.private_key:
            raise ValueError("RPC_URL, ORG_REGISTRY_ADDRESS, and PRIVATE_KEY must be set")

        self.w3 = Web3(Web3.HTTPProvider(self.rpc_url))
        if not self.w3.is_connected():
            raise ConnectionError("Failed to connect to RPC provider")

        self.account = self.w3.eth.account.from_key(self.private_key)
        self.contract = self.w3.eth.contract(address=Web3.to_checksum_address(self.contract_address), abi=self._MIN_ABI)

    def register_organization(self, org_address: str, org_id: int) -> str:
        """Register organization on-chain. Returns tx hash hex string."""
        checksum_addr = Web3.to_checksum_address(org_address)

        # Build transaction
        nonce = self.w3.eth.get_transaction_count(self.account.address)
        tx = self.contract.functions.registerOrganization(checksum_addr, int(org_id)).build_transaction({
            "from": self.account.address,
            "nonce": nonce,
            "gas": 200000,
            "gasPrice": self.w3.eth.gas_price,
        })

        # Sign and send
        signed_tx = self.w3.eth.account.sign_transaction(tx, self.account.key)
        tx_hash = self.w3.eth.send_raw_transaction(signed_tx.rawTransaction)
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        return receipt.transactionHash.hex()

    def get_org_id(self, org_address: str) -> int:
        checksum_addr = Web3.to_checksum_address(org_address)
        return int(self.contract.functions.getOrgId(checksum_addr).call())


