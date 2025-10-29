# Vote Token Issuance Guide

## Overview

This guide explains how to issue vote tokens to voters in the zk-voto system. Vote tokens are cryptographic tokens that grant voters the right to cast a vote in an election.

## Architecture

### Components

1. **Database**: Stores vote tokens in the `vote_tokens` table
2. **Blockchain**: Records tokens on-chain via `VoterRegistry` smart contract
3. **API**: REST endpoints for token issuance and verification

## Workflow

### Step 1: Prepare Voters

Before issuing tokens, ensure:

- ✅ An election exists and is registered on-chain
- ✅ Users are created with their Ethereum addresses
- ✅ Voters are added to the election (via the `voters` table)
- ✅ Environment variables are configured for blockchain interaction

### Step 2: Issue Tokens

#### Option A: Issue to All Voters

Use the API endpoint to issue tokens to all voters in an election:

```bash
POST /api/vote-tokens/elections/{election_id}/issue-all
Authorization: Bearer <JWT_TOKEN>
```

**Example Response:**

```json
{
  "election_id": 1,
  "total_eligible": 10,
  "tokens_issued": 8,
  "tokens": [
    {
      "voter_id": 1,
      "person_name": "John Doe",
      "eth_address": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
      "token": "abc123...",
      "issued_at": "2025-10-27T10:00:00"
    }
  ],
  "errors": []
}
```

#### Option B: Issue to Specific Voter

Use the API endpoint to issue a token to a specific voter:

```bash
POST /api/vote-tokens/elections/{election_id}/voters/{voter_id}/issue
Authorization: Bearer <JWT_TOKEN>
```

### Step 3: On-Chain Registration

When a token is issued:

1. A unique random token string is generated (e.g., using `secrets.token_urlsafe(32)`)
2. The token is stored in the database (off-chain)
3. The token is registered on the blockchain via smart contract
4. Both off-chain and on-chain records are updated

### Step 4: Token Verification

Voters can verify their tokens before voting:

```bash
POST /api/vote-tokens/verify
Authorization: Bearer <JWT_TOKEN>
Content-Type: application/json

{
  "election_id": 1,
  "token": "abc123..."
}
```

## API Endpoints

### POST `/api/vote-tokens/elections/{election_id}/issue-all`

Issues tokens to all eligible voters in an election.

**Authorization:** Required (Admin role)

**Returns:**

- List of issued tokens
- Any errors that occurred

---

### POST `/api/vote-tokens/elections/{election_id}/voters/{voter_id}/issue`

Issues a token to a specific voter.

**Authorization:** Required (Admin role)

**Returns:**

- Token information
- Voter details

---

### POST `/api/vote-tokens/verify`

Verifies a vote token.

**Authorization:** Required

**Request Body:**

```json
{
  "election_id": 1,
  "token": "abc123..."
}
```

**Returns:**

- Token validity
- Whether token has been used

## Smart Contract Integration

### VoterRegistry Contract

The system uses the `VoterRegistry.sol` smart contract to record tokens on-chain.

#### Key Functions

**createVoteToken**

```solidity
function createVoteToken(
    uint256 _voterId,
    uint256 _electionId,
    string memory _token,
    uint256 _orgId
) public onlyRegisteredOrg(_orgId) returns (uint256)
```

**Features:**

- Only registered organizations can call this function
- Prevents duplicate tokens
- Emits `VoteTokenCreated` event
- Returns transaction hash

**useVoteToken**

```solidity
function useVoteToken(
    uint256 _electionId,
    string memory _token
) public returns (bool)
```

**Features:**

- Marks a token as used
- Prevents double-voting
- Emits `VoteTokenUsed` event

## Environment Variables

Required environment variables for blockchain integration:

```bash
# .env or docker.env
RPC_URL=http://localhost:8545
VOTER_REGISTRY_ADDRESS=0x...  # Deployed contract address
PRIVATE_KEY=0x...             # Private key for transaction signing
```

## Using the Test Script

A test script is provided at `backend/test_issue_vote_tokens.py`:

```bash
cd backend
python test_issue_vote_tokens.py
```

The script will:

1. Prompt for JWT authentication token
2. Prompt for election ID
3. Optionally issue to specific voter or all voters
4. Display issued tokens
5. Optionally verify a token

## Security Considerations

1. **Authentication**: All endpoints require valid JWT authentication
2. **Authorization**: Only admins can issue tokens
3. **Idempotency**: Issuing a token to the same voter twice returns the same token
4. **Uniqueness**: Each voter can only have one token per election
5. **Gas Costs**: On-chain token creation requires gas (use testnet for testing)

## Troubleshooting

### Token Not Issued

- Check if voter exists in the database for the election
- Verify organization is registered on-chain
- Check private key has sufficient balance for gas

### Blockchain Registration Fails

- Verify RPC URL is correct
- Check contract address is correct
- Ensure private key has sufficient balance
- Token is still created in database even if blockchain registration fails

### Token Verification Fails

- Ensure token exists in database
- Check token hasn't been used
- Verify election ID matches

## Example cURL Commands

```bash
# Issue tokens to all voters
curl -X POST "http://localhost:8000/api/vote-tokens/elections/1/issue-all" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json"

# Issue token to specific voter
curl -X POST "http://localhost:8000/api/vote-tokens/elections/1/voters/5/issue" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json"

# Verify token
curl -X POST "http://localhost:8000/api/vote-tokens/verify" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"election_id": 1, "token": "your_token_here"}'
```

## Database Schema

### vote_tokens Table

- `id`: Primary key
- `voter_id`: Foreign key to voters table
- `election_id`: Foreign key to elections table
- `token`: Unique token string
- `used`: Boolean flag (whether token has been used)
- `issued_at`: Timestamp when token was issued
- `used_at`: Timestamp when token was used
- `created_at`: Record creation timestamp
- `updated_at`: Record update timestamp

## Related Files

- `backend/controllers/vote_token_controller.py`: API endpoints
- `backend/services/vote_token_service.py`: Business logic
- `backend/services/voter_registry_chain_service.py`: Blockchain integration
- `contracts/VoterRegistry.sol`: Smart contract
- `backend/test_issue_vote_tokens.py`: Test script
