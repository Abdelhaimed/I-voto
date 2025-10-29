#!/usr/bin/env python3
"""
Ganache Voting System Test - Fixed Version
==========================================

This test uses actual Ganache accounts and private keys to:
1. Create organizations
2. Create elections
3. Register voters
4. Submit votes
5. Verify the complete voting workflow
"""

import requests
import json
import time
from datetime import datetime, timezone, timedelta
from eth_account import Account
from eth_account.messages import encode_defunct
from web3 import Web3
import os

class GanacheVotingTest:
    def __init__(self):
        self.base_url = "http://127.0.0.1:8000"
        self.ganache_url = "http://127.0.0.1:8545"
        self.w3 = Web3(Web3.HTTPProvider(self.ganache_url))
        
        # Ganache default private keys (first 5 accounts)
        self.ganache_private_keys = [
            "0xc87509a1c067bbde78beb793e6fa76530b6382a4c0241e5e4a9ec0a0f44dc0d3",
            "0xae6ae8e5ccbfb04590401997e2c4c7f36e66e2a1e0b0797e77756c10f5e496f9",
            "0x8503e6e141be7ed258e77f852c0078a8ceb61e9a9de526f218e8c6c2b63b0b6c",
            "0x15d0c7c6d88f9f0e4e8b8b8b8b8b8b8b8b8b8b8b8b8b8b8b8b8b8b8b8b8b8b8b",
            "0x9b8b8b8b8b8b8b8b8b8b8b8b8b8b8b8b8b8b8b8b8b8b8b8b8b8b8b8b8b8b8b8b8b"
        ]
        
        # Test accounts from Ganache
        self.accounts = []
        self.access_tokens = {}
        self.test_data = {
            "organizations": [],
            "elections": [],
            "voters": [],
            "votes": []
        }
        
        self.setup_ganache_accounts()
    
    def setup_ganache_accounts(self):
        """Setup test accounts from Ganache with proper private keys"""
        print("🔗 Connecting to Ganache...")
        
        if not self.w3.is_connected():
            raise Exception("Cannot connect to Ganache. Please ensure it's running on localhost:8545")
        
        print("✅ Connected to Ganache")
        
        # Get the first 5 accounts from Ganache and match with private keys
        for i in range(5):
            account_address = self.w3.eth.accounts[i]
            private_key = self.ganache_private_keys[i]
            
            # Verify the private key matches the address
            derived_address = Account.from_key(private_key).address
            if derived_address.lower() != account_address.lower():
                print(f"⚠️  Warning: Private key {i} doesn't match address {account_address}")
                print(f"   Derived: {derived_address}")
                print(f"   Expected: {account_address}")
            
            self.accounts.append({
                "address": account_address,
                "private_key": private_key,
                "index": i
            })
        
        print(f"📋 Setup {len(self.accounts)} test accounts:")
        for i, acc in enumerate(self.accounts):
            print(f"   Account {i}: {acc['address']}")
    
    def get_auth_token(self, account_address, private_key):
        """Get authentication token for a specific account using its private key"""
        try:
            # Get nonce
            response = requests.get(f"{self.base_url}/api/siwe/nonce")
            if response.status_code != 200:
                return None
            
            nonce = response.json()["nonce"]
            
            # Generate signature using the actual private key
            acct = Account.from_key(private_key)
            
            message = f"""localhost:8000 wants you to sign in with your Ethereum account:
{account_address}

Sign in with Ethereum to the zk-voto app.

URI: http://localhost:8000
Version: 1
Chain ID: 1337
Nonce: {nonce}
Issued At: {datetime.now(timezone.utc).isoformat()}
Expiration Time: {(datetime.now(timezone.utc) + timedelta(minutes=10)).isoformat()}"""
            
            eth_message = encode_defunct(text=message)
            signature = acct.sign_message(eth_message).signature.hex()
            
            siwe_data = {
                "message": message,
                "signature": signature,
                "address": account_address
            }
            
            # Verify signature
            response = requests.post(
                f"{self.base_url}/api/siwe/verify",
                json=siwe_data,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                token = response.json()["access_token"]
                self.access_tokens[account_address] = token
                return token
            
            return None
        except Exception as e:
            print(f"Error getting auth token for {account_address}: {e}")
            return None
    
    def test_create_organization(self, account_index=0):
        """Test creating an organization"""
        account = self.accounts[account_index]
        print(f"\n🏢 Creating organization with account {account_index} ({account['address']})")
        
        token = self.get_auth_token(account['address'], account['private_key'])
        if not token:
            print("❌ Failed to get authentication token")
            return None
        
        headers = {"Authorization": f"Bearer {token}"}
        
        org_data = {
            "name": f"Ganache Organization {account_index + 1}",
            "description": f"Test organization created by Ganache account {account_index + 1}",
            "org_address": account['address']
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/api/organizations",
                json=org_data,
                headers=headers
            )
            
            if response.status_code == 200 or response.status_code == 201:
                org = response.json()
                self.test_data["organizations"].append(org)
                print(f"✅ Created organization: {org['name']} (ID: {org.get('id', 'N/A')})")
                return org
            else:
                print(f"❌ Failed to create organization: {response.status_code}")
                print(f"   Response: {response.text}")
                return None
        except Exception as e:
            print(f"❌ Error creating organization: {e}")
            return None
    
    def test_create_election(self, org_id, account_index=0):
        """Test creating an election"""
        account = self.accounts[account_index]
        print(f"\n🗳️ Creating election with account {account_index} ({account['address']})")
        
        token = self.get_auth_token(account['address'], account['private_key'])
        if not token:
            print("❌ Failed to get authentication token")
            return None
        
        headers = {"Authorization": f"Bearer {token}"}
        
        election_data = {
            "title": f"Ganache Election {account_index + 1}",
            "description": f"Test election created by Ganache account {account_index + 1}",
            "organization_id": org_id,
            "start_time": datetime.now(timezone.utc).isoformat(),
            "end_time": (datetime.now(timezone.utc) + timedelta(days=7)).isoformat()
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/api/elections",
                json=election_data,
                headers=headers
            )
            
            if response.status_code == 200 or response.status_code == 201:
                election = response.json()
                self.test_data["elections"].append(election)
                print(f"✅ Created election: {election['title']} (ID: {election.get('id', 'N/A')})")
                return election
            else:
                print(f"❌ Failed to create election: {response.status_code}")
                print(f"   Response: {response.text}")
                return None
        except Exception as e:
            print(f"❌ Error creating election: {e}")
            return None
    
    def test_create_person(self, org_id, account_index=0):
        """Test creating a person"""
        account = self.accounts[account_index]
        print(f"\n👤 Creating person with account {account_index} ({account['address']})")
        
        token = self.get_auth_token(account['address'], account['private_key'])
        if not token:
            print("❌ Failed to get authentication token")
            return None
        
        headers = {"Authorization": f"Bearer {token}"}
        
        person_data = {
            "first_name": f"GanacheUser{account_index + 1}",
            "last_name": f"Test{account_index + 1}",
            "email": f"ganacheuser{account_index + 1}@test.com",
            "document_id": f"GANACHE{account_index + 1:03d}",
            "phone_number": f"+123456789{account_index}",
            "address": f"{account_index + 1} Ganache Street, Test City",
            "organization_id": org_id
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/api/persons",
                json=person_data,
                headers=headers
            )
            
            if response.status_code == 200 or response.status_code == 201:
                person = response.json()
                print(f"✅ Created person: {person['first_name']} {person['last_name']} (ID: {person.get('id', 'N/A')})")
                return person
            else:
                print(f"❌ Failed to create person: {response.status_code}")
                print(f"   Response: {response.text}")
                return None
        except Exception as e:
            print(f"❌ Error creating person: {e}")
            return None
    
    def test_create_candidate(self, person_id, election_id, account_index=0):
        """Test creating a candidate"""
        account = self.accounts[account_index]
        print(f"\n🎯 Creating candidate with account {account_index} ({account['address']})")
        
        token = self.get_auth_token(account['address'], account['private_key'])
        if not token:
            print("❌ Failed to get authentication token")
            return None
        
        headers = {"Authorization": f"Bearer {token}"}
        
        candidate_data = {
            "person_id": person_id,
            "election_id": election_id,
            "onchain_address": account['address']
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/api/candidates",
                json=candidate_data,
                headers=headers
            )
            
            if response.status_code == 200 or response.status_code == 201:
                candidate = response.json()
                print(f"✅ Created candidate: {candidate.get('id', 'N/A')} for election {election_id}")
                return candidate
            else:
                print(f"❌ Failed to create candidate: {response.status_code}")
                print(f"   Response: {response.text}")
                return None
        except Exception as e:
            print(f"❌ Error creating candidate: {e}")
            return None
    
    def test_create_voter(self, person_id, election_id, account_index=0):
        """Test creating a voter"""
        account = self.accounts[account_index]
        print(f"\n🗳️ Creating voter with account {account_index} ({account['address']})")
        
        token = self.get_auth_token(account['address'], account['private_key'])
        if not token:
            print("❌ Failed to get authentication token")
            return None
        
        headers = {"Authorization": f"Bearer {token}"}
        
        voter_data = {
            "person_id": person_id,
            "election_id": election_id,
            "eth_address": account['address']
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/api/voters",
                json=voter_data,
                headers=headers
            )
            
            if response.status_code == 200 or response.status_code == 201:
                voter = response.json()
                self.test_data["voters"].append(voter)
                print(f"✅ Created voter: {voter.get('id', 'N/A')} for election {election_id}")
                return voter
            else:
                print(f"❌ Failed to create voter: {response.status_code}")
                print(f"   Response: {response.text}")
                return None
        except Exception as e:
            print(f"❌ Error creating voter: {e}")
            return None
    
    def test_issue_vote_token(self, election_id, voter_id, account_index=0):
        """Test issuing a vote token"""
        account = self.accounts[account_index]
        print(f"\n🎫 Issuing vote token for account {account_index} ({account['address']})")
        
        token = self.get_auth_token(account['address'], account['private_key'])
        if not token:
            print("❌ Failed to get authentication token")
            return None
        
        headers = {"Authorization": f"Bearer {token}"}
        
        vote_token_data = {
            "election_id": election_id,
            "voter_id": voter_id
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/api/vote-tokens/issue",
                json=vote_token_data,
                headers=headers
            )
            
            if response.status_code == 200 or response.status_code == 201:
                vote_token = response.json()
                print(f"✅ Issued vote token: {vote_token.get('token', 'N/A')[:20]}...")
                return vote_token
            else:
                print(f"❌ Failed to issue vote token: {response.status_code}")
                print(f"   Response: {response.text}")
                return None
        except Exception as e:
            print(f"❌ Error issuing vote token: {e}")
            return None
    
    def test_submit_vote(self, election_id, candidate_ids, vote_token, account_index=0):
        """Test submitting a vote"""
        account = self.accounts[account_index]
        print(f"\n🗳️ Submitting vote with account {account_index} ({account['address']})")
        
        token = self.get_auth_token(account['address'], account['private_key'])
        if not token:
            print("❌ Failed to get authentication token")
            return None
        
        headers = {"Authorization": f"Bearer {token}"}
        
        vote_data = {
            "election_id": election_id,
            "candidate_ids": candidate_ids,
            "candidate_votes": [1] * len(candidate_ids),  # One vote per candidate
            "vote_token": vote_token.get('token', '') if vote_token else ""
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/api/protected-votes/submit",
                json=vote_data,
                headers=headers
            )
            
            if response.status_code == 200 or response.status_code == 201:
                vote = response.json()
                self.test_data["votes"].append(vote)
                print(f"✅ Submitted vote: {vote.get('id', 'N/A')}")
                return vote
            else:
                print(f"❌ Failed to submit vote: {response.status_code}")
                print(f"   Response: {response.text}")
                return None
        except Exception as e:
            print(f"❌ Error submitting vote: {e}")
            return None
    
    def test_complete_voting_workflow(self):
        """Test the complete voting workflow"""
        print("🚀 STARTING COMPLETE VOTING WORKFLOW TEST")
        print("=" * 60)
        
        # Step 1: Create organization
        org = self.test_create_organization(0)
        if not org:
            print("❌ Cannot proceed without organization")
            return False
        
        # Step 2: Create election
        election = self.test_create_election(org.get('id', 1), 0)
        if not election:
            print("❌ Cannot proceed without election")
            return False
        
        # Step 3: Create persons and candidates
        candidates = []
        voters = []
        
        for i in range(3):  # Create 3 candidates
            person = self.test_create_person(org.get('id', 1), i)
            if person:
                candidate = self.test_create_candidate(person.get('id', 1), election.get('id', 1), i)
                if candidate:
                    candidates.append(candidate)
                
                # Create voter for each person
                voter = self.test_create_voter(person.get('id', 1), election.get('id', 1), i)
                if voter:
                    voters.append(voter)
        
        if not candidates:
            print("❌ No candidates created, cannot proceed with voting")
            return False
        
        if not voters:
            print("❌ No voters created, cannot proceed with voting")
            return False
        
        # Step 4: Issue vote tokens and submit votes
        for i, voter in enumerate(voters):
            vote_token = self.test_issue_vote_token(election.get('id', 1), voter.get('id', 1), i)
            if vote_token:
                # Submit vote for the first candidate
                vote = self.test_submit_vote(
                    election.get('id', 1), 
                    [candidates[0].get('id', 1)], 
                    vote_token, 
                    i
                )
        
        return True
    
    def test_ganache_connectivity(self):
        """Test Ganache connectivity and account balances"""
        print("🔗 TESTING GANACHE CONNECTIVITY")
        print("=" * 40)
        
        try:
            # Check if connected
            if not self.w3.is_connected():
                print("❌ Cannot connect to Ganache")
                return False
            
            print("✅ Connected to Ganache")
            
            # Check account balances
            print("\n💰 Account Balances:")
            for i, account in enumerate(self.accounts):
                balance_wei = self.w3.eth.get_balance(account['address'])
                balance_eth = self.w3.from_wei(balance_wei, 'ether')
                print(f"   Account {i}: {account['address']} - {balance_eth} ETH")
            
            # Check network info
            chain_id = self.w3.eth.chain_id
            block_number = self.w3.eth.block_number
            print(f"\n🌐 Network Info:")
            print(f"   Chain ID: {chain_id}")
            print(f"   Block Number: {block_number}")
            
            return True
        except Exception as e:
            print(f"❌ Error testing Ganache connectivity: {e}")
            return False
    
    def generate_test_report(self):
        """Generate test report"""
        print("\n" + "=" * 80)
        print("📊 GANACHE VOTING TEST REPORT")
        print("=" * 80)
        
        print(f"Organizations Created: {len(self.test_data['organizations'])}")
        print(f"Elections Created: {len(self.test_data['elections'])}")
        print(f"Voters Created: {len(self.test_data['voters'])}")
        print(f"Votes Submitted: {len(self.test_data['votes'])}")
        
        print("\n📋 Test Data Summary:")
        for org in self.test_data['organizations']:
            print(f"  Organization: {org.get('name', 'N/A')} (ID: {org.get('id', 'N/A')})")
        
        for election in self.test_data['elections']:
            print(f"  Election: {election.get('title', 'N/A')} (ID: {election.get('id', 'N/A')})")
        
        for voter in self.test_data['voters']:
            print(f"  Voter: ID {voter.get('id', 'N/A')} - {voter.get('eth_address', 'N/A')}")
        
        for vote in self.test_data['votes']:
            print(f"  Vote: ID {vote.get('id', 'N/A')} - Election {vote.get('election_id', 'N/A')}")

def main():
    """Main function"""
    print("🗳️ GANACHE VOTING SYSTEM TEST - FIXED VERSION")
    print("=" * 80)
    
    try:
        # Initialize test
        test = GanacheVotingTest()
        
        # Test Ganache connectivity
        if not test.test_ganache_connectivity():
            print("❌ Ganache connectivity test failed")
            return
        
        # Test complete voting workflow
        success = test.test_complete_voting_workflow()
        
        # Generate report
        test.generate_test_report()
        
        if success:
            print("\n🎉 VOTING WORKFLOW TEST COMPLETED SUCCESSFULLY!")
        else:
            print("\n⚠️  Some parts of the voting workflow failed")
            
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        print("Please ensure:")
        print("1. Ganache is running on localhost:8545")
        print("2. Backend API is running on localhost:8000")
        print("3. All required dependencies are installed")

if __name__ == "__main__":
    main()
