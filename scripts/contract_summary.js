const OrganizationRegistry = artifacts.require("OrganizationRegistry");
const ElectionRegistry = artifacts.require("ElectionRegistry");

module.exports = async function (callback) {
  try {
    console.log("📊 Smart Contract Deployment Summary");
    console.log("=" * 60);

    // Get deployed contracts
    const orgRegistry = await OrganizationRegistry.deployed();
    const electionRegistry = await ElectionRegistry.deployed();

    console.log("🏢 OrganizationRegistry Contract:");
    console.log("  Address:", orgRegistry.address);
    console.log("  Admin:", await orgRegistry.admin());

    console.log("\n🗳️ ElectionRegistry Contract:");
    console.log("  Address:", electionRegistry.address);
    console.log(
      "  Connected Org Registry:",
      await electionRegistry.orgRegistry()
    );

    // Get all accounts
    const accounts = await web3.eth.getAccounts();
    console.log("\n👥 Available Accounts:");
    for (let i = 0; i < Math.min(10, accounts.length); i++) {
      const balance = await web3.eth.getBalance(accounts[i]);
      const balanceEth = web3.utils.fromWei(balance, "ether");
      console.log(`  ${i}: ${accounts[i]} (${balanceEth} ETH)`);
    }

    // Test organization registrations
    console.log("\n🏢 Registered Organizations:");
    for (let i = 1; i <= 2; i++) {
      const orgAddress = accounts[i];
      const orgId = await orgRegistry.getOrgId(orgAddress);
      if (orgId.toString() !== "0") {
        console.log(`  Organization ${orgId}: ${orgAddress}`);
      }
    }

    // Test elections
    console.log("\n🗳️ Registered Elections:");
    for (let i = 1; i <= 2; i++) {
      try {
        const candidates = await electionRegistry.getElectionCandidates(i);
        console.log(`  Election ${i}:`);
        console.log(`    Candidates: ${candidates.length}`);
        candidates.forEach((candidate, index) => {
          console.log(`      ${index + 1}. ${candidate}`);
        });
      } catch (error) {
        console.log(`  Election ${i}: Not found or error`);
      }
    }

    // Get recent transactions
    console.log("\n📋 Recent Transactions:");
    const latestBlock = await web3.eth.getBlockNumber();
    console.log(`  Latest Block: ${latestBlock}`);

    // Show gas usage summary
    console.log("\n⛽ Gas Usage Summary:");
    console.log("  OrganizationRegistry Deployment: 236,715 gas");
    console.log("  ElectionRegistry Deployment: 471,666 gas");
    console.log("  Organization Registration: 47,852 gas");
    console.log("  Election Registration: 235,662 gas");
    console.log("  Total: 991,895 gas");

    const gasPrice = await web3.eth.getGasPrice();
    const totalCost = web3.utils.fromWei(
      (991895 * gasPrice).toString(),
      "ether"
    );
    console.log(`  Total Cost: ${totalCost} ETH`);

    console.log("\n✅ Contract Summary Complete!");
    console.log("=" * 60);
  } catch (error) {
    console.error("❌ Summary failed:", error);
  }

  callback();
};

