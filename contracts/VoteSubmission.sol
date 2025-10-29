// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

interface IOrganizationRegistry {
    function getOrgId(address _orgAddress) external view returns (uint256);
}

interface IVoterRegistry {
    function isTokenUsed(uint256 _electionId, string memory _token) external view returns (bool);
    function useVoteToken(uint256 _electionId, string memory _token) external;
}

contract VoteSubmission {
    struct Vote {
        uint256 electionId;
        uint256[] candidateIds; // Up to 15 candidates
        uint256[] candidateVotes; // Vote weights for each candidate
        address voter;
        string token;
        uint256 timestamp;
        bool confirmed;
        bool tokenBurned;
    }

    IOrganizationRegistry public orgRegistry;
    IVoterRegistry public voterRegistry;
    address public admin;

    mapping(bytes32 => Vote) public votes; // txHash => Vote
    mapping(uint256 => mapping(address => bool)) public hasVoted; // electionId => voter => hasVoted
    mapping(uint256 => bytes32[]) public electionVotes; // electionId => voteHashes[]
    mapping(uint256 => mapping(uint256 => uint256)) public candidateVoteCounts; // electionId => candidateId => count
    mapping(uint256 => uint256) public electionDeadlines; // electionId => deadline timestamp

    event VoteSubmitted(
        bytes32 indexed txHash,
        uint256 indexed electionId,
        uint256[] candidateIds,
        uint256[] candidateVotes,
        address voter,
        string token,
        uint256 timestamp
    );

    event VoteConfirmed(
        bytes32 indexed txHash,
        uint256 indexed electionId,
        address voter
    );

    event TokenBurned(
        bytes32 indexed txHash,
        uint256 indexed electionId,
        string token,
        address voter
    );

    event ElectionDeadlineSet(
        uint256 indexed electionId,
        uint256 deadline
    );

    modifier onlyAdmin() {
        require(msg.sender == admin, "Only admin can call this");
        _;
    }

    modifier onlyRegisteredOrg(uint256 _orgId) {
        require(orgRegistry.getOrgId(msg.sender) == _orgId, "Not authorized or orgId mismatch");
        _;
    }

    constructor(address _orgRegistryAddress, address _voterRegistryAddress) {
        admin = msg.sender;
        orgRegistry = IOrganizationRegistry(_orgRegistryAddress);
        voterRegistry = IVoterRegistry(_voterRegistryAddress);
    }

    function setElectionDeadline(uint256 _electionId, uint256 _deadline) public onlyAdmin {
        require(_deadline > block.timestamp, "Deadline must be in the future");
        electionDeadlines[_electionId] = _deadline;
        emit ElectionDeadlineSet(_electionId, _deadline);
    }

    function submitVote(
        uint256 _electionId,
        uint256[] memory _candidateIds,
        uint256[] memory _candidateVotes,
        string memory _token,
        uint256 _orgId
    ) public onlyRegisteredOrg(_orgId) returns (bytes32) {
        // Check election deadline
        require(electionDeadlines[_electionId] > 0, "Election deadline not set");
        require(block.timestamp <= electionDeadlines[_electionId], "Election deadline has passed");
        
        // Validate candidate data
        require(_candidateIds.length > 0 && _candidateIds.length <= 15, "Must vote for 1-15 candidates");
        require(_candidateIds.length == _candidateVotes.length, "Candidate IDs and votes length mismatch");
        
        // Check if voter has already voted
        require(!hasVoted[_electionId][msg.sender], "Voter has already voted in this election");
        
        // Check if token is already used
        require(!voterRegistry.isTokenUsed(_electionId, _token), "Token already used");

        // Use the vote token (this will mark it as used)
        voterRegistry.useVoteToken(_electionId, _token);

        // Create vote record
        bytes32 txHash = keccak256(abi.encodePacked(
            _electionId,
            _candidateIds,
            _candidateVotes,
            msg.sender,
            _token,
            block.timestamp,
            block.number
        ));

        votes[txHash] = Vote({
            electionId: _electionId,
            candidateIds: _candidateIds,
            candidateVotes: _candidateVotes,
            voter: msg.sender,
            token: _token,
            timestamp: block.timestamp,
            confirmed: true,
            tokenBurned: true
        });

        // Mark voter as having voted
        hasVoted[_electionId][msg.sender] = true;
        
        // Add to election votes
        electionVotes[_electionId].push(txHash);
        
        // Update candidate vote counts
        for (uint256 i = 0; i < _candidateIds.length; i++) {
            candidateVoteCounts[_electionId][_candidateIds[i]] += _candidateVotes[i];
        }

        emit VoteSubmitted(txHash, _electionId, _candidateIds, _candidateVotes, msg.sender, _token, block.timestamp);
        emit VoteConfirmed(txHash, _electionId, msg.sender);
        emit TokenBurned(txHash, _electionId, _token, msg.sender);

        return txHash;
    }

    function getVote(bytes32 _txHash) public view returns (Vote memory) {
        return votes[_txHash];
    }

    function hasVoterVoted(uint256 _electionId, address _voter) public view returns (bool) {
        return hasVoted[_electionId][_voter];
    }

    function getElectionVotes(uint256 _electionId) public view returns (bytes32[] memory) {
        return electionVotes[_electionId];
    }

    function getCandidateVoteCount(uint256 _electionId, uint256 _candidateId) public view returns (uint256) {
        return candidateVoteCounts[_electionId][_candidateId];
    }

    function getElectionResults(uint256 _electionId) public view returns (uint256[] memory candidateIds, uint256[] memory voteCounts) {
        // Get all unique candidate IDs from the election
        bytes32[] memory voteHashes = electionVotes[_electionId];
        
        // First pass: collect all unique candidate IDs
        uint256[] memory tempCandidateIds = new uint256[](100); // Max 100 candidates
        uint256 uniqueCount = 0;
        
        for (uint256 i = 0; i < voteHashes.length; i++) {
            Vote memory vote = votes[voteHashes[i]];
            for (uint256 j = 0; j < vote.candidateIds.length; j++) {
                uint256 candidateId = vote.candidateIds[j];
                bool found = false;
                for (uint256 k = 0; k < uniqueCount; k++) {
                    if (tempCandidateIds[k] == candidateId) {
                        found = true;
                        break;
                    }
                }
                if (!found) {
                    tempCandidateIds[uniqueCount] = candidateId;
                    uniqueCount++;
                }
            }
        }
        
        // Create final arrays
        candidateIds = new uint256[](uniqueCount);
        voteCounts = new uint256[](uniqueCount);
        
        for (uint256 i = 0; i < uniqueCount; i++) {
            candidateIds[i] = tempCandidateIds[i];
            voteCounts[i] = candidateVoteCounts[_electionId][tempCandidateIds[i]];
        }
        
        return (candidateIds, voteCounts);
    }

    function getElectionDeadline(uint256 _electionId) public view returns (uint256) {
        return electionDeadlines[_electionId];
    }

    function isElectionOpen(uint256 _electionId) public view returns (bool) {
        return electionDeadlines[_electionId] > 0 && block.timestamp <= electionDeadlines[_electionId];
    }

    function getVoteCount(uint256 _electionId) public view returns (uint256) {
        return electionVotes[_electionId].length;
    }
}
