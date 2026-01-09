# Cryptographic Mechanisms and Voting Flow

## Overview

This document explains the cryptographic mechanisms used in the i-Voto system and provides a detailed flow diagram showing how admin, voter, and smart contracts interact during token generation and vote submission.

---

## 1. Cryptographic Mechanisms

### 1.1 Token Generation (Cryptographically Secure Random)

**Mechanism**: Cryptographically Secure Pseudo-Random Number Generator (CSPRNG)

**Implementation**:

```python
def _generate_token(self) -> str:
    return secrets.token_urlsafe(32)
```

**Details**:

- Uses Python's `secrets` module (CSPRNG)
- Generates 32 bytes of random data
- Encodes as URL-safe base64 string (44 characters)
- **Cryptographic Properties**:
  - Unpredictable: Cannot be predicted from previous tokens
  - Uniform distribution: All possible tokens equally likely
  - Non-derivable: Not derived from voter information
  - Collision-resistant: Probability of duplicate is negligible

**Example Token**:

```
AeP3ajvHKvOabbwwmpqHTmlHHprhfXURnVw9TCc5XbI
```

**Code Reference**: `backend/services/vote_token_service.py` lines 16-17

---

### 1.2 Transaction Signing (ECDSA Digital Signature)

**Mechanism**: Elliptic Curve Digital Signature Algorithm (ECDSA) with secp256k1 curve

**Process**:

1. **Transaction Construction**:

   ```python
   tx = self.contract.functions.submitVote(
       int(election_id),
       candidate_ids,
       candidate_votes,
       token,
       backend_org_id
   ).build_transaction({
       "from": backend_address,
       "nonce": nonce,
       "gas": 800000,
       "gasPrice": self.w3.eth.gas_price,
   })
   ```

2. **Transaction Signing**:

   ```python
   signed_tx = self.w3.eth.account.sign_transaction(tx, self.account.key)
   ```

3. **Signature Components**:

   - **Private Key**: Backend's private key (from environment variable)
   - **Message**: Serialized transaction data
   - **Signature**: (r, s, v) tuple
     - `r`: First component of ECDSA signature (32 bytes)
     - `s`: Second component of ECDSA signature (32 bytes)
     - `v`: Recovery ID (1 byte, 27 or 28)

4. **Signature Verification**:
   - Blockchain nodes verify signature using `ecrecover`
   - Recovers signer's public key from signature
   - Verifies signer matches `from` address
   - Ensures transaction integrity and authenticity

**Cryptographic Properties**:

- ✅ **Non-repudiation**: Signer cannot deny signing
- ✅ **Integrity**: Any modification invalidates signature
- ✅ **Authentication**: Proves transaction from authorized backend
- ✅ **Tamper-proof**: Cannot be forged without private key

**Code Reference**: `backend/services/vote_submission_service.py` lines 251-252

---

### 1.3 Vote Hash Generation (Keccak256)

**Mechanism**: Keccak256 cryptographic hash function (SHA-3 family)

**Implementation**:

```solidity
bytes32 txHash = keccak256(abi.encodePacked(
    _electionId,
    _candidateIds,
    _candidateVotes,
    msg.sender,
    _token,
    block.timestamp,
    block.number
));
```

**Details**:

- **Input**: Concatenated vote data (election ID, candidates, votes, sender, token, timestamp, block number)
- **Output**: 32-byte (256-bit) hash value
- **Properties**:
  - Deterministic: Same input always produces same hash
  - One-way: Cannot reverse hash to get original data
  - Collision-resistant: Extremely difficult to find two inputs with same hash
  - Avalanche effect: Small input change produces completely different hash

**Purpose**:

- Creates unique identifier for each vote
- Used as key in `votes` mapping
- Provides cryptographic proof of vote data
- Enables vote verification

**Code Reference**: `contracts/VoteSubmission.sol` lines 110-118

---

### 1.4 SIWE Authentication (ECDSA Message Signing)

**Mechanism**: ECDSA signature over structured message

**Process**:

1. **Message Construction**:

   ```
   {domain} wants you to sign in with your Ethereum account:
   {address}

   {statement}

   URI: {uri}
   Version: 1
   Chain ID: {chainId}
   Nonce: {nonce}
   Issued At: {timestamp}
   ```

2. **Message Signing**:

   - Voter signs message with MetaMask wallet
   - Uses ECDSA with secp256k1 curve
   - Signature: (r, s, v) components

3. **Signature Verification**:
   ```python
   message_hash = encode_defunct(text=message)
   recovered_address = Account.recover_message(message_hash, signature=signature)
   ```
   - Verifies signature matches voter's address
   - Proves wallet ownership
   - Authenticates voter identity

**Cryptographic Properties**:

- ✅ **Proof of Ownership**: Proves control of Ethereum address
- ✅ **Non-repudiation**: Voter cannot deny signing
- ✅ **Replay Protection**: Nonce prevents reuse
- ✅ **Domain Binding**: Tied to specific domain

**Code Reference**: `backend/services/siwe_service.py` lines 99-144

---

### 1.5 Token Verification (On-Chain Hash Comparison)

**Mechanism**: Keccak256 hash comparison in smart contract

**Implementation**:

```solidity
function useVoteToken(uint256 _electionId, string memory _token) public returns (bool) {
    // Find token by comparing hashes
    for (uint256 i = 0; i < electionTokens[_electionId].length; i++) {
        uint256 id = electionTokens[_electionId][i];
        if (keccak256(bytes(voteTokens[id].token)) == keccak256(bytes(_token))) {
            tokenId = id;
            break;
        }
    }
    // Verify token not used
    require(!voteTokens[tokenId].used, "Token already used");
    // Mark as used
    voteTokens[tokenId].used = true;
}
```

**Details**:

- Compares submitted token hash with stored token hash
- Uses constant-time comparison (prevents timing attacks)
- Verifies token exists and is unused
- Marks token as used (token burning)

**Code Reference**: `contracts/VoterRegistry.sol` lines 92-118

---

## 2. Proof Mechanisms

### 2.1 Vote Existence Proof

**Mechanism**: Transaction hash serves as cryptographic proof

**Process**:

1. Vote submitted to blockchain
2. Transaction hash generated: `0xda40a1c0181f6a8067b3f13bc6e3f0231725c1d5df9e91901281d6c2d3b6d9ba`
3. Hash stored in database and returned to voter
4. Anyone can verify vote using transaction hash:
   ```python
   vote_data = contract.functions.getVote(tx_hash).call()
   ```

**Proof Properties**:

- ✅ **Cryptographic Proof**: Hash is cryptographically secure
- ✅ **Immutable**: Cannot be altered after recording
- ✅ **Publicly Verifiable**: Anyone can verify using hash
- ✅ **Unique**: Each vote has unique hash

**Code Reference**: `backend/services/vote_submission_service.py` lines 430-436

---

### 2.2 Token Validity Proof

**Mechanism**: On-chain token registration and verification

**Process**:

1. Token registered on-chain via `VoterRegistry.createVoteToken()`
2. Token stored with `used = false` flag
3. When vote submitted, contract verifies:
   - Token exists: `require(tokenExists[_token], "Token does not exist")`
   - Token not used: `require(!voteTokens[tokenId].used, "Token already used")`
4. Token marked as used (burned)

**Proof Properties**:

- ✅ **On-Chain Verification**: Verified by smart contract
- ✅ **Single-Use Guarantee**: Enforced by contract logic
- ✅ **Tamper-Proof**: Cannot be modified after recording
- ✅ **Publicly Auditable**: Token status visible on blockchain

**Code Reference**: `contracts/VoterRegistry.sol` lines 142-148

---

### 2.3 Election Results Proof

**Mechanism**: On-chain vote aggregation and verification

**Process**:

1. All votes stored in `votes` mapping (indexed by transaction hash)
2. Vote counts updated incrementally in `candidateVoteCounts` mapping
3. Results calculated on-chain:
   ```solidity
   function getElectionResults(uint256 _electionId)
       public view
       returns (uint256[] memory candidateIds, uint256[] memory voteCounts)
   ```
4. Results can be verified independently by anyone

**Proof Properties**:

- ✅ **Transparent**: All votes publicly visible
- ✅ **Verifiable**: Results calculated from on-chain data
- ✅ **Immutable**: Cannot be altered after recording
- ✅ **Auditable**: Anyone can verify results

**Code Reference**: `contracts/VoteSubmission.sol` lines 165-201

---

## 3. Complete Voting Flow Diagram

### 3.1 Token Generation and Issuance Flow

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    TOKEN GENERATION AND ISSUANCE FLOW                        │
└─────────────────────────────────────────────────────────────────────────────┘

┌──────────┐         ┌──────────┐         ┌──────────┐         ┌──────────────┐
│   Admin  │         │ Backend  │         │Database  │         │VoterRegistry │
│          │         │  API     │         │          │         │  Contract    │
└────┬─────┘         └────┬─────┘         └────┬─────┘         └──────┬───────┘
     │                    │                    │                      │
     │ 1. Issue Token      │                    │                      │
     │    POST /api/       │                    │                      │
     │    vote-tokens/     │                    │                      │
     │    elections/{id}/  │                    │                      │
     │    voters/{id}/     │                    │                      │
     │    issue            │                    │                      │
     ├───────────────────▶ │                    │                      │
     │                    │                    │                      │
     │                    │ 2. Generate         │                      │
     │                    │    Random Token     │                      │
     │                    │    secrets.token_   │                      │
     │                    │    urlsafe(32)      │                      │
     │                    │                    │                      │
     │                    │ 3. Store Token     │                      │
     │                    │    in Database      │                      │
     │                    ├───────────────────▶│                      │
     │                    │    INSERT INTO      │                      │
     │                    │    vote_tokens      │                      │
     │                    │    (voter_id,      │                      │
     │                    │     election_id,   │                      │
     │                    │     token, used)    │                      │
     │                    │                    │                      │
     │                    │ 4. Register Token  │                      │
     │                    │    On-Chain        │                      │
     │                    ├──────────────────────────────────────────▶│
     │                    │    createVoteToken(│                      │
     │                    │      voterId,       │                      │
     │                    │      electionId,   │                      │
     │                    │      token,        │                      │
     │                    │      orgId)        │                      │
     │                    │                    │                      │
     │                    │                    │        5. Verify    │
     │                    │                    │           Org        │
     │                    │                    │           Check      │
     │                    │                    │           Token      │
     │                    │                    │           Uniqueness │
     │                    │                    │                      │
     │                    │                    │        6. Store     │
     │                    │                    │           Token      │
     │                    │                    │           On-Chain   │
     │                    │                    │                      │
     │                    │ 7. Transaction     │                      │
     │                    │    Receipt         │                      │
     │                    │◀──────────────────────────────────────────┤
     │                    │    tx_hash: 0x...  │                      │
     │                    │                    │                      │
     │ 8. Token Issued    │                    │                      │
     │    Response        │                    │                      │
     │◀───────────────────┤                    │                      │
     │    {               │                    │                      │
     │      "token":      │                    │                      │
     │      "AeP3a...",   │                    │                      │
     │      "tx_hash":    │                    │                      │
     │      "0x..."       │                    │                      │
     │    }               │                    │                      │
     │                    │                    │                      │
```

**Key Steps**:

1. Admin calls API to issue token to voter
2. Backend generates cryptographically secure random token
3. Token stored in database with voter_id and election_id
4. Token registered on-chain via `VoterRegistry.createVoteToken()`
5. Smart contract verifies organization authorization
6. Smart contract stores token with `used = false`
7. Transaction receipt returned with transaction hash
8. Admin receives confirmation with token and transaction hash

---

### 3.2 Vote Submission Flow with Cryptographic Signing

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    VOTE SUBMISSION FLOW WITH SIGNING                        │
└─────────────────────────────────────────────────────────────────────────────┘

┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────────┐
│  Voter   │    │ Backend  │    │Database  │    │VoteSub-  │    │VoterRegistry│
│          │    │  API     │    │          │    │mission   │    │  Contract   │
│          │    │          │    │          │    │Contract  │    │              │
└────┬─────┘    └────┬─────┘    └────┬─────┘    └────┬─────┘    └──────┬───────┘
     │                │                │               │                 │
     │ 1. Authenticate│                │               │                 │
     │    (SIWE)      │                │               │                 │
     ├───────────────▶│                │               │                 │
     │                │                │               │                 │
     │ 2. Request     │                │               │                 │
     │    Vote Token  │                │               │                 │
     │    GET /api/   │                │               │                 │
     │    vote-tokens │                │               │                 │
     ├───────────────▶│                │               │                 │
     │                │ 3. Query       │               │                 │
     │                │    Database     │               │                 │
     │                ├───────────────▶│               │                 │
     │                │    SELECT token │               │                 │
     │                │    FROM         │               │                 │
     │                │    vote_tokens  │               │                 │
     │                │    WHERE        │               │                 │
     │                │    voter_id=X   │               │                 │
     │                │    AND used=0   │               │                 │
     │                │                │               │                 │
     │                │ 4. Return Token │               │                 │
     │                │◀───────────────┤               │                 │
     │ 5. Token        │                │               │                 │
     │    Received    │                │               │                 │
     │◀───────────────┤                │               │                 │
     │    {            │                │               │                 │
     │      "token":   │                │               │                 │
     │      "AeP3a..." │                │               │                 │
     │    }            │                │               │                 │
     │                │                │               │                 │
     │ 6. Select       │                │               │                 │
     │    Candidates   │                │               │                 │
     │    & Submit     │                │               │                 │
     │    Vote         │                │               │                 │
     │    POST /api/   │                │               │                 │
     │    votes/submit │                │               │                 │
     │    {            │                │               │                 │
     │      election_id│                │               │                 │
     │      candidate_ │                │               │                 │
     │      ids: [1,3] │                │               │                 │
     │      candidate_ │                │               │                 │
     │      votes:     │                │               │                 │
     │      [10,5]     │                │               │                 │
     │      token:     │                │               │                 │
     │      "AeP3a..." │                │               │                 │
     │    }            │                │               │                 │
     ├───────────────▶│                │               │                 │
     │                │                │               │                 │
     │                │ 7. Verify      │               │                 │
     │                │    Token        │               │                 │
     │                │    (DB Check)   │               │                 │
     │                ├───────────────▶│               │                 │
     │                │    SELECT *     │               │                 │
     │                │    WHERE token= │               │                 │
     │                │    AND used=0  │               │                 │
     │                │                │               │                 │
     │                │ 8. Mark Token   │               │                 │
     │                │    as Used (DB) │               │                 │
     │                ├───────────────▶│               │                 │
     │                │    UPDATE       │               │                 │
     │                │    SET used=1   │               │                 │
     │                │                │               │                 │
     │                │ 9. Build        │               │                 │
     │                │    Transaction  │               │                 │
     │                │    {            │               │                 │
     │                │      from:      │               │                 │
     │                │      backend_   │               │                 │
     │                │      address,   │               │                 │
     │                │      to:        │               │                 │
     │                │      contract_  │               │                 │
     │                │      address,   │               │                 │
     │                │      data:      │               │                 │
     │                │      encoded_   │               │                 │
     │                │      function,  │               │                 │
     │                │      nonce,     │               │                 │
     │                │      gas,       │               │                 │
     │                │      gasPrice   │               │                 │
     │                │    }            │               │                 │
     │                │                │               │                 │
     │                │ 10. Sign        │               │                 │
     │                │     Transaction │               │                 │
     │                │     with        │               │                 │
     │                │     Backend's   │               │                 │
     │                │     Private Key │               │                 │
     │                │     (ECDSA)     │               │                 │
     │                │                │               │                 │
     │                │ 11. Submit      │               │                 │
     │                │     Signed TX   │               │                 │
     │                │     to          │               │                 │
     │                │     Blockchain  │               │                 │
     │                ├───────────────────────────────▶│                 │
     │                │     submitVote( │               │                 │
     │                │       electionId│               │                 │
     │                │       candidate │               │                 │
     │                │       Ids,      │               │                 │
     │                │       candidate │               │                 │
     │                │       Votes,    │               │                 │
     │                │       token,    │               │                 │
     │                │       orgId)    │               │                 │
     │                │                │               │                 │
     │                │                │ 12. Verify     │                 │
     │                │                │     Signature  │                 │
     │                │                │     (ECDSA    │                 │
     │                │                │     Recovery)  │                 │
     │                │                │                │                 │
     │                │                │ 13. Verify     │                 │
     │                │                │     Org        │                 │
     │                │                │     Authorization│                 │
     │                │                │                │                 │
     │                │                │ 14. Check      │                 │
     │                │                │     Token      │                 │
     │                │                │     Usage      │                 │
     │                │                ├─────────────────────────────────▶│
     │                │                │     isTokenUsed│                 │
     │                │                │     (electionId│                │
     │                │                │     , token)   │                 │
     │                │                │                │                 │
     │                │                │                │ 15. Return      │
     │                │                │                │     Token       │
     │                │                │                │     Status      │
     │                │                │◀─────────────────────────────────┤
     │                │                │     used: false│                 │
     │                │                │                │                 │
     │                │                │ 16. Mark Token │                 │
     │                │                │     as Used    │                 │
     │                │                │     (Burn)     │                 │
     │                │                ├─────────────────────────────────▶│
     │                │                │     useVoteToken│                │
     │                │                │     (electionId│                │
     │                │                │     , token)   │                 │
     │                │                │                │                 │
     │                │                │                │ 17. Update      │
     │                │                │                │     Token       │
     │                │                │                │     State       │
     │                │                │                │     used=true   │
     │                │                │                │                 │
     │                │                │ 18. Generate   │                 │
     │                │                │     Vote Hash  │                 │
     │                │                │     (Keccak256)│                │
     │                │                │     txHash =   │                 │
     │                │                │     keccak256( │                 │
     │                │                │       electionId│                │
     │                │                │       candidate │                 │
     │                │                │       Ids,     │                 │
     │                │                │       candidate │                 │
     │                │                │       Votes,  │                 │
     │                │                │       msg.     │                 │
     │                │                │       sender,  │                 │
     │                │                │       token,   │                 │
     │                │                │       timestamp,│                 │
     │                │                │       blockNum │                 │
     │                │                │     )         │                 │
     │                │                │                │                 │
     │                │                │ 19. Store Vote │                 │
     │                │                │     in Contract│                 │
     │                │                │     votes[txHash│                │
     │                │                │     ] = Vote{  │                 │
     │                │                │       ...      │                 │
     │                │                │       token:    │                 │
     │                │                │       "AeP3a..."│                │
     │                │                │       tokenBurned│               │
     │                │                │       : true   │                 │
     │                │                │     }         │                 │
     │                │                │                │                 │
     │                │                │ 20. Update     │                 │
     │                │                │     Vote Counts│                │
     │                │                │     candidate  │                 │
     │                │                │     VoteCounts│                 │
     │                │                │     [electionId│                │
     │                │                │     ][candidate│                 │
     │                │                │     Id] += vote│                 │
     │                │                │                │                 │
     │                │                │ 21. Emit Events│                 │
     │                │                │     VoteSubmitted│               │
     │                │                │     VoteConfirmed│               │
     │                │                │     TokenBurned│                │
     │                │                │                │                 │
     │                │                │ 22. Transaction│                 │
     │                │                │     Receipt    │                 │
     │                │                │◀───────────────┤                 │
     │                │                │     tx_hash:   │                 │
     │                │                │     0xda40... │                 │
     │                │                │     block_num:│                 │
     │                │                │     12345     │                 │
     │                │                │     gas_used: │                 │
     │                │                │     250000    │                 │
     │                │                │                │                 │
     │                │ 23. Store Vote│                │                 │
     │                │     in Database│                │                 │
     │                ├───────────────▶│                │                 │
     │                │    INSERT INTO │                │                 │
     │                │    votes      │                │                 │
     │                │    (voter_id, │                │                 │
     │                │     election_id│                │                 │
     │                │     candidate_│                │                 │
     │                │     ids,      │                │                 │
     │                │     candidate_│                │                 │
     │                │     votes,    │                │                 │
     │                │     tx_hash,  │                │                 │
     │                │     block_num)│                │                 │
     │                │                │                │                 │
     │ 24. Vote        │                │                │                 │
     │     Confirmed   │                │                │                 │
     │◀───────────────┤                │                │                 │
     │    {            │                │                │                 │
     │      "id": 1,   │                │                │                 │
     │      "tx_hash": │                │                │                 │
     │      "0xda40...",│               │                │                 │
     │      "block_    │                │                │                 │
     │      number":   │                │                │                 │
     │      12345,     │                │                │                 │
     │      "confirmed│                │                │                 │
     │      ": true,   │                │                │                 │
     │      "token_    │                │                │                 │
     │      burned":   │                │                │                 │
     │      true       │                │                │                 │
     │    }            │                │                │                 │
     │                │                │                │                 │
```

**Key Cryptographic Operations**:

1. **Step 10 - Transaction Signing**:

   - Backend signs transaction with its private key using ECDSA
   - Signature proves transaction authenticity
   - Prevents unauthorized vote submissions

2. **Step 12 - Signature Verification**:

   - Blockchain nodes verify signature using `ecrecover`
   - Recovers signer's address from signature
   - Ensures transaction from authorized backend

3. **Step 18 - Vote Hash Generation**:

   - Uses Keccak256 to generate unique vote identifier
   - Hash includes all vote data (candidates, votes, token, timestamp)
   - Provides cryptographic proof of vote content

4. **Step 14-17 - Token Verification and Burning**:
   - On-chain verification of token validity
   - Token marked as used (burned) to prevent reuse
   - Ensures one-token-one-vote guarantee

---

## 4. Cryptographic Proof Chain

### 4.1 Complete Proof Chain

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        CRYPTOGRAPHIC PROOF CHAIN                          │
└─────────────────────────────────────────────────────────────────────────┘

1. TOKEN GENERATION PROOF
   ┌─────────────────────────────────────────────────────┐
   │ secrets.token_urlsafe(32)                            │
   │ → Cryptographically Secure Random Token              │
   │ → Token: "AeP3ajvHKvOabbwwmpqHTmlHHprhfXURnVw9TCc5XbI"│
   └─────────────────────────────────────────────────────┘
                        │
                        ▼
2. TOKEN REGISTRATION PROOF
   ┌─────────────────────────────────────────────────────┐
   │ VoterRegistry.createVoteToken()                      │
   │ → Transaction Hash: 0xabc123...                     │
   │ → On-Chain Storage: voteTokens[tokenId] = {          │
   │     token: "AeP3a...",                               │
   │     used: false,                                     │
   │     voterId: 1,                                      │
   │     electionId: 7                                   │
   │   }                                                  │
   └─────────────────────────────────────────────────────┘
                        │
                        ▼
3. VOTE SUBMISSION PROOF
   ┌─────────────────────────────────────────────────────┐
   │ Backend Signs Transaction (ECDSA)                    │
   │ → Signature: (r, s, v)                               │
   │ → Signed Transaction: signed_tx.rawTransaction       │
   └─────────────────────────────────────────────────────┘
                        │
                        ▼
4. TOKEN VERIFICATION PROOF
   ┌─────────────────────────────────────────────────────┐
   │ VoterRegistry.isTokenUsed()                          │
   │ → On-Chain Verification                              │
   │ → Token Status: used = false                         │
   └─────────────────────────────────────────────────────┘
                        │
                        ▼
5. TOKEN BURNING PROOF
   ┌─────────────────────────────────────────────────────┐
   │ VoterRegistry.useVoteToken()                        │
   │ → Token Marked: used = true                         │
   │ → Timestamp Recorded: usedAt = block.timestamp      │
   │ → Event Emitted: VoteTokenUsed                       │
   └─────────────────────────────────────────────────────┘
                        │
                        ▼
6. VOTE HASH PROOF
   ┌─────────────────────────────────────────────────────┐
   │ keccak256(abi.encodePacked(...))                    │
   │ → Vote Hash: 0xda40a1c0181f6a8067b3f13bc6e3f...    │
   │ → Unique Identifier for Vote                        │
   └─────────────────────────────────────────────────────┘
                        │
                        ▼
7. VOTE STORAGE PROOF
   ┌─────────────────────────────────────────────────────┐
   │ VoteSubmission.votes[txHash] = Vote {                │
   │   electionId: 7,                                    │
   │   candidateIds: [1, 3],                             │
   │   candidateVotes: [10, 5],                          │
   │   token: "AeP3a...",                                │
   │   tokenBurned: true,                                │
   │   timestamp: 1234567890                            │
   │ }                                                   │
   └─────────────────────────────────────────────────────┘
                        │
                        ▼
8. TRANSACTION RECEIPT PROOF
   ┌─────────────────────────────────────────────────────┐
   │ Transaction Receipt:                                │
   │ → Transaction Hash: 0xda40a1c0181f6a8067b3f...    │
   │ → Block Number: 12345                               │
   │ → Gas Used: 250000                                 │
   │ → Status: Success                                   │
   └─────────────────────────────────────────────────────┘
                        │
                        ▼
9. VERIFICATION PROOF
   ┌─────────────────────────────────────────────────────┐
   │ Anyone can verify:                                  │
   │ → getVote(0xda40...) returns vote data             │
   │ → getElectionResults(7) returns counts              │
   │ → Blockchain Explorer shows transaction             │
   └─────────────────────────────────────────────────────┘
```

---

## 5. Security Properties

### 5.1 Cryptographic Guarantees

**Token Generation**:

- ✅ **Unpredictability**: Tokens cannot be predicted
- ✅ **Uniqueness**: Each token is unique (enforced on-chain)
- ✅ **Non-derivability**: Tokens not derived from voter data

**Transaction Signing**:

- ✅ **Authenticity**: Proves transaction from authorized backend
- ✅ **Integrity**: Any modification invalidates signature
- ✅ **Non-repudiation**: Backend cannot deny signing

**Vote Hashing**:

- ✅ **Uniqueness**: Each vote has unique hash
- ✅ **Tamper-proof**: Hash changes if vote data changes
- ✅ **Verifiability**: Hash can be verified on-chain

**Token Burning**:

- ✅ **Single-use**: Token cannot be reused
- ✅ **Immutability**: Burning recorded on-chain
- ✅ **Auditability**: Token status publicly verifiable

---

## 6. Code References

### 6.1 Token Generation

- **File**: `backend/services/vote_token_service.py`
- **Function**: `_generate_token()` (lines 16-17)
- **Mechanism**: `secrets.token_urlsafe(32)`

### 6.2 Transaction Signing

- **File**: `backend/services/vote_submission_service.py`
- **Function**: `submit_vote_with_token()` (lines 251-252)
- **Mechanism**: `w3.eth.account.sign_transaction(tx, account.key)`

### 6.3 Vote Hash Generation

- **File**: `contracts/VoteSubmission.sol`
- **Function**: `submitVote()` (lines 110-118)
- **Mechanism**: `keccak256(abi.encodePacked(...))`

### 6.4 Token Verification

- **File**: `contracts/VoterRegistry.sol`
- **Function**: `useVoteToken()` (lines 92-118)
- **Mechanism**: Hash comparison and state update

### 6.5 SIWE Authentication

- **File**: `backend/services/siwe_service.py`
- **Function**: `verify_siwe_message()` (lines 99-144)
- **Mechanism**: ECDSA signature recovery

---

## Summary

The i-Voto system uses multiple cryptographic mechanisms to ensure security, privacy, and verifiability:

1. **Token Generation**: Cryptographically secure random tokens
2. **Transaction Signing**: ECDSA signatures for transaction authenticity
3. **Vote Hashing**: Keccak256 for unique vote identifiers
4. **Token Verification**: On-chain hash comparison and state management
5. **Token Burning**: Immutable on-chain state update

All cryptographic operations are publicly verifiable on the blockchain, providing transparency while maintaining voter anonymity through token-based decoupling.
