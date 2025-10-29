#!/usr/bin/env python3
"""
Script to run election creation tests with Ganache UI and MetaMask integration.
This script provides a complete testing environment for blockchain voting.
"""

import os
import sys
import logging
import subprocess
import json
from datetime import datetime
from web3 import Web3
from web3.middleware import geth_poa_middleware

# Add the backend directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Configure detailed logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(f'ganache_metamask_test_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log')
    ]
)

logger = logging.getLogger(__name__)

class GanacheMetaMaskTester:
    """Tester for Ganache UI and MetaMask integration."""
    
    def __init__(self, ganache_url="http://localhost:7545"):
        self.ganache_url = ganache_url
        self.web3 = None
        self.accounts = []
        self.setup_web3()
    
    def setup_web3(self):
        """Setup Web3 connection to Ganache UI."""
        try:
            self.web3 = Web3(Web3.HTTPProvider(self.ganache_url))
            if self.web3.is_connected():
                # Add PoA middleware for Ganache
                self.web3.middleware_onion.inject(geth_poa_middleware, layer=0)
                self.accounts = self.web3.eth.accounts
                logger.info("✅ Connected to Ganache UI successfully!")
            else:
                logger.error("❌ Failed to connect to Ganache UI!")
                logger.error("   Make sure Ganache UI is running on http://localhost:7545")
        except Exception as e:
            logger.error(f"❌ Error connecting to Ganache UI: {e}")
    
    def check_ganache_connection(self):
        """Check Ganache UI connection and display account information."""
        logger.info("🔗 Checking Ganache UI Connection")
        logger.info("=" * 60)
        
        if not self.web3 or not self.web3.is_connected():
            logger.error("❌ Ganache UI not available!")
            logger.error("   Please start Ganache UI and try again")
            return False
        
        logger.info("✅ Ganache UI is running!")
        logger.info(f"   Network ID: {self.web3.eth.chain_id}")
        logger.info(f"   Latest Block: {self.web3.eth.block_number}")
        logger.info(f"   Gas Price: {self.web3.eth.gas_price} wei")
        logger.info(f"   Available Accounts: {len(self.accounts)}")
        
        # Display accounts with balances
        logger.info("\n📋 Ganache UI Accounts:")
        logger.info("-" * 50)
        for i, account in enumerate(self.accounts[:10]):  # Show first 10 accounts
            balance = self.web3.eth.get_balance(account)
            balance_eth = self.web3.from_wei(balance, 'ether')
            logger.info(f"Account {i}: {account}")
            logger.info(f"  Balance: {balance_eth} ETH")
            logger.info(f"  Balance (wei): {balance}")
        
        if len(self.accounts) > 10:
            logger.info(f"... and {len(self.accounts) - 10} more accounts")
        
        return True
    
    def test_simple_transaction(self):
        """Test a simple transaction between accounts."""
        logger.info("\n🧪 Testing Simple Transaction")
        logger.info("=" * 60)
        
        if not self.web3 or not self.web3.is_connected():
            logger.error("❌ Ganache UI not available!")
            return False
        
        if len(self.accounts) < 2:
            logger.error("❌ Need at least 2 accounts for transaction test")
            return False
        
        sender = self.accounts[0]
        receiver = self.accounts[1]
        
        # Get initial balances
        sender_balance_before = self.web3.eth.get_balance(sender)
        receiver_balance_before = self.web3.eth.get_balance(receiver)
        
        logger.info(f"Sender: {sender}")
        logger.info(f"  Balance before: {self.web3.from_wei(sender_balance_before, 'ether')} ETH")
        logger.info(f"Receiver: {receiver}")
        logger.info(f"  Balance before: {self.web3.from_wei(receiver_balance_before, 'ether')} ETH")
        
        # Build transaction
        amount_wei = self.web3.to_wei(0.1, 'ether')
        gas_price = self.web3.eth.gas_price
        
        transaction = {
            'from': sender,
            'to': receiver,
            'value': amount_wei,
            'gas': 21000,
            'gasPrice': gas_price,
            'nonce': self.web3.eth.get_transaction_count(sender)
        }
        
        logger.info(f"\nTransaction Details:")
        logger.info(f"  Amount: {self.web3.from_wei(amount_wei, 'ether')} ETH")
        logger.info(f"  Gas: {transaction['gas']}")
        logger.info(f"  Gas Price: {gas_price} wei")
        logger.info(f"  Nonce: {transaction['nonce']}")
        
        # Calculate transaction cost
        total_cost = gas_price * transaction['gas']
        logger.info(f"  Total Cost: {self.web3.from_wei(total_cost, 'ether')} ETH")
        
        logger.info("\n⚠️  Note: This transaction would need to be signed by MetaMask")
        logger.info("   In a real application, MetaMask would handle the signing")
        
        return True
    
    def test_election_creation_simulation(self):
        """Simulate election creation with Ganache accounts."""
        logger.info("\n🗳️ Simulating Election Creation")
        logger.info("=" * 60)
        
        if not self.web3 or not self.web3.is_connected():
            logger.error("❌ Ganache UI not available!")
            return False
        
        # Create organization data
        org_data = {
            "name": "Ganache University",
            "org_address": self.accounts[0] if self.accounts else "0x1234567890123456789012345678901234567890",
            "description": "A university using Ganache UI for blockchain testing"
        }
        
        logger.info("📋 Organization Data:")
        logger.info(f"  Name: {org_data['name']}")
        logger.info(f"  Address: {org_data['org_address']}")
        logger.info(f"  Description: {org_data['description']}")
        
        # Create election data
        candidate_addresses = self.accounts[1:4] if len(self.accounts) >= 4 else [
            "0x1111111111111111111111111111111111111111",
            "0x2222222222222222222222222222222222222222",
            "0x3333333333333333333333333333333333333333"
        ]
        
        election_data = {
            "title": "Ganache UI Election Test 2024",
            "description": "Testing election creation with Ganache UI and MetaMask",
            "organization_address": org_data['org_address'],
            "start_time": "2024-01-01T09:00:00Z",
            "end_time": "2024-01-01T17:00:00Z",
            "candidate_addresses": candidate_addresses
        }
        
        logger.info("\n🗳️ Election Data:")
        logger.info(f"  Title: {election_data['title']}")
        logger.info(f"  Description: {election_data['description']}")
        logger.info(f"  Organization: {election_data['organization_address']}")
        logger.info(f"  Start Time: {election_data['start_time']}")
        logger.info(f"  End Time: {election_data['end_time']}")
        logger.info(f"  Candidates: {len(candidate_addresses)}")
        for i, candidate in enumerate(candidate_addresses):
            logger.info(f"    {i + 1}. {candidate}")
        
        # Simulate blockchain registration
        logger.info("\n⛓️ Simulating Blockchain Registration")
        
        # Create mock transaction receipt
        transaction_hash = f"0x{'a' * 64}"
        block_number = self.web3.eth.block_number + 1
        gas_used = 150000 + (len(candidate_addresses) * 10000)
        
        transaction_receipt = {
            "transactionHash": transaction_hash,
            "blockNumber": block_number,
            "gasUsed": gas_used,
            "status": 1,
            "from": org_data['org_address'],
            "to": "0x9876543210987654321098765432109876543210",  # Contract address
            "value": "0x0",
            "gasPrice": hex(self.web3.eth.gas_price),
            "logs": [
                {
                    "address": org_data['org_address'],
                    "topics": [
                        "0x" + "0" * 64,  # Event signature
                        "0x" + "1" * 64,  # Organization ID
                        "0x" + "2" * 64   # Election ID
                    ],
                    "data": "0x" + "0" * 128
                }
            ],
            "timestamp": datetime.now().isoformat()
        }
        
        logger.info("📄 Transaction Receipt:")
        logger.info(f"  Hash: {transaction_receipt['transactionHash']}")
        logger.info(f"  Block: {transaction_receipt['blockNumber']}")
        logger.info(f"  Gas Used: {transaction_receipt['gasUsed']:,}")
        logger.info(f"  Status: {'Success' if transaction_receipt['status'] == 1 else 'Failed'}")
        logger.info(f"  From: {transaction_receipt['from']}")
        logger.info(f"  To: {transaction_receipt['to']}")
        logger.info(f"  Value: {transaction_receipt['value']} ETH")
        logger.info(f"  Gas Price: {int(transaction_receipt['gasPrice'], 16)} wei")
        logger.info(f"  Logs: {len(transaction_receipt['logs'])}")
        
        # Calculate transaction cost
        gas_price_wei = int(transaction_receipt['gasPrice'], 16)
        total_cost = gas_price_wei * transaction_receipt['gasUsed']
        total_cost_eth = self.web3.from_wei(total_cost, 'ether')
        
        logger.info(f"\n💰 Transaction Cost Analysis:")
        logger.info(f"  Gas Price: {gas_price_wei:,} wei")
        logger.info(f"  Gas Used: {transaction_receipt['gasUsed']:,}")
        logger.info(f"  Total Cost: {total_cost_eth} ETH")
        
        return True
    
    def display_metamask_setup_guide(self):
        """Display MetaMask setup guide."""
        logger.info("\n🦊 MetaMask Setup Guide")
        logger.info("=" * 60)
        
        logger.info("📋 Steps to connect MetaMask to Ganache UI:")
        logger.info("1. Open MetaMask browser extension")
        logger.info("2. Click on the network dropdown (top of MetaMask)")
        logger.info("3. Select 'Add Network' or 'Custom RPC'")
        logger.info("4. Enter the following details:")
        logger.info(f"   Network Name: Ganache UI")
        logger.info(f"   RPC URL: {self.ganache_url}")
        logger.info(f"   Chain ID: {self.web3.eth.chain_id if self.web3 else '5777'}")
        logger.info("   Currency Symbol: ETH")
        logger.info("   Block Explorer URL: (leave empty)")
        logger.info("5. Click 'Save'")
        logger.info("6. Switch to the new 'Ganache UI' network")
        
        logger.info("\n🔑 Importing Ganache Accounts to MetaMask:")
        logger.info("1. In Ganache UI, click on the key icon next to any account")
        logger.info("2. Copy the private key")
        logger.info("3. In MetaMask, click on the account icon (top right)")
        logger.info("4. Select 'Import Account'")
        logger.info("5. Paste the private key and click 'Import'")
        logger.info("6. Repeat for other accounts you want to use")
        
        if self.accounts:
            logger.info(f"\n📋 Available Ganache Accounts (first 5):")
            for i, account in enumerate(self.accounts[:5]):
                logger.info(f"  Account {i + 1}: {account}")
                logger.info(f"    Balance: {self.web3.from_wei(self.web3.eth.get_balance(account), 'ether')} ETH")
        
        logger.info("\n💡 Tips:")
        logger.info("- Use the first account as the organization address")
        logger.info("- Use other accounts as candidate addresses")
        logger.info("- All accounts start with 100 ETH in Ganache UI")
        logger.info("- Transactions will be instant in Ganache UI")
        logger.info("- You can see transaction details in Ganache UI")
        
        return True
    
    def run_complete_test(self):
        """Run the complete test suite."""
        logger.info("🚀 Starting Ganache UI and MetaMask Integration Test")
        logger.info("=" * 80)
        logger.info(f"Test started at: {datetime.now()}")
        
        # Check Ganache connection
        if not self.check_ganache_connection():
            logger.error("❌ Cannot proceed without Ganache UI connection")
            return False
        
        # Test simple transaction
        if not self.test_simple_transaction():
            logger.error("❌ Simple transaction test failed")
            return False
        
        # Test election creation simulation
        if not self.test_election_creation_simulation():
            logger.error("❌ Election creation simulation failed")
            return False
        
        # Display MetaMask setup guide
        self.display_metamask_setup_guide()
        
        logger.info("\n🎉 All tests completed successfully!")
        logger.info("=" * 80)
        
        return True

def main():
    """Main function to run the Ganache UI and MetaMask test."""
    print("Ganache UI and MetaMask Integration Test")
    print("=" * 50)
    print("This test will:")
    print("1. Check Ganache UI connection")
    print("2. Display account information")
    print("3. Test simple transactions")
    print("4. Simulate election creation")
    print("5. Provide MetaMask setup guide")
    print()
    
    # Check if Ganache UI is running
    ganache_url = "http://localhost:7545"
    tester = GanacheMetaMaskTester(ganache_url)
    
    if not tester.web3 or not tester.web3.is_connected():
        print("❌ Ganache UI is not running!")
        print("Please start Ganache UI and try again.")
        print("Download from: https://trufflesuite.com/ganache/")
        return False
    
    # Run the complete test
    success = tester.run_complete_test()
    
    if success:
        print("\n✅ Test completed successfully!")
        print("Check the log file for detailed information.")
        print(f"Log file: ganache_metamask_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
    else:
        print("\n❌ Test failed!")
        print("Check the log file for error details.")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
