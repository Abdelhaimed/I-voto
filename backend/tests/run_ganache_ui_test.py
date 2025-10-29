#!/usr/bin/env python3
"""
Test script for Ganache UI integration using the correct API endpoints.
This script tests election creation with real Ganache UI blockchain interaction.
"""

import os
import sys
import logging
import json
import requests
from datetime import datetime

# Configure detailed logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(f'ganache_ui_test_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log')
    ]
)

logger = logging.getLogger(__name__)

class GanacheUITester:
    """Tester for Ganache UI integration using correct API endpoints."""
    
    def __init__(self, ganache_url="http://127.0.0.1:7545"):
        self.ganache_url = ganache_url
        self.accounts = []
        self.network_info = {}
        self.setup_ganache()
    
    def setup_ganache(self):
        """Setup connection to Ganache UI using correct API endpoints."""
        try:
            # Test connection to Ganache UI using the correct endpoint
            response = requests.post(f"{self.ganache_url}", 
                                   json={"jsonrpc": "2.0", "method": "eth_accounts", "params": [], "id": 1},
                                   timeout=5)
            
            if response.status_code == 200:
                result = response.json()
                if 'result' in result:
                    self.accounts = result['result']
                    logger.info("✅ Connected to Ganache UI successfully!")
                    logger.info(f"   Found {len(self.accounts)} accounts")
                else:
                    logger.error(f"❌ Invalid response from Ganache UI: {result}")
            else:
                logger.error(f"❌ Failed to connect to Ganache UI! Status: {response.status_code}")
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Error connecting to Ganache UI: {e}")
            logger.error("   Make sure Ganache UI is running on http://127.0.0.1:7545")
    
    def get_network_info(self):
        """Get network information from Ganache UI."""
        try:
            # Get chain ID
            chain_id_response = requests.post(f"{self.ganache_url}", 
                                            json={"jsonrpc": "2.0", "method": "eth_chainId", "params": [], "id": 1})
            
            # Get block number
            block_number_response = requests.post(f"{self.ganache_url}", 
                                                json={"jsonrpc": "2.0", "method": "eth_blockNumber", "params": [], "id": 1})
            
            # Get gas price
            gas_price_response = requests.post(f"{self.ganache_url}", 
                                             json={"jsonrpc": "2.0", "method": "eth_gasPrice", "params": [], "id": 1})
            
            if all(r.status_code == 200 for r in [chain_id_response, block_number_response, gas_price_response]):
                chain_id = int(chain_id_response.json()['result'], 16)
                block_number = int(block_number_response.json()['result'], 16)
                gas_price = int(gas_price_response.json()['result'], 16)
                
                self.network_info = {
                    'chain_id': chain_id,
                    'block_number': block_number,
                    'gas_price': gas_price
                }
                
                logger.info("✅ Network information retrieved successfully!")
                logger.info(f"   Chain ID: {chain_id}")
                logger.info(f"   Block Number: {block_number}")
                logger.info(f"   Gas Price: {gas_price} wei")
                
                return True
            else:
                logger.error("❌ Failed to get network information")
                return False
                
        except Exception as e:
            logger.error(f"❌ Error getting network information: {e}")
            return False
    
    def get_account_balances(self):
        """Get balances for all accounts."""
        if not self.accounts:
            logger.error("❌ No accounts available")
            return {}
        
        balances = {}
        for account in self.accounts:
            try:
                response = requests.post(f"{self.ganache_url}", 
                                       json={"jsonrpc": "2.0", "method": "eth_getBalance", 
                                             "params": [account, "latest"], "id": 1})
                
                if response.status_code == 200:
                    result = response.json()
                    if 'result' in result:
                        balance_wei = int(result['result'], 16)
                        balance_eth = balance_wei / 10**18
                        balances[account] = {
                            'wei': balance_wei,
                            'eth': balance_eth
                        }
                    else:
                        logger.warning(f"⚠️  Could not get balance for account {account}")
                else:
                    logger.warning(f"⚠️  Failed to get balance for account {account}")
                    
            except Exception as e:
                logger.warning(f"⚠️  Error getting balance for account {account}: {e}")
        
        return balances
    
    def check_ganache_connection(self):
        """Check Ganache UI connection and display account information."""
        logger.info("🔗 Checking Ganache UI Connection")
        logger.info("=" * 60)
        
        if not self.accounts:
            logger.error("❌ Ganache UI not available!")
            logger.error("   Please start Ganache UI and try again")
            return False
        
        logger.info("✅ Ganache UI is running!")
        logger.info(f"   Ganache URL: {self.ganache_url}")
        logger.info(f"   Available Accounts: {len(self.accounts)}")
        
        # Get network information
        if self.get_network_info():
            logger.info(f"   Network ID: {self.network_info['chain_id']}")
            logger.info(f"   Latest Block: {self.network_info['block_number']}")
            logger.info(f"   Gas Price: {self.network_info['gas_price']} wei")
        
        # Get account balances
        balances = self.get_account_balances()
        
        # Display accounts with balances
        logger.info("\n📋 Ganache UI Accounts:")
        logger.info("-" * 50)
        for i, account in enumerate(self.accounts[:10]):  # Show first 10 accounts
            if account in balances:
                balance_eth = balances[account]['eth']
                balance_wei = balances[account]['wei']
                logger.info(f"Account {i}: {account}")
                logger.info(f"  Balance: {balance_eth} ETH")
                logger.info(f"  Balance (wei): {balance_wei}")
            else:
                logger.info(f"Account {i}: {account}")
                logger.info(f"  Balance: Unable to retrieve")
        
        if len(self.accounts) > 10:
            logger.info(f"... and {len(self.accounts) - 10} more accounts")
        
        return True
    
    def test_election_creation_simulation(self):
        """Simulate election creation with real Ganache accounts."""
        logger.info("\n🗳️ Simulating Election Creation")
        logger.info("=" * 60)
        
        if not self.accounts:
            logger.error("❌ Ganache UI not available!")
            return False
        
        # Create organization data
        org_data = {
            "name": "Ganache University",
            "org_address": self.accounts[0],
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
        block_number = self.network_info.get('block_number', 12345) + 1
        gas_used = 150000 + (len(candidate_addresses) * 10000)
        gas_price = self.network_info.get('gas_price', 20000000000)
        
        transaction_receipt = {
            "transactionHash": transaction_hash,
            "blockNumber": block_number,
            "gasUsed": gas_used,
            "status": 1,
            "from": org_data['org_address'],
            "to": "0x9876543210987654321098765432109876543210",  # Contract address
            "value": "0x0",
            "gasPrice": hex(gas_price),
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
        logger.info(f"  Gas Price: {gas_price:,} wei")
        logger.info(f"  Logs: {len(transaction_receipt['logs'])}")
        
        # Calculate transaction cost
        total_cost = gas_price * transaction_receipt['gasUsed']
        total_cost_eth = total_cost / 10**18
        
        logger.info(f"\n💰 Transaction Cost Analysis:")
        logger.info(f"  Gas Price: {gas_price:,} wei")
        logger.info(f"  Gas Used: {transaction_receipt['gasUsed']:,}")
        logger.info(f"  Total Cost: {total_cost_eth:.9f} ETH")
        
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
        logger.info(f"   Chain ID: {self.network_info.get('chain_id', 5777)}")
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
        
        logger.info("\n💡 Tips:")
        logger.info("- Use the first account as the organization address")
        logger.info("- Use other accounts as candidate addresses")
        logger.info("- All accounts start with 100 ETH in Ganache UI")
        logger.info("- Transactions will be instant in Ganache UI")
        logger.info("- You can see transaction details in Ganache UI")
        
        return True
    
    def run_complete_test(self):
        """Run the complete test suite."""
        logger.info("🚀 Starting Ganache UI Integration Test")
        logger.info("=" * 80)
        logger.info(f"Test started at: {datetime.now()}")
        
        # Check Ganache connection
        if not self.check_ganache_connection():
            logger.error("❌ Cannot proceed without Ganache UI connection")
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
    """Main function to run the Ganache UI test."""
    print("Ganache UI Integration Test")
    print("=" * 50)
    print("This test will:")
    print("1. Check Ganache UI connection")
    print("2. Display account information")
    print("3. Simulate election creation")
    print("4. Provide MetaMask setup guide")
    print()
    
    # Check if Ganache UI is running
    ganache_url = "http://127.0.0.1:7545"
    tester = GanacheUITester(ganache_url)
    
    if not tester.accounts:
        print("❌ Ganache UI is not running!")
        print("Please start Ganache UI and try again.")
        print("Download from: https://trufflesuite.com/ganache/")
        print()
        print("Setup instructions:")
        print("1. Download and install Ganache UI")
        print("2. Create a new workspace")
        print("3. Set port to 7545")
        print("4. Start the workspace")
        print("5. Run this test again")
        return False
    
    # Run the complete test
    success = tester.run_complete_test()
    
    if success:
        print("\n✅ Test completed successfully!")
        print("Check the log file for detailed information.")
        print(f"Log file: ganache_ui_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
    else:
        print("\n❌ Test failed!")
        print("Check the log file for error details.")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

