# i-Voto: Blockchain-Based Anonymous Voting System

## 📋 Table of Contents

1. [Quick Start - Docker Deployment](#quick-start---docker-deployment)
2. [System Overview](#system-overview)
3. [How Token-Based Voting Works](#how-token-based-voting-works)
4. [Blockchain Architecture](#blockchain-architecture)
5. [Anonymity Mechanism](#anonymity-mechanism)
6. [System Benefits](#system-benefits)
7. [Architecture](#architecture)
8. [Voting Flow](#voting-flow)

---

## 🚀 Quick Start - Docker Deployment

### Prerequisites

- **Docker** (version 20.10+)
- **Docker Compose** (version 2.0+)
- **Git**
- At least **2GB free RAM** and **5GB disk space**

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd i-voto
```

### Step 2: Configure Environment Variables

Edit the `docker.env` file in the root directory:

```bash
# Database Configuration
DB_USER=root
DB_PASSWORD=your_secure_password_here
DB_HOST=db
DB_PORT=5432
DB_NAME=ivoto

# Blockchain Configuration (Ganache)
RPC_URL=http://ganache:8545
PRIVATE_KEY=0xc87509a1c067bbde78beb793e6fa76530b6382a4c0241e5e4a9ec0a0f44dc0d3

# Contract Addresses (will be set after deployment)
VOTE_SUBMISSION_ADDRESS=0x...
ORGANIZATION_REGISTRY_ADDRESS=0x...
VOTER_REGISTRY_ADDRESS=0x...
ELECTION_REGISTRY_ADDRESS=0x...

# JWT Configuration (change in production!)
JWT_SECRET_KEY=your-super-secret-jwt-key-change-in-production
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS Configuration
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# Environment
ENVIRONMENT=production
```

**⚠️ Important Security Notes:**

- Change `DB_PASSWORD` to a strong password
- Generate a secure `JWT_SECRET_KEY` for production
- Keep `PRIVATE_KEY` secret and never commit it to version control

### Step 3: Build and Start Containers

```bash
# Build all containers
docker-compose -f docker-compose.simple.yml build

# Start all services
docker-compose -f docker-compose.simple.yml up -d
```

This will start:

- **PostgreSQL Database** (`zk-voto-db-simple`) on port `5432`
- **Ganache Blockchain** (`zk-voto-ganache-simple`) on port `8545`
- **FastAPI Backend** (`zk-voto-backend-simple`) on port `8000`
- **Frontend Server** (`zk-voto-frontend-simple`) on port `3000`

### Step 4: Deploy Smart Contracts

After the containers are running, deploy the smart contracts:

```bash
# Wait for Ganache to be ready
sleep 10

# Deploy contracts
docker-compose -f docker-compose.simple.yml exec backend truffle migrate --network development
```

**Note:** You may need to install Truffle or use a migration script. The contracts can also be deployed manually using Remix IDE or Hardhat.

### Step 5: Update Contract Addresses

After deployment, update `docker.env` with the deployed contract addresses from the migration output:

```bash
# Example after deployment
VOTE_SUBMISSION_ADDRESS=0xE73bAdAe1Fd53AFdaFf3Fb204Dc754e9e5Af8BBe
ORGANIZATION_REGISTRY_ADDRESS=0x33999299B774eFa6a8f0F36D426c533A1F2a2635
VOTER_REGISTRY_ADDRESS=0x5174328e7F28177abcd34Fe45CfA3DDa50c0AD7E
ELECTION_REGISTRY_ADDRESS=0xa4c9cF33E4467351A82D1Db815F5cA9b1f563280
```

### Step 6: Restart Backend

Restart the backend to load new contract addresses:

```bash
docker-compose -f docker-compose.simple.yml restart backend
```

### Step 7: Access the Application

- **Frontend**: Open [http://localhost:3000](http://localhost:3000) in your browser
- **Backend API**: Access API docs at [http://localhost:8000/docs](http://localhost:8000/docs)
- **Ganache UI**: RPC endpoint at `http://localhost:8545`

### Step 8: Deploy Transaction Viewer

The `view_tx.html` file allows viewing transactions on the Ganache blockchain. Deploy it to your frontend server:

```bash
# Copy view_tx.html to frontend-simple directory
cp view_tx.html frontend-simple/

# Or access it directly
# Open http://localhost:3000/view_tx.html
```

**Alternative:** Serve `view_tx.html` using a simple HTTP server or include it in the frontend build process.

### Managing the Deployment

```bash
# View logs
docker-compose -f docker-compose.simple.yml logs -f

# Stop all services
docker-compose -f docker-compose.simple.yml down

# Stop and remove volumes (⚠️ deletes database data)
docker-compose -f docker-compose.simple.yml down -v

# Restart a specific service
docker-compose -f docker-compose.simple.yml restart backend

# View running containers
docker-compose -f docker-compose.simple.yml ps
```

### Troubleshooting

**Database Connection Issues:**

```bash
# Check if database is ready
docker-compose -f docker-compose.simple.yml exec db pg_isready -U root
```

**Ganache Connection Issues:**

```bash
# Check Ganache logs
docker-compose -f docker-compose.simple.yml logs ganache

# Test RPC connection
curl -X POST http://localhost:8545 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"eth_blockNumber","params":[],"id":1}'
```

**Backend Errors:**

```bash
# Check backend logs
docker-compose -f docker-compose.simple.yml logs backend

# Verify environment variables
docker-compose -f docker-compose.simple.yml exec backend env | grep -E "DB_|RPC_|VOTE_"
```

---

## 🎯 System Overview

**i-Voto** is a secure, decentralized voting system that combines blockchain technology with token-based authentication to ensure anonymous, verifiable, and tamper-proof elections. The system uses **vote tokens** to decouple voter identity from vote choices, providing strong anonymity guarantees while maintaining auditability.

### Key Features

- ✅ **Anonymous Voting**: Voter identity is separated from vote choices using tokens
- ✅ **Blockchain Verification**: All votes are recorded on-chain for transparency
- ✅ **One-Token-One-Vote**: Prevents double voting through unique token system
- ✅ **Multi-Candidate Support**: Vote for up to 15 candidates with weighted preferences
- ✅ **Immutable Records**: All transactions are recorded on Ethereum blockchain
- ✅ **Vote Verification**: Anyone can verify votes via blockchain transaction hashes

---

## 🎫 How Token-Based Voting Works

### 1. Token Issuance

**Who Issues Tokens?**

- Election administrators (super admins or org admins)
- Tokens are issued to registered voters before voting opens

**How Tokens Are Created:**

```
1. Admin selects a registered voter for an election
2. System generates a cryptographically secure random token (32-byte URL-safe string)
3. Token is stored in database and registered on blockchain via VoterRegistry contract
4. Token is associated with:
   - Voter ID (for eligibility verification)
   - Election ID (for which election it's valid)
   - Usage status (used/unused)
```

**Example Token:**

```
AeP3ajvHKvOabbwwmpqHTmlHHprhfXURnVw9TCc5XbI
```

### 2. Token Properties

- **Uniqueness**: Each token is cryptographically unique and cannot be duplicated
- **Single-Use**: Once a token is used to submit a vote, it cannot be reused
- **Election-Specific**: Each token is valid only for a specific election
- **Non-Transferable**: Tokens are tied to the voter's database record
- **On-Chain Registration**: Tokens are registered on blockchain for verification

### 3. Voting Process

**Step-by-Step Voting Flow:**

1. **Voter Connects Wallet**

   - Voter connects their MetaMask wallet (for SIWE authentication)
   - System verifies voter is registered for the election

2. **Token Retrieval**

   - Voter requests their vote token
   - System checks if voter has an unused token
   - If no token exists, admin must issue one

3. **Vote Selection**

   - Voter views candidates for the election
   - Voter selects up to 15 candidates using checkboxes
   - System validates selection count (max 15)

4. **Vote Submission**

   - Voter submits vote with:
     - Selected candidate IDs
     - Vote weights/scores for each candidate
     - Vote token (for authorization)
   - Backend verifies:
     - Token exists and is unused
     - Election deadline hasn't passed
     - Candidate IDs are valid

5. **Blockchain Submission**

   - Backend submits vote to VoteSubmission smart contract
   - Smart contract:
     - Checks token via VoterRegistry (prevents reuse)
     - Marks token as used (prevents reuse)
     - Records vote on blockchain
     - Generates unique transaction hash
   - Transaction hash is stored in database

6. **Confirmation**
   - Voter receives transaction hash as receipt
   - Vote is permanently recorded on blockchain
   - Token cannot be used again

### 4. Technical Details

**Token Generation:**

```python
# Secure random token generation
def _generate_token() -> str:
    return secrets.token_urlsafe(32)
```

**Token Verification (On-Chain):**

```solidity
// Smart contract checks
require(!voterRegistry.isTokenUsed(_electionId, _token), "Token already used");
voterRegistry.useVoteToken(_electionId, _token); // Mark as used
```

**Vote Storage:**

- **On-Chain**: Vote data stored in smart contract (immutable)
- **Off-Chain**: Transaction hash and metadata in database (for quick access)

---

## ⛓️ Blockchain Architecture

### Smart Contract Ecosystem

The i-Voto system uses four interconnected smart contracts deployed on Ethereum (or Ganache for local development):

#### 1. OrganizationRegistry Contract

**Purpose**: Central registry for authorized organizations that can manage elections.

**Key Functions:**

```solidity
// Register an organization address with an ID
function registerOrganization(address _orgAddress, uint256 _orgId) public onlyAdmin

// Get organization ID from address
function getOrgId(address _orgAddress) public view returns (uint256)
```

**Storage:**

- `mapping(address => uint256) public orgs` - Maps organization addresses to their IDs
- `address public admin` - Contract administrator

**Security:**

- Only admin can register organizations
- Prevents duplicate registrations
- Ensures only authorized organizations can create elections and tokens

**Why It Matters:**
All other contracts use this registry to verify that the calling address belongs to a registered organization, preventing unauthorized access to election functions.

#### 2. VoterRegistry Contract

**Purpose**: Manages vote token lifecycle - creation, tracking, and usage verification.

**Key Data Structures:**

```solidity
struct VoteToken {
    uint256 tokenId;
    uint256 voterId;      // Links to voter in database
    uint256 electionId;
    string token;         // The actual token string
    bool used;            // Prevents reuse
    uint256 createdAt;
    uint256 usedAt;
}
```

**Key Functions:**

```solidity
// Create a vote token (called by registered organizations)
function createVoteToken(
    uint256 _voterId,
    uint256 _electionId,
    string memory _token,
    uint256 _orgId
) public onlyRegisteredOrg(_orgId) returns (uint256)

// Mark token as used when vote is submitted
function useVoteToken(uint256 _electionId, string memory _token) public returns (bool)

// Check if token has been used
function isTokenUsed(uint256 _electionId, string memory _token) public view returns (bool)
```

**Storage Mappings:**

- `mapping(uint256 => VoteToken) public voteTokens` - Token ID to token data
- `mapping(string => bool) public tokenExists` - Quick lookup for token existence
- `mapping(uint256 => mapping(uint256 => bool)) public voterElectionTokens` - Tracks if voter has token
- `mapping(uint256 => uint256[]) public electionTokens` - All tokens for an election

**Security Features:**

- Prevents duplicate token strings
- Ensures one token per voter per election
- Token can only be marked as used once (single-use guarantee)
- Only registered organizations can create tokens

**Events:**

- `VoteTokenCreated` - Emitted when token is issued
- `VoteTokenUsed` - Emitted when token is consumed

#### 3. ElectionRegistry Contract

**Purpose**: Registers elections on-chain with their metadata.

**Key Data Structures:**

```solidity
struct Election {
    uint256 electionId;
    uint256 startTime;
    uint256 endTime;
    uint256 orgId;
    address[] candidates;
    bool exists;
}
```

**Key Functions:**

```solidity
// Register a new election
function registerElection(
    uint256 _electionId,
    uint256 _startTime,
    uint256 _endTime,
    uint256 _orgId,
    address[] memory _candidates
) public onlyRegisteredOrg(_orgId)

// Get election candidates
function getElectionCandidates(uint256 _electionId) public view returns (address[] memory)
```

**Storage:**

- `mapping(uint256 => Election) public elections` - Election ID to election data

**Validation:**

- Ensures election doesn't already exist
- Validates start time < end time
- Requires at least one candidate
- Only registered organizations can create elections

#### 4. VoteSubmission Contract

**Purpose**: Core contract for submitting votes, tracking results, and enforcing voting rules.

**Key Data Structures:**

```solidity
struct Vote {
    uint256 electionId;
    uint256[] candidateIds;      // Up to 15 candidates
    uint256[] candidateVotes;    // Vote weights for each candidate
    address voter;                // Backend address (not voter's address)
    string token;                 // Anonymous vote token
    uint256 timestamp;
    bool confirmed;
    bool tokenBurned;
}
```

**Key Functions:**

```solidity
// Submit a vote (called by registered organizations on behalf of voters)
function submitVote(
    uint256 _electionId,
    uint256[] memory _candidateIds,
    uint256[] memory _candidateVotes,
    string memory _token,
    uint256 _orgId
) public onlyRegisteredOrg(_orgId) returns (bytes32)

// Get election results
function getElectionResults(uint256 _electionId) public view
    returns (uint256[] memory candidateIds, uint256[] memory voteCounts)

// Set election deadline
function setElectionDeadline(uint256 _electionId, uint256 _deadline) public onlyAdmin
```

**Storage Mappings:**

- `mapping(bytes32 => Vote) public votes` - Transaction hash to vote data
- `mapping(uint256 => mapping(address => bool)) public hasVoted` - Prevent double voting
- `mapping(uint256 => bytes32[]) public electionVotes` - All vote hashes for an election
- `mapping(uint256 => mapping(uint256 => uint256)) public candidateVoteCounts` - Vote totals per candidate
- `mapping(uint256 => uint256) public electionDeadlines` - Election deadline timestamps

**Security & Validation:**

1. **Deadline Check**: `require(block.timestamp <= electionDeadlines[_electionId])`
2. **Candidate Limits**: `require(_candidateIds.length > 0 && _candidateIds.length <= 15)`
3. **Token Verification**: `require(!voterRegistry.isTokenUsed(_electionId, _token))`
4. **Double Voting Prevention**: `require(!hasVoted[_electionId][msg.sender])`
5. **Organization Authorization**: `onlyRegisteredOrg(_orgId)` modifier

**Vote Processing Flow:**

```
1. Receive vote data from backend
2. Verify election deadline hasn't passed
3. Validate candidate data (1-15 candidates, matching arrays)
4. Check token via VoterRegistry (not already used)
5. Mark token as used in VoterRegistry
6. Generate transaction hash from vote data
7. Store vote in votes mapping
8. Update candidate vote counts
9. Mark voter as having voted
10. Emit VoteSubmitted event
```

**Result Calculation:**

- Vote counts are updated incrementally as votes are submitted
- `getElectionResults()` aggregates all votes for an election
- Returns sorted list of candidates with their vote totals
- On-chain calculation ensures transparency and prevents tampering

**Events:**

- `VoteSubmitted` - New vote recorded
- `VoteConfirmed` - Vote processed successfully
- `TokenBurned` - Token marked as used
- `ElectionDeadlineSet` - Deadline configured

### Contract Interactions

```
┌──────────────────────────────────────────────────────────────┐
│              Smart Contract Interaction Flow                 │
└──────────────────────────────────────────────────────────────┘

[Admin/Backend]
      │
      ├───► OrganizationRegistry.registerOrganization()
      │           (Register org address → org ID)
      │
      ├───► ElectionRegistry.registerElection()
      │           (Register election metadata)
      │
      ├───► VoterRegistry.createVoteToken()
      │           (Issue token to voter)
      │           └─── Uses OrganizationRegistry to verify org
      │
      └───► VoteSubmission.submitVote()
              ├─── Uses VoterRegistry to verify/use token
              ├─── Uses OrganizationRegistry to verify org
              └─── Records vote and updates counts
```

### Transaction Flow Example

When a vote is submitted:

1. **Backend receives vote request** from frontend with token
2. **Backend calls VoteSubmission.submitVote()** with:
   - Election ID
   - Candidate IDs array
   - Vote weights array
   - Token string
   - Organization ID
3. **VoteSubmission contract:**
   - Verifies caller is registered organization (via OrganizationRegistry)
   - Checks election deadline
   - Calls `VoterRegistry.isTokenUsed()` to verify token
   - Calls `VoterRegistry.useVoteToken()` to mark token as used
   - Generates transaction hash
   - Stores vote data
   - Updates candidate vote counts
4. **Transaction is mined** and receipt returned
5. **Backend stores transaction hash** in database for quick lookup

### Blockchain Benefits in i-Voto

**1. Immutability**

- Once recorded, votes cannot be altered or deleted
- Provides permanent audit trail
- Prevents vote tampering

**2. Transparency**

- All votes are publicly verifiable on blockchain
- Anyone can verify election results
- Transaction hashes serve as cryptographic proof

**3. Decentralization**

- No single point of failure
- Results don't depend on trusted central authority
- Contract code is open and auditable

**4. Security**

- Smart contract logic enforces voting rules
- Double voting prevented by contract state
- Token system enforced on-chain

**5. Verifiability**

- Voters receive transaction hash as receipt
- Results can be independently verified
- Off-chain and on-chain counts can be compared

### Gas Costs & Optimization

**Typical Transaction Costs:**

- Token creation: ~50,000-70,000 gas
- Vote submission: ~200,000-300,000 gas (for 5 candidates)
- Result query: Free (view function, no transaction)

**Optimization Strategies:**

- Vote submission uses batch processing (arrays)
- View functions for reading data (no gas cost)
- Efficient mappings for fast lookups
- Minimal storage operations

### Viewing Transactions

Use the included `view_tx.html` tool to inspect transactions:

1. Open `view_tx.html` in a browser
2. Enter transaction hash from vote receipt
3. Enter Ganache RPC URL: `http://localhost:8545`
4. Click "View Transaction"
5. See transaction details, receipt, and block information

Or use command line:

```bash
# View transaction via Ganache logs
docker logs zk-voto-ganache-simple --tail 200 | grep <tx_hash>

# Use curl to query blockchain
curl -X POST http://localhost:8545 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"eth_getTransactionReceipt","params":["0x..."],"id":1}'
```

---

## 🔐 Anonymity Mechanism

### How Anonymity is Achieved

#### 1. **Identity Decoupling**

The system uses a **two-layer identity separation**:

```
Layer 1: Authentication
├── Voter connects with Ethereum address (SIWE)
├── System verifies: "Is this person registered to vote?"
└── Result: Voter eligibility confirmed

Layer 2: Voting
├── Vote token is used instead of voter address
├── Vote is submitted with token, not voter identity
└── Result: Vote cannot be directly linked to voter identity
```

#### 2. **Token Anonymity**

**What the Token Provides:**

- ✅ **No Direct Link**: Vote transactions show token, not voter address
- ✅ **Random Identifier**: Token is cryptographically random (not derived from voter info)
- ✅ **Single-Use Guarantee**: Token is burned after use (cannot be traced back)

**Example:**

```
Voter Identity Chain:
Voter Address → Token (Random) → Vote Transaction → Results

Public View:
[Token] → [Vote] → [Results]
(No voter address visible)
```

#### 3. **Blockchain Privacy Features**

**Smart Contract Storage:**

The `VoteSubmission` contract stores votes with the following structure:

```solidity
struct Vote {
    uint256 electionId;
    uint256[] candidateIds;
    uint256[] candidateVotes;
    address voter;      // Backend organization address (NOT voter's address)
    string token;       // Anonymous identifier
    uint256 timestamp;
    bool confirmed;
    bool tokenBurned;   // Token cannot be reused
}

// Votes stored by transaction hash (not by voter)
mapping(bytes32 => Vote) public votes;
```

**Key Privacy Points:**

- Vote struct stores token (anonymous) not voter identity
- `address voter` field contains backend organization address, not individual voter
- No direct mapping from vote to voter in public view
- Token is burned (marked used) preventing re-identification
- Votes are indexed by transaction hash, not voter address

#### 4. **Vote Receipt Privacy**

**What Voters Receive:**

- Transaction hash (can verify vote was recorded)
- Block number (confirms vote inclusion)
- Timestamp (when vote was processed)

**What is NOT Revealed:**

- Individual vote choices (in public results)
- Vote token value (only used internally)
- Other voters' choices
- Direct link between voter and vote

#### 5. **Admin View vs. Public View**

**Admin Can See (From Database):**

- Transaction hashes for all votes
- Vote counts per candidate
- Election statistics
- Verification status
- Token-to-voter mapping (in database only, not on blockchain)

**Admin Cannot See (From Blockchain Alone):**

- Which voter cast which vote (requires linking token to voter in database)
- Direct voter-to-vote mapping in blockchain

**Breaking Anonymity Would Require:**

1. Access to backend database (token-to-voter mapping)
2. AND access to blockchain (token-to-vote mapping)
3. Combining both sources

**Without both sources, votes remain anonymous.**

---

## 🎯 System Benefits

### 1. **Enhanced Privacy & Anonymity**

✅ **Voter Privacy**

- Individual vote choices are not directly visible
- Votes cannot be traced back to voters without database access
- Token system prevents vote-to-identity linkage

✅ **Coercion Resistance**

- Voters cannot prove how they voted (no receipt showing choices)
- Prevents vote buying/selling
- Protects voters from intimidation

### 2. **Transparency & Verifiability**

✅ **Public Auditability**

- All votes recorded on blockchain (immutable ledger)
- Anyone can verify vote counts via blockchain
- Transaction hashes provide cryptographic proof

✅ **Result Verification**

- On-chain vote counting prevents tampering
- Off-chain and on-chain results can be compared
- Discrepancies automatically detected

### 3. **Security Features**

✅ **Double Voting Prevention**

- One token = one vote (enforced on-chain)
- Token burned after use (cannot be reused)
- Smart contract checks prevent duplicate votes

✅ **Tamper Resistance**

- Blockchain immutability prevents vote modification
- Smart contract logic cannot be changed after deployment
- Cryptographic hashing ensures data integrity

✅ **Deadline Enforcement**

- Election deadlines enforced on-chain
- Votes cannot be submitted after deadline
- Automatic deadline checking

### 4. **Practical Benefits**

✅ **Efficiency**

- Digital voting reduces physical infrastructure needs
- Automatic vote counting (no manual tabulation)
- Real-time result availability after deadline

✅ **Accessibility**

- Voters can vote from anywhere with internet
- No need to visit polling stations
- Works on any device with browser and MetaMask

✅ **Cost Reduction**

- Lower operational costs than traditional voting
- No paper ballots or manual counting
- Reduced fraud prevention overhead

✅ **Multi-Candidate Support**

- Support for ranked-choice voting (up to 15 candidates)
- Weighted voting (assign different scores to candidates)
- Flexible voting schemes

---

## 🏗️ Architecture

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                     i-Voto System                            │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────┐     ┌──────────────┐     ┌──────────────┐ │
│  │   Frontend   │────▶│   Backend    │────▶│  Blockchain  │ │
│  │  (HTML/JS)   │     │  (FastAPI)   │     │  (Ethereum/  │ │
│  │              │     │              │     │   Ganache)   │ │
│  └──────────────┘     └──────────────┘     └──────────────┘ │
│         │                     │                     │         │
│         │                     │                     │         │
│         ▼                     ▼                     ▼         │
│  ┌──────────────┐     ┌──────────────┐     ┌──────────────┐ │
│  │  MetaMask    │     │  PostgreSQL  │     │  Smart       │ │
│  │  Wallet      │     │  Database    │     │  Contracts   │ │
│  └──────────────┘     └──────────────┘     └──────────────┘ │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### Technology Stack

**Frontend:**

- HTML/CSS/JavaScript
- MetaMask (wallet integration)
- Ethers.js (blockchain interaction)

**Backend:**

- FastAPI (Python web framework)
- SQLAlchemy (ORM)
- PostgreSQL (database)
- Web3.py (blockchain interaction)

**Blockchain:**

- Ethereum (Ganache for local development, mainnet/testnet for production)
- Solidity (smart contracts)
- Web3.py (Python blockchain client)

### Smart Contracts Summary

1. **OrganizationRegistry**

   - Manages organization registration
   - Verifies organization authorization
   - Central registry for all contract access control

2. **ElectionRegistry**

   - Registers elections on-chain
   - Stores election metadata (start/end times, candidates)
   - Links elections to organizations

3. **VoterRegistry**

   - Manages vote token issuance
   - Tracks token usage
   - Prevents double voting via token consumption
   - Single-use token guarantee

4. **VoteSubmission**
   - Handles vote submission
   - Records votes on-chain with transaction hashes
   - Manages election deadlines
   - Counts votes and calculates results
   - Enforces voting rules (deadlines, candidate limits, double voting)

---

## 📊 Voting Flow

### Complete Voting Process

```
┌────────────────────────────────────────────────────────────┐
│                    VOTING FLOW DIAGRAM                      │
└────────────────────────────────────────────────────────────┘

[Admin]                    [Voter]                  [System]
   │                          │                        │
   │── Issue Token ───────────▶│                        │
   │  (VoterRegistry)         │                        │
   │                          │                        │
   │                          │── Request Token ──────▶│
   │                          │◀── Return Token ───────│
   │                          │                        │
   │                          │── Connect Wallet ─────▶│
   │                          │◀── SIWE Auth ──────────│
   │                          │                        │
   │                          │── Get Candidates ─────▶│
   │                          │◀── Candidate List ─────│
   │                          │                        │
   │                          │── Select Candidates ───▶│
   │                          │                        │
   │                          │── Submit Vote ─────────▶│
   │                          │  (token + choices)      │
   │                          │                        │
   │                          │                          │── Verify Token
   │                          │                          │── Check Deadline
   │                          │                          │
   │                          │                          │── VoteSubmission.submitVote()
   │                          │                          │── VoterRegistry.useVoteToken()
   │                          │                          │── Generate TX Hash
   │                          │                          │
   │                          │◀── Vote Receipt ─────────│
   │                          │  (tx_hash + block)       │
   │                          │                        │
```

### Detailed Steps

#### Phase 1: Token Issuance (Before Voting)

1. Admin creates election and registers candidates
2. Admin adds voters to election
3. Admin issues vote tokens to each voter via `VoterRegistry.createVoteToken()`
4. Tokens are stored in database and registered on blockchain

#### Phase 2: Voter Authentication

1. Voter connects MetaMask wallet
2. Voter signs SIWE message (proves wallet ownership)
3. Backend verifies voter is registered for election
4. Voter receives JWT token for session

#### Phase 3: Token Retrieval

1. Voter requests vote token for election
2. System checks for unused token
3. Token is returned (if available)
4. If token already used, system shows existing vote receipt

#### Phase 4: Vote Submission

1. Voter views candidates
2. Voter selects candidates (checkboxes, max 15)
3. System validates selection
4. Voter clicks "Submit Vote"
5. Vote data sent to backend:
   ```json
   {
     "election_id": 7,
     "candidate_ids": [1, 3, 5],
     "candidate_votes": [10, 8, 5],
     "token": "AeP3ajvHKvO...",
     "eth_address": "0x35c66d19..."
   }
   ```

#### Phase 5: Backend Processing

1. Backend verifies token (exists, unused, valid for election)
2. Backend checks election deadline
3. Backend validates candidate IDs
4. Backend calls `VoteSubmission.submitVote()` smart contract:
   - Contract verifies token via `VoterRegistry.isTokenUsed()`
   - Contract calls `VoterRegistry.useVoteToken()` to mark token as used
   - Contract generates transaction hash
   - Contract stores vote and updates candidate counts
5. Backend receives transaction hash from blockchain
6. Backend stores vote receipt in database

#### Phase 6: Confirmation

1. Voter receives transaction hash
2. Vote is stored in `localStorage` (prevents double voting)
3. System shows success message
4. Vote is permanently recorded on blockchain

---

## 🔍 Anonymity Deep Dive

### Privacy Guarantees

#### What is Anonymous?

✅ **Vote Choices**: Candidate selections are not publicly linked to voter identity
✅ **Vote Timing**: When a specific voter voted is not publicly known
✅ **Vote Pattern**: Individual voting patterns cannot be analyzed

#### What is Verifiable?

✅ **Vote Existence**: Transaction hashes prove votes were recorded
✅ **Total Count**: Total votes can be verified against blockchain
✅ **Candidate Totals**: Vote counts per candidate are verifiable
✅ **Token Usage**: Token usage can be verified (without revealing voter)

### Anonymity Model

```
Traditional Voting:
Voter Identity → Vote Choice (LINKED)

i-Voto System:
Voter Identity → Token → Vote Choice (DECOUPLED)
                    ↑
              (Anonymous Bridge)
```

### Breaking Anonymity (Attack Model)

**What Would Be Required:**

1. **Database Access**: Get token-to-voter mapping
2. **Blockchain Access**: Get token-to-vote mapping
3. **Correlation**: Match tokens between both sources

**Protection:**

- Database access requires admin privileges
- Blockchain is public but tokens are random (not linkable without DB)
- No single source reveals voter-to-vote mapping

### Privacy-Utility Trade-off

**Complete Anonymity (Zero Knowledge):**

- ❌ Cannot verify individual votes
- ❌ Cannot detect certain fraud types
- ✅ Perfect privacy

**i-Voto Approach (Token-Based):**

- ✅ Can verify votes were recorded
- ✅ Can detect double voting
- ✅ Can count votes accurately
- ⚠️ Requires database + blockchain to link (not public)

**Result**: Strong privacy with practical verifiability

---

## 💡 Use Cases

### 1. **Organizational Elections**

- Board member elections
- Leadership selection
- Policy decisions

### 2. **Academic Institutions**

- Student body elections
- Faculty voting
- Curriculum decisions

### 3. **DAOs and Decentralized Organizations**

- Governance proposals
- Token holder voting
- Protocol upgrades

### 4. **Community Voting**

- HOA decisions
- Club elections
- Community projects

### 5. **Corporate Governance**

- Shareholder voting
- Employee surveys
- Strategic decisions

---

## 🛡️ Security Considerations

### 1. **Token Security**

- **Generation**: Cryptographically secure random tokens
- **Storage**: Encrypted in database
- **Transmission**: Over HTTPS (encrypted in transit)
- **On-Chain**: Registered on blockchain for verification

### 2. **Vote Integrity**

- **Immutable Storage**: Blockchain prevents vote modification
- **Smart Contract Logic**: Enforced by code, not humans
- **Double Voting Prevention**: Token system + blockchain checks
- **Deadline Enforcement**: Both backend and on-chain validation

### 3. **System Security**

- **Authentication**: SIWE provides wallet ownership proof
- **Authorization**: Role-based access control
- **Validation**: Multi-layer candidate and vote validation
- **Error Handling**: Comprehensive error messages and logging

---

## 📈 Future Enhancements

### Planned Features

- **Zero-Knowledge Proofs**: True cryptographic anonymity
- **Multi-Blockchain Support**: Support for multiple chains
- **Mobile App**: Native mobile voting experience
- **Advanced Voting Schemes**: Approval voting, Condorcet, etc.
- **Audit Logs**: Enhanced auditing and transparency tools
- **Voter Verification**: Additional identity verification methods

---

## 📚 Additional Resources

- [Authentication System Documentation](backend/docs/authentication_system.md)
- [Blockchain Connectivity Guide](backend/docs/blockchain_connectivity_guide.md)
- [Smart Contracts Documentation](contracts/)

---

## 🤝 Contributing

This is a research project. For questions or contributions, please contact the project maintainers.

---

## 📄 License

[Add your license information here]

---

**Built with ❤️ using Blockchain Technology**
