const OrganizationRegistry = artifacts.require("OrganizationRegistry");
const ElectionRegistry = artifacts.require("ElectionRegistry");

module.exports = async function (deployer, network, accounts) {
  console.log("Deploying ElectionRegistry...");
  console.log("Network:", network);
  console.log("Accounts:", accounts.length);
  
  try {
    // Get the deployed OrganizationRegistry
    const orgRegistry = await OrganizationRegistry.deployed();
    console.log("OrganizationRegistry address:", orgRegistry.address);
    
    // Deploy ElectionRegistry with OrganizationRegistry address
    await deployer.deploy(ElectionRegistry, orgRegistry.address);
    
    const electionRegistry = await ElectionRegistry.deployed();
    console.log("ElectionRegistry deployed at:", electionRegistry.address);
    
    // Test basic functionality
    const connectedOrgRegistry = await electionRegistry.orgRegistry();
    console.log("Connected OrganizationRegistry:", connectedOrgRegistry);
    
    // Register a test election
    const testOrgAddress = accounts[1];
    const testOrgId = 1;
    const electionId = 1;
    const startTime = Math.floor(Date.now() / 1000) + 3600; // 1 hour from now
    const endTime = startTime + 86400; // 24 hours later
    const candidates = [accounts[2], accounts[3], accounts[4]]; // Use accounts 2, 3, 4 as candidates
    
    console.log("Registering test election...");
    console.log("Election ID:", electionId);
    console.log("Start time:", new Date(startTime * 1000));
    console.log("End time:", new Date(endTime * 1000));
    console.log("Candidates:", candidates);
    
    // First, make sure the organization is registered
    const orgId = await orgRegistry.getOrgId(testOrgAddress);
    if (orgId.toString() === "0") {
      console.log("Registering organization first...");
      await orgRegistry.registerOrganization(testOrgAddress, testOrgId);
    }
    
    // Register election (this will be called by the organization address)
    await electionRegistry.registerElection(
      electionId,
      startTime,
      endTime,
      testOrgId,
      candidates,
      { from: testOrgAddress }
    );
    
    console.log("Test election registered successfully!");
    
    // Verify election
    const retrievedCandidates = await electionRegistry.getElectionCandidates(electionId);
    console.log("Retrieved candidates:", retrievedCandidates);
    
  } catch (error) {
    console.error("Deployment failed:", error);
    throw error;
  }
};