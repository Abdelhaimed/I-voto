#!/usr/bin/env python3
"""
Environment Setup Script
========================

This script creates the .env file for the backend with the deployed contract addresses.
"""

import os

def create_env_file():
    """Create the .env file with contract addresses."""
    
    env_content = """# Database Configuration
DATABASE_URL=postgresql://user:password@localhost:5432/zk_voto

# JWT Configuration
JWT_SECRET_KEY=your-super-secret-jwt-key-change-in-production
JWT_EXPIRE_MINUTES=30

# SIWE Configuration
SIWE_DOMAIN=localhost:8000
SIWE_URI=http://localhost:8000
SIWE_STATEMENT=Sign in with Ethereum to the zk-voto app.
SIWE_CHAIN_ID=5777

# Blockchain Configuration (Ganache)
RPC_URL=http://127.0.0.1:7545
PRIVATE_KEY=0x1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef

# Contract Addresses (Deployed on Ganache)
ORGANIZATION_REGISTRY_ADDRESS=0x33999299B774eFa6a8f0F36D426c533A1F2a2635
ELECTION_REGISTRY_ADDRESS=0x8a04323EC6EC894bE5e058492577F544C432C02E
VOTER_REGISTRY_ADDRESS=0x5174328e7F28177abcd34Fe45CfA3DDa50c0AD7E
AUTHORITY_TOKEN_REGISTRY_ADDRESS=0xB0697ea89eE62487eDdE6322f5dAaE2eFCF3C709
VOTE_SUBMISSION_ADDRESS=0xE73bAdAe1Fd53AFdaFf3Fb204Dc754e9e5Af8BBe

# Authority Configuration
AUTHORITY_PRIVATE_KEY=0x1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef

# Test Configuration
TEST_KEY=0x1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef
"""
    
    # Create backend directory if it doesn't exist
    os.makedirs("backend", exist_ok=True)
    
    # Write .env file
    with open("backend/.env", "w") as f:
        f.write(env_content)
    
    print("✅ Environment file created: backend/.env")
    print("📋 Contract addresses configured for Ganache deployment")

if __name__ == "__main__":
    create_env_file()
