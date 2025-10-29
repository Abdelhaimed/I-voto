# Ganache Data Seeding Summary

## Overview

Successfully seeded the database with a complete user hierarchy based on Ganache network accounts. The seeding script connects to the running Ganache network, retrieves all available accounts, and creates a realistic organizational structure.

## Ganache Network Details

- **RPC URL**: `http://ganache:8545` (Docker internal network)
- **Total Accounts**: 10 Ethereum addresses
- **Contract Owner**: `0x627306090abab3a6e1400e9345bc60c78a8bef57` (Account #0)

## Created Data Summary

### Database Statistics

- **Users**: 9 total
- **Persons**: 7 total
- **Organizations**: 2 total
- **UserAddresses**: 8 total
- **Candidates**: 2 total
- **Elections**: 2 total

### User Distribution by Type

- **Super Admin**: 1 user
- **Org Admins**: 2 users
- **Voters**: 4 users
- **Candidates**: 2 users

## Detailed Breakdown

### 1. Super Admin

- **Email**: `0x627306090abab3a6e1400e9345bc60c78a8bef57@contract-owner.local`
- **Address**: `0x627306090abab3a6e1400e9345bc60c78a8bef57`
- **Role**: Contract owner with full system access
- **Authentication**: SIWE (no password)

### 2. Organizations

#### Tech University

- **Name**: Tech University
- **Address**: `0xf17f52151ebef6c7334fad080c5704d77216b732`
- **Description**: Leading technology university for blockchain research
- **Users**: 5 total

#### Blockchain Corp

- **Name**: Blockchain Corp
- **Address**: `0xc5fdf4076b8f3a5357c5e395ab970b5b54098fef`
- **Description**: Innovative blockchain solutions company
- **Users**: 2 total

### 3. Tech University Users

#### Organization Admin

- **Name**: Dr. Sarah Johnson
- **Email**: `sarah.johnson@techuni.local`
- **Address**: `0x821aea9a577a9b44299b9c15c88cf3087f3b5544`
- **Role**: Organization Administrator
- **Document ID**: DOC001

#### Candidates

1. **Prof. Michael Chen**

   - **Email**: `michael.chen@techuni.local`
   - **Address**: `0x0d1d4e623d10f9fba5db95830f7d3839406c6af2`
   - **Document ID**: DOC002

2. **Dr. Emily Rodriguez**
   - **Email**: `emily.rodriguez@techuni.local`
   - **Address**: `0x2932b7a2355d6fecc4b5c0b6bd44cc31df247a2e`
   - **Document ID**: DOC003

#### Voters

1. **Alex Thompson**

   - **Email**: `alex.thompson@techuni.local`
   - **Address**: `0x2191ef87e392377ec08e7c08eb105ef5448eced5`
   - **Document ID**: DOC004

2. **Lisa Wang**
   - **Email**: `lisa.wang@techuni.local`
   - **Address**: `0x0f4f2ac550a1b4e2280d04c21cea7ebd822934b5`
   - **Document ID**: DOC005

### 4. Blockchain Corp Users

#### Organization Admin

- **Name**: James Wilson
- **Email**: `james.wilson@blockchain.local`
- **Address**: `0x6330a553fc93768f612722bb8c2ec78ac90b3bbc`
- **Role**: Organization Administrator
- **Document ID**: DOC006

#### Voter

- **Name**: Maria Garcia
- **Email**: `maria.garcia@blockchain.local`
- **Address**: `0x5aeda56215b167893e80b4fe645ba6d5bab767de`
- **Document ID**: DOC007

### 5. Elections Created

#### Student Council Election 2024

- **Organization**: Tech University
- **Start Time**: 1 hour from creation
- **End Time**: 7 days from creation
- **Candidates**: Prof. Michael Chen, Dr. Emily Rodriguez

#### Board of Directors Election

- **Organization**: Blockchain Corp
- **Start Time**: 2 hours from creation
- **End Time**: 14 days from creation
- **Candidates**: None (can be added later)

## Authentication Methods

### SIWE (Sign-In with Ethereum)

- All users can authenticate using their MetaMask wallet
- Addresses are linked to user accounts via `UserAddress` model
- No passwords required for SIWE authentication

### Traditional Login

- Users can also use email/password authentication
- Passwords are hashed using bcrypt
- Compatible with existing authentication system

## Key Features Implemented

1. **Flexible User Management**: Users can have multiple addresses and roles
2. **Organization-Based Structure**: Clear hierarchy with organization admins
3. **Role-Based Access**: Different user types with appropriate permissions
4. **Blockchain Integration**: All users linked to Ganache addresses
5. **Election System**: Ready-to-use elections with candidates
6. **Dual Authentication**: Both SIWE and traditional login supported

## Next Steps

1. **Test Authentication**: Verify both SIWE and traditional login work
2. **Frontend Integration**: Connect the admin panel to this data
3. **Voting Flow**: Test the complete voting process
4. **Role Testing**: Verify different user types have appropriate access
5. **Election Management**: Add more candidates and test election flows

## Files Created/Modified

- `backend/seed_ganache_data.py` - Main seeding script
- Database populated with realistic test data
- All models properly linked and validated

## Usage

To re-run the seeding script:

```bash
docker-compose exec backend python seed_ganache_data.py
```

The script is idempotent and will skip existing data, making it safe to run multiple times.
