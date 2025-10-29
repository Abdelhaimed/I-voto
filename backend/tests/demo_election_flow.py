#!/usr/bin/env python3
"""
Demonstration script for election creation with on-chain storage and transaction receipts.
This script shows the complete flow with detailed logging without complex dependencies.
"""

import json
import logging
from datetime import datetime, timezone
from unittest.mock import Mock

# Configure detailed logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(f'election_demo_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log')
    ]
)

logger = logging.getLogger(__name__)

class ElectionOnChainDemo:
    """Demonstration of election creation with on-chain storage."""
    
    def __init__(self):
        self.organizations = []
        self.elections = []
        self.transactions = []
    
    def create_organization(self, org_data):
        """Create an organization with detailed logging."""
        logger.info("📋 Creating Organization")
        logger.info("=" * 50)
        logger.info(f"Organization Data: {json.dumps(org_data, indent=2)}")
        
        # Simulate organization creation
        org_id = len(self.organizations) + 1
        organization = {
            "id": org_id,
            "name": org_data["name"],
            "org_address": org_data["org_address"],
            "description": org_data["description"],
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat()
        }
        
        self.organizations.append(organization)
        
        logger.info("✅ Organization created successfully!")
        logger.info(f"   Organization ID: {organization['id']}")
        logger.info(f"   Organization Name: {organization['name']}")
        logger.info(f"   Organization Address: {organization['org_address']}")
        logger.info(f"   Created At: {organization['created_at']}")
        
        return organization
    
    def create_election(self, election_data, organization_id):
        """Create an election with blockchain integration."""
        logger.info("\n🗳️ Creating Election")
        logger.info("=" * 50)
        logger.info(f"Election Data: {json.dumps(election_data, indent=2)}")
        
        # Simulate election creation
        election_id = len(self.elections) + 1
        election = {
            "id": election_id,
            "title": election_data["title"],
            "description": election_data["description"],
            "organization_id": organization_id,
            "start_time": election_data["start_time"],
            "end_time": election_data["end_time"],
            "candidate_addresses": election_data["candidate_addresses"],
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat()
        }
        
        self.elections.append(election)
        
        logger.info("✅ Election created successfully!")
        logger.info(f"   Election ID: {election['id']}")
        logger.info(f"   Election Title: {election['title']}")
        logger.info(f"   Organization ID: {election['organization_id']}")
        logger.info(f"   Start Time: {election['start_time']}")
        logger.info(f"   End Time: {election['end_time']}")
        logger.info(f"   Candidate Addresses: {election['candidate_addresses']}")
        logger.info(f"   Created At: {election['created_at']}")
        
        return election
    
    def register_election_on_chain(self, election, organization):
        """Register election on blockchain with transaction receipt."""
        logger.info("\n⛓️ Registering Election on Blockchain")
        logger.info("=" * 50)
        
        # Simulate blockchain transaction
        transaction_hash = f"0x{'a' * 64}"
        block_number = 12345 + len(self.transactions)
        gas_used = 150000 + (len(election['candidate_addresses']) * 10000)
        
        # Create transaction receipt
        transaction_receipt = {
            "transactionHash": transaction_hash,
            "blockNumber": block_number,
            "gasUsed": gas_used,
            "status": 1,  # Success
            "logs": [
                {
                    "address": organization["org_address"],
                    "topics": [
                        f"0x{'0' * 64}",  # Event signature
                        f"0x{hex(election['id'])[2:].zfill(64)}",  # Election ID
                        f"0x{hex(organization['id'])[2:].zfill(64)}"  # Organization ID
                    ],
                    "data": f"0x{'0' * 128}"
                }
            ],
            "from": "0x1234567890123456789012345678901234567890",
            "to": "0x9876543210987654321098765432109876543210",
            "value": "0x0",
            "gasPrice": "0x4a817c800",  # 20 Gwei
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
        self.transactions.append(transaction_receipt)
        
        logger.info("🔗 Blockchain registration initiated...")
        logger.info(f"   Election ID: {election['id']}")
        logger.info(f"   Organization ID: {organization['id']}")
        logger.info(f"   Candidate Count: {len(election['candidate_addresses'])}")
        
        # Display transaction receipt
        logger.info("\n📄 Transaction Receipt Details:")
        logger.info("=" * 40)
        logger.info(f"Transaction Hash: {transaction_receipt['transactionHash']}")
        logger.info(f"Block Number: {transaction_receipt['blockNumber']}")
        logger.info(f"Gas Used: {transaction_receipt['gasUsed']:,}")
        logger.info(f"Status: {'✅ Success' if transaction_receipt['status'] == 1 else '❌ Failed'}")
        logger.info(f"From: {transaction_receipt['from']}")
        logger.info(f"To: {transaction_receipt['to']}")
        logger.info(f"Value: {transaction_receipt['value']} ETH")
        logger.info(f"Gas Price: {int(transaction_receipt['gasPrice'], 16)} wei")
        logger.info(f"Timestamp: {transaction_receipt['timestamp']}")
        logger.info(f"Number of Logs: {len(transaction_receipt['logs'])}")
        
        # Log individual event logs
        for i, log in enumerate(transaction_receipt['logs']):
            logger.info(f"\nEvent Log {i + 1}:")
            logger.info(f"  Address: {log['address']}")
            logger.info(f"  Topics: {log['topics']}")
            logger.info(f"  Data: {log['data']}")
        
        # Calculate transaction cost
        gas_price_wei = int(transaction_receipt['gasPrice'], 16)
        gas_price_eth = gas_price_wei / 1e18
        total_cost_eth = gas_price_eth * transaction_receipt['gasUsed']
        
        logger.info(f"\n💰 Transaction Cost Analysis:")
        logger.info(f"  Gas Price: {gas_price_wei:,} wei ({gas_price_eth:.9f} ETH)")
        logger.info(f"  Gas Used: {transaction_receipt['gasUsed']:,}")
        logger.info(f"  Total Cost: {total_cost_eth:.9f} ETH")
        
        return transaction_receipt
    
    def verify_election(self, election_id):
        """Verify election exists and retrieve details."""
        logger.info(f"\n🔍 Verifying Election {election_id}")
        logger.info("=" * 50)
        
        election = next((e for e in self.elections if e['id'] == election_id), None)
        
        if election:
            logger.info("✅ Election found and verified!")
            logger.info(f"   Election ID: {election['id']}")
            logger.info(f"   Title: {election['title']}")
            logger.info(f"   Organization ID: {election['organization_id']}")
            logger.info(f"   Status: Active")
            return election
        else:
            logger.error(f"❌ Election {election_id} not found!")
            return None
    
    def list_elections(self):
        """List all elections with details."""
        logger.info("\n📋 Listing All Elections")
        logger.info("=" * 50)
        
        logger.info(f"Total Elections: {len(self.elections)}")
        
        for i, election in enumerate(self.elections):
            logger.info(f"\nElection {i + 1}:")
            logger.info(f"  ID: {election['id']}")
            logger.info(f"  Title: {election['title']}")
            logger.info(f"  Organization ID: {election['organization_id']}")
            logger.info(f"  Start Time: {election['start_time']}")
            logger.info(f"  End Time: {election['end_time']}")
            logger.info(f"  Candidates: {len(election['candidate_addresses'])}")
            logger.info(f"  Created: {election['created_at']}")
    
    def get_transaction_history(self):
        """Get transaction history."""
        logger.info("\n📊 Transaction History")
        logger.info("=" * 50)
        
        logger.info(f"Total Transactions: {len(self.transactions)}")
        
        for i, tx in enumerate(self.transactions):
            logger.info(f"\nTransaction {i + 1}:")
            logger.info(f"  Hash: {tx['transactionHash']}")
            logger.info(f"  Block: {tx['blockNumber']}")
            logger.info(f"  Gas Used: {tx['gasUsed']:,}")
            logger.info(f"  Status: {'Success' if tx['status'] == 1 else 'Failed'}")
            logger.info(f"  Timestamp: {tx['timestamp']}")
    
    def run_complete_demo(self):
        """Run the complete election creation demo."""
        logger.info("🚀 Starting Election On-Chain Creation Demo")
        logger.info("=" * 80)
        logger.info(f"Demo started at: {datetime.now()}")
        
        # Step 1: Create Organization
        org_data = {
            "name": "Blockchain University",
            "org_address": "0x1234567890123456789012345678901234567890",
            "description": "A university implementing blockchain-based voting systems"
        }
        
        organization = self.create_organization(org_data)
        
        # Step 2: Create Election
        election_data = {
            "title": "Student Council Election 2024",
            "description": "Annual election for student council representatives using blockchain technology",
            "start_time": "2024-01-01T09:00:00Z",
            "end_time": "2024-01-01T17:00:00Z",
            "candidate_addresses": [
                "0x1111111111111111111111111111111111111111",
                "0x2222222222222222222222222222222222222222",
                "0x3333333333333333333333333333333333333333",
                "0x4444444444444444444444444444444444444444"
            ]
        }
        
        election = self.create_election(election_data, organization['id'])
        
        # Step 3: Register on Blockchain
        transaction_receipt = self.register_election_on_chain(election, organization)
        
        # Step 4: Verify Election
        verified_election = self.verify_election(election['id'])
        
        # Step 5: List Elections
        self.list_elections()
        
        # Step 6: Show Transaction History
        self.get_transaction_history()
        
        # Step 7: Summary
        logger.info("\n📊 Demo Summary")
        logger.info("=" * 50)
        logger.info("✅ Organization created and stored")
        logger.info("✅ Election created and stored")
        logger.info("✅ Election registered on blockchain")
        logger.info("✅ Transaction receipt captured")
        logger.info("✅ Election verified and retrieved")
        logger.info("✅ Complete workflow demonstrated")
        
        logger.info("\n🎉 Election On-Chain Creation Demo Completed Successfully!")
        logger.info("=" * 80)
        
        return {
            "organization": organization,
            "election": election,
            "transaction_receipt": transaction_receipt
        }

def main():
    """Main function to run the demo."""
    print("Election On-Chain Creation Demo")
    print("=" * 40)
    print("This demo shows the complete flow of:")
    print("1. Creating an organization")
    print("2. Creating an election")
    print("3. Storing election data on-chain")
    print("4. Capturing transaction receipts")
    print("5. Verifying the election")
    print()
    
    demo = ElectionOnChainDemo()
    result = demo.run_complete_demo()
    
    print("\nDemo completed! Check the log file for detailed information.")
    print(f"Log file: election_demo_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")

if __name__ == "__main__":
    main()
