#!/usr/bin/env python3
"""
Simple Test Script for SIWE Authentication
==========================================

This script tests the core SIWE functionality step by step.
"""

import requests
import json
from datetime import datetime, timezone, timedelta
from eth_account import Account
from eth_account.messages import encode_defunct

def test_siwe_flow():
    """Test the complete SIWE authentication flow"""
    base_url = "http://127.0.0.1:8000"
    private_key = "0x1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef"
    
    print("🔐 Testing SIWE Authentication Flow")
    print("=" * 50)
    
    # Step 1: Get nonce
    print("1. Getting nonce...")
    try:
        response = requests.get(f"{base_url}/api/siwe/nonce")
        if response.status_code == 200:
            nonce_data = response.json()
            nonce = nonce_data["nonce"]
            print(f"   ✅ Nonce: {nonce[:20]}...")
        else:
            print(f"   ❌ Failed to get nonce: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Error getting nonce: {e}")
        return False
    
    # Step 2: Generate signature
    print("2. Generating SIWE signature...")
    try:
        acct = Account.from_key(private_key)
        
        message = f"""localhost:8000 wants you to sign in with your Ethereum account:
{acct.address}

Sign in with Ethereum to the zk-voto app.

URI: http://localhost:8000
Version: 1
Chain ID: 1
Nonce: {nonce}
Issued At: {datetime.now(timezone.utc).isoformat()}
Expiration Time: {(datetime.now(timezone.utc) + timedelta(minutes=10)).isoformat()}"""
        
        eth_message = encode_defunct(text=message)
        signature = acct.sign_message(eth_message).signature.hex()
        
        siwe_data = {
            "message": message,
            "signature": signature,
            "address": acct.address
        }
        
        print(f"   ✅ Address: {acct.address}")
        print(f"   ✅ Signature: {signature[:20]}...")
    except Exception as e:
        print(f"   ❌ Error generating signature: {e}")
        return False
    
    # Step 3: Verify signature
    print("3. Verifying SIWE signature...")
    try:
        response = requests.post(
            f"{base_url}/api/siwe/verify",
            json=siwe_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            auth_data = response.json()
            access_token = auth_data["access_token"]
            user_info = auth_data["user"]
            
            print(f"   ✅ Access token: {access_token[:30]}...")
            print(f"   ✅ User ID: {user_info['id']}")
            print(f"   ✅ Roles: {user_info['roles']}")
        else:
            print(f"   ❌ Verification failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except Exception as e:
        print(f"   ❌ Error verifying signature: {e}")
        return False
    
    # Step 4: Test authenticated endpoints
    print("4. Testing authenticated endpoints...")
    headers = {"Authorization": f"Bearer {access_token}"}
    
    # Test /api/siwe/me
    try:
        response = requests.get(f"{base_url}/api/siwe/me", headers=headers)
        if response.status_code == 200:
            user_data = response.json()
            print(f"   ✅ Current user: {user_data['eth_address']}")
        else:
            print(f"   ❌ Failed to get user info: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error getting user info: {e}")
    
    # Test database endpoints
    print("5. Testing database endpoints...")
    
    # Test organizations
    try:
        response = requests.get(f"{base_url}/api/organizations", headers=headers)
        if response.status_code == 200:
            orgs = response.json()
            print(f"   ✅ Organizations: {len(orgs)} found")
            if orgs:
                print(f"      - {orgs[0]['name']}")
        else:
            print(f"   ❌ Failed to get organizations: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error getting organizations: {e}")
    
    # Test elections
    try:
        response = requests.get(f"{base_url}/api/elections", headers=headers)
        if response.status_code == 200:
            elections = response.json()
            print(f"   ✅ Elections: {len(elections)} found")
            if elections:
                print(f"      - {elections[0]['title']}")
        else:
            print(f"   ❌ Failed to get elections: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error getting elections: {e}")
    
    # Test persons
    try:
        response = requests.get(f"{base_url}/api/persons", headers=headers)
        if response.status_code == 200:
            persons = response.json()
            print(f"   ✅ Persons: {len(persons)} found")
            if persons:
                print(f"      - {persons[0]['first_name']} {persons[0]['last_name']}")
        else:
            print(f"   ❌ Failed to get persons: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error getting persons: {e}")
    
    print("\n🎉 SIWE Authentication Flow Test Completed!")
    return True

def test_error_scenarios():
    """Test error handling scenarios"""
    base_url = "http://127.0.0.1:8000"
    
    print("\n🚨 Testing Error Scenarios")
    print("=" * 50)
    
    # Test invalid SIWE data
    print("1. Testing invalid SIWE data...")
    try:
        invalid_data = {
            "message": "invalid message",
            "signature": "invalid_signature",
            "address": "0xinvalid"
        }
        
        response = requests.post(
            f"{base_url}/api/siwe/verify",
            json=invalid_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 400:
            print("   ✅ Invalid data properly rejected")
        else:
            print(f"   ❌ Unexpected response: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error testing invalid data: {e}")
    
    # Test unauthorized access
    print("2. Testing unauthorized access...")
    try:
        response = requests.get(f"{base_url}/api/siwe/me")
        if response.status_code == 401 or response.status_code == 403:
            print("   ✅ Unauthorized access properly rejected")
        else:
            print(f"   ❌ Unexpected response: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error testing unauthorized access: {e}")
    
    # Test expired nonce
    print("3. Testing expired nonce...")
    try:
        # Use an old nonce
        old_nonce = "expired_nonce_12345"
        acct = Account.from_key("0x1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef")
        
        message = f"""localhost:8000 wants you to sign in with your Ethereum account:
{acct.address}

Sign in with Ethereum to the zk-voto app.

URI: http://localhost:8000
Version: 1
Chain ID: 1
Nonce: {old_nonce}
Issued At: 2025-01-01T00:00:00+00:00
Expiration Time: 2025-01-01T00:01:00+00:00"""
        
        eth_message = encode_defunct(text=message)
        signature = acct.sign_message(eth_message).signature.hex()
        
        siwe_data = {
            "message": message,
            "signature": signature,
            "address": acct.address
        }
        
        response = requests.post(
            f"{base_url}/api/siwe/verify",
            json=siwe_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 400:
            print("   ✅ Expired nonce properly rejected")
        else:
            print(f"   ❌ Unexpected response: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error testing expired nonce: {e}")

def main():
    """Main function"""
    print("🔐 SIWE Authentication Test Suite")
    print("=" * 60)
    
    # Test basic connectivity
    try:
        response = requests.get("http://127.0.0.1:8000/", timeout=5)
        if response.status_code != 200:
            print("❌ Server is not running or not responding properly")
            return
    except requests.exceptions.RequestException:
        print("❌ Cannot connect to server at http://127.0.0.1:8000")
        print("Please start the server with: docker-compose up -d")
        return
    
    # Run tests
    success = test_siwe_flow()
    test_error_scenarios()
    
    if success:
        print("\n🎉 All core tests passed!")
    else:
        print("\n⚠️  Some tests failed.")

if __name__ == "__main__":
    main()
