# Smart Contract to Backend Connectivity Guide

## Overview

The connectivity between smart contracts and the backend in your zk-voto system works through several layers and protocols. This guide explains the complete architecture and implementation.

## Architecture Diagram

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend       │    │   Blockchain    │
│   (React/Vue)   │    │   (FastAPI)     │    │   (Ethereum)    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │ HTTP/HTTPS            │ Web3.py               │ JSON-RPC
         │ REST API              │ HTTP Provider         │ HTTP/WebSocket
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────────┐
                    │   Ganache UI    │
                    │   (Local Dev)   │
                    └─────────────────┘
```

## 1. Connection Layers

### Layer 1: Network Connection
- **Protocol**: JSON-RPC over HTTP/WebSocket
- **Provider**: Web3.py HTTPProvider
- **Endpoint**: Ganache UI (http://127.0.0.1:7545)

### Layer 2: Contract Interface
- **ABI**: Application Binary Interface (contract function signatures)
- **Address**: Deployed contract address on blockchain
- **Account**: Private key for transaction signing

### Layer 3: Service Layer
- **OrganizationChainService**: Manages organization registration
- **ElectionChainService**: Manages election registration
- **Web3Submitter**: Handles vote submissions

## 2. Key Components

### 2.1 Web3.py Integration

```python
from web3 import Web3

# 1. Connect to blockchain
w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:7545"))

# 2. Load contract ABI and address
contract_abi = [...]  # Contract interface
contract_address = "0x0f67CC173d698c755b07Df89138D4aC509614B7C"

# 3. Create contract instance
contract = w3.eth.contract(
    address=contract_address,
    abi=contract_abi
)

# 4. Interact with contract
result = contract.functions.getOrgId(org_address).call()
```

### 2.2 Transaction Flow

```
1. Backend receives API request
2. Validates request data
3. Builds transaction with contract function call
4. Signs transaction with private key
5. Sends transaction to blockchain
6. Waits for transaction confirmation
7. Returns transaction hash to client
8. Client can verify transaction on blockchain explorer
```

## 3. Implementation Examples

### 3.1 Organization Registration

```python
class OrganizationChainService:
    def register_organization(self, org_address: str, org_id: int) -> str:
        # 1. Build transaction
        nonce = self.w3.eth.get_transaction_count(self.account.address)
        tx = self.contract.functions.registerOrganization(
            org_address, org_id
        ).build_transaction({
            "from": self.account.address,
            "nonce": nonce,
            "gas": 200000,
            "gasPrice": self.w3.eth.gas_price,
        })
        
        # 2. Sign transaction
        signed_tx = self.w3.eth.account.sign_transaction(tx, self.account.key)
        
        # 3. Send transaction
        tx_hash = self.w3.eth.send_raw_transaction(signed_tx.rawTransaction)
        
        # 4. Wait for confirmation
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        return receipt.transactionHash.hex()
```

### 3.2 Election Registration

```python
class ElectionChainService:
    def register_election(self, election_id: int, start_time: int, 
                         end_time: int, org_id: int, candidates: List[str]) -> str:
        # 1. Build transaction
        nonce = self.w3.eth.get_transaction_count(self.account.address)
        tx = self.contract.functions.registerElection(
            election_id, start_time, end_time, org_id, candidates
        ).build_transaction({
            "from": self.account.address,
            "nonce": nonce,
            "gas": 500000,
            "gasPrice": self.w3.eth.gas_price,
        })
        
        # 2. Sign and send
        signed_tx = self.w3.eth.account.sign_transaction(tx, self.account.key)
        tx_hash = self.w3.eth.send_raw_transaction(signed_tx.rawTransaction)
        
        # 3. Wait for confirmation
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        return receipt.transactionHash.hex()
```

## 4. Data Flow

### 4.1 Write Operations (Transactions)

```
Frontend → Backend API → Web3 Service → Blockchain
    ↓           ↓            ↓            ↓
  Request   Validation   Transaction   Confirmation
    ↓           ↓            ↓            ↓
  Response ← Transaction ← Receipt ← Block
```

### 4.2 Read Operations (Calls)

```
Frontend → Backend API → Web3 Service → Blockchain
    ↓           ↓            ↓            ↓
  Request   Processing   Contract Call   State Query
    ↓           ↓            ↓            ↓
  Response ← Data ← Result ← Contract State
```

## 5. Environment Configuration

### 5.1 Required Environment Variables

```bash
# Blockchain connection
RPC_URL=http://127.0.0.1:7545
CHAIN_ID=5777

# Contract addresses
ORG_REGISTRY_ADDRESS=0x0f67CC173d698c755b07Df89138D4aC509614B7C
ELECTION_REGISTRY_ADDRESS=0xa2B5716F1D2887EAb5Ef349ce42182d0a3c788fb

# Account credentials
PRIVATE_KEY=0x1234567890abcdef...
ACCOUNT_ADDRESS=0xA7167195e9b5a18DE08267911a8F578be5667293
```

### 5.2 Contract ABI

```json
[
  {
    "inputs": [
      {"internalType": "address", "name": "_orgAddress", "type": "address"},
      {"internalType": "uint256", "name": "_orgId", "type": "uint256"}
    ],
    "name": "registerOrganization",
    "outputs": [],
    "stateMutability": "nonpayable",
    "type": "function"
  }
]
```

## 6. Error Handling

### 6.1 Common Error Types

```python
try:
    # Contract interaction
    result = contract.functions.registerOrganization(org_address, org_id).call()
except web3.exceptions.ContractLogicError as e:
    # Contract-level error (e.g., "Org already registered")
    logger.error(f"Contract error: {e}")
except web3.exceptions.TransactionNotFound as e:
    # Transaction not found
    logger.error(f"Transaction not found: {e}")
except web3.exceptions.BlockNotFound as e:
    # Block not found
    logger.error(f"Block not found: {e}")
except Exception as e:
    # General error
    logger.error(f"Unexpected error: {e}")
```

## 7. Security Considerations

### 7.1 Private Key Management

```python
# ❌ Never hardcode private keys
PRIVATE_KEY = "0x1234567890abcdef..."

# ✅ Use environment variables
PRIVATE_KEY = os.getenv("PRIVATE_KEY")

# ✅ Use secure key management
from eth_account import Account
account = Account.from_key(os.getenv("PRIVATE_KEY"))
```

### 7.2 Input Validation

```python
def validate_address(address: str) -> bool:
    """Validate Ethereum address format."""
    if not address.startswith("0x"):
        return False
    if len(address) != 42:
        return False
    try:
        Web3.to_checksum_address(address)
        return True
    except:
        return False
```

## 8. Testing Strategy

### 8.1 Unit Tests

```python
def test_organization_registration():
    # Mock Web3 provider
    with patch('web3.Web3') as mock_web3:
        service = OrganizationChainService()
        result = service.register_organization(org_address, org_id)
        assert result == "0x1234567890abcdef..."
```

### 8.2 Integration Tests

```python
def test_election_workflow():
    # Use real Ganache instance
    service = ElectionChainService(
        rpc_url="http://127.0.0.1:7545",
        contract_address="0xa2B5716F1D2887EAb5Ef349ce42182d0a3c788fb"
    )
    
    # Test real transaction
    tx_hash = service.register_election(1, start_time, end_time, 1, candidates)
    assert tx_hash.startswith("0x")
```

## 9. Performance Optimization

### 9.1 Gas Optimization

```python
# Estimate gas before sending
gas_estimate = contract.functions.registerOrganization(
    org_address, org_id
).estimate_gas()

# Use estimated gas with buffer
tx = contract.functions.registerOrganization(
    org_address, org_id
).build_transaction({
    "gas": int(gas_estimate * 1.1),  # 10% buffer
    "gasPrice": w3.eth.gas_price
})
```

### 9.2 Batch Operations

```python
def batch_register_organizations(organizations: List[Tuple[str, int]]):
    """Register multiple organizations in batch."""
    for org_address, org_id in organizations:
        # Process in parallel
        asyncio.create_task(
            register_organization(org_address, org_id)
        )
```

## 10. Monitoring and Logging

### 10.1 Transaction Monitoring

```python
def monitor_transaction(tx_hash: str):
    """Monitor transaction status."""
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    
    if receipt.status == 1:
        logger.info(f"Transaction {tx_hash} successful")
    else:
        logger.error(f"Transaction {tx_hash} failed")
```

### 10.2 Event Listening

```python
def listen_for_events():
    """Listen for contract events."""
    event_filter = contract.events.OrganizationRegistered.create_filter(
        fromBlock='latest'
    )
    
    for event in event_filter.get_new_entries():
        logger.info(f"New organization registered: {event.args}")
```

## 11. Deployment Checklist

- [ ] Contract compiled and deployed
- [ ] Contract addresses updated in environment
- [ ] Private keys securely stored
- [ ] RPC endpoint accessible
- [ ] Gas limits configured
- [ ] Error handling implemented
- [ ] Logging configured
- [ ] Tests passing
- [ ] Security audit completed

## 12. Troubleshooting

### 12.1 Connection Issues

```python
# Check connection
if not w3.is_connected():
    raise ConnectionError("Cannot connect to blockchain")

# Check account balance
balance = w3.eth.get_balance(account.address)
if balance == 0:
    raise ValueError("Account has no ETH for gas")
```

### 12.2 Transaction Issues

```python
# Check transaction status
try:
    receipt = w3.eth.get_transaction_receipt(tx_hash)
    if receipt.status == 0:
        logger.error("Transaction failed")
except TransactionNotFound:
    logger.error("Transaction not found")
```

This guide provides a comprehensive understanding of how your backend connects to smart contracts in the zk-voto system.

