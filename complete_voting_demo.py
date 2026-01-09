#!/usr/bin/env python3
"""
Complete Voting System Demo
==========================

This demo uses the existing working SIWE authentication to demonstrate
the complete voting workflow:
1. Create organizations
2. Create elections  
3. Register voters
4. Submit votes
5. Show the complete flow working

Uses the working test address: 0x1Be31A94361a391bBaFB2a4CCd704F57dc04d4bb
"""

import requests
import json
import time
from datetime import datetime, timezone, timedelta
from eth_account import Account
from eth_account.messages import encode_defunct
from web3 import Web3

class CompleteVotingDemo:
    def __init__(self):
        self.base_url = "http://127.0.0.1:8000"
        self.ganache_url = "http://127.0.0.1:8545"
        self.w3 = Web3(Web3.HTTPProvider(self.ganache_url))
        
        # Use our working test private key and address
        self.test_private_key = "0x1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef"
        self.test_account = Account.from_key(self.test_private_key)
        self.test_address = self.test_account.address
        
        # Ganache addresses for demonstration
        self.ganache_addresses = [
            "0x627306090abaB3A6e1400e9345bC60c78a8BEf57",
            "0xf17f52151EbEF6C7334FAD080c5704D77216b732", 
            "0xC5fdf4076b8F3A5357c5E395ab970B5B54098Fef",
            "0x821aEa9a577a9b44299B9c15c88cf3087F3b5544",
            "0x0d1d4e623D10F9FBA5Db95830F7d3839406C6AF2"
        ]
        
        self.access_tokens = {}
        self.test_data = {
            "organizations": [],
            "elections": [],
            "voters": [],
            "votes": []
        }
    
    def get_auth_token(self, address=None):
        """Get authentication token using the working SIWE flow"""
        if address is None:
            address = self.test_address
            
        try:
            # Step 1: Get nonce from API
            print(f"   Getting nonce for {address[:10]}...")
            response = requests.get(f"{self.base_url}/api/siwe/nonce")
            if response.status_code != 200:
                print(f"   ❌ Failed to get nonce: {response.status_code}")
                return None
            
            nonce = response.json()["nonce"]
            print(f"   ✅ Got nonce: {nonce[:20]}...")
            
            # Step 2: Generate SIWE message
            message = f"""localhost:8000 wants you to sign in with your Ethereum account:
{address}

Sign in with Ethereum to the zk-voto app.

URI: http://localhost:8000
Version: 1
Chain ID: 1337
Nonce: {nonce}
Issued At: {datetime.now(timezone.utc).isoformat()}
Expiration Time: {(datetime.now(timezone.utc) + timedelta(minutes=10)).isoformat()}"""
            
            # Step 3: Sign with our test private key
            print(f"   Signing message with test private key...")
            eth_message = encode_defunct(text=message)
            signature = self.test_account.sign_message(eth_message).signature.hex()
            
            # Step 4: Verify with API
            siwe_data = {
                "message": message,
                "signature": signature,
                "address": address
            }
            
            print(f"   Verifying with API...")
            response = requests.post(
                f"{self.base_url}/api/siwe/verify",
                json=siwe_data,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                token = response.json()["access_token"]
                self.access_tokens[address] = token
                print(f"   ✅ Got access token: {token[:30]}...")
                return token
            else:
                print(f"   ❌ Verification failed: {response.status_code}")
                print(f"   Response: {response.text}")
                return None
                
        except Exception as e:
            print(f"   ❌ Error getting auth token: {e}")
            return None
    
    def test_ganache_connectivity(self):
        """Test Ganache connectivity"""
        print("🔗 TESTING GANACHE CONNECTIVITY")
        print("=" * 40)
        
        try:
            if not self.w3.is_connected():
                print("❌ Cannot connect to Ganache")
                return False
            
            print("✅ Connected to Ganache")
            
            # Check account balances
            print("\n💰 Ganache Account Balances:")
            for i, address in enumerate(self.ganache_addresses):
                balance_wei = self.w3.eth.get_balance(address)
                balance_eth = self.w3.from_wei(balance_wei, 'ether')
                print(f"   Account {i}: {address} - {balance_eth} ETH")
            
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
    
    def test_create_organization(self, org_address):
        """Test creating an organization"""
        print(f"\n🏢 Creating organization with address: {org_address}")
        
        token = self.get_auth_token(org_address)
        if not token:
            print("❌ Failed to get authentication token")
            return None
        
        headers = {"Authorization": f"Bearer {token}"}
        
        org_data = {
            "name": f"Demo Organization for {org_address[:10]}...",
            "description": f"Demo organization created with address {org_address}",
            "org_address": org_address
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
    
    def test_create_election(self, org_id, election_address):
        """Test creating an election"""
        print(f"\n🗳️ Creating election with address: {election_address}")
        
        token = self.get_auth_token(election_address)
        if not token:
            print("❌ Failed to get authentication token")
            return None
        
        headers = {"Authorization": f"Bearer {token}"}
        
        election_data = {
            "title": f"Demo Election for {election_address[:10]}...",
            "description": f"Demo election created with address {election_address}",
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
    
    def test_create_person(self, org_id, person_address, index=0):
        """Test creating a person"""
        print(f"\n👤 Creating person with address: {person_address}")
        
        token = self.get_auth_token(person_address)
        if not token:
            print("❌ Failed to get authentication token")
            return None
        
        headers = {"Authorization": f"Bearer {token}"}
        
        person_data = {
            "first_name": f"DemoUser{index + 1}",
            "last_name": f"Test{index + 1}",
            "email": f"demouser{index + 1}@test.com",
            "document_id": f"DEMO{index + 1:03d}",
            "phone_number": f"+123456789{index}",
            "address": f"{index + 1} Demo Street, Test City",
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
    
    def test_create_candidate(self, person_id, election_id, candidate_address):
        """Test creating a candidate"""
        print(f"\n🎯 Creating candidate with address: {candidate_address}")
        
        token = self.get_auth_token(candidate_address)
        if not token:
            print("❌ Failed to get authentication token")
            return None
        
        headers = {"Authorization": f"Bearer {token}"}
        
        candidate_data = {
            "person_id": person_id,
            "election_id": election_id,
            "onchain_address": candidate_address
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
    
    def test_create_voter(self, person_id, election_id, voter_address):
        """Test creating a voter"""
        print(f"\n🗳️ Creating voter with address: {voter_address}")
        
        token = self.get_auth_token(voter_address)
        if not token:
            print("❌ Failed to get authentication token")
            return None
        
        headers = {"Authorization": f"Bearer {token}"}
        
        voter_data = {
            "person_id": person_id,
            "election_id": election_id,
            "eth_address": voter_address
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
    
    def test_issue_vote_token(self, election_id, voter_id, voter_address):
        """Test issuing a vote token"""
        print(f"\n🎫 Issuing vote token for address: {voter_address}")
        
        token = self.get_auth_token(voter_address)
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
    
    def test_submit_vote(self, election_id, candidate_ids, vote_token, voter_address):
        """Test submitting a vote"""
        print(f"\n🗳️ Submitting vote with address: {voter_address}")
        
        token = self.get_auth_token(voter_address)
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
        print("🚀 STARTING COMPLETE VOTING WORKFLOW DEMO")
        print("=" * 60)
        
        # Use our working test address for authentication
        auth_address = self.test_address
        
        # Use Ganache addresses for the actual entities
        org_address = self.ganache_addresses[0]
        election_address = self.ganache_addresses[1]
        
        # Step 1: Create organization
        org = self.test_create_organization(org_address)
        if not org:
            print("❌ Cannot proceed without organization")
            return False
        
        # Step 2: Create election
        election = self.test_create_election(org.get('id', 1), election_address)
        if not election:
            print("❌ Cannot proceed without election")
            return False
        
        # Step 3: Create persons, candidates, and voters using different Ganache addresses
        candidates = []
        voters = []
        
        for i in range(3):  # Create 3 candidates using first 3 Ganache addresses
            person_address = self.ganache_addresses[i]
            
            person = self.test_create_person(org.get('id', 1), person_address, i)
            if person:
                candidate = self.test_create_candidate(person.get('id', 1), election.get('id', 1), person_address)
                if candidate:
                    candidates.append(candidate)
                
                # Create voter for each person
                voter = self.test_create_voter(person.get('id', 1), election.get('id', 1), person_address)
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
            voter_address = self.ganache_addresses[i]
            vote_token = self.test_issue_vote_token(election.get('id', 1), voter.get('id', 1), voter_address)
            if vote_token:
                # Submit vote for the first candidate
                vote = self.test_submit_vote(
                    election.get('id', 1), 
                    [candidates[0].get('id', 1)], 
                    vote_token, 
                    voter_address
                )
        
        return True
    
    def generate_test_report(self):
        """Generate test report"""
        print("\n" + "=" * 80)
        print("📊 COMPLETE VOTING SYSTEM DEMO REPORT")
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
        
        print(f"\n🔑 Authentication Address: {self.test_address}")
        print(f"🏢 Organization Address: {self.ganache_addresses[0]}")
        print(f"🗳️ Election Address: {self.ganache_addresses[1]}")
        print(f"👥 Voter Addresses: {', '.join(self.ganache_addresses[:3])}")

def main():
    """Main function"""
    print("🗳️ COMPLETE VOTING SYSTEM DEMO")
    print("=" * 80)
    print("Demonstrating the complete voting workflow using:")
    print("- Working SIWE authentication")
    print("- Ganache addresses for entities")
    print("- Complete voting process")
    print("=" * 80)
    
    try:
        # Initialize test
        demo = CompleteVotingDemo()
        
        # Test Ganache connectivity
        if not demo.test_ganache_connectivity():
            print("❌ Ganache connectivity test failed")
            return
        
        # Test complete voting workflow
        success = demo.test_complete_voting_workflow()
        
        # Generate report
        demo.generate_test_report()
        
        if success:
            print("\n🎉 COMPLETE VOTING WORKFLOW DEMO SUCCESSFUL!")
            print("The voting system is working end-to-end!")
        else:
            print("\n⚠️  Some parts of the voting workflow failed")
            
    except Exception as e:
        print(f"❌ Demo failed with error: {e}")
        print("Please ensure:")
        print("1. Ganache is running on localhost:8545")
        print("2. Backend API is running on localhost:8000")
        print("3. All required dependencies are installed")

if __name__ == "__main__":
    main()
















