# Smart Contract to Backend Connectivity Flow

## Complete Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                                FRONTEND LAYER                                  │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐            │
│  │   React/Vue     │    │   Mobile App    │    │   Web App       │            │
│  │   Interface     │    │   Interface     │    │   Interface     │            │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘            │
└─────────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    │ HTTP/HTTPS
                                    │ REST API Calls
                                    │
┌─────────────────────────────────────────────────────────────────────────────────┐
│                                BACKEND LAYER                                   │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐            │
│  │   FastAPI       │    │   Controllers   │    │   Services      │            │
│  │   Endpoints     │    │   (Business     │    │   (Data         │            │
│  │   /api/v1/...   │    │    Logic)       │    │    Processing)  │            │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘            │
│                                    │                                           │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐            │
│  │   Database      │    │   Web3.py       │    │   Blockchain    │            │
│  │   (PostgreSQL)  │    │   Services      │    │   Services      │            │
│  │   - Users       │    │   - Contract    │    │   - Organization│            │
│  │   - Elections   │    │     Interaction │    │     Registry    │            │
│  │   - Votes       │    │   - Transaction │    │   - Election    │            │
│  │   - Tokens      │    │     Signing     │    │     Registry    │            │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘            │
└─────────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    │ JSON-RPC
                                    │ HTTP/WebSocket
                                    │
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              BLOCKCHAIN LAYER                                  │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐            │
│  │   Ganache UI    │    │   Ethereum      │    │   Smart         │            │
│  │   (Local Dev)   │    │   Testnet       │    │   Contracts     │            │
│  │   - 10 Accounts │    │   (Goerli)      │    │   - Organization│            │
│  │   - 100 ETH     │    │   - Real Gas    │    │     Registry    │            │
│  │   - Fast Blocks │    │   - Real Cost   │    │   - Election    │            │
│  └─────────────────┘    └─────────────────┘    │     Registry    │            │
│                                                 └─────────────────┘            │
└─────────────────────────────────────────────────────────────────────────────────┘
```

## Detailed Transaction Flow

### 1. Organization Registration Flow

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Frontend  │    │   Backend   │    │   Web3.py   │    │  Blockchain │
│             │    │             │    │             │    │             │
│ 1. User     │───▶│ 2. Validate │───▶│ 3. Build    │───▶│ 4. Execute  │
│    submits  │    │    data     │    │    tx       │    │    tx       │
│    org data │    │             │    │             │    │             │
│             │    │             │    │             │    │             │
│ 5. Show     │◀───│ 6. Return   │◀───│ 7. Get      │◀───│ 8. Return   │
│    success  │    │    tx hash  │    │    receipt  │    │    receipt  │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
```

### 2. Election Registration Flow

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Frontend  │    │   Backend   │    │   Web3.py   │    │  Blockchain │
│             │    │             │    │             │    │             │
│ 1. User     │───▶│ 2. Validate │───▶│ 3. Check    │───▶│ 4. Verify   │
│    creates  │    │    election │    │    org      │    │    org      │
│    election │    │    data     │    │    exists   │    │    exists   │
│             │    │             │    │             │    │             │
│             │    │             │    │ 5. Build    │───▶│ 6. Execute  │
│             │    │             │    │    tx       │    │    tx       │
│             │    │             │    │             │    │             │
│ 7. Show     │◀───│ 8. Return   │◀───│ 9. Get      │◀───│10. Return   │
│    success  │    │    tx hash  │    │    receipt  │    │    receipt  │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
```

## Code Architecture Layers

### Layer 1: API Endpoints (FastAPI)
```python
@app.post("/api/v1/organizations")
async def create_organization(org_data: OrganizationCreate):
    # Validate input
    # Call service layer
    # Return response
```

### Layer 2: Service Layer (Business Logic)
```python
class OrganizationService:
    def create_organization(self, org_data):
        # Business logic
        # Database operations
        # Blockchain operations
```

### Layer 3: Blockchain Service (Web3.py)
```python
class OrganizationChainService:
    def register_organization(self, org_address, org_id):
        # Build transaction
        # Sign transaction
        # Send transaction
        # Wait for confirmation
```

### Layer 4: Smart Contracts (Solidity)
```solidity
contract OrganizationRegistry {
    function registerOrganization(address _orgAddress, uint256 _orgId) public {
        // Contract logic
        // Emit events
    }
}
```

## Data Flow Examples

### Example 1: Organization Registration

```python
# 1. Frontend sends request
POST /api/v1/organizations
{
    "name": "Election Commission",
    "address": "0x413b0E86761aeAafD48F3F43CB551681D0B70365",
    "description": "Government election body"
}

# 2. Backend processes request
def create_organization(org_data):
    # Validate data
    # Save to database
    # Register on blockchain
    tx_hash = org_chain_service.register_organization(
        org_data.address, 
        org_data.id
    )
    return {"tx_hash": tx_hash}

# 3. Web3.py builds transaction
tx = contract.functions.registerOrganization(
    org_address, org_id
).build_transaction({
    "from": account.address,
    "nonce": nonce,
    "gas": gas_limit,
    "gasPrice": gas_price
})

# 4. Transaction sent to blockchain
signed_tx = account.sign_transaction(tx)
tx_hash = w3.eth.send_raw_transaction(signed_tx.rawTransaction)
receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
```

### Example 2: Election Registration

```python
# 1. Frontend sends request
POST /api/v1/elections
{
    "title": "Presidential Election 2024",
    "start_time": "2024-01-01T00:00:00Z",
    "end_time": "2024-01-02T00:00:00Z",
    "organization_id": 1,
    "candidates": [
        "0xcd7d0FE9E20231Dfff8540c166a65CEaa724f176",
        "0x48b6d71eF16BA935014F047678b6b658F1ca5f67"
    ]
}

# 2. Backend processes request
def create_election(election_data):
    # Validate data
    # Check organization exists
    # Save to database
    # Register on blockchain
    tx_hash = election_chain_service.register_election(
        election_data.id,
        election_data.start_time,
        election_data.end_time,
        election_data.organization_id,
        election_data.candidates
    )
    return {"tx_hash": tx_hash}

# 3. Web3.py builds transaction
tx = contract.functions.registerElection(
    election_id, start_time, end_time, org_id, candidates
).build_transaction({
    "from": account.address,
    "nonce": nonce,
    "gas": gas_limit,
    "gasPrice": gas_price
})

# 4. Transaction sent to blockchain
signed_tx = account.sign_transaction(tx)
tx_hash = w3.eth.send_raw_transaction(signed_tx.rawTransaction)
receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
```

## Error Handling Flow

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Frontend  │    │   Backend   │    │   Web3.py   │    │  Blockchain │
│             │    │             │    │             │    │             │
│ 1. User     │───▶│ 2. Validate │───▶│ 3. Build    │───▶│ 4. Execute  │
│    submits  │    │    data     │    │    tx       │    │    tx       │
│    data     │    │             │    │             │    │             │
│             │    │             │    │             │    │             │
│ 5. Show     │◀───│ 6. Return   │◀───│ 7. Handle   │◀───│ 8. Return   │
│    error    │    │    error    │    │    error    │    │    error    │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
```

## Security Considerations

### 1. Private Key Management
```python
# ❌ Never hardcode
PRIVATE_KEY = "0x1234567890abcdef..."

# ✅ Use environment variables
PRIVATE_KEY = os.getenv("PRIVATE_KEY")

# ✅ Use secure key management
from eth_account import Account
account = Account.from_key(os.getenv("PRIVATE_KEY"))
```

### 2. Input Validation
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

### 3. Gas Management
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

## Monitoring and Logging

### 1. Transaction Monitoring
```python
def monitor_transaction(tx_hash: str):
    """Monitor transaction status."""
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    
    if receipt.status == 1:
        logger.info(f"Transaction {tx_hash} successful")
    else:
        logger.error(f"Transaction {tx_hash} failed")
```

### 2. Event Listening
```python
def listen_for_events():
    """Listen for contract events."""
    event_filter = contract.events.OrganizationRegistered.create_filter(
        fromBlock='latest'
    )
    
    for event in event_filter.get_new_entries():
        logger.info(f"New organization registered: {event.args}")
```

This diagram shows the complete flow from frontend to blockchain, including all the layers and data transformations that occur in your zk-voto system.

