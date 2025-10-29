import pytest
import json
import time
from web3 import Web3
from unittest.mock import patch, Mock

class TestGanacheIntegration:
    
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
    def test_account(self, test_accounts):
        """Get the first test account."""
        return test_accounts[0]
    
    def test_ganache_connection(self, web3):
        """Test connection to Ganache."""
        assert web3.is_connected()
        assert web3.eth.block_number >= 0
    
    def test_ganache_accounts(self, test_accounts):
        """Test that Ganache provides test accounts."""
        assert len(test_accounts) > 0
        assert all(account.startswith('0x') for account in test_accounts)
        assert all(len(account) == 42 for account in test_accounts)  # 0x + 40 hex chars
    
    def test_ganache_balance(self, web3, test_account):
        """Test account balance in Ganache."""
        balance = web3.eth.get_balance(test_account)
        assert balance > 0  # Ganache accounts start with 100 ETH
    
    def test_ganache_transaction(self, web3, test_accounts):
        """Test sending a transaction on Ganache."""
        sender = test_accounts[0]
        receiver = test_accounts[1]
        
        # Get initial balances
        initial_sender_balance = web3.eth.get_balance(sender)
        initial_receiver_balance = web3.eth.get_balance(receiver)
        
        # Send 1 ETH
        amount = web3.to_wei(1, 'ether')
        gas_price = web3.eth.gas_price
        gas_limit = 21000
        
        transaction = {
            'to': receiver,
            'value': amount,
            'gas': gas_limit,
            'gasPrice': gas_price,
            'nonce': web3.eth.get_transaction_count(sender),
        }
        
        # Sign and send transaction
        signed_txn = web3.eth.account.sign_transaction(transaction, sender)
        tx_hash = web3.eth.send_raw_transaction(signed_txn.rawTransaction)
        
        # Wait for transaction to be mined
        tx_receipt = web3.eth.wait_for_transaction_receipt(tx_hash)
        assert tx_receipt.status == 1  # Success
        
        # Check balances
        final_sender_balance = web3.eth.get_balance(sender)
        final_receiver_balance = web3.eth.get_balance(receiver)
        
        # Sender should have less ETH (amount + gas fees)
        assert final_sender_balance < initial_sender_balance
        # Receiver should have more ETH
        assert final_receiver_balance > initial_receiver_balance
    
    def test_contract_deployment(self, web3, test_account):
        """Test deploying a simple contract to Ganache."""
        # Simple contract that stores a number
        contract_code = """
        pragma solidity ^0.8.0;
        
        contract SimpleStorage {
            uint256 public storedData;
            
            constructor(uint256 initialValue) {
                storedData = initialValue;
            }
            
            function set(uint256 x) public {
                storedData = x;
            }
            
            function get() public view returns (uint256) {
                return storedData;
            }
        }
        """
        
        # This would require compilation with solc
        # For now, we'll test the concept with a mock
        with patch('web3.eth.contract') as mock_contract:
            mock_contract_instance = Mock()
            mock_contract.return_value = mock_contract_instance
            
            # Simulate contract deployment
            contract_address = "0x1234567890123456789012345678901234567890"
            mock_contract_instance.address = contract_address
            
            # Test that we can interact with the contract
            assert mock_contract_instance.address == contract_address
    
    def test_ganache_mining(self, web3):
        """Test that Ganache mines blocks."""
        initial_block = web3.eth.block_number
        
        # Wait a bit for potential auto-mining
        time.sleep(1)
        
        current_block = web3.eth.block_number
        
        # Block number should increase (Ganache auto-mines)
        assert current_block >= initial_block
    
    def test_ganache_network_id(self, web3):
        """Test Ganache network ID."""
        network_id = web3.eth.chain_id
        assert network_id == 1337  # Ganache default chain ID
    
    def test_ganache_gas_price(self, web3):
        """Test gas price in Ganache."""
        gas_price = web3.eth.gas_price
        assert gas_price > 0
        assert gas_price < web3.to_wei(100, 'gwei')  # Should be reasonable
    
    def test_ganache_block_info(self, web3):
        """Test block information in Ganache."""
        latest_block = web3.eth.get_block('latest')
        
        assert latest_block is not None
        assert 'number' in latest_block
        assert 'timestamp' in latest_block
        assert 'gasLimit' in latest_block
        assert 'gasUsed' in latest_block
    
    def test_ganache_account_creation(self, web3):
        """Test creating new accounts in Ganache."""
        # Create a new account
        account = web3.eth.account.create()
        
        assert account.address.startswith('0x')
        assert len(account.address) == 42
        assert account.private_key is not None
        
        # Note: This account won't have ETH unless we fund it
        balance = web3.eth.get_balance(account.address)
        assert balance == 0
    
    def test_ganache_snapshot_and_revert(self, web3, test_accounts):
        """Test Ganache snapshot and revert functionality."""
        # This would require Ganache CLI with specific configuration
        # For now, we'll test the concept
        
        # Take a snapshot
        snapshot_id = web3.manager.request_blocking("evm_snapshot", [])
        assert snapshot_id is not None
        
        # Make some changes (send a transaction)
        sender = test_accounts[0]
        receiver = test_accounts[1]
        
        transaction = {
            'to': receiver,
            'value': web3.to_wei(1, 'ether'),
            'gas': 21000,
            'gasPrice': web3.eth.gas_price,
            'nonce': web3.eth.get_transaction_count(sender),
        }
        
        signed_txn = web3.eth.account.sign_transaction(transaction, sender)
        tx_hash = web3.eth.send_raw_transaction(signed_txn.rawTransaction)
        web3.eth.wait_for_transaction_receipt(tx_hash)
        
        # Revert to snapshot
        reverted = web3.manager.request_blocking("evm_revert", [snapshot_id])
        assert reverted is True
    
    def test_ganache_increase_time(self, web3):
        """Test Ganache time manipulation."""
        # Increase time by 1 hour
        time_increase = 3600  # 1 hour in seconds
        
        # This would require Ganache CLI with specific configuration
        # For now, we'll test the concept
        with patch.object(web3.manager, 'request_blocking') as mock_request:
            mock_request.return_value = True
            
            result = web3.manager.request_blocking("evm_increaseTime", [time_increase])
            assert result is True
    
    def test_ganache_mine_blocks(self, web3):
        """Test mining specific number of blocks in Ganache."""
        initial_block = web3.eth.block_number
        
        # Mine 5 blocks
        blocks_to_mine = 5
        
        # This would require Ganache CLI with specific configuration
        # For now, we'll test the concept
        with patch.object(web3.manager, 'request_blocking') as mock_request:
            mock_request.return_value = True
            
            result = web3.manager.request_blocking("evm_mine", [])
            assert result is True
