# Ganache UI and MetaMask Setup Guide

This guide will help you set up Ganache UI and MetaMask for testing the zk-voto election system with real blockchain interactions.

## 🚀 Prerequisites

- [Ganache UI](https://trufflesuite.com/ganache/) installed
- [MetaMask](https://metamask.io/) browser extension installed
- Python 3.12+ with required dependencies

## 📋 Step 1: Install Ganache UI

1. Download Ganache UI from [https://trufflesuite.com/ganache/](https://trufflesuite.com/ganache/)
2. Install and launch Ganache UI
3. Create a new workspace:
   - Click "New Workspace"
   - Name it "Election Testing"
   - Configure network settings:
     - Hostname: `127.0.0.1`
     - Port: `7545`
     - Network ID: `5777`
   - Click "Create Workspace"

## 🦊 Step 2: Configure MetaMask

1. Open MetaMask browser extension
2. Click on the network dropdown (top of MetaMask)
3. Select "Add Network" or "Custom RPC"
4. Enter the following details:
   - **Network Name**: `Ganache UI`
   - **RPC URL**: `http://localhost:7545`
   - **Chain ID**: `5777`
   - **Currency Symbol**: `ETH`
   - **Block Explorer URL**: (leave empty)
5. Click "Save"
6. Switch to the new "Ganache UI" network

## 🔑 Step 3: Import Ganache Accounts to MetaMask

1. In Ganache UI, click on the key icon next to any account
2. Copy the private key
3. In MetaMask, click on the account icon (top right)
4. Select "Import Account"
5. Paste the private key and click "Import"
6. Repeat for other accounts you want to use

## 🧪 Step 4: Run the Test

```bash
# Navigate to the backend directory
cd backend

# Run the Ganache UI and MetaMask test
python tests/run_ganache_metamask_test.py
```

## 📊 What the Test Does

The test will:

1. **Check Ganache UI Connection**

   - Verify Ganache UI is running
   - Display network information
   - Show all available accounts with balances

2. **Test Simple Transactions**

   - Simulate transactions between accounts
   - Calculate gas costs
   - Display transaction details

3. **Simulate Election Creation**

   - Create organization data
   - Set up election with candidate addresses
   - Simulate blockchain registration
   - Generate transaction receipts

4. **Provide MetaMask Integration Guide**
   - Step-by-step setup instructions
   - Account import process
   - Usage tips

## 🔧 Configuration

### Environment Variables

Set these environment variables for your application:

```bash
export GANACHE_URL="http://localhost:7545"
export NETWORK_ID="5777"
export CHAIN_ID="5777"
```

### Update Your Application

In your application code, use the Ganache UI URL:

```python
# In your Web3 configuration
web3 = Web3(Web3.HTTPProvider("http://localhost:7545"))
```

## 📋 Test Accounts

Ganache UI provides 10 test accounts by default:

| Account | Address | Balance | Usage                |
| ------- | ------- | ------- | -------------------- |
| 0       | `0x...` | 100 ETH | Organization address |
| 1       | `0x...` | 100 ETH | Candidate 1          |
| 2       | `0x...` | 100 ETH | Candidate 2          |
| 3       | `0x...` | 100 ETH | Candidate 3          |
| 4       | `0x...` | 100 ETH | Voter 1              |
| ...     | ...     | ...     | ...                  |

## 🗳️ Election Testing Flow

1. **Create Organization**

   - Use Account 0 as organization address
   - Set up organization in your database

2. **Create Election**

   - Use Accounts 1-3 as candidate addresses
   - Set election parameters (start/end time, etc.)

3. **Register on Blockchain**

   - Deploy election contract
   - Register election with candidate addresses
   - Capture transaction receipt

4. **Verify Election**
   - Check election is registered
   - Verify candidate addresses
   - Confirm transaction success

## 🔍 Monitoring Transactions

### In Ganache UI:

- View all transactions in real-time
- See gas usage and costs
- Monitor account balances
- Debug failed transactions
- View contract events and logs

### In MetaMask:

- See transaction history
- Monitor account balances
- Sign transactions
- View transaction details

## 🐛 Troubleshooting

### Common Issues:

1. **"Could not connect to Ganache UI"**

   - Make sure Ganache UI is running
   - Check the port (should be 7545)
   - Verify the URL is correct

2. **"MetaMask not connected"**

   - Make sure MetaMask is installed
   - Check you're on the correct network
   - Verify the network configuration

3. **"Transaction failed"**

   - Check account balances
   - Verify gas limits
   - Check transaction parameters

4. **"Account not found"**
   - Make sure accounts are imported to MetaMask
   - Check account addresses are correct
   - Verify private keys are correct

### Debug Steps:

1. Check Ganache UI logs
2. Verify MetaMask network settings
3. Check account balances
4. Review transaction parameters
5. Check gas limits and prices

## 📚 Additional Resources

- [Ganache UI Documentation](https://trufflesuite.com/docs/ganache/)
- [MetaMask Documentation](https://docs.metamask.io/)
- [Web3.py Documentation](https://web3py.readthedocs.io/)
- [Ethereum Development Guide](https://ethereum.org/en/developers/)

## 🎯 Next Steps

After setting up Ganache UI and MetaMask:

1. Run the test script to verify everything works
2. Integrate with your application
3. Test real transactions
4. Deploy smart contracts
5. Test the complete voting flow

## 📞 Support

If you encounter issues:

1. Check the log files for detailed error messages
2. Verify all prerequisites are installed
3. Check network connectivity
4. Review the troubleshooting section
5. Check the official documentation

---

**Happy Testing! 🚀**

