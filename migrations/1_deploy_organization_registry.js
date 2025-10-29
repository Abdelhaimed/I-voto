const OrganizationRegistry = artifacts.require("OrganizationRegistry");

module.exports = async function (deployer, network, accounts) {
  console.log("Deploying OrganizationRegistry...");
  console.log("Network:", network);
  console.log("Accounts:", accounts.length);
  console.log("Deployer account:", accounts[0]);
  
  try {
    // Deploy OrganizationRegistry
    await deployer.deploy(OrganizationRegistry);
    
    const orgRegistry = await OrganizationRegistry.deployed();
    console.log("OrganizationRegistry deployed at:", orgRegistry.address);
    
    // Test basic functionality
    const admin = await orgRegistry.admin();
    console.log("Admin address:", admin);
    
    // Register a test organization
    const testOrgAddress = accounts[1];
    const testOrgId = 1;
    
    console.log("Registering test organization...");
    console.log("Organization address:", testOrgAddress);
    console.log("Organization ID:", testOrgId);
    
    await orgRegistry.registerOrganization(testOrgAddress, testOrgId);
    console.log("Test organization registered successfully!");
    
    // Verify registration
    const retrievedOrgId = await orgRegistry.getOrgId(testOrgAddress);
    console.log("Retrieved organization ID:", retrievedOrgId.toString());
    
  } catch (error) {
    console.error("Deployment failed:", error);
    throw error;
  }
};