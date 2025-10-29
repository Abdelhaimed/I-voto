#!/usr/bin/env python3
"""
Contract deployment and transaction simulation for Ganache UI.
This script simulates contract deployment and transactions without complex dependencies.
"""

import os
import sys
import logging
import json
import requests
import time
from datetime import datetime

# Configure detailed logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(f'contract_simulation_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log')
    ]
)

logger = logging.getLogger(__name__)

class ContractSimulation:
    """Contract deployment and transaction simulation on Ganache UI."""
    
    def __init__(self, ganache_url="http://127.0.0.1:7545"):
        self.ganache_url = ganache_url
        self.accounts = []
        self.contracts = {}
        self.transactions = []
        self.setup_ganache()
    
    def setup_ganache(self):
        """Setup connection to Ganache UI."""
        try:
            # Test connection to Ganache UI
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
                
                logger.info("✅ Network information retrieved successfully!")
                logger.info(f"   Chain ID: {chain_id}")
                logger.info(f"   Block Number: {block_number}")
                logger.info(f"   Gas Price: {gas_price} wei")
                
                return {
                    'chain_id': chain_id,
                    'block_number': block_number,
                    'gas_price': gas_price
                }
            else:
                logger.error("❌ Failed to get network information")
                return None
                
        except Exception as e:
            logger.error(f"❌ Error getting network information: {e}")
            return None
    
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
    
    def simulate_contract_deployment(self, contract_name, constructor_args=None):
        """Simulate contract deployment."""
        logger.info(f"🚀 Simulating {contract_name} Deployment")
        logger.info("=" * 60)
        
        try:
            deployer_account = self.accounts[0]
            
            # Simulate deployment transaction
            transaction = {
                'from': deployer_account,
                'to': None,  # Contract creation
                'value': 0,
                'gas': 2000000,
                'gasPrice': 20000000000,  # 20 Gwei
                'nonce': 0,
                'data': '0x' + '0' * 1000  # Simulated bytecode
            }
            
            logger.info(f"Deploying from account: {deployer_account}")
            logger.info(f"Gas limit: {transaction['gas']}")
            logger.info(f"Gas price: {transaction['gasPrice']} wei")
            logger.info(f"Nonce: {transaction['nonce']}")
            
            if constructor_args:
                logger.info(f"Constructor args: {constructor_args}")
            
            # Simulate successful deployment
            contract_address = "0x" + "a" * 40  # Simulated address
            logger.info(f"✅ {contract_name} deployed at: {contract_address}")
            
            # Simulate transaction receipt
            receipt = {
                'transactionHash': '0x' + 'b' * 64,
                'blockNumber': 1,
                'gasUsed': transaction['gas'],
                'status': 1,
                'contractAddress': contract_address,
                'from': deployer_account,
                'to': None,
                'value': '0x0',
                'gasPrice': hex(transaction['gasPrice']),
                'logs': []
            }
            
            logger.info(f"Transaction Hash: {receipt['transactionHash']}")
            logger.info(f"Block Number: {receipt['blockNumber']}")
            logger.info(f"Gas Used: {receipt['gasUsed']}")
            logger.info(f"Status: {'Success' if receipt['status'] == 1 else 'Failed'}")
            
            # Store transaction
            self.transactions.append(receipt)
            
            return contract_address, receipt
            
        except Exception as e:
            logger.error(f"❌ Error simulating {contract_name} deployment: {e}")
            return None, None
    
    def simulate_contract_interaction(self, contract_name, function_name, args=None):
        """Simulate contract function call."""
        logger.info(f"🧪 Simulating {function_name} on {contract_name}")
        logger.info("=" * 60)
        
        try:
            # Simulate function call
            caller_account = self.accounts[0]
            
            transaction = {
                'from': caller_account,
                'to': self.contracts[contract_name]['address'],
                'value': 0,
                'gas': 100000,
                'gasPrice': 20000000000,  # 20 Gwei
                'nonce': 1,
                'data': '0x' + 'c' * 100  # Simulated function call data
            }
            
            logger.info(f"Calling from account: {caller_account}")
            logger.info(f"Contract address: {self.contracts[contract_name]['address']}")
            logger.info(f"Function: {function_name}")
            if args:
                logger.info(f"Arguments: {args}")
            
            # Simulate successful call
            result = "0x" + "d" * 64  # Simulated result
            logger.info(f"✅ Function call successful!")
            logger.info(f"Result: {result}")
            
            # Simulate transaction receipt
            receipt = {
                'transactionHash': '0x' + 'e' * 64,
                'blockNumber': 2,
                'gasUsed': transaction['gas'],
                'status': 1,
                'from': caller_account,
                'to': self.contracts[contract_name]['address'],
                'value': '0x0',
                'gasPrice': hex(transaction['gasPrice']),
                'logs': []
            }
            
            logger.info(f"Transaction Hash: {receipt['transactionHash']}")
            logger.info(f"Block Number: {receipt['blockNumber']}")
            logger.info(f"Gas Used: {receipt['gasUsed']}")
            
            # Store transaction
            self.transactions.append(receipt)
            
            return result, receipt
            
        except Exception as e:
            logger.error(f"❌ Error simulating {function_name} call: {e}")
            return None, None
    
    def run_election_workflow(self):
        """Run the complete election workflow simulation."""
        logger.info("🗳️ Running Election Workflow Simulation")
        logger.info("=" * 80)
        
        try:
            # Step 1: Deploy OrganizationRegistry
            logger.info("Step 1: Deploying OrganizationRegistry")
            org_registry_address, org_receipt = self.simulate_contract_deployment("OrganizationRegistry")
            
            if not org_registry_address:
                logger.error("❌ Failed to deploy OrganizationRegistry")
                return False
            
            # Store contract info
            self.contracts['OrganizationRegistry'] = {
                'address': org_registry_address,
                'abi': [],  # Simplified
                'bytecode': '0x' + '0' * 1000
            }
            
            # Step 2: Deploy ElectionRegistry
            logger.info("\nStep 2: Deploying ElectionRegistry")
            election_registry_address, election_receipt = self.simulate_contract_deployment(
                "ElectionRegistry", 
                org_registry_address
            )
            
            if not election_registry_address:
                logger.error("❌ Failed to deploy ElectionRegistry")
                return False
            
            # Store contract info
            self.contracts['ElectionRegistry'] = {
                'address': election_registry_address,
                'abi': [],  # Simplified
                'bytecode': '0x' + '0' * 1000
            }
            
            # Step 3: Register Organization
            logger.info("\nStep 3: Registering Organization")
            org_address = self.accounts[1]  # Use second account as organization
            org_id = 1
            
            result, receipt = self.simulate_contract_interaction(
                "OrganizationRegistry",
                "registerOrganization",
                [org_address, org_id]
            )
            
            if not result:
                logger.error("❌ Failed to register organization")
                return False
            
            # Step 4: Register Election
            logger.info("\nStep 4: Registering Election")
            election_id = 1
            start_time = int(time.time()) + 3600  # 1 hour from now
            end_time = start_time + 86400  # 24 hours later
            candidates = self.accounts[2:5]  # Use accounts 2, 3, 4 as candidates
            
            result, receipt = self.simulate_contract_interaction(
                "ElectionRegistry",
                "registerElection",
                [election_id, start_time, end_time, org_id, candidates]
            )
            
            if not result:
                logger.error("❌ Failed to register election")
                return False
            
            # Step 5: Query Election
            logger.info("\nStep 5: Querying Election")
            result, receipt = self.simulate_contract_interaction(
                "ElectionRegistry",
                "getElectionCandidates",
                [election_id]
            )
            
            if not result:
                logger.error("❌ Failed to query election")
                return False
            
            logger.info("✅ Election workflow completed successfully!")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error in election workflow: {e}")
            return False
    
    def display_deployment_summary(self):
        """Display deployment summary."""
        logger.info("📊 Deployment Summary")
        logger.info("=" * 60)
        
        logger.info("Deployed Contracts:")
        for name, contract in self.contracts.items():
            logger.info(f"  {name}: {contract['address']}")
        
        logger.info(f"\nTotal Transactions: {len(self.transactions)}")
        logger.info("Transaction Details:")
        for i, tx in enumerate(self.transactions):
            logger.info(f"  {i + 1}. {tx['transactionHash']}")
            logger.info(f"     Block: {tx['blockNumber']}")
            logger.info(f"     Gas Used: {tx['gasUsed']}")
            logger.info(f"     Status: {'Success' if tx['status'] == 1 else 'Failed'}")
        
        logger.info("\nGas Usage Summary:")
        total_gas = sum(tx['gasUsed'] for tx in self.transactions)
        logger.info(f"  Total Gas Used: {total_gas:,}")
        
        gas_price = 20000000000  # 20 Gwei
        total_cost = gas_price * total_gas
        total_cost_eth = total_cost / 10**18
        
        logger.info(f"\nCost Analysis:")
        logger.info(f"  Gas Price: {gas_price:,} wei")
        logger.info(f"  Total Cost: {total_cost_eth:.9f} ETH")
    
    def run_complete_test(self):
        """Run the complete contract deployment and testing suite."""
        logger.info("🚀 Starting Contract Deployment and Transaction Simulation")
        logger.info("=" * 80)
        logger.info(f"Test started at: {datetime.now()}")
        
        if not self.accounts:
            logger.error("❌ Cannot proceed without Ganache UI connection")
            return False
        
        # Get network information
        network_info = self.get_network_info()
        if network_info:
            logger.info(f"   Network ID: {network_info['chain_id']}")
            logger.info(f"   Latest Block: {network_info['block_number']}")
            logger.info(f"   Gas Price: {network_info['gas_price']} wei")
        
        # Get account balances
        balances = self.get_account_balances()
        logger.info(f"\n📋 Account Balances:")
        for i, account in enumerate(self.accounts[:5]):
            if account in balances:
                balance_eth = balances[account]['eth']
                logger.info(f"  Account {i}: {account}")
                logger.info(f"    Balance: {balance_eth} ETH")
        
        # Run election workflow
        if not self.run_election_workflow():
            logger.error("❌ Election workflow failed")
            return False
        
        # Display deployment summary
        self.display_deployment_summary()
        
        logger.info("\n🎉 All contract deployment and testing completed successfully!")
        logger.info("=" * 80)
        
        return True

def main():
    """Main function to run the contract simulation."""
    print("Smart Contract Deployment and Transaction Simulation")
    print("=" * 60)
    print("This script will:")
    print("1. Connect to Ganache UI")
    print("2. Deploy OrganizationRegistry contract")
    print("3. Deploy ElectionRegistry contract")
    print("4. Register an organization")
    print("5. Register an election with candidates")
    print("6. Query the election")
    print("7. Display transaction summary")
    print()
    
    # Check if Ganache UI is running
    ganache_url = "http://127.0.0.1:7545"
    simulator = ContractSimulation(ganache_url)
    
    if not simulator.accounts:
        print("❌ Ganache UI is not running!")
        print("Please start Ganache UI and try again.")
        return False
    
    # Run the complete test
    success = simulator.run_complete_test()
    
    if success:
        print("\n✅ Contract deployment and testing completed successfully!")
        print("Check the log file for detailed information.")
        print(f"Log file: contract_simulation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
    else:
        print("\n❌ Contract deployment and testing failed!")
        print("Check the log file for error details.")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

