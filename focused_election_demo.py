#!/usr/bin/env python3
"""
Focused Election Demo
====================

This demo builds on the existing working system to show:
1. Complete election flow with existing data
2. Detailed transaction logging
3. Balance changes in Ganache
4. Results calculation
5. Perfect for demonstrations!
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

class FocusedElectionDemo:
    def __init__(self):
        self.base_url = "http://127.0.0.1:8000"
        self.ganache_url = "http://127.0.0.1:8545"
        self.w3 = Web3(Web3.HTTPProvider(self.ganache_url))
        
        # Get accounts dynamically from Ganache
        self.ganache_accounts = []
        self.access_token = None
        self.demo_data = {
            "election": None,
            "voters": [],
            "candidates": [],
            "votes": [],
            "transactions": [],
            "initial_balances": {},
            "final_balances": {}
        }
        
        print("🎯 FOCUSED ELECTION DEMO")
        print("=" * 60)
        print("Building on existing system to show complete flow!")
        print("=" * 60)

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

    def setup_ganache_connection(self):
        """Setup Ganache connection and get initial balances"""
        try:
            if not self.w3.is_connected():
                raise Exception("Not connected to Ganache")
            
            self.log_event("INFO", "Connected to Ganache successfully")
            
            # Get accounts dynamically from Ganache
            self.ganache_accounts = self.w3.eth.accounts
            self.log_event("INFO", f"Found {len(self.ganache_accounts)} accounts in Ganache")
            
            # Get initial balances
            self.log_event("BALANCE", "Initial Ganache Account Balances:")
            for i, account in enumerate(self.ganache_accounts):
                balance_wei = self.w3.eth.get_balance(account)
                balance_eth = self.w3.from_wei(balance_wei, 'ether')
                self.demo_data["initial_balances"][account] = float(balance_eth)
                self.log_event("BALANCE", f"   Account {i}: {account} - {balance_eth} ETH")
            
            return True
            
        except Exception as e:
            self.log_event("ERROR", f"Ganache setup failed: {e}")
            return False

    def authenticate(self):
        """Authenticate with SIWE using existing system"""
        try:
            self.log_event("AUTH", "Starting SIWE authentication...")
            
            # Use the same authentication method as working demo
            test_private_key = "0x1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef"
            test_account = Account.from_key(test_private_key)
            auth_address = test_account.address
            
            # Get nonce
            response = requests.get(f"{self.base_url}/api/siwe/nonce")
            if response.status_code != 200:
                raise Exception(f"Failed to get nonce: {response.text}")
            
            nonce = response.json()["nonce"]
            self.log_event("AUTH", f"Got nonce: {nonce[:20]}...")
            
            # Create SIWE message
            message = f"""localhost:8000 wants you to sign in with your Ethereum account:
{auth_address}

Sign in with Ethereum to the zk-voto app.

URI: http://localhost:8000
Version: 1
Chain ID: 1337
Nonce: {nonce}
Issued At: {datetime.now(timezone.utc).isoformat()}
Expiration Time: {(datetime.now(timezone.utc) + timedelta(minutes=10)).isoformat()}"""
            
            # Sign message
            message_hash = encode_defunct(text=message)
            signature = test_account.sign_message(message_hash)
            
            # Verify signature
            verify_data = {
                "message": message,
                "signature": signature.signature.hex(),
                "address": auth_address
            }
            
            response = requests.post(f"{self.base_url}/api/siwe/verify", json=verify_data)
            if response.status_code == 200:
                self.access_token = response.json()["access_token"]
                self.log_event("AUTH", f"Authentication successful with {auth_address}")
                return True
            else:
                raise Exception(f"Authentication failed: {response.text}")
                
        except Exception as e:
            self.log_event("ERROR", f"Authentication failed: {e}")
            return False

    def get_existing_data(self):
        """Get existing election data from the system"""
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            
            # Get current user info
            response = requests.get(f"{self.base_url}/api/siwe/me", headers=headers)
            if response.status_code == 200:
                user_info = response.json()
                self.log_event("DATA", f"Current user: {user_info.get('address', 'N/A')} (ID: {user_info.get('id', 'N/A')})")
            
            # Get elections
            response = requests.get(f"{self.base_url}/api/elections", headers=headers)
            if response.status_code == 200:
                elections = response.json()
                if elections:
                    self.demo_data["election"] = elections[0]
                    self.log_event("DATA", f"Using existing election: {self.demo_data['election']['title']}")
                else:
                    self.log_event("ERROR", "No elections found")
                    return False
            
            # Get candidates
            response = requests.get(f"{self.base_url}/api/elections/{self.demo_data['election']['id']}/candidates", headers=headers)
            if response.status_code == 200:
                self.demo_data["candidates"] = response.json()
                self.log_event("DATA", f"Found {len(self.demo_data['candidates'])} candidates")
                for candidate in self.demo_data["candidates"]:
                    self.log_event("DATA", f"   - {candidate['name']} ({candidate.get('onchain_address', 'N/A')})")
            
            # Get voters
            response = requests.get(f"{self.base_url}/api/elections/{self.demo_data['election']['id']}/voters", headers=headers)
            if response.status_code == 200:
                self.demo_data["voters"] = response.json()
                self.log_event("DATA", f"Found {len(self.demo_data['voters'])} voters")
                for voter in self.demo_data["voters"]:
                    self.log_event("DATA", f"   - {voter.get('person', {}).get('first_name', 'Unknown')} ({voter.get('eth_address', 'N/A')})")
            
            return True
            
        except Exception as e:
            self.log_event("ERROR", f"Failed to get existing data: {e}")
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
                    voter_name = voter.get('person', {}).get('first_name', 'Unknown')
                    self.log_event("TOKENS", f"Token issued to {voter_name}: {token['token'][:20]}...")
                    self.log_event("TRANSACTION", "Vote token issuance", {
                        "voter_id": voter["id"],
                        "token_id": token["id"],
                        "eth_address": voter.get('eth_address', 'N/A')
                    })
                else:
                    self.log_event("WARNING", f"Token might already be issued for voter {voter['id']}")
            
            return True
            
        except Exception as e:
            self.log_event("ERROR", f"Token issuance failed: {e}")
            return False

    def submit_votes(self):
        """Submit votes and log transactions"""
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            
            self.log_event("VOTING", "Submitting votes...")
            
            # Submit votes for each voter
            for i, voter in enumerate(self.demo_data["voters"]):
                if "vote_token" in voter and self.demo_data["candidates"]:
                    # Rotate through candidates
                    candidate = self.demo_data["candidates"][i % len(self.demo_data["candidates"])]
                    
                    vote_data = {
                        "election_id": self.demo_data["election"]["id"],
                        "candidate_id": candidate["id"],
                        "vote_weight": 1,
                        "token": voter["vote_token"]
                    }
                    
                    response = requests.post(f"{self.base_url}/api/votes", json=vote_data, headers=headers)
                    if response.status_code == 201:
                        vote = response.json()
                        self.demo_data["votes"].append(vote)
                        voter_name = voter.get('person', {}).get('first_name', 'Unknown')
                        candidate_name = candidate.get('name', 'Unknown')
                        self.log_event("VOTING", f"Vote submitted by {voter_name} for {candidate_name}")
                        self.log_event("TRANSACTION", "Vote submission", {
                            "voter_id": voter["id"],
                            "candidate_id": candidate["id"],
                            "eth_address": voter.get('eth_address', 'N/A'),
                            "vote_id": vote["id"]
                        })
                    else:
                        self.log_event("ERROR", f"Failed to submit vote: {response.text}")
            
            return True
            
        except Exception as e:
            self.log_event("ERROR", f"Vote submission failed: {e}")
            return False

    def calculate_results(self):
        """Calculate and display results"""
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            
            self.log_event("RESULTS", "Calculating election results...")
            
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
                
                if results.get('winner'):
                    self.log_event("RESULTS", f"🏆 WINNER: {results['winner']['candidate_name']} with {results['winner']['votes']} votes")
                
                self.log_event("RESULTS", "Detailed Results:")
                for result in results.get('results', []):
                    self.log_event("RESULTS", f"  - {result['candidate_name']}: {result['votes']} votes ({result['percentage']:.1f}%)")
                
                self.log_event("RESULTS", "=" * 50)
                
                return results
            else:
                self.log_event("ERROR", f"Failed to get results: {response.text}")
                return None
                
        except Exception as e:
            self.log_event("ERROR", f"Results calculation failed: {e}")
            return None

    def check_final_balances(self):
        """Check final balances after transactions"""
        try:
            self.log_event("BALANCE", "Final Ganache Account Balances:")
            for i, account in enumerate(self.ganache_accounts):
                balance_wei = self.w3.eth.get_balance(account)
                balance_eth = self.w3.from_wei(balance_wei, 'ether')
                self.demo_data["final_balances"][account] = float(balance_eth)
                
                initial_balance = self.demo_data["initial_balances"].get(account, 0)
                change = balance_eth - initial_balance
                
                self.log_event("BALANCE", f"   Account {i}: {account}")
                self.log_event("BALANCE", f"     Initial: {initial_balance} ETH")
                self.log_event("BALANCE", f"     Final: {balance_eth} ETH")
                self.log_event("BALANCE", f"     Change: {change:+.6f} ETH")
            
            return True
            
        except Exception as e:
            self.log_event("ERROR", f"Balance check failed: {e}")
            return False

    def show_final_summary(self):
        """Show final summary with all details"""
        print("\n" + "=" * 60)
        print("🎉 FOCUSED ELECTION DEMO SUMMARY")
        print("=" * 60)
        
        print(f"\n📊 ELECTION DETAILS:")
        if self.demo_data['election']:
            print(f"   Title: {self.demo_data['election']['title']}")
            print(f"   ID: {self.demo_data['election']['id']}")
        
        print(f"\n🗳️ VOTING STATISTICS:")
        print(f"   Candidates: {len(self.demo_data['candidates'])}")
        print(f"   Voters: {len(self.demo_data['voters'])}")
        print(f"   Votes Submitted: {len(self.demo_data['votes'])}")
        
        print(f"\n🔑 GANACHE ACCOUNTS USED:")
        for i, account in enumerate(self.ganache_accounts[:5]):  # Show first 5
            role = ["Admin", "Org", "Voter 1", "Voter 2", "Voter 3"][i]
            print(f"   {role}: {account}")
        
        print(f"\n💳 TRANSACTIONS LOGGED: {len(self.demo_data['transactions'])}")
        for tx in self.demo_data['transactions']:
            print(f"   [{tx['timestamp']}] {tx['message']}")
        
        print(f"\n🔗 GANACHE UI:")
        print(f"   Open Ganache UI at: http://localhost:7545")
        print(f"   Check transactions and balance changes")
        print(f"   Network: Local (1337)")
        
        print("\n" + "=" * 60)
        print("✅ DEMO COMPLETED SUCCESSFULLY!")
        print("=" * 60)

    def run_demo(self):
        """Run the focused election demo"""
        try:
            # Step 1: Setup Ganache connection
            if not self.setup_ganache_connection():
                return False
            
            # Step 2: Authenticate
            if not self.authenticate():
                return False
            
            # Step 3: Get existing data
            if not self.get_existing_data():
                return False
            
            # Step 4: Issue vote tokens
            if not self.issue_vote_tokens():
                return False
            
            # Step 5: Submit votes
            if not self.submit_votes():
                return False
            
            # Step 6: Calculate results
            results = self.calculate_results()
            
            # Step 7: Check final balances
            self.check_final_balances()
            
            # Step 8: Show final summary
            self.show_final_summary()
            
            return True
            
        except Exception as e:
            self.log_event("ERROR", f"Demo failed: {e}")
            return False

if __name__ == "__main__":
    demo = FocusedElectionDemo()
    demo.run_demo()
