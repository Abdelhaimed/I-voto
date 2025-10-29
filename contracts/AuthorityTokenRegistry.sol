// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

interface IOrganizationRegistry {
    function getOrgId(address _orgAddress) external view returns (uint256);
}

contract AuthorityTokenRegistry {
    struct AuthorityToken {
        bytes32 token;
        address voter;
        uint256 electionId;
        bool used;
        uint256 usedAt;
        uint256 createdAt;
    }

    IOrganizationRegistry public orgRegistry;
    address public admin;
    address public authority; // The authority that signs tokens
    
    mapping(bytes32 => AuthorityToken) public tokens;
    mapping(address => mapping(uint256 => bool)) public voterElectionVoted; // voter => electionId => hasVoted
    mapping(uint256 => bytes32[]) public electionTokens; // electionId => tokenHashes[]
    
    uint256 public nextTokenId = 1;

    event TokenCreated(
        bytes32 indexed tokenHash,
        address indexed voter,
        uint256 indexed electionId,
        address authority
    );
    
    event TokenUsed(
        bytes32 indexed tokenHash,
        address indexed voter,
        uint256 indexed electionId,
        uint256 usedAt
    );

    modifier onlyAdmin() {
        require(msg.sender == admin, "Only admin can call this");
        _;
    }

    modifier onlyAuthority() {
        require(msg.sender == authority, "Only authority can call this");
        _;
    }

    modifier onlyRegisteredOrg(uint256 _orgId) {
        require(orgRegistry.getOrgId(msg.sender) == _orgId, "Not authorized or orgId mismatch");
        _;
    }

    constructor(address _orgRegistryAddress, address _authority) {
        admin = msg.sender;
        orgRegistry = IOrganizationRegistry(_orgRegistryAddress);
        authority = _authority;
    }

    function setAuthority(address _newAuthority) public onlyAdmin {
        authority = _newAuthority;
    }

    function createToken(
        bytes32 _tokenHash,
        address _voter,
        uint256 _electionId,
        uint256 _orgId
    ) public onlyRegisteredOrg(_orgId) returns (bytes32) {
        require(_tokenHash != bytes32(0), "Invalid token hash");
        require(_voter != address(0), "Invalid voter address");
        require(_electionId > 0, "Invalid election ID");
        require(tokens[_tokenHash].token == bytes32(0), "Token already exists");
        require(!voterElectionVoted[_voter][_electionId], "Voter already has token for this election");

        tokens[_tokenHash] = AuthorityToken({
            token: _tokenHash,
            voter: _voter,
            electionId: _electionId,
            used: false,
            usedAt: 0,
            createdAt: block.timestamp
        });

        voterElectionVoted[_voter][_electionId] = true;
        electionTokens[_electionId].push(_tokenHash);

        emit TokenCreated(_tokenHash, _voter, _electionId, msg.sender);
        
        return _tokenHash;
    }

    function useToken(
        bytes32 _tokenHash,
        uint8 _v,
        bytes32 _r,
        bytes32 _s
    ) public returns (bool) {
        require(tokens[_tokenHash].token != bytes32(0), "Token does not exist");
        require(!tokens[_tokenHash].used, "Token already used");
        
        // Verify the signature
        bytes32 messageHash = keccak256(abi.encodePacked(_tokenHash, msg.sender));
        bytes32 ethSignedMessageHash = keccak256(abi.encodePacked("\x19Ethereum Signed Message:\n32", messageHash));
        
        address recoveredSigner = ecrecover(ethSignedMessageHash, _v, _r, _s);
        require(recoveredSigner == authority, "Invalid signature");
        require(tokens[_tokenHash].voter == msg.sender, "Token not assigned to this voter");

        tokens[_tokenHash].used = true;
        tokens[_tokenHash].usedAt = block.timestamp;

        emit TokenUsed(_tokenHash, msg.sender, tokens[_tokenHash].electionId, block.timestamp);
        
        return true;
    }

    function verifyTokenSignature(
        bytes32 _tokenHash,
        address _voter,
        uint8 _v,
        bytes32 _r,
        bytes32 _s
    ) public view returns (bool) {
        bytes32 messageHash = keccak256(abi.encodePacked(_tokenHash, _voter));
        bytes32 ethSignedMessageHash = keccak256(abi.encodePacked("\x19Ethereum Signed Message:\n32", messageHash));
        
        address recoveredSigner = ecrecover(ethSignedMessageHash, _v, _r, _s);
        return recoveredSigner == authority;
    }

    function isTokenUsed(bytes32 _tokenHash) public view returns (bool) {
        return tokens[_tokenHash].used;
    }

    function getToken(bytes32 _tokenHash) public view returns (AuthorityToken memory) {
        require(tokens[_tokenHash].token != bytes32(0), "Token does not exist");
        return tokens[_tokenHash];
    }

    function hasVoterToken(address _voter, uint256 _electionId) public view returns (bool) {
        return voterElectionVoted[_voter][_electionId];
    }

    function getElectionTokens(uint256 _electionId) public view returns (bytes32[] memory) {
        return electionTokens[_electionId];
    }

    function getElectionTokenCount(uint256 _electionId) public view returns (uint256) {
        return electionTokens[_electionId].length;
    }
}
