#!/usr/bin/env python3
"""
Comprehensive Test Suite for SIWE Authentication and Voting System
================================================================

This script provides comprehensive testing for:
1. SIWE Authentication Flow
2. Database Operations
3. API Endpoints
4. Voting System Functionality
5. Error Handling
"""

import requests
import json
import time
import sys
from datetime import datetime, timezone, timedelta
from eth_account import Account
from eth_account.messages import encode_defunct
import os

class TestSuite:
    def __init__(self, base_url="http://127.0.0.1:8000"):
        self.base_url = base_url
        self.session = requests.Session()
        self.test_results = []
        self.access_token = None
        self.test_address = "0x1Be31A94361a391bBaFB2a4CCd704F57dc04d4bb"
        self.private_key = "0x1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef"
        
    def log_test(self, test_name, success, message="", details=None):
        """Log test results"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
        if message:
            print(f"   {message}")
        if details:
            print(f"   Details: {details}")
        
        self.test_results.append({
            "test": test_name,
            "success": success,
            "message": message,
            "details": details
        })
        print()
    
    def generate_siwe_signature(self, nonce):
        """Generate SIWE signature for testing"""
        acct = Account.from_key(self.private_key)
        
        message = f"""localhost:8000 wants you to sign in with your Ethereum account:
{acct.address}

Sign in with Ethereum to the zk-voto app.

URI: http://localhost:8000
Version: 1
Chain ID: 1
Nonce: {nonce}
Issued At: {datetime.now(timezone.utc).isoformat()}
Expiration Time: {(datetime.now(timezone.utc).replace(microsecond=0) + timedelta(minutes=10)).isoformat()}"""
        
        eth_message = encode_defunct(text=message)
        signature = acct.sign_message(eth_message).signature.hex()
        
        return {
            "message": message,
            "signature": signature,
            "address": acct.address
        }
    
    def test_health_check(self):
        """Test basic API health"""
        try:
            response = self.session.get(f"{self.base_url}/")
            success = response.status_code == 200
            data = response.json() if success else {}
            self.log_test(
                "Health Check",
                success,
                f"Status: {response.status_code}",
                data
            )
            return success
        except Exception as e:
            self.log_test("Health Check", False, f"Error: {str(e)}")
            return False
    
    def test_siwe_nonce_endpoint(self):
        """Test SIWE nonce generation"""
        try:
            response = self.session.get(f"{self.base_url}/api/siwe/nonce")
            success = response.status_code == 200
            data = response.json() if success else {}
            
            if success and "nonce" in data and "expires_at" in data:
                self.log_test(
                    "SIWE Nonce Generation",
                    True,
                    f"Nonce: {data['nonce'][:20]}...",
                    data
                )
                return data["nonce"]
            else:
                self.log_test("SIWE Nonce Generation", False, f"Invalid response: {data}")
                return None
        except Exception as e:
            self.log_test("SIWE Nonce Generation", False, f"Error: {str(e)}")
            return None
    
    def test_siwe_verification(self, nonce):
        """Test SIWE signature verification"""
        try:
            siwe_data = self.generate_siwe_signature(nonce)
            
            response = self.session.post(
                f"{self.base_url}/api/siwe/verify",
                json=siwe_data,
                headers={"Content-Type": "application/json"}
            )
            
            success = response.status_code == 200
            data = response.json() if success else {}
            
            if success and "access_token" in data:
                self.access_token = data["access_token"]
                self.log_test(
                    "SIWE Verification",
                    True,
                    f"Token: {data['access_token'][:50]}...",
                    {
                        "user_id": data.get("user", {}).get("id"),
                        "eth_address": data.get("user", {}).get("eth_address"),
                        "roles": data.get("user", {}).get("roles")
                    }
                )
                return True
            else:
                self.log_test("SIWE Verification", False, f"Error: {data}")
                return False
        except Exception as e:
            self.log_test("SIWE Verification", False, f"Error: {str(e)}")
            return False
    
    def test_authenticated_endpoints(self):
        """Test authenticated endpoints"""
        if not self.access_token:
            self.log_test("Authenticated Endpoints", False, "No access token available")
            return False
        
        headers = {"Authorization": f"Bearer {self.access_token}"}
        
        # Test /api/siwe/me endpoint
        try:
            response = self.session.get(f"{self.base_url}/api/siwe/me", headers=headers)
            success = response.status_code == 200
            data = response.json() if success else {}
            
            self.log_test(
                "Get Current User Info",
                success,
                f"Status: {response.status_code}",
                data
            )
        except Exception as e:
            self.log_test("Get Current User Info", False, f"Error: {str(e)}")
        
        return True
    
    def test_database_operations(self):
        """Test database operations through API"""
        if not self.access_token:
            self.log_test("Database Operations", False, "No access token available")
            return False
        
        headers = {"Authorization": f"Bearer {self.access_token}"}
        
        # Test getting organizations
        try:
            response = self.session.get(f"{self.base_url}/api/organizations", headers=headers)
            success = response.status_code == 200
            data = response.json() if success else {}
            
            self.log_test(
                "Get Organizations",
                success,
                f"Found {len(data)} organizations",
                data[:2] if isinstance(data, list) else data
            )
        except Exception as e:
            self.log_test("Get Organizations", False, f"Error: {str(e)}")
        
        # Test getting elections
        try:
            response = self.session.get(f"{self.base_url}/api/elections", headers=headers)
            success = response.status_code == 200
            data = response.json() if success else {}
            
            self.log_test(
                "Get Elections",
                success,
                f"Found {len(data)} elections",
                data[:2] if isinstance(data, list) else data
            )
        except Exception as e:
            self.log_test("Get Elections", False, f"Error: {str(e)}")
        
        return True
    
    def test_error_handling(self):
        """Test error handling scenarios"""
        
        # Test invalid nonce
        try:
            invalid_data = {
                "message": "invalid message",
                "signature": "invalid_signature",
                "address": "0xinvalid"
            }
            
            response = self.session.post(
                f"{self.base_url}/api/siwe/verify",
                json=invalid_data,
                headers={"Content-Type": "application/json"}
            )
            
            success = response.status_code == 400 or response.status_code == 500
            self.log_test(
                "Invalid SIWE Data Handling",
                success,
                f"Status: {response.status_code}",
                response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
            )
        except Exception as e:
            self.log_test("Invalid SIWE Data Handling", False, f"Error: {str(e)}")
        
        # Test expired nonce
        try:
            # Use an old nonce
            old_nonce = "expired_nonce_12345"
            siwe_data = self.generate_siwe_signature(old_nonce)
            
            response = self.session.post(
                f"{self.base_url}/api/siwe/verify",
                json=siwe_data,
                headers={"Content-Type": "application/json"}
            )
            
            success = response.status_code == 400
            self.log_test(
                "Expired Nonce Handling",
                success,
                f"Status: {response.status_code}",
                response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
            )
        except Exception as e:
            self.log_test("Expired Nonce Handling", False, f"Error: {str(e)}")
        
        # Test unauthorized access
        try:
            response = self.session.get(f"{self.base_url}/api/siwe/me")
            success = response.status_code == 401
            self.log_test(
                "Unauthorized Access Handling",
                success,
                f"Status: {response.status_code}",
                response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
            )
        except Exception as e:
            self.log_test("Unauthorized Access Handling", False, f"Error: {str(e)}")
    
    def test_performance(self):
        """Test API performance"""
        if not self.access_token:
            self.log_test("Performance Tests", False, "No access token available")
            return False
        
        headers = {"Authorization": f"Bearer {self.access_token}"}
        
        # Test nonce generation performance
        try:
            start_time = time.time()
            response = self.session.get(f"{self.base_url}/api/siwe/nonce")
            end_time = time.time()
            
            success = response.status_code == 200
            response_time = (end_time - start_time) * 1000  # Convert to milliseconds
            
            self.log_test(
                "Nonce Generation Performance",
                success,
                f"Response time: {response_time:.2f}ms",
                {"response_time_ms": response_time}
            )
        except Exception as e:
            self.log_test("Nonce Generation Performance", False, f"Error: {str(e)}")
        
        # Test multiple concurrent requests
        try:
            import threading
            import queue
            
            results = queue.Queue()
            
            def make_request():
                try:
                    start = time.time()
                    response = self.session.get(f"{self.base_url}/api/siwe/nonce")
                    end = time.time()
                    results.put((response.status_code, (end - start) * 1000))
                except Exception as e:
                    results.put((0, str(e)))
            
            # Start 5 concurrent requests
            threads = []
            for _ in range(5):
                thread = threading.Thread(target=make_request)
                thread.start()
                threads.append(thread)
            
            # Wait for all threads to complete
            for thread in threads:
                thread.join()
            
            # Collect results
            status_codes = []
            response_times = []
            while not results.empty():
                status, time_or_error = results.get()
                if isinstance(time_or_error, (int, float)):
                    status_codes.append(status)
                    response_times.append(time_or_error)
                else:
                    status_codes.append(0)
            
            success = all(code == 200 for code in status_codes)
            avg_time = sum(response_times) / len(response_times) if response_times else 0
            
            self.log_test(
                "Concurrent Request Handling",
                success,
                f"Average response time: {avg_time:.2f}ms",
                {
                    "successful_requests": sum(1 for code in status_codes if code == 200),
                    "total_requests": len(status_codes),
                    "average_response_time_ms": avg_time
                }
            )
        except Exception as e:
            self.log_test("Concurrent Request Handling", False, f"Error: {str(e)}")
    
    def test_voting_system_integration(self):
        """Test voting system integration"""
        if not self.access_token:
            self.log_test("Voting System Integration", False, "No access token available")
            return False
        
        headers = {"Authorization": f"Bearer {self.access_token}"}
        
        # Test getting elections (should show available elections)
        try:
            response = self.session.get(f"{self.base_url}/api/elections", headers=headers)
            success = response.status_code == 200
            elections = response.json() if success else []
            
            if success and elections:
                election_id = elections[0]["id"]
                self.log_test(
                    "Get Available Elections",
                    True,
                    f"Found {len(elections)} elections",
                    {"election_id": election_id, "title": elections[0].get("title")}
                )
                
                # Test getting candidates for the election
                try:
                    response = self.session.get(f"{self.base_url}/api/elections/{election_id}/candidates", headers=headers)
                    success = response.status_code == 200
                    candidates = response.json() if success else []
                    
                    self.log_test(
                        "Get Election Candidates",
                        success,
                        f"Found {len(candidates)} candidates",
                        candidates[:2] if candidates else []
                    )
                except Exception as e:
                    self.log_test("Get Election Candidates", False, f"Error: {str(e)}")
            else:
                self.log_test("Get Available Elections", False, "No elections found")
        except Exception as e:
            self.log_test("Get Available Elections", False, f"Error: {str(e)}")
    
    def run_all_tests(self):
        """Run all tests in sequence"""
        print("🚀 Starting Comprehensive Test Suite")
        print("=" * 60)
        
        # Basic connectivity tests
        self.test_health_check()
        
        # SIWE authentication flow
        nonce = self.test_siwe_nonce_endpoint()
        if nonce:
            self.test_siwe_verification(nonce)
        
        # Authenticated endpoints
        self.test_authenticated_endpoints()
        
        # Database operations
        self.test_database_operations()
        
        # Error handling
        self.test_error_handling()
        
        # Performance tests
        self.test_performance()
        
        # Voting system integration
        self.test_voting_system_integration()
        
        # Summary
        self.print_summary()
    
    def print_summary(self):
        """Print test summary"""
        print("\n" + "=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result["success"])
        failed_tests = total_tests - passed_tests
        
        print(f"Total Tests: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        if failed_tests > 0:
            print("\n❌ FAILED TESTS:")
            for result in self.test_results:
                if not result["success"]:
                    print(f"  - {result['test']}: {result['message']}")
        
        print("\n" + "=" * 60)
        
        return passed_tests == total_tests

def main():
    """Main function"""
    print("🔐 SIWE Authentication & Voting System - Comprehensive Test Suite")
    print("=" * 80)
    
    # Check if server is running
    try:
        response = requests.get("http://127.0.0.1:8000/", timeout=5)
        if response.status_code != 200:
            print("❌ Server is not running or not responding properly")
            print("Please start the server with: docker-compose up -d")
            sys.exit(1)
    except requests.exceptions.RequestException:
        print("❌ Cannot connect to server at http://127.0.0.1:8000")
        print("Please start the server with: docker-compose up -d")
        sys.exit(1)
    
    # Run tests
    test_suite = TestSuite()
    success = test_suite.run_all_tests()
    
    if success:
        print("\n🎉 All tests passed! The system is working correctly.")
        sys.exit(0)
    else:
        print("\n⚠️  Some tests failed. Please check the output above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
