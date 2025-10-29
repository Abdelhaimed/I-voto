#!/usr/bin/env python3
"""
Test Vote Counting and Results System
=====================================

This script demonstrates the vote counting and results functionality:
1. Creates test elections and candidates
2. Simulates vote submissions
3. Tests off-chain vote counting
4. Tests on-chain verification
5. Demonstrates result calculation after election deadline
"""

import requests
import json
import time
from datetime import datetime, timezone, timedelta
from eth_account import Account
from eth_account.messages import encode_defunct
from web3 import Web3
import os

class VoteCountingTest:
    def __init__(self):
        self.base_url = "http://127.0.0.1:8000"
        self.ganache_url = "http://127.0.0.1:7545"
        self.w3 = Web3(Web3.HTTPProvider(self.ganache_url))
        
        # Test account for authentication
        self.test_private_key = "0x1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef"
        self.test_account = Account.from_key(self.test_private_key)
        self.auth_address = self.test_account.address
        
        # Ganache addresses for testing
        self.ganache_addresses = [
            "0x627306090abaB3A6e1400e9345bC60c78a8BEf57",
            "0xf17f52151EbEF6C7334FAD080c5704D77216b732", 
            "0xC5fdf4076b8F3A5357c5E395ab970B5B54098Fef",
            "0x821aEa9a577a9b44299B9c15c88cf3087F3b5544",
            "0x0d1d4e623D10F9FBA5Db95830F7d3839406C6AF2"
        ]
        
        self.access_token = None
        self.test_data = {
            "organization": None,
            "election": None,
            "candidates": [],
            "voters": [],
            "votes": []
        }
    
    def get_auth_token(self):
        """Get authentication token using SIWE flow"""
        try:
            # Step 1: Get SIWE message
            response = requests.get(f"{self.base_url}/api/siwe/nonce")
            if response.status_code != 200:
                print(f"Failed to get nonce: {response.text}")
                return False
            
            nonce = response.json()["nonce"]
            
            # Step 2: Create SIWE message
            message = f"""localhost:8000 wants you to sign in with your Ethereum account:
{self.auth_address}

Sign in with Ethereum to the zk-voto app.

URI: http://localhost:8000
Version: 1
Chain ID: 1337
Nonce: {nonce}
Issued At: {datetime.now(timezone.utc).isoformat()}
Expiration Time: {(datetime.now(timezone.utc) + timedelta(minutes=10)).isoformat()}"""
            
            # Step 3: Sign message
            message_hash = encode_defunct(text=message)
            signature = self.test_account.sign_message(message_hash)
            
            # Step 4: Verify signature
            verify_data = {
                "message": message,
                "signature": signature.signature.hex(),
                "address": self.auth_address
            }
            
            response = requests.post(f"{self.base_url}/api/siwe/verify", json=verify_data)
            if response.status_code == 200:
                self.access_token = response.json()["access_token"]
                print(f"✅ Authentication successful")
                return True
            else:
                print(f"❌ Authentication failed: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Authentication error: {e}")
            return False
    
    def get_existing_organization(self):
        """Get existing organization from database"""
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            
            # Get organizations list
            response = requests.get(f"{self.base_url}/api/organizations", headers=headers)
            if response.status_code == 200:
                organizations = response.json()
                if organizations:
                    self.test_data["organization"] = organizations[0]
                    print(f"✅ Using existing organization: {self.test_data['organization']['name']}")
                    return True
                else:
                    print("❌ No organizations found in database")
                    return False
            else:
                print(f"❌ Failed to get organizations: {response.text}")
                return False
        except Exception as e:
            print(f"❌ Error getting organization: {e}")
            return False
    
    def get_existing_election(self):
        """Get existing election from database"""
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            
            # Get elections list
            response = requests.get(f"{self.base_url}/api/elections", headers=headers)
            if response.status_code == 200:
                elections = response.json()
                if elections:
                    self.test_data["election"] = elections[0]
                    print(f"✅ Using existing election: {self.test_data['election']['title']}")
                    return True
                else:
                    print("❌ No elections found in database")
                    return False
            else:
                print(f"❌ Failed to get elections: {response.text}")
                return False
        except Exception as e:
            print(f"❌ Error getting election: {e}")
            return False
    
    def get_existing_candidates(self):
        """Get existing candidates for the election"""
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            election_id = self.test_data["election"]["id"]
            
            # Get candidates for this election
            response = requests.get(f"{self.base_url}/api/elections/{election_id}/candidates", headers=headers)
            if response.status_code == 200:
                candidates = response.json()
                self.test_data["candidates"] = candidates
                print(f"✅ Found {len(candidates)} existing candidates")
                for candidate in candidates:
                    print(f"   - {candidate['name']}")
                return len(candidates) > 0
            else:
                print(f"❌ Failed to get candidates: {response.text}")
                return False
        except Exception as e:
            print(f"❌ Error getting candidates: {e}")
            return False
    
    def get_existing_voters(self):
        """Get existing voters for the election"""
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            election_id = self.test_data["election"]["id"]
            
            # Get voters for this election
            response = requests.get(f"{self.base_url}/api/elections/{election_id}/voters", headers=headers)
            if response.status_code == 200:
                voters = response.json()
                self.test_data["voters"] = voters
                print(f"✅ Found {len(voters)} existing voters")
                for voter in voters:
                    print(f"   - {voter['name']}")
                return len(voters) > 0
            else:
                print(f"❌ Failed to get voters: {response.text}")
                return False
        except Exception as e:
            print(f"❌ Error getting voters: {e}")
            return False
    
    def issue_vote_tokens(self):
        """Issue vote tokens to voters"""
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            election_id = self.test_data["election"]["id"]
            
            for voter in self.test_data["voters"]:
                response = requests.post(
                    f"{self.base_url}/api/vote-tokens/issue",
                    json={"voter_id": voter["id"], "election_id": election_id},
                    headers=headers
                )
                if response.status_code == 201:
                    token_data = response.json()
                    voter["vote_token"] = token_data["token"]
                    print(f"✅ Vote token issued to {voter['name']}")
                else:
                    print(f"❌ Failed to issue token to {voter['name']}: {response.text}")
            
            return True
        except Exception as e:
            print(f"❌ Error issuing vote tokens: {e}")
            return False
    
    def simulate_votes(self):
        """Simulate vote submissions"""
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            election_id = self.test_data["election"]["id"]
            
            # Simulate different voting patterns
            vote_patterns = [
                {"candidate_id": 1, "weight": 1},  # Vote for Alice
                {"candidate_id": 2, "weight": 1},  # Vote for Bob
                {"candidate_id": 1, "weight": 1},  # Vote for Alice again
                {"candidate_id": 3, "weight": 1},  # Vote for Carol
                {"candidate_id": 2, "weight": 1},  # Vote for Bob again
            ]
            
            for i, voter in enumerate(self.test_data["voters"]):
                if "vote_token" in voter:
                    vote_data = {
                        "election_id": election_id,
                        "candidate_id": vote_patterns[i % len(vote_patterns)]["candidate_id"],
                        "vote_weight": vote_patterns[i % len(vote_patterns)]["weight"],
                        "token": voter["vote_token"]
                    }
                    
                    response = requests.post(f"{self.base_url}/api/votes", json=vote_data, headers=headers)
                    if response.status_code == 201:
                        vote_result = response.json()
                        self.test_data["votes"].append(vote_result)
                        print(f"✅ Vote submitted by {voter['name']} for candidate {vote_data['candidate_id']}")
                    else:
                        print(f"❌ Failed to submit vote for {voter['name']}: {response.text}")
            
            return len(self.test_data["votes"]) > 0
        except Exception as e:
            print(f"❌ Error simulating votes: {e}")
            return False
    
    def test_election_status(self):
        """Test election status checking"""
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            election_id = self.test_data["election"]["id"]
            
            response = requests.get(f"{self.base_url}/api/v1/election-results/{election_id}/status", headers=headers)
            if response.status_code == 200:
                status_data = response.json()
                print(f"📊 Election Status:")
                print(f"   - Title: {status_data['election_title']}")
                print(f"   - Finished: {status_data['is_finished']}")
                print(f"   - Results Available: {status_data['results_available']}")
                print(f"   - End Time: {status_data['end_time']}")
                return True
            else:
                print(f"❌ Failed to get election status: {response.text}")
                return False
        except Exception as e:
            print(f"❌ Error checking election status: {e}")
            return False
    
    def test_offchain_results(self):
        """Test off-chain vote counting"""
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            election_id = self.test_data["election"]["id"]
            
            response = requests.get(f"{self.base_url}/api/v1/election-results/{election_id}/results/offchain", headers=headers)
            if response.status_code == 200:
                results = response.json()
                print(f"📊 Off-Chain Results:")
                print(f"   - Total Votes: {results['total_votes']}")
                print(f"   - Total Voters: {results['total_voters']}")
                print(f"   - Results:")
                for result in results['results']:
                    print(f"     * {result['candidate_name']}: {result['votes']} votes ({result['percentage']:.1f}%)")
                return results
            else:
                print(f"❌ Failed to get off-chain results: {response.text}")
                return None
        except Exception as e:
            print(f"❌ Error getting off-chain results: {e}")
            return None
    
    def test_onchain_verification(self):
        """Test on-chain verification"""
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            election_id = self.test_data["election"]["id"]
            
            response = requests.get(f"{self.base_url}/api/v1/election-results/{election_id}/verification", headers=headers)
            if response.status_code == 200:
                verification = response.json()
                print(f"🔗 On-Chain Verification:")
                print(f"   - Verified: {verification['verified']}")
                if verification['verified']:
                    print(f"   - On-Chain Total Votes: {verification['total_onchain_votes']}")
                    print(f"   - On-Chain Total Voters: {verification['total_onchain_voters']}")
                    print(f"   - On-Chain Results:")
                    for result in verification['onchain_results']:
                        print(f"     * Candidate {result['candidate_id']}: {result['votes']} votes")
                else:
                    print(f"   - Error: {verification.get('error', 'Unknown error')}")
                return verification
            else:
                print(f"❌ Failed to get on-chain verification: {response.text}")
                return None
        except Exception as e:
            print(f"❌ Error getting on-chain verification: {e}")
            return None
    
    def test_final_results(self):
        """Test final results with verification"""
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            election_id = self.test_data["election"]["id"]
            
            response = requests.get(f"{self.base_url}/api/v1/election-results/{election_id}/results", headers=headers)
            if response.status_code == 200:
                results = response.json()
                print(f"🏆 Final Election Results:")
                print(f"   - Election: {results['election_title']}")
                print(f"   - Total Votes: {results['total_votes']}")
                print(f"   - Total Voters: {results['total_voters']}")
                print(f"   - Verification Status: {results['verification_status']}")
                print(f"   - Finalized: {results['finalized']}")
                
                if results['winner']:
                    print(f"   - Winner: {results['winner']['candidate_name']} with {results['winner']['votes']} votes")
                
                print(f"   - Detailed Results:")
                for result in results['results']:
                    print(f"     * {result['candidate_name']}: {result['votes']} votes ({result['percentage']:.1f}%)")
                
                return results
            else:
                print(f"❌ Failed to get final results: {response.text}")
                return None
        except Exception as e:
            print(f"❌ Error getting final results: {e}")
            return None
    
    def test_candidate_votes(self):
        """Test individual candidate vote counts"""
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            election_id = self.test_data["election"]["id"]
            
            for candidate in self.test_data["candidates"]:
                response = requests.get(
                    f"{self.base_url}/api/v1/election-results/{election_id}/candidate/{candidate['id']}/votes",
                    headers=headers
                )
                if response.status_code == 200:
                    vote_data = response.json()
                    print(f"📈 {vote_data['candidate_name']}:")
                    print(f"   - Off-chain votes: {vote_data['offchain_votes']}")
                    print(f"   - On-chain votes: {vote_data['onchain_votes']}")
                    print(f"   - Verified: {vote_data['verified']}")
                else:
                    print(f"❌ Failed to get votes for {candidate['name']}: {response.text}")
            
            return True
        except Exception as e:
            print(f"❌ Error getting candidate votes: {e}")
            return False
    
    def run_complete_test(self):
        """Run the complete vote counting test"""
        print("🚀 Starting Vote Counting and Results Test")
        print("=" * 50)
        
        # Step 1: Authentication
        if not self.get_auth_token():
            return False
        
        # Step 2: Get existing test data
        if not self.get_existing_organization():
            return False
        
        if not self.get_existing_election():
            return False
        
        if not self.get_existing_candidates():
            return False
        
        if not self.get_existing_voters():
            return False
        
        # Step 3: Issue vote tokens and simulate votes
        if not self.issue_vote_tokens():
            return False
        
        if not self.simulate_votes():
            return False
        
        print("\n" + "=" * 50)
        print("📊 Testing Vote Counting and Results")
        print("=" * 50)
        
        # Step 4: Test election status
        self.test_election_status()
        
        # Step 5: Test off-chain results
        print("\n🔍 Testing Off-Chain Vote Counting:")
        offchain_results = self.test_offchain_results()
        
        # Step 6: Test on-chain verification
        print("\n🔗 Testing On-Chain Verification:")
        onchain_verification = self.test_onchain_verification()
        
        # Step 7: Test final results
        print("\n🏆 Testing Final Results:")
        final_results = self.test_final_results()
        
        # Step 8: Test individual candidate votes
        print("\n📈 Testing Individual Candidate Votes:")
        self.test_candidate_votes()
        
        print("\n" + "=" * 50)
        print("✅ Vote Counting Test Completed!")
        print("=" * 50)
        
        return True

if __name__ == "__main__":
    test = VoteCountingTest()
    test.run_complete_test()
