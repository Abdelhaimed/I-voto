#!/usr/bin/env python3
"""
Script to run the election on-chain creation test with enhanced logging.
This script demonstrates the complete flow of creating an election and storing it on-chain.
"""

import os
import sys
import logging
import subprocess
from datetime import datetime

# Add the backend directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Configure detailed logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(f'election_onchain_test_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log')
    ]
)

logger = logging.getLogger(__name__)

def run_election_onchain_test():
    """Run the election on-chain creation test with detailed logging."""
    
    logger.info("🚀 Starting Election On-Chain Creation Test")
    logger.info("=" * 80)
    logger.info(f"Test started at: {datetime.now()}")
    logger.info(f"Python version: {sys.version}")
    logger.info(f"Working directory: {os.getcwd()}")
    
    try:
        # Set environment variables
        os.environ["DATABASE_URL"] = "postgresql://root:hama123*@localhost:5432/ivoto_test"
        os.environ["GANACHE_URL"] = "http://localhost:8545"
        os.environ["PYTHONPATH"] = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        logger.info("Environment variables set:")
        logger.info(f"  DATABASE_URL: {os.environ.get('DATABASE_URL')}")
        logger.info(f"  GANACHE_URL: {os.environ.get('GANACHE_URL')}")
        logger.info(f"  PYTHONPATH: {os.environ.get('PYTHONPATH')}")
        
        # Run the specific test
        test_command = [
            sys.executable, "-m", "pytest", 
            "tests/integration/test_election_onchain_creation.py::TestElectionOnChainCreation::test_create_election_with_onchain_storage_and_logs",
            "-v", "-s", "--tb=short", "--log-cli-level=INFO"
        ]
        
        logger.info(f"Running command: {' '.join(test_command)}")
        logger.info("-" * 80)
        
        # Run the test
        result = subprocess.run(
            test_command,
            cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            capture_output=False,  # Let output go to console
            text=True
        )
        
        logger.info("-" * 80)
        logger.info(f"Test completed with exit code: {result.returncode}")
        
        if result.returncode == 0:
            logger.info("✅ Test passed successfully!")
        else:
            logger.error("❌ Test failed!")
            
        return result.returncode == 0
        
    except Exception as e:
        logger.error(f"❌ Error running test: {e}")
        return False

def run_all_election_tests():
    """Run all election-related tests."""
    
    logger.info("🔄 Running All Election Tests")
    logger.info("=" * 80)
    
    try:
        # Set environment variables
        os.environ["DATABASE_URL"] = "postgresql://root:hama123*@localhost:5432/ivoto_test"
        os.environ["GANACHE_URL"] = "http://localhost:8545"
        os.environ["PYTHONPATH"] = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        # Run all election tests
        test_command = [
            sys.executable, "-m", "pytest", 
            "tests/integration/test_election_onchain_creation.py",
            "-v", "-s", "--tb=short", "--log-cli-level=INFO"
        ]
        
        logger.info(f"Running command: {' '.join(test_command)}")
        logger.info("-" * 80)
        
        result = subprocess.run(
            test_command,
            cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            capture_output=False,
            text=True
        )
        
        logger.info("-" * 80)
        logger.info(f"All tests completed with exit code: {result.returncode}")
        
        return result.returncode == 0
        
    except Exception as e:
        logger.error(f"❌ Error running tests: {e}")
        return False

if __name__ == "__main__":
    print("Election On-Chain Creation Test Runner")
    print("=" * 50)
    print("1. Run single on-chain test")
    print("2. Run all election tests")
    print("3. Exit")
    
    choice = input("\nEnter your choice (1-3): ").strip()
    
    if choice == "1":
        success = run_election_onchain_test()
        sys.exit(0 if success else 1)
    elif choice == "2":
        success = run_all_election_tests()
        sys.exit(0 if success else 1)
    elif choice == "3":
        print("Goodbye!")
        sys.exit(0)
    else:
        print("Invalid choice!")
        sys.exit(1)
