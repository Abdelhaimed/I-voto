const VoteSubmission = artifacts.require("VoteSubmission");
const OrganizationRegistry = artifacts.require("OrganizationRegistry");
const VoterRegistry = artifacts.require("VoterRegistry");

module.exports = async function (deployer, network, accounts) {
  // Deploy VoteSubmission with OrganizationRegistry and VoterRegistry addresses
  await deployer.deploy(VoteSubmission, OrganizationRegistry.address, VoterRegistry.address);
};
