#!/usr/bin/env python3
"""
Test script to issue vote tokens to voters.
Run this from the backend directory after the server is running.
"""

import requests
import json
import sys

BASE_URL = "http://localhost:8000"

def get_auth_token():
    """Get authentication token - you need to replace this with actual login"""
    # TODO: Replace with actual SIWE authentication flow
    # For now, you'll need to manually get a token from the admin interface
    print("⚠️  You need to provide a valid JWT token.")
    print("Get it from the admin panel after logging in with MetaMask.")
    return input("Enter JWT token: ").strip()

def issue_tokens_to_all_voters(election_id, token):
    """Issue tokens to all voters for an election"""
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    print(f"\n📝 Issuing tokens to all voters for election {election_id}...")
    
    response = requests.post(
        f"{BASE_URL}/api/vote-tokens/elections/{election_id}/issue-all",
        headers=headers
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Issued {result['tokens_issued']} tokens to {result['tokens_issued']} voters")
        print(f"\nTokens issued:")
        for token_info in result['tokens']:
            print(f"  - {token_info['person_name']}: {token_info['token'][:30]}...")
        
        if result.get('errors'):
            print(f"\n⚠️  Errors ({len(result['errors'])}):")
            for error in result['errors']:
                print(f"  - {error['person_name']}: {error['error']}")
        
        return result
    else:
        print(f"❌ Error: {response.status_code}")
        print(response.text)
        return None

def issue_token_to_voter(election_id, voter_id, token):
    """Issue token to a specific voter"""
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    print(f"\n📝 Issuing token to voter {voter_id} for election {election_id}...")
    
    response = requests.post(
        f"{BASE_URL}/api/vote-tokens/elections/{election_id}/voters/{voter_id}/issue",
        headers=headers
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Token issued to {result['person_name']}")
        print(f"   Token: {result['token'][:30]}...")
        return result
    else:
        print(f"❌ Error: {response.status_code}")
        print(response.text)
        return None

def verify_token(election_id, vote_token, auth_token):
    """Verify a vote token"""
    headers = {
        "Authorization": f"Bearer {auth_token}",
        "Content-Type": "application/json"
    }
    
    print(f"\n🔍 Verifying token for election {election_id}...")
    
    data = {
        "election_id": election_id,
        "token": vote_token
    }
    
    response = requests.post(
        f"{BASE_URL}/api/vote-tokens/verify",
        headers=headers,
        json=data
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Token is valid")
        print(f"   Voter ID: {result['voter_id']}")
        print(f"   Used: {result['used']}")
        return result
    else:
        print(f"❌ Error: {response.status_code}")
        print(response.text)
        return None

def main():
    """Main test flow"""
    print("🔐 Vote Token Issuance Test")
    print("=" * 50)
    
    # Get auth token
    auth_token = get_auth_token()
    if not auth_token:
        print("❌ No token provided")
        sys.exit(1)
    
    # Get election ID
    election_id = input("\nEnter election ID: ").strip()
    if not election_id:
        print("❌ No election ID provided")
        sys.exit(1)
    
    try:
        election_id = int(election_id)
    except ValueError:
        print("❌ Invalid election ID")
        sys.exit(1)
    
    # Get voter ID (optional)
    voter_id_input = input("Enter voter ID (or press Enter to issue to all voters): ").strip()
    
    if voter_id_input:
        try:
            voter_id = int(voter_id_input)
            result = issue_token_to_voter(election_id, voter_id, auth_token)
        except ValueError:
            print("❌ Invalid voter ID")
            sys.exit(1)
    else:
        # Issue tokens to all voters
        result = issue_tokens_to_all_voters(election_id, auth_token)
        
        # If tokens were issued, ask if user wants to verify one
        if result and result.get('tokens'):
            verify_input = input(f"\nDo you want to verify a token? (y/n): ").strip().lower()
            if verify_input == 'y' and result['tokens']:
                test_token = result['tokens'][0]['token']
                verify_token(election_id, test_token, auth_token)
    
    print("\n✅ Test completed")

if __name__ == "__main__":
    main()

