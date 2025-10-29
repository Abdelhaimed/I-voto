const AuthorityTokenRegistry = artifacts.require("AuthorityTokenRegistry");
const OrganizationRegistry = artifacts.require("OrganizationRegistry");

module.exports = async function (deployer, network, accounts) {
  // Deploy AuthorityTokenRegistry with OrganizationRegistry address
  // The authority address will be set to the first account initially
  // In production, this should be set to a dedicated authority address
  await deployer.deploy(AuthorityTokenRegistry, OrganizationRegistry.address, accounts[0]);
};
