#!/usr/bin/env python3
"""
Create a JWT token for the super admin user
"""
import os
import sys
import jwt
from datetime import datetime, timedelta, timezone

# Add the backend directory to the path
sys.path.append('backend')

from backend.database import get_db
from backend.models.user import User, UserType
from backend.services.dual_auth_service import DualAuthService

def create_admin_token():
    """Create a JWT token for the super admin user."""
    # Get database session
    db = next(get_db())
    
    # Find the super admin user
    super_admin = db.query(User).filter(User.user_type == UserType.SUPER_ADMIN).first()
    
    if not super_admin:
        print("❌ No super admin user found!")
        return None
    
    print(f"✅ Found super admin: {super_admin.email} (ID: {super_admin.id})")
    
    # Create auth service
    auth_service = DualAuthService(db)
    
    # Create token for super admin
    token = auth_service.create_access_token(
        user_id=super_admin.id,
        auth_method="password",
        eth_address=None
    )
    
    print(f"🔑 Super Admin Token: {token}")
    print(f"📧 Email: {super_admin.email}")
    print(f"👤 User Type: {super_admin.user_type}")
    
    return token

if __name__ == "__main__":
    create_admin_token()
