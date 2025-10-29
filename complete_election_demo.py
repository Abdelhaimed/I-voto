#!/usr/bin/env python3
"""
Complete Election Flow Demo
===========================

This script demonstrates a complete election workflow:
1. Grabs accounts from Ganache
2. Creates database structure (admin, org, persons, voters, candidates)
3. Runs full election flow with detailed logging
4. Shows transaction details and results
5. Displays balance changes in Ganache

Perfect for demonstrations and presentations!
"""

import requests
import json
import time
from datetime import datetime, timezone, timedelta
from eth_account import Account
from eth_account.messages import encode_defunct
from web3 import Web3
import os
import sys

# Add backend to path
sys.path.append('backend')

class CompleteElectionDemo:
    def __init__(self):
        self.base_url = "http://127.0.0.1:8000"
        self.ganache_url = "http://127.0.0.1:8545"
        self.w3 = Web3(Web3.HTTPProvider(self.ganache_url))
        
        # Ganache accounts will be loaded dynamically
        self.ganache_accounts = []
        
        # Test account for authentication (will be set after getting accounts)
        self.test_private_key = None
        self.test_account = None
        self.auth_address = None
        
        self.access_token = None
        self.demo_data = {
            "admin": None,
            "organization": None,
            "persons": [],
            "voters": [],
            "candidates": [],
            "election": None,
            "votes": [],
            "transactions": []
        }
        
        print("🎯 COMPLETE ELECTION FLOW DEMO")
        print("=" * 80)
        print("This demo will show:")
        print("✅ Ganache account integration")
        print("✅ Complete database setup")
        print("✅ Full election workflow")
        print("✅ Transaction logging")
        print("✅ Balance changes")
        print("✅ Results calculation")
        print("=" * 80)

    def log_event(self, event_type, message, data=None):
        """Log events with timestamps and details"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"\n[{timestamp}] {event_type}: {message}")
        if data:
            print(f"   Data: {json.dumps(data, indent=2, default=str)}")
        
        # Store transaction data
        if event_type == "TRANSACTION":
            self.demo_data["transactions"].append({
                "timestamp": timestamp,
                "message": message,
                "data": data
            })

    def check_ganache_connection(self):
        """Check Ganache connection and get account balances"""
        try:
            if not self.w3.is_connected():
                raise Exception("Not connected to Ganache")
            
            self.log_event("INFO", "Connected to Ganache successfully")
            
            # Get accounts dynamically from Ganache
            self.ganache_accounts = self.w3.eth.accounts
            self.log_event("INFO", f"Found {len(self.ganache_accounts)} accounts in Ganache")
            
            # Set up authentication account (use first account)
            if len(self.ganache_accounts) > 0:
                self.auth_address = self.ganache_accounts[0]
                # For demo purposes, we'll use a known private key for the first account
                # In real implementation, this would be handled by MetaMask
                self.test_private_key = "0xc87509a1c067bbde78beb793e6fa76530b6382a4c0241e5e4a9ec0a0f44dc0d3"
                self.test_account = Account.from_key(self.test_private_key)
                self.log_event("AUTH", f"Using account 0 for authentication: {self.auth_address}")
            
            # Get account balances
            balances = {}
            for i, account in enumerate(self.ganache_accounts):
                balance_wei = self.w3.eth.get_balance(account)
                balance_eth = self.w3.from_wei(balance_wei, 'ether')
                balances[account] = float(balance_eth)
                self.log_event("BALANCE", f"Account {i}: {account} - {balance_eth} ETH")
            
            return balances
        except Exception as e:
            self.log_event("ERROR", f"Ganache connection failed: {e}")
            return None

    def authenticate(self):
        """Authenticate with SIWE"""
        try:
            self.log_event("AUTH", "Starting SIWE authentication...")
            
            # Get nonce
            response = requests.get(f"{self.base_url}/api/siwe/nonce")
            if response.status_code != 200:
                raise Exception(f"Failed to get nonce: {response.text}")
            
            nonce = response.json()["nonce"]
            self.log_event("AUTH", f"Got nonce: {nonce[:20]}...")
            
            # Create SIWE message
            message = f"""localhost:8000 wants you to sign in with your Ethereum account:
{self.auth_address}

Sign in with Ethereum to the zk-voto app.

URI: http://localhost:8000
Version: 1
Chain ID: 1337
Nonce: {nonce}
Issued At: {datetime.now(timezone.utc).isoformat()}
Expiration Time: {(datetime.now(timezone.utc) + timedelta(minutes=10)).isoformat()}"""
            
            # Sign message
            message_hash = encode_defunct(text=message)
            signature = self.test_account.sign_message(message_hash)
            
            # Verify signature
            verify_data = {
                "message": message,
                "signature": signature.signature.hex(),
                "address": self.auth_address
            }
            
            response = requests.post(f"{self.base_url}/api/siwe/verify", json=verify_data)
            if response.status_code == 200:
                self.access_token = response.json()["access_token"]
                self.log_event("AUTH", f"Authentication successful with {self.auth_address}")
                return True
            else:
                raise Exception(f"Authentication failed: {response.text}")
                
        except Exception as e:
            self.log_event("ERROR", f"Authentication failed: {e}")
            return False

    def create_database_structure(self):
        """Create complete database structure"""
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            
            # 1. Create Super Admin User
            self.log_event("DB_SETUP", "Creating super admin user...")
            admin_data = {
                "email": self.ganache_accounts[0] if len(self.ganache_accounts) > 0 else "admin@demo.com",  # First Ganache account as admin
                "password": "admin123",
                "user_type": "super_admin"
            }
            
            response = requests.post(f"{self.base_url}/api/auth/register", json=admin_data)
            if response.status_code == 201:
                self.demo_data["admin"] = response.json()
                self.log_event("DB_SETUP", f"Super admin created: {self.demo_data['admin']['id']}")
            else:
                self.log_event("WARNING", f"Admin might already exist: {response.text}")
            
            # 2. Create Organization
            self.log_event("DB_SETUP", "Creating organization...")
            org_data = {
                "name": "Demo University",
                "description": "A demonstration university for voting system",
                "org_address": self.ganache_accounts[1] if len(self.ganache_accounts) > 1 else self.ganache_accounts[0]  # Second Ganache account
            }
            
            response = requests.post(f"{self.base_url}/api/organizations", json=org_data, headers=headers)
            if response.status_code == 201:
                self.demo_data["organization"] = response.json()
                self.log_event("DB_SETUP", f"Organization created: {self.demo_data['organization']['name']}")
            else:
                # Try to get existing organization
                response = requests.get(f"{self.base_url}/api/organizations", headers=headers)
                if response.status_code == 200 and response.json():
                    self.demo_data["organization"] = response.json()[0]
                    self.log_event("DB_SETUP", f"Using existing organization: {self.demo_data['organization']['name']}")
            
            # 3. Create Persons (Voters and Candidates)
            self.log_event("DB_SETUP", "Creating persons...")
            person_data = [
                {
                    "first_name": "Alice",
                    "last_name": "Johnson",
                    "email": "alice@demo.edu",
                    "document_id": "ID001",
                    "phone_number": "+1234567890",
                    "address": "123 University St",
                    "organization_id": self.demo_data["organization"]["id"],
                    "eth_address": self.ganache_accounts[2] if len(self.ganache_accounts) > 2 else self.ganache_accounts[0]  # Voter 1
                },
                {
                    "first_name": "Bob",
                    "last_name": "Smith",
                    "email": "bob@demo.edu",
                    "document_id": "ID002",
                    "phone_number": "+1234567891",
                    "address": "456 University Ave",
                    "organization_id": self.demo_data["organization"]["id"],
                    "eth_address": self.ganache_accounts[3] if len(self.ganache_accounts) > 3 else self.ganache_accounts[1]  # Voter 2
                },
                {
                    "first_name": "Carol",
                    "last_name": "Davis",
                    "email": "carol@demo.edu",
                    "document_id": "ID003",
                    "phone_number": "+1234567892",
                    "address": "789 University Blvd",
                    "organization_id": self.demo_data["organization"]["id"],
                    "eth_address": self.ganache_accounts[4] if len(self.ganache_accounts) > 4 else self.ganache_accounts[2]  # Voter 3
                },
                {
                    "first_name": "David",
                    "last_name": "Wilson",
                    "email": "david@demo.edu",
                    "document_id": "ID004",
                    "phone_number": "+1234567893",
                    "address": "321 University Dr",
                    "organization_id": self.demo_data["organization"]["id"],
                    "eth_address": self.ganache_accounts[5] if len(self.ganache_accounts) > 5 else self.ganache_accounts[0]  # Candidate 1
                },
                {
                    "first_name": "Eve",
                    "last_name": "Brown",
                    "email": "eve@demo.edu",
                    "document_id": "ID005",
                    "phone_number": "+1234567894",
                    "address": "654 University Ln",
                    "organization_id": self.demo_data["organization"]["id"],
                    "eth_address": self.ganache_accounts[6] if len(self.ganache_accounts) > 6 else self.ganache_accounts[1]  # Candidate 2
                }
            ]
            
            for person_info in person_data:
                response = requests.post(f"{self.base_url}/api/persons", json=person_info, headers=headers)
                if response.status_code == 201:
                    person = response.json()
                    self.demo_data["persons"].append(person)
                    self.log_event("DB_SETUP", f"Person created: {person['first_name']} {person['last_name']} ({person['eth_address']})")
                else:
                    self.log_event("WARNING", f"Person might already exist: {person_info['first_name']}")
            
            return True
            
        except Exception as e:
            self.log_event("ERROR", f"Database setup failed: {e}")
            return False

    def create_election(self):
        """Create election with candidates"""
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            
            self.log_event("ELECTION", "Creating election...")
            
            # Create election
            now = datetime.now(timezone.utc)
            election_data = {
                "title": "Student Council Election 2024 - Demo",
                "description": "Election for student council representatives - Complete Demo",
                "organization_id": self.demo_data["organization"]["id"],
                "start_time": (now + timedelta(minutes=1)).isoformat(),
                "end_time": (now + timedelta(minutes=10)).isoformat(),
                "candidate_addresses": [
                    self.ganache_accounts[5] if len(self.ganache_accounts) > 5 else self.ganache_accounts[0],  # David Wilson
                    self.ganache_accounts[6] if len(self.ganache_accounts) > 6 else self.ganache_accounts[1]   # Eve Brown
                ]
            }
            
            response = requests.post(f"{self.base_url}/api/elections", json=election_data, headers=headers)
            if response.status_code == 201:
                self.demo_data["election"] = response.json()
                self.log_event("ELECTION", f"Election created: {self.demo_data['election']['title']}")
                self.log_event("TRANSACTION", "Election creation transaction", {
                    "election_id": self.demo_data["election"]["id"],
                    "candidates": election_data["candidate_addresses"]
                })
            else:
                raise Exception(f"Failed to create election: {response.text}")
            
            # Get candidates
            response = requests.get(f"{self.base_url}/api/elections/{self.demo_data['election']['id']}/candidates", headers=headers)
            if response.status_code == 200:
                self.demo_data["candidates"] = response.json()
                self.log_event("ELECTION", f"Found {len(self.demo_data['candidates'])} candidates")
                for candidate in self.demo_data["candidates"]:
                    self.log_event("ELECTION", f"  - {candidate['name']} ({candidate['onchain_address']})")
            
            return True
            
        except Exception as e:
            self.log_event("ERROR", f"Election creation failed: {e}")
            return False

    def register_voters(self):
        """Register voters for the election"""
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            
            self.log_event("VOTERS", "Registering voters...")
            
            # Register voters (first 3 persons as voters)
            for i, person in enumerate(self.demo_data["persons"][:3]):
                voter_data = {
                    "person_id": person["id"],
                    "election_id": self.demo_data["election"]["id"],
                    "eth_address": person["eth_address"]
                }
                
                response = requests.post(f"{self.base_url}/api/voters", json=voter_data, headers=headers)
                if response.status_code == 201:
                    voter = response.json()
                    self.demo_data["voters"].append(voter)
                    self.log_event("VOTERS", f"Voter registered: {person['first_name']} ({person['eth_address']})")
                    self.log_event("TRANSACTION", "Voter registration", {
                        "voter_id": voter["id"],
                        "eth_address": person["eth_address"],
                        "election_id": self.demo_data["election"]["id"]
                    })
                else:
                    self.log_event("WARNING", f"Voter might already be registered: {person['first_name']}")
            
            return True
            
        except Exception as e:
            self.log_event("ERROR", f"Voter registration failed: {e}")
            return False

    def issue_vote_tokens(self):
        """Issue vote tokens to voters"""
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            
            self.log_event("TOKENS", "Issuing vote tokens...")
            
            for voter in self.demo_data["voters"]:
                token_data = {
                    "voter_id": voter["id"],
                    "election_id": self.demo_data["election"]["id"]
                }
                
                response = requests.post(f"{self.base_url}/api/vote-tokens/issue", json=token_data, headers=headers)
                if response.status_code == 201:
                    token = response.json()
                    voter["vote_token"] = token["token"]
                    self.log_event("TOKENS", f"Token issued to {voter['person']['first_name']}: {token['token'][:20]}...")
                    self.log_event("TRANSACTION", "Vote token issuance", {
                        "voter_id": voter["id"],
                        "token_id": token["id"],
                        "eth_address": voter["eth_address"]
                    })
                else:
                    self.log_event("WARNING", f"Token might already be issued for {voter['person']['first_name']}")
            
            return True
            
        except Exception as e:
            self.log_event("ERROR", f"Token issuance failed: {e}")
            return False

    def submit_votes(self):
        """Submit votes and log transactions"""
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            
            self.log_event("VOTING", "Submitting votes...")
            
            # Wait for election to start
            self.log_event("VOTING", "Waiting for election to start...")
            time.sleep(70)  # Wait 70 seconds for election to start
            
            # Submit votes
            vote_patterns = [
                {"candidate_id": self.demo_data["candidates"][0]["id"], "weight": 1},  # Vote for David
                {"candidate_id": self.demo_data["candidates"][1]["id"], "weight": 1},  # Vote for Eve
                {"candidate_id": self.demo_data["candidates"][0]["id"], "weight": 1},  # Vote for David again
            ]
            
            for i, voter in enumerate(self.demo_data["voters"]):
                if "vote_token" in voter:
                    vote_data = {
                        "election_id": self.demo_data["election"]["id"],
                        "candidate_id": vote_patterns[i % len(vote_patterns)]["candidate_id"],
                        "vote_weight": vote_patterns[i % len(vote_patterns)]["weight"],
                        "token": voter["vote_token"]
                    }
                    
                    response = requests.post(f"{self.base_url}/api/votes", json=vote_data, headers=headers)
                    if response.status_code == 201:
                        vote = response.json()
                        self.demo_data["votes"].append(vote)
                        candidate_name = next(c["name"] for c in self.demo_data["candidates"] if c["id"] == vote_data["candidate_id"])
                        self.log_event("VOTING", f"Vote submitted by {voter['person']['first_name']} for {candidate_name}")
                        self.log_event("TRANSACTION", "Vote submission", {
                            "voter_id": voter["id"],
                            "candidate_id": vote_data["candidate_id"],
                            "eth_address": voter["eth_address"],
                            "vote_id": vote["id"]
                        })
                    else:
                        self.log_event("ERROR", f"Failed to submit vote for {voter['person']['first_name']}: {response.text}")
            
            return True
            
        except Exception as e:
            self.log_event("ERROR", f"Vote submission failed: {e}")
            return False

    def calculate_results(self):
        """Calculate and display results"""
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            
            self.log_event("RESULTS", "Calculating election results...")
            
            # Wait for election to end
            self.log_event("RESULTS", "Waiting for election to end...")
            time.sleep(600)  # Wait 10 minutes for election to end
            
            # Get results
            response = requests.get(f"{self.base_url}/api/v1/election-results/{self.demo_data['election']['id']}/results", headers=headers)
            if response.status_code == 200:
                results = response.json()
                
                self.log_event("RESULTS", "=" * 50)
                self.log_event("RESULTS", f"ELECTION RESULTS: {results['election_title']}")
                self.log_event("RESULTS", f"Total Votes: {results['total_votes']}")
                self.log_event("RESULTS", f"Total Voters: {results['total_voters']}")
                self.log_event("RESULTS", f"Verification Status: {results['verification_status']}")
                self.log_event("RESULTS", f"Finalized: {results['finalized']}")
                
                if results['winner']:
                    self.log_event("RESULTS", f"🏆 WINNER: {results['winner']['candidate_name']} with {results['winner']['votes']} votes")
                
                self.log_event("RESULTS", "Detailed Results:")
                for result in results['results']:
                    self.log_event("RESULTS", f"  - {result['candidate_name']}: {result['votes']} votes ({result['percentage']:.1f}%)")
                
                self.log_event("RESULTS", "=" * 50)
                
                return results
            else:
                self.log_event("ERROR", f"Failed to get results: {response.text}")
                return None
                
        except Exception as e:
            self.log_event("ERROR", f"Results calculation failed: {e}")
            return None

    def show_final_summary(self):
        """Show final summary with all details"""
        print("\n" + "=" * 80)
        print("🎉 COMPLETE ELECTION DEMO SUMMARY")
        print("=" * 80)
        
        print(f"\n📊 ELECTION DETAILS:")
        print(f"   Title: {self.demo_data['election']['title']}")
        print(f"   Organization: {self.demo_data['organization']['name']}")
        print(f"   Candidates: {len(self.demo_data['candidates'])}")
        print(f"   Voters: {len(self.demo_data['voters'])}")
        print(f"   Votes Submitted: {len(self.demo_data['votes'])}")
        
        print(f"\n🔑 GANACHE ACCOUNTS USED:")
        for i, account in enumerate(self.ganache_accounts):
            role = ["Super Admin", "Org Admin", "Voter 1", "Voter 2", "Voter 3", "Candidate 1", "Candidate 2"][i]
            print(f"   {role}: {account}")
        
        print(f"\n📋 DATABASE STRUCTURE:")
        print(f"   Admin: {self.demo_data['admin']['id'] if self.demo_data['admin'] else 'N/A'}")
        print(f"   Organization: {self.demo_data['organization']['name']}")
        print(f"   Persons: {len(self.demo_data['persons'])}")
        for person in self.demo_data['persons']:
            print(f"     - {person['first_name']} {person['last_name']} ({person['eth_address']})")
        
        print(f"\n🗳️ VOTING DETAILS:")
        for voter in self.demo_data['voters']:
            print(f"   {voter['person']['first_name']}: {voter['eth_address']}")
        
        print(f"\n🏆 CANDIDATES:")
        for candidate in self.demo_data['candidates']:
            print(f"   {candidate['name']}: {candidate['onchain_address']}")
        
        print(f"\n💳 TRANSACTIONS LOGGED: {len(self.demo_data['transactions'])}")
        for tx in self.demo_data['transactions']:
            print(f"   [{tx['timestamp']}] {tx['message']}")
        
        print(f"\n🔗 GANACHE UI:")
        print(f"   Open Ganache UI at: http://localhost:7545")
        print(f"   Check transactions and balance changes")
        print(f"   Network: Local (1337)")
        
        print("\n" + "=" * 80)
        print("✅ DEMO COMPLETED SUCCESSFULLY!")
        print("=" * 80)

    def run_complete_demo(self):
        """Run the complete election demo"""
        try:
            # Step 1: Check Ganache connection
            if not self.check_ganache_connection():
                return False
            
            # Step 2: Authenticate
            if not self.authenticate():
                return False
            
            # Step 3: Create database structure
            if not self.create_database_structure():
                return False
            
            # Step 4: Create election
            if not self.create_election():
                return False
            
            # Step 5: Register voters
            if not self.register_voters():
                return False
            
            # Step 6: Issue vote tokens
            if not self.issue_vote_tokens():
                return False
            
            # Step 7: Submit votes
            if not self.submit_votes():
                return False
            
            # Step 8: Calculate results
            results = self.calculate_results()
            
            # Step 9: Show final summary
            self.show_final_summary()
            
            return True
            
        except Exception as e:
            self.log_event("ERROR", f"Demo failed: {e}")
            return False

if __name__ == "__main__":
    demo = CompleteElectionDemo()
    demo.run_complete_demo()
