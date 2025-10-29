// SPDX-License-Identifier: MIT
pragma solidity 0.8.19;

interface IOrganizationRegistry {
    function getOrgId(address _orgAddress) external view returns (uint256);
}

contract ElectionRegistry {
    struct Election {
        uint256 electionId;
        uint256 startTime;
        uint256 endTime;
        uint256 orgId;
        address[] candidates;
        bool exists;
    }

    IOrganizationRegistry public orgRegistry;
    mapping(uint256 => Election) public elections;

    event ElectionRegistered(
        uint256 indexed electionId,
        uint256 startTime,
        uint256 endTime,
        uint256 orgId,
        address[] candidates
    );

    constructor(address _orgRegistryAddress) {
        orgRegistry = IOrganizationRegistry(_orgRegistryAddress);
    }

    modifier onlyRegisteredOrg(uint256 _orgId) {
        require(orgRegistry.getOrgId(msg.sender) == _orgId, "Not authorized or orgId mismatch");
        _;
    }

    function registerElection(
        uint256 _electionId,
        uint256 _startTime,
        uint256 _endTime,
        uint256 _orgId,
        address[] memory _candidates
    ) public onlyRegisteredOrg(_orgId) {
        require(!elections[_electionId].exists, "Election already exists");
        require(_startTime < _endTime, "Start time must be before end time");
        require(_candidates.length > 0, "At least one candidate required");

        elections[_electionId] = Election({
            electionId: _electionId,
            startTime: _startTime,
            endTime: _endTime,
            orgId: _orgId,
            candidates: _candidates,
            exists: true
        });

        emit ElectionRegistered(_electionId, _startTime, _endTime, _orgId, _candidates);
    }

    function getElectionCandidates(uint256 _electionId) public view returns (address[] memory) {
        require(elections[_electionId].exists, "Election does not exist");
        return elections[_electionId].candidates;
    }
}

// Truffle will automatically detect and compile this contract. 