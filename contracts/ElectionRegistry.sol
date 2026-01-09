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

    event ElectionUpdated(
        uint256 indexed electionId,
        uint256 newStartTime,
        uint256 newEndTime,
        address[] newCandidates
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

    function updateElection(
        uint256 _electionId,
        uint256 _newStartTime,
        uint256 _newEndTime,
        address[] memory _newCandidates
    ) public {
        require(elections[_electionId].exists, "Election does not exist");
        
        // Get the orgId from the existing election
        uint256 orgId = elections[_electionId].orgId;
        
        // Verify the caller is authorized (same org that registered the election)
        require(orgRegistry.getOrgId(msg.sender) == orgId, "Not authorized to update this election");
        
        // Check if election has already started
        require(block.timestamp < elections[_electionId].startTime, "Election has already started");
        
        // Validate new times
        require(_newStartTime < _newEndTime, "Start time must be before end time");
        require(_newStartTime > block.timestamp, "Start time must be in the future");
        
        // Validate candidates
        require(_newCandidates.length > 0, "At least one candidate required");
        
        // Update election data
        elections[_electionId].startTime = _newStartTime;
        elections[_electionId].endTime = _newEndTime;
        elections[_electionId].candidates = _newCandidates;
        
        emit ElectionUpdated(_electionId, _newStartTime, _newEndTime, _newCandidates);
    }
}

// Truffle will automatically detect and compile this contract. 