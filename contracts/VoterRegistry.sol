// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

interface IOrganizationRegistry {
    function getOrgId(address _orgAddress) external view returns (uint256);
}

contract VoterRegistry {
    struct VoteToken {
        uint256 tokenId;
        uint256 voterId;
        uint256 electionId;
        string token;
        bool used;
        uint256 createdAt;
        uint256 usedAt;
    }

    IOrganizationRegistry public orgRegistry;
    address public admin;
    
    mapping(uint256 => VoteToken) public voteTokens;
    mapping(string => bool) public tokenExists;
    mapping(uint256 => mapping(uint256 => bool)) public voterElectionTokens; // voterId => electionId => hasToken
    mapping(uint256 => uint256[]) public electionTokens; // electionId => tokenIds[]
    
    uint256 public nextTokenId = 1;

    event VoteTokenCreated(
        uint256 indexed tokenId,
        uint256 indexed voterId,
        uint256 indexed electionId,
        string token,
        address orgAddress
    );
    
    event VoteTokenUsed(
        uint256 indexed tokenId,
        uint256 indexed voterId,
        uint256 indexed electionId,
        string token
    );

    modifier onlyAdmin() {
        require(msg.sender == admin, "Only admin can call this");
        _;
    }

    modifier onlyRegisteredOrg(uint256 _orgId) {
        require(orgRegistry.getOrgId(msg.sender) == _orgId, "Not authorized or orgId mismatch");
        _;
    }

    constructor(address _orgRegistryAddress) {
        admin = msg.sender;
        orgRegistry = IOrganizationRegistry(_orgRegistryAddress);
    }

    function createVoteToken(
        uint256 _voterId,
        uint256 _electionId,
        string memory _token,
        uint256 _orgId
    ) public onlyRegisteredOrg(_orgId) returns (uint256) {
        require(_voterId > 0, "Invalid voter ID");
        require(_electionId > 0, "Invalid election ID");
        require(bytes(_token).length > 0, "Token cannot be empty");
        require(!tokenExists[_token], "Token already exists");
        require(!voterElectionTokens[_voterId][_electionId], "Voter already has token for this election");

        uint256 tokenId = nextTokenId++;
        
        voteTokens[tokenId] = VoteToken({
            tokenId: tokenId,
            voterId: _voterId,
            electionId: _electionId,
            token: _token,
            used: false,
            createdAt: block.timestamp,
            usedAt: 0
        });

        tokenExists[_token] = true;
        voterElectionTokens[_voterId][_electionId] = true;
        electionTokens[_electionId].push(tokenId);

        emit VoteTokenCreated(tokenId, _voterId, _electionId, _token, msg.sender);
        
        return tokenId;
    }

    function useVoteToken(
        uint256 _electionId,
        string memory _token
    ) public returns (bool) {
        require(bytes(_token).length > 0, "Token cannot be empty");
        require(tokenExists[_token], "Token does not exist");

        // Find the token by searching through election tokens
        uint256 tokenId = 0;
        for (uint256 i = 0; i < electionTokens[_electionId].length; i++) {
            uint256 id = electionTokens[_electionId][i];
            if (keccak256(bytes(voteTokens[id].token)) == keccak256(bytes(_token))) {
                tokenId = id;
                break;
            }
        }

        require(tokenId > 0, "Token not found for this election");
        require(!voteTokens[tokenId].used, "Token already used");

        voteTokens[tokenId].used = true;
        voteTokens[tokenId].usedAt = block.timestamp;

        emit VoteTokenUsed(tokenId, voteTokens[tokenId].voterId, _electionId, _token);
        
        return true;
    }

    function getVoteToken(uint256 _tokenId) public view returns (VoteToken memory) {
        require(_tokenId > 0 && _tokenId < nextTokenId, "Token does not exist");
        return voteTokens[_tokenId];
    }

    function getVoteTokenByString(uint256 _electionId, string memory _token) public view returns (VoteToken memory) {
        require(bytes(_token).length > 0, "Token cannot be empty");
        
        for (uint256 i = 0; i < electionTokens[_electionId].length; i++) {
            uint256 tokenId = electionTokens[_electionId][i];
            if (keccak256(bytes(voteTokens[tokenId].token)) == keccak256(bytes(_token))) {
                return voteTokens[tokenId];
            }
        }
        
        revert("Token not found for this election");
    }

    function hasVoteToken(uint256 _voterId, uint256 _electionId) public view returns (bool) {
        return voterElectionTokens[_voterId][_electionId];
    }

    function isTokenUsed(uint256 _electionId, string memory _token) public view returns (bool) {
        try this.getVoteTokenByString(_electionId, _token) returns (VoteToken memory token) {
            return token.used;
        } catch {
            return false;
        }
    }

    function getElectionTokens(uint256 _electionId) public view returns (uint256[] memory) {
        return electionTokens[_electionId];
    }

    function getElectionTokenCount(uint256 _electionId) public view returns (uint256) {
        return electionTokens[_electionId].length;
    }

    function getTotalTokenCount() public view returns (uint256) {
        return nextTokenId - 1;
    }
}
