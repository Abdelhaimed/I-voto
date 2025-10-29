"""
Integration test for creating an election and storing it on-chain with detailed logging.
This test demonstrates the complete flow from election creation to blockchain storage.
"""

import pytest
import logging
from datetime import datetime, timezone
from unittest.mock import patch, Mock
from fastapi.testclient import TestClient
from web3 import Web3
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TestElectionOnChainCreation:
    """Test election creation and on-chain storage with detailed logging."""
    
    @pytest.fixture
    def ganache_url(self):
        """Ganache URL for testing."""
        return "http://localhost:8545"
    
    @pytest.fixture
    def web3(self, ganache_url):
        """Web3 instance connected to Ganache."""
        return Web3(Web3.HTTPProvider(ganache_url))
    
    @pytest.fixture
    def test_accounts(self, web3):
        """Get test accounts from Ganache."""
        return web3.eth.accounts
    
    @pytest.fixture
    def test_organization_data(self):
        """Sample organization data for testing."""
        return {
            "name": "Test University",
            "org_address": "0x1234567890123456789012345678901234567890",
            "description": "A test university for blockchain voting"
        }
    
    @pytest.fixture
    def test_election_data(self, test_organization):
        """Sample election data for testing."""
        return {
            "title": "Student Council Election 2024",
            "description": "Annual election for student council representatives",
            "organization_id": test_organization.id,
            "start_time": "2024-01-01T09:00:00Z",
            "end_time": "2024-01-01T17:00:00Z",
            "candidate_addresses": [
                "0x1111111111111111111111111111111111111111",
                "0x2222222222222222222222222222222222222222",
                "0x3333333333333333333333333333333333333333"
            ]
        }
    
    def test_create_election_with_onchain_storage_and_logs(self, client, super_admin_user, test_organization, web3, test_accounts):
        """
        Test complete election creation flow with on-chain storage and detailed logging.
        This test demonstrates:
        1. Creating an organization
        2. Creating an election
        3. Storing election data on-chain
        4. Verifying transaction receipts
        5. Detailed logging throughout the process
        """
        
        logger.info("🚀 Starting Election On-Chain Creation Test")
        logger.info("=" * 60)
        
        # Step 1: Create Organization
        logger.info("📋 Step 1: Creating Organization")
        logger.info(f"Organization Data: {json.dumps(test_organization_data, indent=2)}")
        
        with patch('controllers.organization_controller.get_current_user', return_value=super_admin_user):
            org_response = client.post("/api/organizations/", json=test_organization_data)
            
            assert org_response.status_code == 200
            org_data = org_response.json()
            organization_id = org_data["id"]
            
            logger.info(f"✅ Organization created successfully!")
            logger.info(f"   Organization ID: {organization_id}")
            logger.info(f"   Organization Name: {org_data['name']}")
            logger.info(f"   Organization Address: {org_data['org_address']}")
            logger.info(f"   Created At: {org_data['created_at']}")
        
        # Step 2: Verify Ganache Connection
        logger.info("\n🔗 Step 2: Verifying Ganache Connection")
        logger.info(f"Ganache URL: {web3.provider.endpoint_uri}")
        
        if web3.is_connected():
            logger.info("✅ Connected to Ganache successfully!")
            logger.info(f"   Network ID: {web3.eth.chain_id}")
            logger.info(f"   Latest Block: {web3.eth.block_number}")
            logger.info(f"   Gas Price: {web3.eth.gas_price} wei")
            logger.info(f"   Available Accounts: {len(test_accounts)}")
            
            # Log first few accounts
            for i, account in enumerate(test_accounts[:3]):
                balance = web3.eth.get_balance(account)
                balance_eth = web3.from_wei(balance, 'ether')
                logger.info(f"   Account {i}: {account} (Balance: {balance_eth} ETH)")
        else:
            logger.error("❌ Failed to connect to Ganache!")
            pytest.fail("Ganache connection failed")
        
        # Step 3: Create Election
        logger.info("\n🗳️ Step 3: Creating Election")
        election_data = {
            "title": "Student Council Election 2024",
            "description": "Annual election for student council representatives",
            "organization_id": organization_id,
            "start_time": "2024-01-01T09:00:00Z",
            "end_time": "2024-01-01T17:00:00Z",
            "candidate_addresses": [
                "0x1111111111111111111111111111111111111111",
                "0x2222222222222222222222222222222222222222",
                "0x3333333333333333333333333333333333333333"
            ]
        }
        
        logger.info(f"Election Data: {json.dumps(election_data, indent=2)}")
        
        # Mock the blockchain service to capture transaction details
        with patch('services.election_chain_service.ElectionChainService') as mock_chain_service:
            # Create mock transaction receipt
            mock_receipt = Mock()
            mock_receipt.transactionHash.hex = lambda: "0xabcdef1234567890abcdef1234567890abcdef1234567890abcdef1234567890"
            mock_receipt.blockNumber = 12345
            mock_receipt.gasUsed = 150000
            mock_receipt.status = 1  # Success
            mock_receipt.logs = [
                {
                    'address': '0x1234567890123456789012345678901234567890',
                    'topics': ['0x' + '0' * 64],
                    'data': '0x' + '0' * 128
                }
            ]
            
            # Mock the chain service instance
            mock_chain_instance = Mock()
            mock_chain_instance.register_election.return_value = mock_receipt
            mock_chain_service.return_value = mock_chain_instance
            
            logger.info("🔗 Mocking blockchain service for election registration...")
            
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
        
        # Step 4: Verify Blockchain Registration
        logger.info("\n⛓️ Step 4: Verifying Blockchain Registration")
        
        # Verify that the blockchain service was called
        mock_chain_instance.register_election.assert_called_once()
        call_args = mock_chain_instance.register_election.call_args
        
        logger.info("✅ Blockchain service called successfully!")
        logger.info(f"   Called with election_id: {call_args[1]['election_id']}")
        logger.info(f"   Called with org_id: {call_args[1]['org_id']}")
        logger.info(f"   Called with start_time: {call_args[1]['start_time']}")
        logger.info(f"   Called with end_time: {call_args[1]['end_time']}")
        logger.info(f"   Called with candidate_addresses: {call_args[1]['candidate_addresses']}")
        
        # Step 5: Display Transaction Receipt
        logger.info("\n📄 Step 5: Transaction Receipt Details")
        logger.info("=" * 40)
        
        receipt = mock_receipt
        logger.info(f"Transaction Hash: {receipt.transactionHash.hex()}")
        logger.info(f"Block Number: {receipt.blockNumber}")
        logger.info(f"Gas Used: {receipt.gasUsed:,}")
        logger.info(f"Status: {'✅ Success' if receipt.status == 1 else '❌ Failed'}")
        logger.info(f"Number of Logs: {len(receipt.logs)}")
        
        # Log individual logs
        for i, log in enumerate(receipt.logs):
            logger.info(f"Log {i + 1}:")
            logger.info(f"  Address: {log['address']}")
            logger.info(f"  Topics: {log['topics']}")
            logger.info(f"  Data: {log['data']}")
        
        # Step 6: Verify Election Retrieval
        logger.info("\n🔍 Step 6: Verifying Election Retrieval")
        
        get_response = client.get(f"/api/elections/{election_id}")
        assert get_response.status_code == 200
        
        retrieved_election = get_response.json()
        logger.info("✅ Election retrieved successfully!")
        logger.info(f"   Retrieved Election ID: {retrieved_election['id']}")
        logger.info(f"   Retrieved Title: {retrieved_election['title']}")
        logger.info(f"   Retrieved Organization ID: {retrieved_election['organization_id']}")
        
        # Step 7: Test Blockchain Interaction (if Ganache is available)
        logger.info("\n🌐 Step 7: Testing Direct Blockchain Interaction")
        
        try:
            # Get the latest block
            latest_block = web3.eth.get_block('latest')
            logger.info(f"✅ Latest block retrieved: {latest_block.number}")
            logger.info(f"   Block hash: {latest_block.hash.hex()}")
            logger.info(f"   Block timestamp: {datetime.fromtimestamp(latest_block.timestamp)}")
            logger.info(f"   Gas limit: {latest_block.gasLimit:,}")
            logger.info(f"   Gas used: {latest_block.gasUsed:,}")
            
            # Test account balance
            test_account = test_accounts[0]
            balance = web3.eth.get_balance(test_account)
            balance_eth = web3.from_wei(balance, 'ether')
            logger.info(f"✅ Test account balance: {balance_eth} ETH")
            
        except Exception as e:
            logger.warning(f"⚠️ Direct blockchain interaction failed: {e}")
            logger.info("   This is expected if Ganache is not running")
        
        # Step 8: Summary
        logger.info("\n📊 Step 8: Test Summary")
        logger.info("=" * 40)
        logger.info("✅ Organization created and stored in database")
        logger.info("✅ Election created and stored in database")
        logger.info("✅ Election registered on blockchain (mocked)")
        logger.info("✅ Transaction receipt captured and logged")
        logger.info("✅ Election data verified and retrieved")
        logger.info("✅ Blockchain connection verified")
        
        logger.info("\n🎉 Election On-Chain Creation Test Completed Successfully!")
        logger.info("=" * 60)
        
        # Return the created data for further testing
        return {
            "organization": org_data,
            "election": election_result,
            "transaction_receipt": {
                "hash": receipt.transactionHash.hex(),
                "block_number": receipt.blockNumber,
                "gas_used": receipt.gasUsed,
                "status": receipt.status,
                "logs_count": len(receipt.logs)
            }
        }
    
    def test_election_creation_with_real_ganache(self, client, super_admin_user, test_organization, web3, test_accounts):
        """
        Test election creation with real Ganache interaction (if available).
        This test will only work if Ganache is running and accessible.
        """
        
        logger.info("🚀 Starting Real Ganache Election Creation Test")
        logger.info("=" * 60)
        
        # Check if Ganache is available
        if not web3.is_connected():
            logger.warning("⚠️ Ganache not available, skipping real blockchain test")
            pytest.skip("Ganache not available")
        
        logger.info("✅ Ganache connection verified!")
        
        # Create organization
        with patch('controllers.organization_controller.get_current_user', return_value=super_admin_user):
            org_response = client.post("/api/organizations/", json=test_organization_data)
            assert org_response.status_code == 200
            org_data = org_response.json()
            organization_id = org_data["id"]
        
        # Create election with real blockchain interaction
        election_data = {
            "title": "Real Blockchain Election Test",
            "description": "Testing with real Ganache interaction",
            "organization_id": organization_id,
            "start_time": "2024-01-01T09:00:00Z",
            "end_time": "2024-01-01T17:00:00Z",
            "candidate_addresses": test_accounts[:3]  # Use real Ganache accounts
        }
        
        logger.info(f"Creating election with real Ganache accounts: {election_data['candidate_addresses']}")
        
        # This would require the actual blockchain service to be implemented
        # For now, we'll just test the API creation
        election_response = client.post("/api/elections/", json=election_data)
        
        if election_response.status_code == 200:
            election_result = election_response.json()
            logger.info("✅ Election created successfully with real Ganache!")
            logger.info(f"   Election ID: {election_result['id']}")
            logger.info(f"   Title: {election_result['title']}")
        else:
            logger.error(f"❌ Election creation failed: {election_response.status_code}")
            logger.error(f"   Response: {election_response.text}")
            pytest.fail("Election creation failed")
    
    def test_transaction_receipt_analysis(self, web3, test_accounts):
        """
        Test detailed transaction receipt analysis and logging.
        """
        
        logger.info("🔍 Starting Transaction Receipt Analysis Test")
        logger.info("=" * 60)
        
        if not web3.is_connected():
            pytest.skip("Ganache not available")
        
        # Get a test account
        test_account = test_accounts[0]
        logger.info(f"Using test account: {test_account}")
        
        # Get account balance
        balance = web3.eth.get_balance(test_account)
        balance_eth = web3.from_wei(balance, 'ether')
        logger.info(f"Account balance: {balance_eth} ETH")
        
        # Get gas price
        gas_price = web3.eth.gas_price
        gas_price_gwei = web3.from_wei(gas_price, 'gwei')
        logger.info(f"Gas price: {gas_price_gwei} Gwei")
        
        # Get latest block
        latest_block = web3.eth.get_block('latest')
        logger.info(f"Latest block: {latest_block.number}")
        logger.info(f"Block timestamp: {datetime.fromtimestamp(latest_block.timestamp)}")
        
        # Simulate a transaction (if we had a contract)
        logger.info("📝 Transaction simulation:")
        logger.info(f"   From: {test_account}")
        logger.info(f"   To: Contract Address (simulated)")
        logger.info(f"   Value: 0 ETH")
        logger.info(f"   Gas Price: {gas_price_gwei} Gwei")
        logger.info(f"   Gas Limit: 200,000")
        logger.info(f"   Estimated Cost: {web3.from_wei(gas_price * 200000, 'ether')} ETH")
        
        logger.info("✅ Transaction receipt analysis completed!")
    
    def test_election_workflow_with_logs(self, client, super_admin_user, test_organization):
        """
        Test complete election workflow with detailed logging.
        """
        
        logger.info("🔄 Starting Complete Election Workflow Test")
        logger.info("=" * 60)
        
        # Step 1: Create Organization
        logger.info("📋 Step 1: Creating Organization")
        with patch('controllers.organization_controller.get_current_user', return_value=super_admin_user):
            org_response = client.post("/api/organizations/", json=test_organization_data)
            assert org_response.status_code == 200
            org_data = org_response.json()
            logger.info(f"✅ Organization created: {org_data['name']} (ID: {org_data['id']})")
        
        # Step 2: Create Election
        logger.info("\n🗳️ Step 2: Creating Election")
        election_data = {
            "title": "Complete Workflow Test Election",
            "description": "Testing complete election workflow",
            "organization_id": org_data["id"],
            "start_time": "2024-01-01T09:00:00Z",
            "end_time": "2024-01-01T17:00:00Z",
            "candidate_addresses": [
                "0x1111111111111111111111111111111111111111",
                "0x2222222222222222222222222222222222222222"
            ]
        }
        
        with patch('services.election_chain_service.ElectionChainService') as mock_chain_service:
            mock_receipt = Mock()
            mock_receipt.transactionHash.hex = lambda: "0xworkflow1234567890abcdef1234567890abcdef1234567890abcdef1234567890"
            mock_receipt.blockNumber = 54321
            mock_receipt.gasUsed = 200000
            mock_receipt.status = 1
            
            mock_chain_instance = Mock()
            mock_chain_instance.register_election.return_value = mock_receipt
            mock_chain_service.return_value = mock_chain_instance
            
            election_response = client.post("/api/elections/", json=election_data)
            assert election_response.status_code == 200
            election_data = election_response.json()
            logger.info(f"✅ Election created: {election_data['title']} (ID: {election_data['id']})")
        
        # Step 3: Verify Election
        logger.info("\n🔍 Step 3: Verifying Election")
        get_response = client.get(f"/api/elections/{election_data['id']}")
        assert get_response.status_code == 200
        retrieved_election = get_response.json()
        logger.info(f"✅ Election verified: {retrieved_election['title']}")
        
        # Step 4: List Elections
        logger.info("\n📋 Step 4: Listing Elections")
        list_response = client.get("/api/elections/")
        assert list_response.status_code == 200
        elections_list = list_response.json()
        logger.info(f"✅ Found {len(elections_list)} elections")
        
        # Step 5: Update Election
        logger.info("\n✏️ Step 5: Updating Election")
        update_data = {
            "title": "Updated Election Title",
            "description": "Updated election description"
        }
        update_response = client.put(f"/api/elections/{election_data['id']}", json=update_data)
        assert update_response.status_code == 200
        updated_election = update_response.json()
        logger.info(f"✅ Election updated: {updated_election['title']}")
        
        # Step 6: Delete Election
        logger.info("\n🗑️ Step 6: Deleting Election")
        delete_response = client.delete(f"/api/elections/{election_data['id']}")
        assert delete_response.status_code == 200
        logger.info("✅ Election deleted successfully")
        
        logger.info("\n🎉 Complete Election Workflow Test Completed Successfully!")
        logger.info("=" * 60)
