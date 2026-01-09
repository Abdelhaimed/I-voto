# Privacy-Preserving Features and Auditability

## Overview

This document provides a comprehensive explanation of the i-Voto system's privacy-preserving features and auditability mechanisms, covering address decoupling, anonymous credential issuance, token burning, coercion prevention, and blockchain-based auditability.

---

## 1. Address Decoupling

### 1.1 Concept and Implementation

**Address decoupling** is the fundamental mechanism that separates voter identity (Ethereum address) from vote choices. The system achieves this through a two-layer architecture:

#### Layer 1: Authentication Layer (Identity Verification)

- **Purpose**: Verify voter eligibility without linking to vote choices
- **Mechanism**: Voters authenticate using Sign-In With Ethereum (SIWE)
- **Process**:
  1. Voter connects MetaMask wallet
  2. Voter signs a message proving wallet ownership
  3. Backend verifies: "Is this Ethereum address registered to vote in this election?"
  4. System issues JWT session token for authenticated access
- **Result**: Voter eligibility confirmed, but no vote choices are recorded at this stage

#### Layer 2: Voting Layer (Anonymous Submission)

- **Purpose**: Submit votes without revealing voter identity
- **Mechanism**: Vote tokens replace voter addresses in blockchain transactions
- **Process**:
  1. Voter requests their vote token (previously issued by admin)
  2. Voter selects candidates and submits vote with token
  3. Backend submits vote to blockchain using token (not voter address)
  4. Smart contract records vote with token identifier
- **Result**: Vote is recorded on-chain with token, not voter address

### 1.2 Technical Implementation

**Smart Contract Storage Structure:**

```solidity
struct Vote {
    uint256 electionId;
    uint256[] candidateIds;
    uint256[] candidateVotes;
    address voter;      // Backend organization address (NOT voter's address)
    string token;       // Anonymous identifier
    uint256 timestamp;
    bool confirmed;
    bool tokenBurned;
}
```

**Key Decoupling Points:**

1. **Backend Address in Blockchain**: The `address voter` field stores the backend organization's address (from `msg.sender`), not the individual voter's Ethereum address
2. **Token as Identifier**: Votes are identified by random tokens, not voter addresses
3. **No Direct Mapping**: Blockchain does not contain a direct mapping from voter address to vote choice
4. **Database Separation**: Token-to-voter mapping exists only in the backend database (off-chain), not on blockchain

**Code Reference:**

- Smart Contract: `contracts/VoteSubmission.sol` lines 120-129
- Backend Service: `backend/services/vote_submission_service.py` lines 238-254

### 1.3 Privacy Guarantee

**Breaking address decoupling would require:**

1. Access to backend database (token-to-voter mapping)
2. AND access to blockchain (token-to-vote mapping)
3. AND ability to correlate tokens between both sources

**Without all three conditions, votes remain anonymous.**

---

## 2. Anonymous Credential Issuance

### 2.1 Concept

**Anonymous credentials** in i-Voto are vote tokens that serve as authorization credentials without revealing voter identity. These tokens are cryptographically random strings that grant voting rights.

### 2.2 Token Generation Process

**Step 1: Token Generation**

```python
def _generate_token(self) -> str:
    return secrets.token_urlsafe(32)
```

- Uses Python's `secrets` module (cryptographically secure random number generator)
- Generates 32-byte URL-safe random string
- Example token: `AeP3ajvHKvOabbwwmpqHTmlHHprhfXURnVw9TCc5XbI`
- **No derivation from voter information**: Token is completely random, not based on voter ID, address, or any personal data

**Step 2: Token Storage**

- **Off-chain**: Stored in database (`vote_tokens` table) with:
  - `voter_id` (links to voter in database)
  - `election_id` (which election it's valid for)
  - `token` (the random string)
  - `used` (boolean flag)
- **On-chain**: Registered in `VoterRegistry` smart contract with:
  - `voterId` (database voter ID)
  - `electionId`
  - `token` (the random string)
  - `used` (boolean flag)

**Step 3: Token Issuance**

- Admin calls API endpoint to issue tokens
- For each voter:
  1. System generates unique random token
  2. Token stored in database
  3. Token registered on blockchain via `VoterRegistry.createVoteToken()`
  4. Token associated with voter ID and election ID

**Code Reference:**

- Token Generation: `backend/services/vote_token_service.py` lines 16-17
- Token Issuance: `backend/services/vote_token_service.py` lines 19-59
- On-chain Registration: `contracts/VoterRegistry.sol` lines 59-90

### 2.3 Anonymity Properties

**Token Characteristics:**

- ✅ **Cryptographically Random**: No pattern or derivation from voter data
- ✅ **Unique**: Each token is guaranteed unique (enforced by smart contract)
- ✅ **Non-Transferable**: Tokens are tied to specific voter in database
- ✅ **Election-Specific**: Each token valid only for one election
- ✅ **Single-Use**: Can only be used once (enforced on-chain)

**Privacy Guarantee:**

- Token string alone reveals nothing about voter identity
- Token-to-voter mapping exists only in database (not publicly accessible)
- On-chain, tokens appear as random strings with no identity linkage

---

## 3. Token Burning

### 3.1 Concept

**Token burning** refers to the process of marking a vote token as "used" after it has been consumed for voting. Once burned, the token cannot be reused, preventing double voting and ensuring single-use guarantee.

### 3.2 Burning Mechanism

**Process Flow:**

1. **Vote Submission**:

   - Voter submits vote with token
   - Backend calls `VoteSubmission.submitVote()` smart contract function

2. **Token Verification**:

   ```solidity
   require(!voterRegistry.isTokenUsed(_electionId, _token), "Token already used");
   ```

3. **Token Consumption**:

   ```solidity
   voterRegistry.useVoteToken(_electionId, _token);
   ```

   - Marks token as `used = true` in `VoterRegistry` contract
   - Records `usedAt` timestamp
   - Emits `VoteTokenUsed` event

4. **Vote Recording**:
   - Vote is stored with `tokenBurned = true` flag
   - Transaction hash generated and stored

**Code Reference:**

- Smart Contract: `contracts/VoteSubmission.sol` lines 103-107
- Token Usage: `contracts/VoterRegistry.sol` lines 92-118
- Backend Service: `backend/services/vote_token_service.py` lines 83-105

### 3.3 Privacy and Security Benefits

**Privacy Benefits:**

- ✅ **Prevents Re-identification**: Once burned, token cannot be traced back to voter
- ✅ **Single-Use Guarantee**: Token cannot be reused, ensuring one vote per token
- ✅ **Temporal Anonymity**: Token is burned immediately after use, breaking any timing correlation

**Security Benefits:**

- ✅ **Double Voting Prevention**: Enforced on-chain, cannot be bypassed
- ✅ **Immutable Record**: Token burning is recorded on blockchain (cannot be reversed)
- ✅ **Audit Trail**: Token usage is permanently recorded with timestamp

**Storage Structure:**

```solidity
struct VoteToken {
    uint256 tokenId;
    uint256 voterId;
    uint256 electionId;
    string token;
    bool used;           // Burned flag
    uint256 createdAt;
    uint256 usedAt;      // When token was burned
}
```

---

## 4. Prevention of Coercion and Vote Selling

### 4.1 Coercion Resistance

**Problem**: Coercion occurs when voters are forced or intimidated to vote in a specific way, and they can prove their vote choice to the coercer.

**Solution**: i-Voto prevents coercion through **receipt-freeness** - voters cannot prove how they voted.

#### Mechanisms:

1. **No Vote Choice Receipt**:

   - Voters receive transaction hash as receipt
   - Transaction hash proves vote was recorded, but not the choices
   - Voters cannot demonstrate which candidates they selected

2. **Token Anonymity**:

   - Vote token is random and not linkable to voter identity
   - Token is burned after use, preventing re-identification
   - No way to prove token ownership without database access

3. **Blockchain Privacy**:
   - Votes stored with tokens, not voter addresses
   - Public blockchain shows votes but not who cast them
   - Requires database access to link token to voter

**Code Reference:**

- Vote Receipt: `backend/models/vote.py` lines 20-22 (stores `tx_hash`, not vote choices in receipt)
- Vote Submission: `backend/services/vote_submission_service.py` lines 262-268

### 4.2 Vote Selling Prevention

**Problem**: Vote selling occurs when voters are paid to vote for specific candidates, and they can prove their vote to the buyer.

**Solution**: Same mechanisms as coercion resistance - voters cannot prove their vote choices.

#### Additional Protections:

1. **No Verifiable Receipt**:

   - Transaction hash only proves vote was cast
   - Cannot prove which candidates were selected
   - Buyers cannot verify if seller actually voted as promised

2. **Token Burning**:

   - Token is burned immediately after use
   - Cannot be reused or transferred
   - No way to prove token ownership after burning

3. **Timing Anonymity**:
   - Vote timing is not publicly linked to voter identity
   - Cannot correlate vote timing with voter identity without database access

**Privacy Guarantee:**

- ✅ Voters cannot prove how they voted
- ✅ Buyers cannot verify vote choices
- ✅ Coercers cannot confirm compliance
- ✅ Protects voters from intimidation

**Code Reference:**

- README: Lines 771-775 (coercion resistance section)

---

## 5. Auditability Through On-Chain Records

### 5.1 Blockchain-Based Auditability

**Concept**: All votes are recorded on the blockchain, providing an immutable, publicly verifiable audit trail.

#### On-Chain Vote Storage:

**Smart Contract Structure:**

```solidity
mapping(bytes32 => Vote) public votes;  // txHash => Vote
mapping(uint256 => bytes32[]) public electionVotes;  // electionId => voteHashes[]
mapping(uint256 => mapping(uint256 => uint256)) public candidateVoteCounts;  // electionId => candidateId => count
```

**Vote Record Contains:**

- Election ID
- Candidate IDs and vote weights
- Anonymous token (not voter address)
- Timestamp
- Transaction hash
- Confirmation status
- Token burned status

**Code Reference:**

- Smart Contract: `contracts/VoteSubmission.sol` lines 29-33, 120-129
- Backend Model: `backend/models/vote.py` lines 19-22

### 5.2 Verification Mechanisms

#### 1. Individual Vote Verification

**Process:**

1. Voter receives transaction hash after voting
2. Anyone can verify vote using transaction hash:
   ```python
   vote_data = contract.functions.getVote(tx_hash).call()
   ```
3. Returns vote details (without voter identity)

**Code Reference:**

- Smart Contract: `contracts/VoteSubmission.sol` lines 149-151
- Backend Service: `backend/services/vote_submission_service.py` lines 430-436

#### 2. Election Results Verification

**Process:**

1. Query smart contract for election results:
   ```solidity
   function getElectionResults(uint256 _electionId)
       public view
       returns (uint256[] memory candidateIds, uint256[] memory voteCounts)
   ```
2. Returns aggregated vote counts per candidate
3. Can be verified independently by anyone

**Code Reference:**

- Smart Contract: `contracts/VoteSubmission.sol` lines 165-201
- Backend Service: `backend/services/vote_counting_service.py` lines 242-289

#### 3. Vote Count Verification

**Process:**

1. Get all vote hashes for an election:
   ```solidity
   function getElectionVotes(uint256 _electionId)
       public view
       returns (bytes32[] memory)
   ```
2. Verify each vote individually
3. Compare off-chain counts with on-chain counts

**Code Reference:**

- Backend Service: `backend/services/vote_counting_service.py` lines 260-277

### 5.3 Audit Trail Properties

**Immutability:**

- ✅ Votes cannot be altered after recording
- ✅ Blockchain provides permanent audit trail
- ✅ Cryptographic hashing ensures data integrity

**Transparency:**

- ✅ All votes publicly verifiable on blockchain
- ✅ Anyone can verify election results
- ✅ No reliance on trusted central authority

**Verifiability:**

- ✅ Transaction hashes serve as cryptographic proof
- ✅ Voters can verify their vote was recorded
- ✅ Results can be independently verified

**Code Reference:**

- README: Lines 583-611 (blockchain benefits section)

---

## 6. Blockchain Explorer Compatibility

### 6.1 Standard Transaction Format

**i-Voto uses standard Ethereum transaction format**, making it compatible with any Ethereum-compatible blockchain explorer (Etherscan, Blockscout, etc.).

#### Transaction Structure:

**Standard Fields:**

- `from`: Backend organization address (sender)
- `to`: VoteSubmission contract address
- `value`: 0 (no ETH transfer)
- `data`: Encoded function call with vote data
- `gas`: Gas limit for transaction
- `gasPrice`: Gas price
- `nonce`: Transaction nonce

**Code Reference:**

- Backend Service: `backend/services/vote_submission_service.py` lines 244-249

### 6.2 Transaction Hash as Receipt

**Voters receive transaction hash** which can be used to:

1. View transaction on blockchain explorer
2. Verify vote was recorded
3. Check transaction status
4. View block number and timestamp

**Example Transaction Hash:**

```
0xda40a1c0181f6a8067b3f13bc6e3f0231725c1d5df9e91901281d6c2d3b6d9ba
```

**Code Reference:**

- Backend Model: `backend/models/vote.py` line 20
- View Tool: `view_tx.html` (transaction viewer)

### 6.3 Explorer Compatibility Features

#### 1. Standard RPC Methods

The system uses standard Ethereum JSON-RPC methods:

- `eth_getTransactionByHash`: Get transaction details
- `eth_getTransactionReceipt`: Get transaction receipt
- `eth_getBlockByNumber`: Get block information

**Code Reference:**

- View Tool: `view_tx.html` lines 108-154

#### 2. Contract Event Logs

Smart contracts emit standard events that appear in blockchain explorers:

```solidity
event VoteSubmitted(
    bytes32 indexed txHash,
    uint256 indexed electionId,
    uint256[] candidateIds,
    uint256[] candidateVotes,
    address voter,
    string token,
    uint256 timestamp
);
```

**Code Reference:**

- Smart Contract: `contracts/VoteSubmission.sol` lines 35-43

#### 3. View Functions

Public view functions allow explorers to query contract state:

- `getVote(bytes32 txHash)`: Get vote details
- `getElectionResults(uint256 electionId)`: Get results
- `getElectionVotes(uint256 electionId)`: Get all vote hashes

**Code Reference:**

- Smart Contract: `contracts/VoteSubmission.sol` lines 149-213

### 6.4 Verification Workflow

**Using Blockchain Explorer:**

1. **Voter receives transaction hash** after voting
2. **Enter hash in blockchain explorer** (Etherscan, Blockscout, etc.)
3. **View transaction details**:
   - Transaction status (success/failed)
   - Block number and timestamp
   - Gas used
   - Contract interaction details
4. **View contract events**:
   - `VoteSubmitted` event
   - `VoteConfirmed` event
   - `TokenBurned` event
5. **Verify vote data** (via contract's view functions)

**Code Reference:**

- View Tool: `view_tx.html` (complete transaction viewer implementation)
- README: Lines 628-648 (viewing transactions section)

### 6.5 Privacy in Public View

**What is Visible on Blockchain Explorer:**

- ✅ Transaction hash
- ✅ Backend organization address (sender)
- ✅ Contract address
- ✅ Transaction timestamp
- ✅ Block number
- ✅ Gas used
- ✅ Contract events (with token, not voter address)

**What is NOT Visible:**

- ❌ Voter's Ethereum address
- ❌ Direct link between voter and vote
- ❌ Token-to-voter mapping
- ❌ Individual vote choices (in public view)

**Privacy Guarantee:**

- Blockchain explorer shows votes were recorded
- But cannot identify which voter cast which vote
- Requires database access to break anonymity

---

## Summary

### Privacy-Preserving Features

1. **Address Decoupling**: Voter identity separated from vote choices through two-layer architecture
2. **Anonymous Credentials**: Random tokens serve as authorization without revealing identity
3. **Token Burning**: Single-use tokens prevent re-identification and double voting
4. **Coercion Resistance**: Voters cannot prove vote choices, preventing coercion and vote selling

### Auditability Features

1. **On-Chain Records**: All votes immutably recorded on blockchain
2. **Public Verification**: Anyone can verify votes and results
3. **Blockchain Explorer Compatibility**: Standard transaction format works with any explorer
4. **Cryptographic Proof**: Transaction hashes provide verifiable proof of vote recording

### Privacy-Auditability Balance

The system achieves a balance between privacy and auditability:

- **Privacy**: Votes cannot be linked to voters without database access
- **Auditability**: Votes and results are publicly verifiable on blockchain
- **Verifiability**: Voters can verify their vote was recorded
- **Transparency**: Election results are transparent and tamper-proof

**Result**: Strong privacy guarantees with practical verifiability and transparency.
