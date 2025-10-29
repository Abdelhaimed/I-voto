module.exports = {
  networks: {
    development: {
      host: "127.0.0.1", // Localhost (default: none)
      port: 7545, // Standard Ganache port
      network_id: "*", // Any network (default: none)
      gas: 6721975, // Block gas limit
      gasPrice: 20000000000, // 20 gwei
    },
  },
  compilers: {
    solc: {
      version: "0.8.19", // Use a specific stable version
      settings: {
        optimizer: {
          enabled: true,
          runs: 200
        }
      }
    },
  },
  mocha: {
    timeout: 100000
  }
};
