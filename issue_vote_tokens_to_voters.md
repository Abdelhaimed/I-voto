# How to Issue Vote Tokens to Voters

## Overview
This document explains how to distribute vote tokens from on-chain to voters based on the test script workflow.

## Workflow

### 1. Prerequisites
- An election must be created and registered on-chain
- Users must be registered in the system with their Ethereum addresses
- Voters must be assigned to the election (in the `voters` table)
- The private key for issuing tokens must be configured in environment variables

### 2. Voting Token Issuance Flow

```
┌─────────────────────────────────────────────────────────────────┐
│ 1. Admin calls API to issue tokens to all voters                │
│    POST /api/vote-tokens/elections/{election_id}/issue-all      │
└─────────────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 2. Backend retrieves all voters for the election                │
│    - Queries voters table for election_id                       │
│    - Gets associated person and user info                       │
└─────────────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 3. For each voter:                                              │
│    a. Generate a unique vote token (random string)              │
│    b. Store token in database (vote_tokens table)               │
│    c. Register token on blockchain                              │
└─────────────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 4. On-chain registration:                                      │
│    - Contract: VoterRegistry                                    │
│    - Function: createVoteToken(voterId, electionId, token, orgId)│
│    - Emits: VoteTokenCreated event                             │
│    - Returns: Transaction hash                                 │
└─────────────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│ 5. Response:                                                     │
│    - List of issued tokens with voter info                     │
│    - Any errors that occurred                                  │
└─────────────────────────────────────────────────────────────────┘
```

## API Endpoints

### Issue Tokens to All Voters
```http
POST /api/vote-tokens/elections/{election_id}/issue-all
Authorization: Bearer <JWT_TOKEN>
```

**Response:**
```json
{
  "election_id": 1,
  "total_eligible": 10,
  "tokens_issued": 8,
  "tokens": [
    {
      "voter_id": 1,
      "person_name": "John Doe",
      "eth_address": "0x...",
      "token": "abc123...",
      "issued_at": "2025-10-27T10:00:00"
    }
  ],
  "errors": []
}
```

### Issue Token to Specific Voter
```http
POST /api/vote-tokens/elections/{election_id}/voters/{voter_id}/issue
Authorization: Bearer <JWT_TOKEN>
```

### Verify Token
```http
POST /api/vote-tokens/verify
Authorization: Bearer <JWT_TOKEN>
Content-Type: application/json

{
  "election_id": 1,
  "token": "abc123..."
}
```

## Smart Contract Functions

### VoterRegistry.sol

#### createVoteToken
```solidity
function createVoteToken(
    uint256 _voterId,
    uint256 _electionId,
    string memory _token,
    uint256 _orgId
) public onlyRegisteredOrg(_orgId) returns (uint256)
```

**Requirements:**
- Caller must be a registered organization
- Voter ID must be valid (> 0)
- Election ID must be valid (> 0)
- Token must not already exist
- Voter must not already have a token for this election

**Effects:**
- Creates a new vote token on-chain
- Emits `VoteTokenCreated` event
- Returns token ID

#### useVoteToken
```solidity
function useVoteToken(
    uint256 _electionId,
    string memory _token
) public returns (bool)
```

**Requirements:**
- Token must exist
- Token must not be already used
- Token must belong to the specified election

**Effects:**
- Marks token as used
- Records usage timestamp
- Emits `VoteTokenUsed` event

## Environment Variables

Required for blockchain interaction:

```bash
RPC_URL=http://localhost:8545  # Ganache RPC endpoint
VOTER_REGISTRY_ADDRESS=0x...   # Deployed VoterRegistry contract address
PRIVATE_KEY=0x...              # Private key for issuing tokens (must be org admin)
```

## Test Script Example

```python
#!/usr/bin/env python3
"""Test vote token issuance workflow"""

import requests
import json

BASE_URL = "http://localhost:8000"
# Get your JWT token from login
JWT_TOKEN = "your_jwt_token_here"

headers = {
    "Authorization": f"Bearer {JWT_TOKEN}",
    "Content-Type": "application/json"
}

# Step 1: Issue tokens to all voters
election_id = 1
response = requests.post(
    f"{BASE_URL}/api/vote-tokens/elections/{election_id}/issue-all",
    headers=headers
)

if response.status_code == 200:
    result = response.json()
    print(f"Issued {result['tokens_issued']} tokens:")
    for token_info in result['tokens']:
        print(f"  - {token_info['person_name']}: {token_info['token']}")
else:
    print(f"Error: {response.status_code} - {response.text}")
```

## Notes

1. **Idempotency**: If a voter already has a token for an election, the same token is returned (won't create duplicates)
2. **Gas Costs**: Each on-chain token creation requires gas. Bulk operations may be costly
3. **Authorization**: Only authenticated admin users can issue tokens
4. **Off-chain First**: Tokens are created in database first, then synced to blockchain
5. **Error Handling**: If blockchain registration fails, the token still exists in database

