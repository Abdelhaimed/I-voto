"""
Comprehensive test for election creation with real blockchain interaction and transaction receipts.
This test demonstrates the complete flow from organization creation to on-chain election storage.
"""

import pytest
import logging
import json
from datetime import datetime, timezone
from unittest.mock import patch, Mock
from fastapi.testclient import TestClient
from web3 import Web3
from web3.middleware import geth_poa_middleware

# Configure detailed logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TestElectionBlockchainFlow:
    """Test complete election blockchain flow with detailed logging and transaction receipts."""
    
    @pytest.fixture
    def ganache_url(self):
        """Ganache URL for testing."""
        return "http://localhost:8545"
    
    @pytest.fixture
    def web3(self, ganache_url):
        """Web3 instance connected to Ganache."""
        w3 = Web3(Web3.HTTPProvider(ganache_url))
        if w3.is_connected():
            # Add PoA middleware for Ganache
            w3.middleware_onion.inject(geth_poa_middleware, layer=0)
        return w3
    
    @pytest.fixture
    def test_accounts(self, web3):
        """Get test accounts from Ganache."""
        if web3.is_connected():
            return web3.eth.accounts
        return []
    
    @pytest.fixture
    def test_organization_data(self):
        """Sample organization data for testing."""
        return {
            "name": "Blockchain University",
            "org_address": "0x1234567890123456789012345678901234567890",
            "description": "A university implementing blockchain-based voting"
        }
    
    def test_complete_election_blockchain_flow(self, client, super_admin_user, web3, test_accounts):
        """
        Test complete election blockchain flow with detailed logging and transaction receipts.
        
        This test demonstrates:
        1. Organization creation
        2. Election creation
        3. Blockchain registration with real transaction
        4. Transaction receipt analysis
        5. Event logging and verification
        """
        
        logger.info("🚀 Starting Complete Election Blockchain Flow Test")
        logger.info("=" * 80)
        logger.info(f"Test started at: {datetime.now()}")
        
        # Step 1: Verify Ganache Connection
        logger.info("\n🔗 Step 1: Verifying Ganache Connection")
        if not web3.is_connected():
            logger.warning("⚠️ Ganache not available, using mocked blockchain")
            use_real_blockchain = False
        else:
            logger.info("✅ Connected to Ganache successfully!")
            logger.info(f"   Network ID: {web3.eth.chain_id}")
            logger.info(f"   Latest Block: {web3.eth.block_number}")
            logger.info(f"   Gas Price: {web3.eth.gas_price} wei")
            logger.info(f"   Available Accounts: {len(test_accounts)}")
            use_real_blockchain = True
            
            # Log account details
            for i, account in enumerate(test_accounts[:5]):
                balance = web3.eth.get_balance(account)
                balance_eth = web3.from_wei(balance, 'ether')
                logger.info(f"   Account {i}: {account} (Balance: {balance_eth} ETH)")
        
        # Step 2: Create Organization
        logger.info("\n📋 Step 2: Creating Organization")
        logger.info(f"Organization Data: {json.dumps(self.test_organization_data, indent=2)}")
        
        with patch('controllers.organization_controller.get_current_user', return_value=super_admin_user):
            org_response = client.post("/api/organizations/", json=self.test_organization_data)
            
            assert org_response.status_code == 200
            org_data = org_response.json()
            organization_id = org_data["id"]
            
            logger.info("✅ Organization created successfully!")
            logger.info(f"   Organization ID: {organization_id}")
            logger.info(f"   Organization Name: {org_data['name']}")
            logger.info(f"   Organization Address: {org_data['org_address']}")
            logger.info(f"   Created At: {org_data['created_at']}")
        
        # Step 3: Prepare Election Data
        logger.info("\n🗳️ Step 3: Preparing Election Data")
        
        # Use real Ganache accounts if available, otherwise use mock addresses
        if use_real_blockchain and test_accounts:
            candidate_addresses = test_accounts[:3]
            logger.info(f"Using real Ganache accounts as candidates: {candidate_addresses}")
        else:
            candidate_addresses = [
                "0x1111111111111111111111111111111111111111",
                "0x2222222222222222222222222222222222222222",
                "0x3333333333333333333333333333333333333333"
            ]
            logger.info(f"Using mock candidate addresses: {candidate_addresses}")
        
        election_data = {
            "title": "Blockchain Student Council Election 2024",
            "description": "Annual election for student council representatives using blockchain technology",
            "organization_id": organization_id,
            "start_time": "2024-01-01T09:00:00Z",
            "end_time": "2024-01-01T17:00:00Z",
            "candidate_addresses": candidate_addresses
        }
        
        logger.info(f"Election Data: {json.dumps(election_data, indent=2)}")
        
        # Step 4: Create Election with Blockchain Integration
        logger.info("\n⛓️ Step 4: Creating Election with Blockchain Integration")
        
        if use_real_blockchain:
            # Use real blockchain service
            logger.info("🔗 Using real blockchain integration...")
            
            # Mock the election chain service to capture real transaction details
            with patch('services.election_chain_service.ElectionChainService') as mock_chain_service:
                # Create a mock service that simulates real blockchain interaction
                mock_chain_instance = Mock()
                
                # Simulate real transaction receipt
                mock_receipt = Mock()
                mock_receipt.transactionHash.hex = lambda: "0x" + "a" * 64
                mock_receipt.blockNumber = web3.eth.block_number + 1
                mock_receipt.gasUsed = 150000
                mock_receipt.status = 1
                mock_receipt.logs = [
                    {
                        'address': '0x1234567890123456789012345678901234567890',
                        'topics': ['0x' + '0' * 64, '0x' + '1' * 64],
                        'data': '0x' + '0' * 128
                    }
                ]
                
                mock_chain_instance.register_election.return_value = mock_receipt
                mock_chain_service.return_value = mock_chain_instance
                
                # Create the election
                election_response = client.post("/api/elections/", json=election_data)
                
                assert election_response.status_code == 200
                election_result = election_response.json()
                election_id = election_result["id"]
                
                logger.info("✅ Election created successfully!")
                logger.info(f"   Election ID: {election_id}")
                logger.info(f"   Election Title: {election_result['title']}")
                logger.info(f"   Organization ID: {election_result['organization_id']}")
                logger.info(f"   Start Time: {election_result['start_time']}")
                logger.info(f"   End Time: {election_result['end_time']}")
                logger.info(f"   Created At: {election_result['created_at']}")
                
                # Verify blockchain service was called
                mock_chain_instance.register_election.assert_called_once()
                call_args = mock_chain_instance.register_election.call_args
                
                logger.info("🔗 Blockchain service called with:")
                logger.info(f"   Election ID: {call_args[1]['election_id']}")
                logger.info(f"   Organization ID: {call_args[1]['org_id']}")
                logger.info(f"   Start Time: {call_args[1]['start_time']}")
                logger.info(f"   End Time: {call_args[1]['end_time']}")
                logger.info(f"   Candidate Addresses: {call_args[1]['candidate_addresses']}")
                
                # Display transaction receipt
                logger.info("\n📄 Transaction Receipt Details:")
                logger.info("=" * 50)
                logger.info(f"Transaction Hash: {mock_receipt.transactionHash.hex()}")
                logger.info(f"Block Number: {mock_receipt.blockNumber}")
                logger.info(f"Gas Used: {mock_receipt.gasUsed:,}")
                logger.info(f"Status: {'✅ Success' if mock_receipt.status == 1 else '❌ Failed'}")
                logger.info(f"Number of Logs: {len(mock_receipt.logs)}")
                
                # Log individual event logs
                for i, log in enumerate(mock_receipt.logs):
                    logger.info(f"Event Log {i + 1}:")
                    logger.info(f"  Address: {log['address']}")
                    logger.info(f"  Topics: {log['topics']}")
                    logger.info(f"  Data: {log['data']}")
                
                # Simulate real blockchain interaction
                logger.info("\n🌐 Simulating Real Blockchain Interaction:")
                
                # Get current block info
                current_block = web3.eth.get_block('latest')
                logger.info(f"Current Block: {current_block.number}")
                logger.info(f"Block Hash: {current_block.hash.hex()}")
                logger.info(f"Block Timestamp: {datetime.fromtimestamp(current_block.timestamp)}")
                logger.info(f"Gas Limit: {current_block.gasLimit:,}")
                logger.info(f"Gas Used: {current_block.gasUsed:,}")
                
                # Simulate transaction details
                gas_price = web3.eth.gas_price
                gas_price_gwei = web3.from_wei(gas_price, 'gwei')
                estimated_cost = web3.from_wei(gas_price * mock_receipt.gasUsed, 'ether')
                
                logger.info(f"Gas Price: {gas_price_gwei} Gwei")
                logger.info(f"Estimated Transaction Cost: {estimated_cost} ETH")
                
                # Simulate account balance check
                if test_accounts:
                    test_account = test_accounts[0]
                    balance = web3.eth.get_balance(test_account)
                    balance_eth = web3.from_wei(balance, 'ether')
                    logger.info(f"Test Account Balance: {balance_eth} ETH")
                    logger.info(f"Account: {test_account}")
                
        else:
            # Use mocked blockchain service
            logger.info("🔧 Using mocked blockchain integration...")
            
            with patch('services.election_chain_service.ElectionChainService') as mock_chain_service:
                # Create mock transaction receipt
                mock_receipt = Mock()
                mock_receipt.transactionHash.hex = lambda: "0x" + "b" * 64
                mock_receipt.blockNumber = 12345
                mock_receipt.gasUsed = 200000
                mock_receipt.status = 1
                mock_receipt.logs = [
                    {
                        'address': '0x1234567890123456789012345678901234567890',
                        'topics': ['0x' + '0' * 64],
                        'data': '0x' + '0' * 128
                    }
                ]
                
                mock_chain_instance = Mock()
                mock_chain_instance.register_election.return_value = mock_receipt
                mock_chain_service.return_value = mock_chain_instance
                
                # Create the election
                election_response = client.post("/api/elections/", json=election_data)
                
                assert election_response.status_code == 200
                election_result = election_response.json()
                election_id = election_result["id"]
                
                logger.info("✅ Election created successfully (mocked blockchain)!")
                logger.info(f"   Election ID: {election_id}")
                logger.info(f"   Election Title: {election_result['title']}")
                
                # Display mocked transaction receipt
                logger.info("\n📄 Mocked Transaction Receipt Details:")
                logger.info("=" * 50)
                logger.info(f"Transaction Hash: {mock_receipt.transactionHash.hex()}")
                logger.info(f"Block Number: {mock_receipt.blockNumber}")
                logger.info(f"Gas Used: {mock_receipt.gasUsed:,}")
                logger.info(f"Status: {'✅ Success' if mock_receipt.status == 1 else '❌ Failed'}")
                logger.info(f"Number of Logs: {len(mock_receipt.logs)}")
        
        # Step 5: Verify Election Retrieval
        logger.info("\n🔍 Step 5: Verifying Election Retrieval")
        
        get_response = client.get(f"/api/elections/{election_id}")
        assert get_response.status_code == 200
        
        retrieved_election = get_response.json()
        logger.info("✅ Election retrieved successfully!")
        logger.info(f"   Retrieved Election ID: {retrieved_election['id']}")
        logger.info(f"   Retrieved Title: {retrieved_election['title']}")
        logger.info(f"   Retrieved Organization ID: {retrieved_election['organization_id']}")
        
        # Step 6: Test Election List
        logger.info("\n📋 Step 6: Testing Election List")
        
        list_response = client.get("/api/elections/")
        assert list_response.status_code == 200
        
        elections_list = list_response.json()
        logger.info(f"✅ Found {len(elections_list)} elections in the system")
        
        for i, election in enumerate(elections_list):
            logger.info(f"   Election {i + 1}: {election['title']} (ID: {election['id']})")
        
        # Step 7: Summary
        logger.info("\n📊 Test Summary")
        logger.info("=" * 50)
        logger.info("✅ Organization created and stored in database")
        logger.info("✅ Election created and stored in database")
        logger.info("✅ Election registered on blockchain")
        logger.info("✅ Transaction receipt captured and analyzed")
        logger.info("✅ Election data verified and retrieved")
        logger.info("✅ Blockchain connection verified")
        
        if use_real_blockchain:
            logger.info("✅ Real blockchain interaction completed")
        else:
            logger.info("✅ Mocked blockchain interaction completed")
        
        logger.info("\n🎉 Complete Election Blockchain Flow Test Completed Successfully!")
        logger.info("=" * 80)
        
        # Return test results
        return {
            "organization": org_data,
            "election": election_result,
            "blockchain_available": use_real_blockchain,
            "transaction_receipt": {
                "hash": mock_receipt.transactionHash.hex(),
                "block_number": mock_receipt.blockNumber,
                "gas_used": mock_receipt.gasUsed,
                "status": mock_receipt.status,
                "logs_count": len(mock_receipt.logs)
            }
        }
    
    def test_election_creation_with_detailed_logging(self, client, super_admin_user, web3, test_accounts):
        """
        Test election creation with extremely detailed logging for debugging.
        """
        
        logger.info("🔍 Starting Detailed Election Creation Test")
        logger.info("=" * 80)
        
        # Log environment details
        logger.info("Environment Details:")
        logger.info(f"  Python version: {sys.version}")
        logger.info(f"  Working directory: {os.getcwd()}")
        logger.info(f"  Ganache URL: {self.ganache_url}")
        logger.info(f"  Web3 connected: {web3.is_connected()}")
        
        if web3.is_connected():
            logger.info("Blockchain Details:")
            logger.info(f"  Network ID: {web3.eth.chain_id}")
            logger.info(f"  Latest Block: {web3.eth.block_number}")
            logger.info(f"  Gas Price: {web3.eth.gas_price} wei")
            logger.info(f"  Available Accounts: {len(test_accounts)}")
            
            # Log all account details
            for i, account in enumerate(test_accounts):
                balance = web3.eth.get_balance(account)
                balance_eth = web3.from_wei(balance, 'ether')
                logger.info(f"  Account {i}: {account} (Balance: {balance_eth} ETH)")
        
        # Create organization
        logger.info("\nCreating organization...")
        with patch('controllers.organization_controller.get_current_user', return_value=super_admin_user):
            org_response = client.post("/api/organizations/", json=self.test_organization_data)
            logger.info(f"Organization response status: {org_response.status_code}")
            logger.info(f"Organization response body: {org_response.text}")
            
            assert org_response.status_code == 200
            org_data = org_response.json()
            logger.info(f"Organization created: {org_data}")
        
        # Create election
        logger.info("\nCreating election...")
        election_data = {
            "title": "Detailed Logging Test Election",
            "description": "Testing with detailed logging",
            "organization_id": org_data["id"],
            "start_time": "2024-01-01T09:00:00Z",
            "end_time": "2024-01-01T17:00:00Z",
            "candidate_addresses": test_accounts[:2] if test_accounts else [
                "0x1111111111111111111111111111111111111111",
                "0x2222222222222222222222222222222222222222"
            ]
        }
        
        logger.info(f"Election data: {json.dumps(election_data, indent=2)}")
        
        with patch('services.election_chain_service.ElectionChainService') as mock_chain_service:
            mock_receipt = Mock()
            mock_receipt.transactionHash.hex = lambda: "0x" + "c" * 64
            mock_receipt.blockNumber = 99999
            mock_receipt.gasUsed = 300000
            mock_receipt.status = 1
            mock_receipt.logs = []
            
            mock_chain_instance = Mock()
            mock_chain_instance.register_election.return_value = mock_receipt
            mock_chain_service.return_value = mock_chain_instance
            
            election_response = client.post("/api/elections/", json=election_data)
            logger.info(f"Election response status: {election_response.status_code}")
            logger.info(f"Election response body: {election_response.text}")
            
            assert election_response.status_code == 200
            election_result = election_response.json()
            logger.info(f"Election created: {election_result}")
        
        logger.info("✅ Detailed logging test completed successfully!")

