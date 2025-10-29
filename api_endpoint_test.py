#!/usr/bin/env python3
"""
API Endpoint Discovery and Test
===============================

This script discovers and tests all available API endpoints.
"""

import requests
import json
from datetime import datetime, timezone, timedelta
from eth_account import Account
from eth_account.messages import encode_defunct

def get_auth_token():
    """Get authentication token for testing"""
    base_url = "http://127.0.0.1:8000"
    private_key = "0x1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef"
    
    # Get nonce
    response = requests.get(f"{base_url}/api/siwe/nonce")
    if response.status_code != 200:
        return None
    
    nonce = response.json()["nonce"]
    
    # Generate signature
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
    
    # Verify signature
    response = requests.post(
        f"{base_url}/api/siwe/verify",
        json=siwe_data,
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 200:
        return response.json()["access_token"]
    
    return None

def test_endpoint(method, url, headers=None, data=None, description=""):
    """Test a single endpoint"""
    try:
        if method.upper() == "GET":
            response = requests.get(url, headers=headers)
        elif method.upper() == "POST":
            response = requests.post(url, json=data, headers=headers)
        elif method.upper() == "PUT":
            response = requests.put(url, json=data, headers=headers)
        elif method.upper() == "DELETE":
            response = requests.delete(url, headers=headers)
        else:
            return False, f"Unsupported method: {method}"
        
        status = "✅" if 200 <= response.status_code < 300 else "❌"
        print(f"{status} {method} {url} - {response.status_code}")
        if description:
            print(f"   {description}")
        
        if response.headers.get('content-type', '').startswith('application/json'):
            try:
                json_data = response.json()
                if isinstance(json_data, list):
                    print(f"   Response: {len(json_data)} items")
                    if json_data and len(json_data) > 0:
                        print(f"   Sample: {json_data[0]}")
                else:
                    print(f"   Response: {json_data}")
            except:
                print(f"   Response: {response.text[:100]}...")
        else:
            print(f"   Response: {response.text[:100]}...")
        
        return True, response.status_code
    except Exception as e:
        print(f"❌ {method} {url} - Error: {e}")
        return False, str(e)

def discover_endpoints():
    """Discover and test all available endpoints"""
    print("🔍 API Endpoint Discovery and Testing")
    print("=" * 60)
    
    # Get authentication token
    print("Getting authentication token...")
    token = get_auth_token()
    if not token:
        print("❌ Failed to get authentication token")
        return
    
    print(f"✅ Authentication token obtained")
    headers = {"Authorization": f"Bearer {token}"}
    
    base_url = "http://127.0.0.1:8000"
    
    # Define endpoints to test
    endpoints = [
        # Public endpoints
        ("GET", f"{base_url}/", None, None, "Health check"),
        ("GET", f"{base_url}/api/siwe/nonce", None, None, "Get SIWE nonce"),
        
        # SIWE endpoints
        ("GET", f"{base_url}/api/siwe/me", headers, None, "Get current user info"),
        ("POST", f"{base_url}/api/siwe/refresh", headers, {"token": token}, "Refresh token"),
        ("POST", f"{base_url}/api/siwe/logout", headers, {"token": token}, "Logout"),
        
        # Organization endpoints
        ("GET", f"{base_url}/api/organizations", headers, None, "Get organizations"),
        ("POST", f"{base_url}/api/organizations", headers, {
            "name": "Test Org",
            "description": "Test organization",
            "org_address": "0x1234567890123456789012345678901234567890"
        }, "Create organization"),
        
        # Person endpoints
        ("GET", f"{base_url}/api/persons", headers, None, "Get persons"),
        ("POST", f"{base_url}/api/persons", headers, {
            "first_name": "Test",
            "last_name": "User",
            "email": "test@example.com",
            "document_id": "TEST123",
            "organization_id": 1
        }, "Create person"),
        
        # Election endpoints
        ("GET", f"{base_url}/api/elections", headers, None, "Get elections"),
        ("POST", f"{base_url}/api/elections", headers, {
            "title": "Test Election",
            "description": "Test election description",
            "organization_id": 1,
            "end_time": (datetime.now(timezone.utc) + timedelta(days=7)).isoformat()
        }, "Create election"),
        
        # Candidate endpoints
        ("GET", f"{base_url}/api/candidates", headers, None, "Get candidates"),
        ("POST", f"{base_url}/api/candidates", headers, {
            "person_id": 1,
            "election_id": 1,
            "onchain_address": "0x1234567890123456789012345678901234567890"
        }, "Create candidate"),
        
        # Voter endpoints
        ("GET", f"{base_url}/api/voters", headers, None, "Get voters"),
        ("POST", f"{base_url}/api/voters", headers, {
            "person_id": 1,
            "election_id": 1,
            "eth_address": "0x1234567890123456789012345678901234567890"
        }, "Create voter"),
        
        # Vote token endpoints
        ("GET", f"{base_url}/api/vote-tokens", headers, None, "Get vote tokens"),
        ("POST", f"{base_url}/api/vote-tokens/issue", headers, {
            "election_id": 1,
            "voter_id": 1
        }, "Issue vote token"),
        
        # Authority token endpoints
        ("GET", f"{base_url}/api/authority-tokens", headers, None, "Get authority tokens"),
        ("POST", f"{base_url}/api/authority-tokens/create", headers, {
            "voter_address": "0x1234567890123456789012345678901234567890",
            "election_id": 1
        }, "Create authority token"),
        
        # Protected vote endpoints
        ("GET", f"{base_url}/api/protected-votes/eligibility/1", headers, None, "Check eligibility"),
        ("POST", f"{base_url}/api/protected-votes/submit", headers, {
            "election_id": 1,
            "candidate_ids": [1],
            "candidate_votes": [1]
        }, "Submit vote"),
    ]
    
    print(f"\nTesting {len(endpoints)} endpoints...")
    print("-" * 60)
    
    results = []
    for method, url, header, data, description in endpoints:
        success, result = test_endpoint(method, url, header, data, description)
        results.append((method, url, success, result))
        print()
    
    # Summary
    print("📊 SUMMARY")
    print("=" * 60)
    successful = sum(1 for _, _, success, _ in results if success)
    total = len(results)
    
    print(f"Total endpoints tested: {total}")
    print(f"Successful: {successful}")
    print(f"Failed: {total - successful}")
    print(f"Success rate: {(successful/total)*100:.1f}%")
    
    print("\n❌ FAILED ENDPOINTS:")
    for method, url, success, result in results:
        if not success:
            print(f"  {method} {url} - {result}")
    
    return results

def test_specific_functionality():
    """Test specific functionality that should work"""
    print("\n🎯 Testing Specific Functionality")
    print("=" * 60)
    
    token = get_auth_token()
    if not token:
        print("❌ No authentication token available")
        return
    
    headers = {"Authorization": f"Bearer {token}"}
    base_url = "http://127.0.0.1:8000"
    
    # Test database queries directly
    print("1. Testing database connectivity through API...")
    
    # Try to get organizations with different approaches
    endpoints_to_try = [
        f"{base_url}/api/organizations",
        f"{base_url}/api/organizations/",
        f"{base_url}/organizations",
        f"{base_url}/api/system/organizations",
    ]
    
    for endpoint in endpoints_to_try:
        try:
            response = requests.get(endpoint, headers=headers)
            print(f"   {endpoint}: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"      Found {len(data) if isinstance(data, list) else 'data'}")
        except Exception as e:
            print(f"   {endpoint}: Error - {e}")
    
    # Test OpenAPI/Swagger documentation
    print("\n2. Testing API documentation...")
    try:
        response = requests.get(f"{base_url}/docs")
        print(f"   /docs: {response.status_code}")
        if response.status_code == 200:
            print("   ✅ Swagger UI available")
    except Exception as e:
        print(f"   /docs: Error - {e}")
    
    try:
        response = requests.get(f"{base_url}/openapi.json")
        print(f"   /openapi.json: {response.status_code}")
        if response.status_code == 200:
            openapi_data = response.json()
            paths = openapi_data.get("paths", {})
            print(f"   ✅ OpenAPI spec available with {len(paths)} paths")
    except Exception as e:
        print(f"   /openapi.json: Error - {e}")

def main():
    """Main function"""
    print("🔍 Comprehensive API Testing Suite")
    print("=" * 80)
    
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
    discover_endpoints()
    test_specific_functionality()

if __name__ == "__main__":
    main()
