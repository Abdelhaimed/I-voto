const VoterRegistry = artifacts.require("VoterRegistry");
const OrganizationRegistry = artifacts.require("OrganizationRegistry");

module.exports = async function (deployer) {
  // Deploy VoterRegistry with OrganizationRegistry address
  await deployer.deploy(VoterRegistry, OrganizationRegistry.address);
};

