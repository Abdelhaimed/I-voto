// SPDX-License-Identifier: MIT
pragma solidity 0.8.19;

contract OrganizationRegistry {
    address public admin;
    mapping(address => uint256) public orgs;

    event OrganizationRegistered(address indexed orgAddress, uint256 orgId);

    modifier onlyAdmin() {
        require(msg.sender == admin, "Only admin can call this");
        _;
    }

    constructor() {
        admin = msg.sender;
    }

    function registerOrganization(address _orgAddress, uint256 _orgId) public onlyAdmin {
        require(_orgAddress != address(0), "Invalid address");
        require(orgs[_orgAddress] == 0, "Org already registered");
        orgs[_orgAddress] = _orgId;
        emit OrganizationRegistered(_orgAddress, _orgId);
    }

    function getOrgId(address _orgAddress) public view returns (uint256) {
        return orgs[_orgAddress];
    }
}

// Truffle will automatically detect and compile this contract. 