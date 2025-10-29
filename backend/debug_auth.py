#!/usr/bin/env python3
"""
Debug authentication issues
"""
import sys
import os
sys.path.append('/app')

from services.dual_auth_service import DualAuthService
from database import get_db

def debug_auth():
    db = next(get_db())
    auth_service = DualAuthService(db)
    
    # Test password hashing
    test_password = "test"
    print(f"Original password: '{test_password}'")
    print(f"Password length: {len(test_password)}")
    print(f"Password bytes: {len(test_password.encode('utf-8'))}")
    
    try:
        hashed = auth_service.get_password_hash(test_password)
        print(f"Hash successful: {hashed[:50]}...")
        
        # Test verification
        verified = auth_service.verify_password(test_password, hashed)
        print(f"Verification successful: {verified}")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_auth()
