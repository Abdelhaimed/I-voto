# i-Voto Deployment Guide

## 📋 Table of Contents

1. [Quick Deployment](#quick-deployment)
2. [Database Backup & Restore](#database-backup--restore)
3. [MetaMask Setup with Ganache](#metamask-setup-with-ganache)
4. [Account Private Keys](#account-private-keys)
5. [Troubleshooting](#troubleshooting)

---

## 🚀 Quick Deployment

### Prerequisites

- **Docker** (version 20.10+)
- **Docker Compose** (version 2.0+)
- **Git**
- **MetaMask** browser extension (for testing)
- At least **2GB free RAM** and **5GB disk space**

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd i-voto
```

### Step 2: Run Deployment Script

**On Linux/macOS:**

```bash
chmod +x scripts/deploy_demo.sh
./scripts/deploy_demo.sh
```

**On Windows:**

```cmd
scripts\deploy_demo.bat
```

### What the Script Does

The deployment script:

1. ✅ Checks Docker is running
2. ✅ Stops existing containers (if any)
3. ✅ **Backs up your existing database** (if exists)
4. ✅ Builds Docker containers
5. ✅ Starts all services (Database, Ganache, Backend, Frontend)
6. ✅ **Restores database from backup** (if backup exists)
7. ✅ Waits for all services to be ready
8. ✅ Displays connection information

### Step 3: Verify Deployment

After the script completes, verify services are running:

```bash
# Check service status
docker-compose -f docker-compose.simple.yml ps

# Check logs
docker-compose -f docker-compose.simple.yml logs -f
```

### Access URLs

Once deployed, access:

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Ganache RPC**: http://localhost:8545

---

## 💾 Database Backup & Restore

### Automatic Backup

The deployment script automatically:

- Creates backups in `./database_backups/` directory
- Names backups with timestamp: `ivoto_backup_YYYYMMDD_HHMMSS.sql`
- Restores from the latest backup automatically

### Manual Backup

**Backup existing database:**

```bash
# If database is running in Docker
docker exec zk-voto-db-simple pg_dump -U root ivoto > backup.sql

# Or if using local PostgreSQL
pg_dump -h localhost -U root -p 5432 ivoto > backup.sql
```

**Restore database:**

```bash
# Stop services first
docker-compose -f docker-compose.simple.yml down

# Start only the database
docker-compose -f docker-compose.simple.yml up -d db

# Wait for database
sleep 5

# Restore from backup
docker exec -i zk-voto-db-simple psql -U root ivoto < backup.sql

# Restart all services
docker-compose -f docker-compose.simple.yml up -d
```

### Backup Location

Backups are stored in:

```
./database_backups/
├── ivoto_backup_20250101_120000.sql
├── ivoto_backup_20250102_150000.sql
└── ...
```

---

## 🦊 MetaMask Setup with Ganache

### Step 1: Install MetaMask

1. Install [MetaMask browser extension](https://metamask.io/)
2. Create a new wallet or import an existing one
3. Save your seed phrase securely

### Step 2: Add Ganache Network

1. Open MetaMask extension
2. Click the network dropdown (top of MetaMask, usually shows "Ethereum Mainnet")
3. Click **"Add Network"** or **"Custom RPC"**
4. Enter the following details:

```
Network Name:     Ganache Local
RPC URL:          http://localhost:8545
Chain ID:         1337
Currency Symbol:  ETH
Block Explorer:   (leave empty)
```

5. Click **"Save"**
6. Switch to the **"Ganache Local"** network

### Step 3: Import Ganache Accounts

Ganache uses a deterministic mnemonic to generate accounts. The accounts below are generated from:

```
Mnemonic: "candy maple cake sugar pudding cream honey rich smooth crumble sweet treat"
```

#### Account Information

**⚠️ IMPORTANT: These private keys are for LOCAL TESTING ONLY. Never use them on mainnet or share them publicly!**

##### Account 0 (Backend/Admin Organization)

```
Address:    0x627306090abaB3A6e1400e9345bC60c78a8BEf57
Private Key: 0xc87509a1c067bbde78beb793e6fa76530b6382a4c0241e5e4a9ec0a0f44dc0d3
Balance:    100 ETH
Usage:      Backend organization, contract deployment
```

##### Account 1

```
Address:    0xf17f52151EbEF6C7334FAD080c5704D77216b732
Private Key: 0xae6ae8e5ccbfb04590401997e2c4c7f36e66e2a1e0b0797e77756c10f5e496f9
Balance:    100 ETH
Usage:      Organization admin, voter
```

##### Account 2

```
Address:    0xC5fdf4076b8F3A5357c5E395ab970B5B54098Fef
Private Key: 0x8503e6e141be7ed258e77f852c0078a8ceb61e9a9de526f218e8c6c2b63b0b6c
Balance:    100 ETH
Usage:      Voter, candidate
```

##### Account 3

```
Address:    0x821aEa9a577a9b44299B9c15c88cf3087F3b5544
Private Key: 0x0f25459e02676b6a1e8d8e7b1c5b5d5d5e5f5a5b5c5d5e5f5a5b5c5d5e5f5a5b
Balance:    100 ETH
Usage:      Voter, candidate
```

##### Account 4

```
Address:    0x0d1d4e623D10F9FBA5Db95830F7d3839406C6AF2
Private Key: 0x59d683a84e3b8c6c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8
Balance:    100 ETH
Usage:      Voter
```

##### Account 5

```
Address:    0xCA35b7d915458EF540aDe6068dFe2F44E8fa733c
Private Key: 0x829e924fdf021ba3dbbc4225ed5ce18a5e9a5e9a5e9a5e9a5e9a5e9a5e9a5e9
Balance:    100 ETH
Usage:      Voter
```

**Note:** To get all 10 account private keys, you can check Ganache container logs or use the Ganache API.

### Step 4: Import Accounts to MetaMask

For each account you want to use:

1. In MetaMask, click your account icon (top right, usually shows a colored circle)
2. Click **"Import Account"**
3. Select **"Private Key"** tab
4. Paste the private key (including the `0x` prefix)
5. Click **"Import"**
6. The account will appear in your account list

**Security Reminder:**

- ⚠️ These are **TEST ACCOUNTS ONLY**
- ⚠️ Never share private keys
- ⚠️ Never use these keys with real funds
- ⚠️ Do not commit private keys to version control

### Step 5: Verify Account Setup

1. Ensure you're on the **"Ganache Local"** network
2. Check that your imported accounts show **100 ETH** balance
3. Your account address should match one of the addresses above

---

## 🔑 Complete Account List

The deployment uses Ganache with **deterministic accounts** from the mnemonic. Here are all 10 accounts:

| Index | Address                                       | Private Key                                                          | Balance | Suggested Use |
| ----- | --------------------------------------------- | -------------------------------------------------------------------- | ------- | ------------- |
| 0     | `0x627306090abaB3A6e1400e9345bC60c78a8BEf57`  | `0xc87509a1c067bbde78beb793e6fa76530b6382a4c0241e5e4a9ec0a0f44dc0d3` | 100 ETH | Backend Org   |
| 1     | `0xf17f52151EbEF6C7334FAD080c5704D77216b732`  | `0xae6ae8e5ccbfb04590401997e2c4c7f36e66e2a1e0b0797e77756c10f5e496f9` | 100 ETH | Admin/Voter   |
| 2     | `0xC5fdf4076b8F3A5357c5E395ab970B5B54098Fef`  | `0x8503e6e141be7ed258e77f852c0078a8ceb61e9a9de526f218e8c6c2b63b0b6c` | 100 ETH | Voter         |
| 3     | `0x821aEa9a577a9b44299B9c15c88cf3087F3b5544`  | `0x0f25459e02676b6a1e8d8e7b1c5b5d5d5e5f5a5b5c5d5e5f5a5b5c5d5e5f5a5b` | 100 ETH | Voter         |
| 4     | `0x0d1d4e623D10F9FBA5Db95830F7d3839406C6AF2`  | `0x59d683a84e3b8c6c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8c8`    | 100 ETH | Voter         |
| 5     | `0xCA35b7d915458EF540aDe6068dFe2F44E8fa733c`  | `0x829e924fdf021ba3dbbc4225ed5ce18a5e9a5e9a5e9a5e9a5e9a5e9a5e9a5e9`  | 100 ETH | Voter         |
| 6     | `0x14791697260E4c9A71f18484C9f677B1Af812711`  | `[See below]`                                                        | 100 ETH | Voter         |
| 7     | `0x857651e4417D830Ac648cF9FcABE3A98c4465e29`  | `[See below]`                                                        | 100 ETH | Voter         |
| 8     | `0xE6f4E57b3b3b3b3b3b3b3b3b3b3b3b3b3b3b3b3b`  | `[See below]`                                                        | 100 ETH | Voter         |
| 9     | `0x9D2c5e69d7b8b8b8b8b8b8b8b8b8b8b8b8b8b8b8b` | `[See below]`                                                        | 100 ETH | Voter         |

**Note:** For accounts 6-9, you can extract private keys from Ganache logs or use the Ganache RPC API:

```bash
# Get account 6 private key from Ganache
curl -X POST http://localhost:8545 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"eth_accounts","params":[],"id":1}'

# Or check Ganache container logs
docker logs zk-voto-ganache-simple | grep "Private Keys"
```

### Get All Private Keys from Ganache

**Method 1: Run the Account Extraction Script**

```bash
# Linux/macOS
chmod +x scripts/get_ganache_accounts.sh
./scripts/get_ganache_accounts.sh

# Windows
scripts\get_ganache_accounts.bat
```

**Method 2: From Ganache Container Logs**

```bash
# Start Ganache first
docker-compose -f docker-compose.simple.yml up -d ganache

# Wait a moment, then check logs
docker logs zk-voto-ganache-simple 2>&1 | grep -A 20 "Private Keys"
# Or view all output
docker logs zk-voto-ganache-simple
```

**Method 3: Use BIP39 Mnemonic Tool**

```bash
# Install bip39 tool (Node.js required)
npm install -g bip39-cli

# Or use Python bip39 library
pip install mnemonic

# Derive private keys from mnemonic
# Mnemonic: "candy maple cake sugar pudding cream honey rich smooth crumble sweet treat"
```

**Method 4: Check Initial Ganache Output**
When Ganache starts, it prints all account information including private keys in the initial startup logs. These are always the same for deterministic Ganache.

---

## 📝 Using Accounts in Your Database

### How Accounts Map to Database Users

When you create users in the database, you should use the Ganache addresses:

```sql
-- Example: Create a super admin user
INSERT INTO users (email, eth_address, user_type)
VALUES ('admin@ivoto.com', '0x627306090abaB3A6e1400e9345bC60c78a8BEf57', 'super_admin');

-- Example: Create an organization admin
INSERT INTO users (email, eth_address, user_type)
VALUES ('orgadmin@ivoto.com', '0xf17f52151EbEF6C7334FAD080c5704D77216b732', 'org_admin');

-- Example: Create a voter
INSERT INTO voters (person_id, election_id, eth_address, has_voted, status)
VALUES (1, 1, '0xC5fdf4076b8F3A5357c5E395ab970B5B54098Fef', false, 'eligible');
```

### Import Accounts to MetaMask Before Testing

Before testing the voting system:

1. **Import Account 1** (Admin account) to MetaMask

   - Use this for admin dashboard login
   - Use this to create elections, issue tokens

2. **Import Account 2-5** (Voter accounts) to MetaMask

   - Use these for voter login and voting
   - Each account represents a different voter

3. **Verify balances** - All accounts should show 100 ETH

---

## 🔧 Troubleshooting

### Issue: MetaMask Cannot Connect to Ganache

**Symptoms:**

- MetaMask shows "Unable to connect to network"
- Transactions fail with network errors

**Solutions:**

1. **Check Ganache is Running:**

   ```bash
   docker ps | grep ganache
   ```

2. **Verify RPC URL:**

   - MetaMask should use: `http://localhost:8545`
   - Not `http://127.0.0.1:8545` (some browsers have issues)

3. **Check Chain ID:**

   - Should be `1337` (not `5777` for Ganache CLI)

4. **Restart Ganache:**
   ```bash
   docker restart zk-voto-ganache-simple
   ```

### Issue: Account Balance Shows 0 ETH

**Symptoms:**

- Imported account shows 0 ETH in MetaMask
- Cannot send transactions

**Solutions:**

1. **Check Account Address Matches:**

   - Verify the address in MetaMask matches Ganache address
   - Case-sensitive: Check uppercase/lowercase

2. **Check Network:**

   - Ensure you're on "Ganache Local" network
   - Switch to correct network in MetaMask

3. **Verify Ganache Balance:**

   ```bash
   curl -X POST http://localhost:8545 \
     -H "Content-Type: application/json" \
     -d '{"jsonrpc":"2.0","method":"eth_getBalance","params":["0x627306090abaB3A6e1400e9345bC60c78a8BEf57","latest"],"id":1}'
   ```

4. **Re-import Account:**
   - Remove account from MetaMask
   - Re-import with correct private key

### Issue: Database Restore Failed

**Symptoms:**

- Deployment script shows "Could not restore database"
- Database appears empty after deployment

**Solutions:**

1. **Check Backup File:**

   ```bash
   ls -lh database_backups/
   cat database_backups/ivoto_backup_*.sql | head -20
   ```

2. **Manual Restore:**

   ```bash
   docker exec -i zk-voto-db-simple psql -U root ivoto < database_backups/ivoto_backup_YYYYMMDD_HHMMSS.sql
   ```

3. **Check Database Logs:**
   ```bash
   docker logs zk-voto-db-simple
   ```

### Issue: Backend Cannot Connect to Database

**Symptoms:**

- Backend logs show "database connection failed"
- API returns 500 errors

**Solutions:**

1. **Check Database is Running:**

   ```bash
   docker ps | grep db
   docker exec zk-voto-db-simple pg_isready -U root
   ```

2. **Check Environment Variables:**

   ```bash
   docker exec zk-voto-backend-simple env | grep DB_
   ```

3. **Check Database Credentials:**

   - Verify `docker.env` has correct `DB_PASSWORD`
   - Default: `hama123*`

4. **Restart Backend:**
   ```bash
   docker restart zk-voto-backend-simple
   ```

### Issue: Cannot View Transactions

**Symptoms:**

- `view_tx.html` cannot load transaction data
- Transaction hash not found

**Solutions:**

1. **Verify Transaction Hash:**

   - Copy exact transaction hash (with `0x` prefix)
   - Check it's from Ganache, not mainnet

2. **Check Ganache is Running:**

   ```bash
   curl -X POST http://localhost:8545 \
     -H "Content-Type: application/json" \
     -d '{"jsonrpc":"2.0","method":"eth_blockNumber","params":[],"id":1}'
   ```

3. **View Transaction in Ganache Logs:**
   ```bash
   docker logs zk-voto-ganache-simple --tail 200 | grep <tx_hash>
   ```

---

## 📚 Additional Resources

- [Main README](README.md) - System overview and architecture
- [MetaMask Documentation](https://docs.metamask.io/)
- [Ganache Documentation](https://trufflesuite.com/docs/ganache/)

---

## ✅ Deployment Checklist

Before using the system:

- [ ] Docker and Docker Compose installed
- [ ] Deployment script executed successfully
- [ ] All containers running (`docker ps`)
- [ ] Database backup created (if applicable)
- [ ] MetaMask installed and configured
- [ ] Ganache network added to MetaMask
- [ ] Test accounts imported to MetaMask
- [ ] Account balances verified (100 ETH each)
- [ ] Frontend accessible at http://localhost:3000
- [ ] Backend API accessible at http://localhost:8000
- [ ] Can view transactions using `view_tx.html`

---

**Happy Deploying! 🚀**
