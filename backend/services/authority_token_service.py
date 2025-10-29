import os
import secrets
from typing import Optional, Tuple
from web3 import Web3
from eth_account import Account
from eth_account.messages import encode_defunct
import hashlib


class AuthorityTokenService:
    """
    Service for managing authority-signed tokens with blind signatures.
    
    Env vars required:
    - RPC_URL: HTTP RPC endpoint
    - AUTHORITY_TOKEN_REGISTRY_ADDRESS: Deployed AuthorityTokenRegistry contract address
    - AUTHORITY_PRIVATE_KEY: Authority's private key for signing tokens
    - PRIVATE_KEY: Organization admin private key for contract calls
    """

    _MIN_ABI = [
        {
            "inputs": [
                {"internalType": "bytes32", "name": "_tokenHash", "type": "bytes32"},
                {"internalType": "address", "name": "_voter", "type": "address"},
                {"internalType": "uint256", "name": "_electionId", "type": "uint256"},
                {"internalType": "uint256", "name": "_orgId", "type": "uint256"},
            ],
            "name": "createToken",
            "outputs": [{"internalType": "bytes32", "name": "", "type": "bytes32"}],
            "stateMutability": "nonpayable",
            "type": "function",
        },
        {
            "inputs": [
                {"internalType": "bytes32", "name": "_tokenHash", "type": "bytes32"},
                {"internalType": "uint8", "name": "_v", "type": "uint8"},
                {"internalType": "bytes32", "name": "_r", "type": "bytes32"},
                {"internalType": "bytes32", "name": "_s", "type": "bytes32"},
            ],
            "name": "useToken",
            "outputs": [{"internalType": "bool", "name": "", "type": "bool"}],
            "stateMutability": "nonpayable",
            "type": "function",
        },
        {
            "inputs": [
                {"internalType": "bytes32", "name": "_tokenHash", "type": "bytes32"},
                {"internalType": "address", "name": "_voter", "type": "address"},
                {"internalType": "uint8", "name": "_v", "type": "uint8"},
                {"internalType": "bytes32", "name": "_r", "type": "bytes32"},
                {"internalType": "bytes32", "name": "_s", "type": "bytes32"},
            ],
            "name": "verifyTokenSignature",
            "outputs": [{"internalType": "bool", "name": "", "type": "bool"}],
            "stateMutability": "view",
            "type": "function",
        },
        {
            "inputs": [{"internalType": "bytes32", "name": "_tokenHash", "type": "bytes32"}],
            "name": "isTokenUsed",
            "outputs": [{"internalType": "bool", "name": "", "type": "bool"}],
            "stateMutability": "view",
            "type": "function",
        },
    ]

    def __init__(self, rpc_url: Optional[str] = None, contract_address: Optional[str] = None, 
                 private_key: Optional[str] = None, authority_private_key: Optional[str] = None):
        self.rpc_url = rpc_url or os.getenv("RPC_URL")
        self.contract_address = contract_address or os.getenv("AUTHORITY_TOKEN_REGISTRY_ADDRESS")
        self.private_key = private_key or os.getenv("PRIVATE_KEY")
        self.authority_private_key = authority_private_key or os.getenv("AUTHORITY_PRIVATE_KEY")

        if not all([self.rpc_url, self.contract_address, self.private_key, self.authority_private_key]):
            raise ValueError("RPC_URL, AUTHORITY_TOKEN_REGISTRY_ADDRESS, PRIVATE_KEY, and AUTHORITY_PRIVATE_KEY must be set")

        self.w3 = Web3(Web3.HTTPProvider(self.rpc_url))
        if not self.w3.is_connected():
            raise ConnectionError("Failed to connect to RPC provider")

        self.account = self.w3.eth.account.from_key(self.private_key)
        self.authority_account = Account.from_key(self.authority_private_key)
        self.contract = self.w3.eth.contract(
            address=Web3.to_checksum_address(self.contract_address), 
            abi=self._MIN_ABI
        )

    def generate_token(self) -> str:
        """Generate a random 32-byte token."""
        return secrets.token_bytes(32).hex()

    def sign_token(self, token: str, voter_address: str) -> Tuple[int, str, str]:
        """
        Sign a token for a specific voter address.
        Returns (v, r, s) signature components.
        """
        # Create message hash: keccak256(token + voter_address)
        message_hash = self.w3.keccak(
            self.w3.codec.encode(['bytes32', 'address'], 
                               [bytes.fromhex(token), Web3.to_checksum_address(voter_address)])
        )
        
        # Sign the message
        signed_message = self.authority_account.sign_message(encode_defunct(message_hash))
        
        return signed_message.v, signed_message.r.hex(), signed_message.s.hex()

    def create_token_onchain(self, token_hash: str, voter_address: str, election_id: int, org_id: int) -> str:
        """Create a token on-chain."""
        nonce = self.w3.eth.get_transaction_count(self.account.address)
        tx = self.contract.functions.createToken(
            bytes.fromhex(token_hash),
            Web3.to_checksum_address(voter_address),
            int(election_id),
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

    def use_token_onchain(self, token_hash: str, v: int, r: str, s: str) -> str:
        """Use a token on-chain."""
        nonce = self.w3.eth.get_transaction_count(self.account.address)
        tx = self.contract.functions.useToken(
            bytes.fromhex(token_hash),
            v,
            bytes.fromhex(r),
            bytes.fromhex(s)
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

    def verify_token_signature(self, token_hash: str, voter_address: str, v: int, r: str, s: str) -> bool:
        """Verify a token signature on-chain."""
        return self.contract.functions.verifyTokenSignature(
            bytes.fromhex(token_hash),
            Web3.to_checksum_address(voter_address),
            v,
            bytes.fromhex(r),
            bytes.fromhex(s)
        ).call()

    def is_token_used(self, token_hash: str) -> bool:
        """Check if a token is used on-chain."""
        return self.contract.functions.isTokenUsed(bytes.fromhex(token_hash)).call()

    def create_and_sign_token(self, voter_address: str, election_id: int, org_id: int) -> dict:
        """
        Create a token, sign it, and register on-chain.
        Returns token data with signature.
        """
        # Generate token
        token = self.generate_token()
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        
        # Sign token
        v, r, s = self.sign_token(token_hash, voter_address)
        
        # Register on-chain
        tx_hash = self.create_token_onchain(token_hash, voter_address, election_id, org_id)
        
        return {
            "token": token,
            "token_hash": token_hash,
            "signature": {
                "v": v,
                "r": r,
                "s": s
            },
            "voter_address": voter_address,
            "election_id": election_id,
            "tx_hash": tx_hash
        }
