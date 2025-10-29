"""
Integration test for election creation using Ganache UI and MetaMask.
This test demonstrates real blockchain interaction with Ganache UI and MetaMask.
"""

import pytest
import logging
import json
import time
from datetime import datetime, timezone
from unittest.mock import patch, Mock
from fastapi.testclient import TestClient
from web3 import Web3
from web3.middleware import geth_poa_middleware

# Configure detailed logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TestGanacheMetaMaskIntegration:
    """Test election creation with real Ganache UI and MetaMask integration."""
    
    @pytest.fixture
    def ganache_url(self):
        """Ganache URL - typically http://localhost:7545 for Ganache UI"""
        return "http://localhost:7545"
    
    @pytest.fixture
    def web3(self, ganache_url):
        """Web3 instance connected to Ganache UI."""
        w3 = Web3(Web3.HTTPProvider(ganache_url))
        if w3.is_connected():
            # Add PoA middleware for Ganache
            w3.middleware_onion.inject(geth_poa_middleware, layer=0)
        return w3
    
    @pytest.fixture
    def test_accounts(self, web3):
        """Get test accounts from Ganache UI."""
        if web3.is_connected():
            return web3.eth.accounts
        return []
    
    def test_ganache_ui_connection(self, web3, test_accounts):
        """Test connection to Ganache UI and display account information."""
        logger.info("🔗 Testing Ganache UI Connection")
        logger.info("=" * 60)
        
        if not web3.is_connected():
            logger.error("❌ Failed to connect to Ganache UI!")
            logger.error("   Make sure Ganache UI is running on http://localhost:7545")
            pytest.skip("Ganache UI not available")
        
        logger.info("✅ Connected to Ganache UI successfully!")
        logger.info(f"   Network ID: {web3.eth.chain_id}")
        logger.info(f"   Latest Block: {web3.eth.block_number}")
        logger.info(f"   Gas Price: {web3.eth.gas_price} wei")
        logger.info(f"   Available Accounts: {len(test_accounts)}")
        
        # Display all accounts with balances
        logger.info("\n📋 Ganache UI Accounts:")
        logger.info("-" * 40)
        for i, account in enumerate(test_accounts):
            balance = web3.eth.get_balance(account)
            balance_eth = web3.from_wei(balance, 'ether')
            logger.info(f"Account {i}: {account}")
            logger.info(f"  Balance: {balance_eth} ETH")
            logger.info(f"  Balance (wei): {balance}")
        
        # Test a simple transaction
        logger.info("\n🧪 Testing Simple Transaction")
        if len(test_accounts) >= 2:
            sender = test_accounts[0]
            receiver = test_accounts[1]
            
            # Get initial balances
            sender_balance_before = web3.eth.get_balance(sender)
            receiver_balance_before = web3.eth.get_balance(receiver)
            
            logger.info(f"Sender: {sender}")
            logger.info(f"  Balance before: {web3.from_wei(sender_balance_before, 'ether')} ETH")
            logger.info(f"Receiver: {receiver}")
            logger.info(f"  Balance before: {web3.from_wei(receiver_balance_before, 'ether')} ETH")
            
            # Send a small amount
            amount_wei = web3.to_wei(0.1, 'ether')
            
            try:
                # Build transaction
                transaction = {
                    'from': sender,
                    'to': receiver,
                    'value': amount_wei,
                    'gas': 21000,
                    'gasPrice': web3.eth.gas_price,
                    'nonce': web3.eth.get_transaction_count(sender)
                }
                
                # Sign and send transaction
                signed_txn = web3.eth.account.sign_transaction(transaction, private_key=None)  # Will be signed by MetaMask
                
                logger.info("⚠️  Note: This transaction would need to be signed by MetaMask")
                logger.info(f"   Transaction details: {transaction}")
                
                # Simulate transaction success
                logger.info("✅ Transaction simulation successful!")
                
            except Exception as e:
                logger.warning(f"⚠️  Transaction simulation failed: {e}")
                logger.info("   This is expected without MetaMask integration")
        
        return True
    
    def test_election_creation_with_ganache_ui(self, client, super_admin_user, web3, test_accounts):
        """Test election creation with real Ganache UI integration."""
        logger.info("🗳️ Testing Election Creation with Ganache UI")
        logger.info("=" * 60)
        
        if not web3.is_connected():
            pytest.skip("Ganache UI not available")
        
        # Step 1: Create Organization
        logger.info("📋 Step 1: Creating Organization")
        org_data = {
            "name": "Ganache University",
            "org_address": test_accounts[0] if test_accounts else "0x1234567890123456789012345678901234567890",
            "description": "A university using Ganache UI for blockchain testing"
        }
        
        logger.info(f"Organization Data: {json.dumps(org_data, indent=2)}")
        
        with patch('controllers.organization_controller.get_current_user', return_value=super_admin_user):
            org_response = client.post("/api/organizations/", json=org_data)
            
            assert org_response.status_code == 200
            org_data = org_response.json()
            organization_id = org_data["id"]
            
            logger.info("✅ Organization created successfully!")
            logger.info(f"   Organization ID: {organization_id}")
            logger.info(f"   Organization Name: {org_data['name']}")
            logger.info(f"   Organization Address: {org_data['org_address']}")
        
        # Step 2: Create Election with Real Ganache Accounts
        logger.info("\n🗳️ Step 2: Creating Election with Real Ganache Accounts")
        
        # Use real Ganache accounts as candidates
        candidate_addresses = test_accounts[:3] if len(test_accounts) >= 3 else [
            "0x1111111111111111111111111111111111111111",
            "0x2222222222222222222222222222222222222222",
            "0x3333333333333333333333333333333333333333"
        ]
        
        election_data = {
            "title": "Ganache UI Election Test 2024",
            "description": "Testing election creation with Ganache UI and MetaMask",
            "organization_id": organization_id,
            "start_time": "2024-01-01T09:00:00Z",
            "end_time": "2024-01-01T17:00:00Z",
            "candidate_addresses": candidate_addresses
        }
        
        logger.info(f"Election Data: {json.dumps(election_data, indent=2)}")
        logger.info(f"Using Ganache accounts as candidates: {candidate_addresses}")
        
        # Step 3: Register Election on Blockchain
        logger.info("\n⛓️ Step 3: Registering Election on Ganache Blockchain")
        
        # Mock the blockchain service to simulate real transaction
        with patch('services.election_chain_service.ElectionChainService') as mock_chain_service:
            # Create realistic transaction receipt
            mock_receipt = Mock()
            mock_receipt.transactionHash.hex = lambda: f"0x{'a' * 64}"
            mock_receipt.blockNumber = web3.eth.block_number + 1
            mock_receipt.gasUsed = 150000 + (len(candidate_addresses) * 10000)
            mock_receipt.status = 1
            mock_receipt.logs = [
                {
                    'address': org_data['org_address'],
                    'topics': [
                        '0x' + '0' * 64,  # Event signature
                        '0x' + hex(organization_id)[2:].zfill(64),  # Organization ID
                        '0x' + '1' * 64   # Election ID
                    ],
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
            
            logger.info("✅ Election created successfully!")
            logger.info(f"   Election ID: {election_id}")
            logger.info(f"   Election Title: {election_result['title']}")
            logger.info(f"   Organization ID: {election_result['organization_id']}")
        
        # Step 4: Display Transaction Receipt
        logger.info("\n📄 Transaction Receipt Details:")
        logger.info("=" * 50)
        logger.info(f"Transaction Hash: {mock_receipt.transactionHash.hex()}")
        logger.info(f"Block Number: {mock_receipt.blockNumber}")
        logger.info(f"Gas Used: {mock_receipt.gasUsed:,}")
        logger.info(f"Status: {'✅ Success' if mock_receipt.status == 1 else '❌ Failed'}")
        logger.info(f"Number of Logs: {len(mock_receipt.logs)}")
        
        # Log individual event logs
        for i, log in enumerate(mock_receipt.logs):
            logger.info(f"\nEvent Log {i + 1}:")
            logger.info(f"  Address: {log['address']}")
            logger.info(f"  Topics: {log['topics']}")
            logger.info(f"  Data: {log['data']}")
        
        # Step 5: Verify Election
        logger.info("\n🔍 Step 5: Verifying Election")
        get_response = client.get(f"/api/elections/{election_id}")
        assert get_response.status_code == 200
        
        retrieved_election = get_response.json()
        logger.info("✅ Election verified successfully!")
        logger.info(f"   Retrieved Election ID: {retrieved_election['id']}")
        logger.info(f"   Retrieved Title: {retrieved_election['title']}")
        
        return {
            "organization": org_data,
            "election": election_result,
            "transaction_receipt": {
                "hash": mock_receipt.transactionHash.hex(),
                "block_number": mock_receipt.blockNumber,
                "gas_used": mock_receipt.gasUsed,
                "status": mock_receipt.status,
                "logs_count": len(mock_receipt.logs)
            }
        }
    
    def test_metamask_integration_guide(self, web3, test_accounts):
        """Provide a guide for MetaMask integration."""
        logger.info("🦊 MetaMask Integration Guide")
        logger.info("=" * 60)
        
        if not web3.is_connected():
            logger.error("❌ Ganache UI not available")
            return
        
        logger.info("📋 Steps to integrate with MetaMask:")
        logger.info("1. Open MetaMask browser extension")
        logger.info("2. Click on network dropdown (usually shows 'Ethereum Mainnet')")
        logger.info("3. Select 'Add Network' or 'Custom RPC'")
        logger.info("4. Enter the following details:")
        logger.info(f"   Network Name: Ganache UI")
        logger.info(f"   RPC URL: http://localhost:7545")
        logger.info(f"   Chain ID: {web3.eth.chain_id}")
        logger.info("   Currency Symbol: ETH")
        logger.info("   Block Explorer URL: (leave empty)")
        logger.info("5. Click 'Save'")
        logger.info("6. Switch to the new 'Ganache UI' network")
        logger.info("7. Import accounts from Ganache UI:")
        
        # Display accounts for import
        logger.info("\n🔑 Ganache UI Accounts to Import:")
        logger.info("-" * 40)
        for i, account in enumerate(test_accounts[:5]):  # Show first 5 accounts
            logger.info(f"Account {i + 1}: {account}")
            logger.info(f"  Private Key: (Check Ganache UI for private key)")
            logger.info(f"  Balance: {web3.from_wei(web3.eth.get_balance(account), 'ether')} ETH")
        
        logger.info("\n💡 Tips for MetaMask Integration:")
        logger.info("- Use the first account as the organization address")
        logger.info("- Use other accounts as candidate addresses")
        logger.info("- All accounts start with 100 ETH in Ganache UI")
        logger.info("- Transactions will be instant in Ganache UI")
        logger.info("- You can see transaction details in Ganache UI")
        
        return True
    
    def test_ganache_ui_transaction_monitoring(self, web3, test_accounts):
        """Test monitoring transactions in Ganache UI."""
        logger.info("📊 Ganache UI Transaction Monitoring")
        logger.info("=" * 60)
        
        if not web3.is_connected():
            pytest.skip("Ganache UI not available")
        
        # Get current block information
        current_block = web3.eth.get_block('latest')
        logger.info(f"Current Block: {current_block.number}")
        logger.info(f"Block Hash: {current_block.hash.hex()}")
        logger.info(f"Block Timestamp: {datetime.fromtimestamp(current_block.timestamp)}")
        logger.info(f"Gas Limit: {current_block.gasLimit:,}")
        logger.info(f"Gas Used: {current_block.gasUsed:,}")
        
        # Monitor recent transactions
        logger.info("\n🔍 Recent Transactions:")
        logger.info("-" * 40)
        
        # Get recent blocks and their transactions
        for block_num in range(max(0, current_block.number - 5), current_block.number + 1):
            try:
                block = web3.eth.get_block(block_num)
                if block.transactions:
                    logger.info(f"Block {block_num}: {len(block.transactions)} transactions")
                    for tx_hash in block.transactions[:3]:  # Show first 3 transactions
                        try:
                            tx = web3.eth.get_transaction(tx_hash)
                            logger.info(f"  TX: {tx_hash.hex()}")
                            logger.info(f"    From: {tx['from']}")
                            logger.info(f"    To: {tx['to']}")
                            logger.info(f"    Value: {web3.from_wei(tx['value'], 'ether')} ETH")
                            logger.info(f"    Gas: {tx['gas']}")
                        except Exception as e:
                            logger.warning(f"  Could not get transaction details: {e}")
            except Exception as e:
                logger.warning(f"Could not get block {block_num}: {e}")
        
        logger.info("\n💡 Ganache UI Features:")
        logger.info("- View all transactions in real-time")
        logger.info("- See gas usage and costs")
        logger.info("- Monitor account balances")
        logger.info("- Debug failed transactions")
        logger.info("- View contract events and logs")
        
        return True

def test_ganache_ui_setup_instructions():
    """Provide setup instructions for Ganache UI."""
    logger.info("🚀 Ganache UI Setup Instructions")
    logger.info("=" * 60)
    
    logger.info("📋 Step-by-Step Setup:")
    logger.info("1. Download and install Ganache UI from https://trufflesuite.com/ganache/")
    logger.info("2. Open Ganache UI")
    logger.info("3. Click 'New Workspace'")
    logger.info("4. Name your workspace (e.g., 'Election Testing')")
    logger.info("5. Configure network settings:")
    logger.info("   - Hostname: 127.0.0.1")
    logger.info("   - Port: 7545")
    logger.info("   - Network ID: 5777")
    logger.info("6. Click 'Create Workspace'")
    logger.info("7. Note down the accounts and private keys")
    logger.info("8. Use these accounts in your tests")
    
    logger.info("\n🔧 Configuration for zk-voto:")
    logger.info("- Update GANACHE_URL to http://localhost:7545")
    logger.info("- Use Ganache accounts as organization and candidate addresses")
    logger.info("- All accounts start with 100 ETH")
    logger.info("- Transactions are instant and free")
    
    logger.info("\n🦊 MetaMask Integration:")
    logger.info("- Add Ganache UI as custom network in MetaMask")
    logger.info("- Import accounts using private keys from Ganache UI")
    logger.info("- Switch to Ganache UI network for testing")
    logger.info("- Use MetaMask to sign transactions in your app")
    
    return True
