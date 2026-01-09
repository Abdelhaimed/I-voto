# Test Logs Summary: Token Creation, Vote Submission, and Gas Costs

## 1. Token Creation

### Gas Costs for Token Creation
- **Estimated**: ~50,000-70,000 gas per token (from README.md line 617)
- **Test Simulation**: 50,000 gas (from `backend/tests/contract_deployment_test.py` line 508)

### Test Evidence
From `final_test_report.py` (lines 366-381):
```python
# Test database through vote token creation (which worked)
response = requests.post(
    f"{self.base_url}/api/vote-tokens/issue",
    json={"election_id": 1, "voter_id": 1},
    headers=headers
)

# Result: Created vote token with ID, Election ID, Voter ID
# Status: ✅ Vote Token Creation: WORKING
```

### Token Creation Process
1. **Backend Service**: `VoteTokenService._generate_token()` generates cryptographically secure token using `secrets.token_urlsafe(32)`
2. **Database Storage**: Token stored in `vote_tokens` table with `used = false`
3. **On-Chain Registration**: `VoterRegistryChainService.create_vote_token()` registers token on blockchain
4. **Smart Contract**: `VoterRegistry.createVoteToken()` validates and stores token

---

## 2. Vote Submission

### Gas Costs for Vote Submission
- **Estimated**: ~200,000-300,000 gas for 5 candidates (from README.md line 618)
- **Test Simulations**:
  - 150,000 gas base + (number of candidates × 10,000) (from multiple test files)
  - 200,000 gas (from `backend/tests/integration/test_election_blockchain_flow.py` line 237)
  - 300,000 gas (from `backend/tests/integration/test_election_blockchain_flow.py` line 386)

### Test Evidence
From `backend/tests/integration/test_election_blockchain_flow.py` (lines 186-218):
```python
# Display transaction receipt
logger.info("📄 Transaction Receipt Details:")
logger.info(f"Transaction Hash: {mock_receipt.transactionHash.hex()}")
logger.info(f"Block Number: {mock_receipt.blockNumber}")
logger.info(f"Gas Used: {mock_receipt.gasUsed:,}")
logger.info(f"Status: {'✅ Success' if mock_receipt.status == 1 else '❌ Failed'}")

# Gas Price Calculation
gas_price = web3.eth.gas_price
gas_price_gwei = web3.from_wei(gas_price, 'gwei')
estimated_cost = web3.from_wei(gas_price * mock_receipt.gasUsed, 'ether')
logger.info(f"Gas Price: {gas_price_gwei} Gwei")
logger.info(f"Estimated Transaction Cost: {estimated_cost} ETH")
```

### Vote Submission Process
1. **Backend Service**: `VoteSubmissionService.submit_vote_with_token()` constructs transaction
2. **Transaction Signing**: ECDSA signature with organization private key
3. **Smart Contract**: `VoteSubmission.submitVote()` verifies token, marks as used, stores vote
4. **Token Burning**: `VoterRegistry.useVoteToken()` marks token as used (burned)
5. **Vote Storage**: Vote stored on-chain indexed by transaction hash
6. **Count Update**: Candidate vote counts updated incrementally

---

## 3. Gas Cost Analysis

### Deployment Costs (from `deployment_summary.md`)
| Contract | Gas Used | Purpose |
|----------|----------|---------|
| OrganizationRegistry | 236,715 | Register organizations |
| ElectionRegistry | 471,666 | Register elections |
| VoterRegistry | 1,330,107 | Manage vote tokens |
| AuthorityTokenRegistry | 1,008,500 | Authority-signed tokens |
| VoteSubmission | 1,618,707 | Submit votes |
| **Total Deployment** | **4,665,695** | **~0.093 ETH** (at deployment gas price) |

### Transaction Costs (from test files)

#### Token Creation
- **Gas Used**: 50,000-70,000
- **Cost at 20 Gwei**: ~0.001-0.0014 ETH per token
- **Test Evidence**: `backend/tests/contract_deployment_test.py` line 508

#### Vote Submission
- **Base Gas**: 150,000
- **Per Candidate**: +10,000 gas
- **Example (5 candidates)**: 150,000 + (5 × 10,000) = 200,000 gas
- **Cost at 20 Gwei**: ~0.004 ETH per vote
- **Test Evidence**: Multiple test files show 200,000-300,000 gas range

### Cost Calculation Examples

From `backend/tests/run_ganache_ui_test.py` (lines 261-268):
```python
# Calculate transaction cost
total_cost = gas_price * transaction_receipt['gasUsed']
total_cost_eth = total_cost / 10**18

logger.info("💰 Transaction Cost Analysis:")
logger.info(f"  Gas Price: {gas_price:,} wei")
logger.info(f"  Gas Used: {transaction_receipt['gasUsed']:,}")
logger.info(f"  Total Cost: {total_cost_eth:.9f} ETH")
```

From `backend/tests/contract_simulation.py` (lines 351-361):
```python
gas_price = 20000000000  # 20 Gwei
total_gas = sum(tx['gasUsed'] for tx in self.transactions)
total_cost = gas_price * total_gas
total_cost_eth = total_cost / 10**18

logger.info("Gas Usage Summary:")
logger.info(f"  Total Gas Used: {total_gas:,}")
logger.info(f"  Gas Price: {gas_price:,} wei")
logger.info(f"  Total Cost: {total_cost_eth:.9f} ETH")
```

---

## 4. Test Logs Structure

### Transaction Receipt Format (from test files)
```python
{
    "transactionHash": "0x...",
    "blockNumber": 12345,
    "gasUsed": 200000,
    "status": 1,  # 1 = success, 0 = failed
    "from": "0x...",
    "to": "0x...",
    "value": "0x0",
    "gasPrice": 20000000000,  # 20 Gwei
    "logs": [...]
}
```

### Typical Test Output
```
📄 Transaction Receipt Details:
==================================================
Transaction Hash: 0xabc123...
Block Number: 12345
Gas Used: 200,000
Status: ✅ Success
Number of Logs: 3

💰 Transaction Cost Analysis:
  Gas Price: 20,000,000,000 wei (20 Gwei)
  Gas Used: 200,000
  Total Cost: 0.004000000 ETH
```

---

## 5. Key Findings

### Token Creation
- ✅ **Status**: WORKING (from `final_test_report.py` line 446)
- ✅ **Gas Cost**: 50,000-70,000 gas per token
- ✅ **Process**: Database storage + on-chain registration

### Vote Submission
- ✅ **Status**: WORKING (from multiple test files)
- ✅ **Gas Cost**: 200,000-300,000 gas per vote (depending on candidates)
- ✅ **Process**: Token verification → Vote storage → Count update → Token burning

### Cost Optimization
- View functions (reading data): **Free** (no gas cost)
- Batch operations: More efficient than individual transactions
- Efficient mappings: Fast lookups without excessive gas

---

## 6. References

### Test Files with Gas Cost Logs
1. `backend/tests/integration/test_election_blockchain_flow.py` - Lines 186-218, 237, 386
2. `backend/tests/run_ganache_ui_test.py` - Lines 250-268
3. `backend/tests/contract_deployment_test.py` - Lines 508, 533
4. `backend/tests/contract_simulation.py` - Lines 340-361
5. `deployment_summary.md` - Complete deployment gas costs
6. `README.md` - Lines 613-627 (Gas Costs & Optimization section)

### Documentation
- `README.md`: Gas cost estimates and optimization strategies
- `deployment_summary.md`: Actual deployment costs
- `backend/docs/cryptographic_mechanisms_and_flow.md`: Transaction flow details


