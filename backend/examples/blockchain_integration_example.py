#!/usr/bin/env python3
"""
Complete example of backend to smart contract connectivity.
This demonstrates the full flow from API request to blockchain transaction.
"""

import os
import json
import logging
from typing import Dict, List, Optional
from web3 import Web3
from web3.middleware import geth_poa_middleware

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BlockchainIntegrationExample:
    """
    Complete example showing backend to smart contract connectivity.
    """
    
    def __init__(self):
        # Configuration
        self.rpc_url = "http://127.0.0.1:7545"
        self.chain_id = 5777
        
        # Contract addresses (from your deployment)
        self.org_registry_address = "0x0f67CC173d698c755b07Df89138D4aC509614B7C"
        self.election_registry_address = "0xa2B5716F1D2887EAb5Ef349ce42182d0a3c788fb"
        
        # Private key (in production, use environment variables)
        self.private_key = "0x1234567890abcdef..."  # Replace with actual private key
        
        # Initialize Web3
        self.w3 = Web3(Web3.HTTPProvider(self.rpc_url))
        self.w3.middleware_onion.inject(geth_poa_middleware, layer=0)
        
        if not self.w3.is_connected():
            raise ConnectionError("Cannot connect to blockchain")
        
        # Setup account
        self.account = self.w3.eth.account.from_key(self.private_key)
        
        # Contract ABIs
        self.org_registry_abi = [
            {
                "inputs": [
                    {"internalType": "address", "name": "_orgAddress", "type": "address"},
                    {"internalType": "uint256", "name": "_orgId", "type": "uint256"}
                ],
                "name": "registerOrganization",
                "outputs": [],
                "stateMutability": "nonpayable",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "address", "name": "_orgAddress", "type": "address"}],
                "name": "getOrgId",
                "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
                "stateMutability": "view",
                "type": "function"
            }
        ]
        
        self.election_registry_abi = [
            {
                "inputs": [
                    {"internalType": "uint256", "name": "_electionId", "type": "uint256"},
                    {"internalType": "uint256", "name": "_startTime", "type": "uint256"},
                    {"internalType": "uint256", "name": "_endTime", "type": "uint256"},
                    {"internalType": "uint256", "name": "_orgId", "type": "uint256"},
                    {"internalType": "address[]", "name": "_candidates", "type": "address[]"}
                ],
                "name": "registerElection",
                "outputs": [],
                "stateMutability": "nonpayable",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "uint256", "name": "_electionId", "type": "uint256"}],
                "name": "getElectionCandidates",
                "outputs": [{"internalType": "address[]", "name": "", "type": "address[]"}],
                "stateMutability": "view",
                "type": "function"
            }
        ]
        
        # Create contract instances
        self.org_registry = self.w3.eth.contract(
            address=self.org_registry_address,
            abi=self.org_registry_abi
        )
        
        self.election_registry = self.w3.eth.contract(
            address=self.election_registry_address,
            abi=self.election_registry_abi
        )
    
    def get_network_info(self) -> Dict:
        """Get blockchain network information."""
        try:
            chain_id = self.w3.eth.chain_id
            block_number = self.w3.eth.block_number
            gas_price = self.w3.eth.gas_price
            accounts = self.w3.eth.accounts
            
            return {
                "chain_id": chain_id,
                "block_number": block_number,
                "gas_price": gas_price,
                "account_count": len(accounts),
                "connected": True
            }
        except Exception as e:
            logger.error(f"Error getting network info: {e}")
            return {"connected": False, "error": str(e)}
    
    def get_account_balance(self, address: str) -> float:
        """Get account balance in ETH."""
        try:
            balance_wei = self.w3.eth.get_balance(address)
            balance_eth = self.w3.from_wei(balance_wei, 'ether')
            return float(balance_eth)
        except Exception as e:
            logger.error(f"Error getting balance: {e}")
            return 0.0
    
    def register_organization(self, org_address: str, org_id: int) -> Dict:
        """
        Register an organization on the blockchain.
        
        Args:
            org_address: Ethereum address of the organization
            org_id: Unique ID for the organization
            
        Returns:
            Dict with transaction details
        """
        try:
            logger.info(f"Registering organization: {org_address} with ID: {org_id}")
            
            # Validate address
            if not self.w3.is_address(org_address):
                raise ValueError("Invalid Ethereum address")
            
            # Check if organization already exists
            existing_org_id = self.org_registry.functions.getOrgId(org_address).call()
            if existing_org_id != 0:
                return {
                    "success": False,
                    "error": "Organization already registered",
                    "org_id": existing_org_id
                }
            
            # Build transaction
            nonce = self.w3.eth.get_transaction_count(self.account.address)
            
            # Estimate gas
            gas_estimate = self.org_registry.functions.registerOrganization(
                org_address, org_id
            ).estimate_gas()
            
            # Build transaction
            tx = self.org_registry.functions.registerOrganization(
                org_address, org_id
            ).build_transaction({
                "from": self.account.address,
                "nonce": nonce,
                "gas": int(gas_estimate * 1.1),  # 10% buffer
                "gasPrice": self.w3.eth.gas_price,
            })
            
            # Sign transaction
            signed_tx = self.w3.eth.account.sign_transaction(tx, self.account.key)
            
            # Send transaction
            tx_hash = self.w3.eth.send_raw_transaction(signed_tx.rawTransaction)
            logger.info(f"Transaction sent: {tx_hash.hex()}")
            
            # Wait for confirmation
            receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
            
            if receipt.status == 1:
                logger.info("Organization registered successfully!")
                return {
                    "success": True,
                    "transaction_hash": receipt.transactionHash.hex(),
                    "block_number": receipt.blockNumber,
                    "gas_used": receipt.gasUsed,
                    "org_id": org_id
                }
            else:
                return {
                    "success": False,
                    "error": "Transaction failed",
                    "transaction_hash": receipt.transactionHash.hex()
                }
                
        except Exception as e:
            logger.error(f"Error registering organization: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def register_election(self, election_id: int, start_time: int, end_time: int, 
                         org_id: int, candidates: List[str]) -> Dict:
        """
        Register an election on the blockchain.
        
        Args:
            election_id: Unique ID for the election
            start_time: Unix timestamp for election start
            end_time: Unix timestamp for election end
            org_id: Organization ID
            candidates: List of candidate addresses
            
        Returns:
            Dict with transaction details
        """
        try:
            logger.info(f"Registering election: {election_id} for org: {org_id}")
            
            # Validate inputs
            if start_time >= end_time:
                raise ValueError("Start time must be before end time")
            
            if not candidates:
                raise ValueError("At least one candidate required")
            
            # Validate candidate addresses
            for candidate in candidates:
                if not self.w3.is_address(candidate):
                    raise ValueError(f"Invalid candidate address: {candidate}")
            
            # Build transaction
            nonce = self.w3.eth.get_transaction_count(self.account.address)
            
            # Estimate gas
            gas_estimate = self.election_registry.functions.registerElection(
                election_id, start_time, end_time, org_id, candidates
            ).estimate_gas()
            
            # Build transaction
            tx = self.election_registry.functions.registerElection(
                election_id, start_time, end_time, org_id, candidates
            ).build_transaction({
                "from": self.account.address,
                "nonce": nonce,
                "gas": int(gas_estimate * 1.1),  # 10% buffer
                "gasPrice": self.w3.eth.gas_price,
            })
            
            # Sign transaction
            signed_tx = self.w3.eth.account.sign_transaction(tx, self.account.key)
            
            # Send transaction
            tx_hash = self.w3.eth.send_raw_transaction(signed_tx.rawTransaction)
            logger.info(f"Transaction sent: {tx_hash.hex()}")
            
            # Wait for confirmation
            receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
            
            if receipt.status == 1:
                logger.info("Election registered successfully!")
                return {
                    "success": True,
                    "transaction_hash": receipt.transactionHash.hex(),
                    "block_number": receipt.blockNumber,
                    "gas_used": receipt.gasUsed,
                    "election_id": election_id
                }
            else:
                return {
                    "success": False,
                    "error": "Transaction failed",
                    "transaction_hash": receipt.transactionHash.hex()
                }
                
        except Exception as e:
            logger.error(f"Error registering election: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_election_candidates(self, election_id: int) -> Dict:
        """
        Get candidates for an election.
        
        Args:
            election_id: ID of the election
            
        Returns:
            Dict with candidates list
        """
        try:
            candidates = self.election_registry.functions.getElectionCandidates(
                election_id
            ).call()
            
            return {
                "success": True,
                "election_id": election_id,
                "candidates": candidates,
                "candidate_count": len(candidates)
            }
            
        except Exception as e:
            logger.error(f"Error getting election candidates: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_organization_id(self, org_address: str) -> Dict:
        """
        Get organization ID by address.
        
        Args:
            org_address: Organization address
            
        Returns:
            Dict with organization ID
        """
        try:
            org_id = self.org_registry.functions.getOrgId(org_address).call()
            
            return {
                "success": True,
                "org_address": org_address,
                "org_id": org_id
            }
            
        except Exception as e:
            logger.error(f"Error getting organization ID: {e}")
            return {
                "success": False,
                "error": str(e)
            }

def main():
    """Demonstrate the complete blockchain integration."""
    print("🔗 Blockchain Integration Example")
    print("=" * 50)
    
    try:
        # Initialize integration
        integration = BlockchainIntegrationExample()
        
        # Get network info
        print("\n📡 Network Information:")
        network_info = integration.get_network_info()
        for key, value in network_info.items():
            print(f"  {key}: {value}")
        
        # Get account balance
        balance = integration.get_account_balance(integration.account.address)
        print(f"\n💰 Account Balance: {balance} ETH")
        
        # Example: Register organization
        print("\n🏢 Registering Organization:")
        org_result = integration.register_organization(
            org_address="0x413b0E86761aeAafD48F3F43CB551681D0B70365",
            org_id=3
        )
        print(f"  Result: {json.dumps(org_result, indent=2)}")
        
        # Example: Register election
        print("\n🗳️ Registering Election:")
        election_result = integration.register_election(
            election_id=3,
            start_time=1758720000,  # Future timestamp
            end_time=1758806400,    # 24 hours later
            org_id=3,
            candidates=[
                "0xcd7d0FE9E20231Dfff8540c166a65CEaa724f176",
                "0x48b6d71eF16BA935014F047678b6b658F1ca5f67",
                "0x4fBe9EFcDD740ed53EC5c9a4cf9e380b24975DED"
            ]
        )
        print(f"  Result: {json.dumps(election_result, indent=2)}")
        
        # Example: Query election
        print("\n🔍 Querying Election:")
        candidates_result = integration.get_election_candidates(3)
        print(f"  Result: {json.dumps(candidates_result, indent=2)}")
        
        # Example: Query organization
        print("\n🏢 Querying Organization:")
        org_query_result = integration.get_organization_id(
            "0x413b0E86761aeAafD48F3F43CB551681D0B70365"
        )
        print(f"  Result: {json.dumps(org_query_result, indent=2)}")
        
        print("\n✅ Blockchain integration example completed!")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()

