#!/usr/bin/env python3
"""
SIWE Signature Generator for Testing
====================================

This script generates a SIWE (Sign-In With Ethereum) message and signature
for testing the authentication system via Swagger UI.

Usage:
1. Get a nonce from GET /api/siwe/nonce
2. Run this script with the nonce
3. Use the generated message and signature in POST /api/siwe/verify
"""

from eth_account import Account
from eth_account.messages import encode_defunct
import os
import json
from datetime import datetime, timedelta, timezone

def generate_siwe_signature(nonce: str, private_key: str = None):
    """
    Generate a SIWE message and signature for testing.
    
    Args:
        nonce: The nonce obtained from /auth/nonce endpoint
        private_key: Private key for signing (defaults to TEST_KEY env var)
    
    Returns:
        dict: Contains message, signature, and address
    """
    
    # Use provided private key or get from environment
    if private_key is None:
        private_key = os.getenv("TEST_KEY", "0x1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef")
    
    # Create account from private key
    acct = Account.from_key(private_key)
    
    # SIWE message components
    domain = "localhost:8000"
    uri = "http://localhost:8000"
    version = "1"
    chain_id = "1337"  # Ganache (matches SIWE service default)
    issued_at = datetime.now(timezone.utc).isoformat()
    expiration_time = (datetime.now(timezone.utc) + timedelta(minutes=10)).isoformat()
    
    # Construct SIWE message
    message = f"""{domain} wants you to sign in with your Ethereum account:
{acct.address}

Sign in with Ethereum to the zk-voto app.

URI: {uri}
Version: {version}
Chain ID: {chain_id}
Nonce: {nonce}
Issued At: {issued_at}
Expiration Time: {expiration_time}"""
    
    # Sign the message
    eth_message = encode_defunct(text=message)
    signature = acct.sign_message(eth_message).signature.hex()
    
    return {
        "message": message,
        "signature": signature,
        "address": acct.address,
        "private_key": private_key
    }

def main():
    """Main function for command-line usage."""
    import sys
    
    # Get nonce from command line or prompt user
    if len(sys.argv) > 1:
        nonce = sys.argv[1]
    else:
        nonce = input("Enter nonce from /auth/nonce: ").strip()
    
    if not nonce:
        print("Error: Nonce is required")
        sys.exit(1)
    
    # Generate signature
    try:
        result = generate_siwe_signature(nonce)
        
        print("=" * 60)
        print("SIWE SIGNATURE GENERATED")
        print("=" * 60)
        print(f"Address: {result['address']}")
        print(f"Nonce: {nonce}")
        print()
        print("Message:")
        print("-" * 40)
        print(result['message'])
        print("-" * 40)
        print()
        print("Signature:")
        print(result['signature'])
        print()
        print("=" * 60)
        print("SWAGGER REQUEST BODY")
        print("=" * 60)
        print(json.dumps({
            "message": result['message'],
            "signature": result['signature'],
            "address": result['address']
        }, indent=2))
        print("=" * 60)
        
    except Exception as e:
        print(f"Error generating signature: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
