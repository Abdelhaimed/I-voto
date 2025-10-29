const OrganizationRegistry = artifacts.require("OrganizationRegistry");
const ElectionRegistry = artifacts.require("ElectionRegistry");

module.exports = async function (callback) {
  try {
    console.log("🧪 Testing Deployed Contracts");
    console.log("=" * 50);

    // Get deployed contracts
    const orgRegistry = await OrganizationRegistry.deployed();
    const electionRegistry = await ElectionRegistry.deployed();

    console.log("📋 Contract Addresses:");
    console.log("OrganizationRegistry:", orgRegistry.address);
    console.log("ElectionRegistry:", electionRegistry.address);

    // Test OrganizationRegistry
    console.log("\n🏢 Testing OrganizationRegistry:");
    const admin = await orgRegistry.admin();
    console.log("Admin:", admin);

    // Register a new organization
    const accounts = await web3.eth.getAccounts();
    const newOrgAddress = accounts[5];
    const newOrgId = 2;

    console.log("\nRegistering new organization...");
    console.log("Organization Address:", newOrgAddress);
    console.log("Organization ID:", newOrgId);

    const registerTx = await orgRegistry.registerOrganization(
      newOrgAddress,
      newOrgId
    );
    console.log("Transaction Hash:", registerTx.tx);
    console.log("Gas Used:", registerTx.receipt.gasUsed);

    // Verify registration
    const retrievedOrgId = await orgRegistry.getOrgId(newOrgAddress);
    console.log("Retrieved Organization ID:", retrievedOrgId.toString());

    // Test ElectionRegistry
    console.log("\n🗳️ Testing ElectionRegistry:");
    const connectedOrgRegistry = await electionRegistry.orgRegistry();
    console.log("Connected OrganizationRegistry:", connectedOrgRegistry);

    // Register a new election
    const electionId = 2;
    const startTime = Math.floor(Date.now() / 1000) + 3600; // 1 hour from now
    const endTime = startTime + 86400; // 24 hours later
    const candidates = [accounts[6], accounts[7], accounts[8]]; // Use accounts 6, 7, 8 as candidates

    console.log("\nRegistering new election...");
    console.log("Election ID:", electionId);
    console.log("Start Time:", new Date(startTime * 1000));
    console.log("End Time:", new Date(endTime * 1000));
    console.log("Candidates:", candidates);

    const electionTx = await electionRegistry.registerElection(
      electionId,
      startTime,
      endTime,
      newOrgId,
      candidates,
      { from: newOrgAddress }
    );
    console.log("Transaction Hash:", electionTx.tx);
    console.log("Gas Used:", electionTx.receipt.gasUsed);

    // Verify election
    const retrievedCandidates = await electionRegistry.getElectionCandidates(
      electionId
    );
    console.log("Retrieved Candidates:", retrievedCandidates);

    // Test querying existing election
    console.log("\n🔍 Querying existing election (ID: 1):");
    const existingCandidates = await electionRegistry.getElectionCandidates(1);
    console.log("Existing Election Candidates:", existingCandidates);

    console.log("\n✅ All contract tests completed successfully!");
  } catch (error) {
    console.error("❌ Test failed:", error);
  }

  callback();
};

